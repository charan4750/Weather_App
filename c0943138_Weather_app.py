
"""
Weather App
Author : Charan Devaraju
rollnumber: c0943138
"""
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import io
import json
import threading
from datetime import datetime, timedelta
import os
import sys
import urllib.request
import urllib.parse
import json as jsonlib

# storing the script folder used and also path and the  config file pat
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(SCRIPT_DIR, "config.json")

# The weather API key got form the openweather website 
API_KEY = "84123b47203ffa4db4807f444d53aed0"  
API_URL = "https://api.openweathermap.org/data/2.5/weather"

# The function used  to read a saved city and interval from config.json
def read_config():
    try:
        with open(CONFIG_PATH, "r") as f:
            return json.load(f)
    except Exception:
        # if the file is not found just use defaults
        return {"city": "Sarnia", "interval": 5}

# The function used to fetch the weather data from API
def fetch_weather(city):
    try:
        params = {
            "q": city,
            "appid": API_KEY,
            "units": "metric"  # To use metric so the temp is displayed  in °C
        }
        url = API_URL + "?" + urllib.parse.urlencode(params)
        with urllib.request.urlopen(url) as r:
            return jsonlib.loads(r.read().decode())
    except Exception as e:
        print("Error fetching weather:", e)
        return None

# The function used  to download the weather icon from openweathermap
def fetch_icon_image(icon_code):
    url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
    with urllib.request.urlopen(url) as r:
        return Image.open(io.BytesIO(r.read()))

# The main app class 
class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Desktop App")
        self.root.geometry("500x500")
        self.root.resizable(False, False)

        # To get the  city and refresh interval from config file
        self.city = read_config().get("city", "Sarnia")
        self.interval_min = read_config().get("interval", 5)
        self.next_update = None  # time when next update happens

        # The UI design 
        self.main_frame = ttk.Frame(root, padding=20)
        self.main_frame.pack(expand=True, fill="both")

        # The label to show which city’s weather is being displayed
        self.city_label = ttk.Label(self.main_frame, text=f"Weather in {self.city}", font=("Arial", 18, "bold"), anchor="center", justify="center")
        self.city_label.pack(pady=10)

        # The temperature display in both °C and °F
        self.temp_label = ttk.Label(self.main_frame, text="-- °C / -- °F", font=("Arial", 24, "bold"), anchor="center", justify="center")
        self.temp_label.pack(pady=5)

        self.icon_label = ttk.Label(self.main_frame, anchor="center", justify="center")
        self.icon_label.pack(pady=5)

        # The condition text like  clear sky, few clouds ect
        self.cond_label = ttk.Label(self.main_frame, text="Condition: --", font=("Arial", 14), anchor="center", justify="center")
        self.cond_label.pack(pady=5)

        # The pressure, humidity, wind speed is displayed 
        self.extra_label = ttk.Label(self.main_frame, text="Clouds: --%   Wind: -- m/s   Humidity: --%   Pressure: -- hPa", font=("Arial", 12), anchor="center", justify="center")
        self.extra_label.pack(pady=5)

        # The date and  time display at the bottom
        self.datetime_label = ttk.Label(self.main_frame, text="", font=("Arial", 12), anchor="center", justify="center")
        self.datetime_label.pack(pady=10)

        # The label that shows the countdown for next update
        self.countdown_label = ttk.Label(self.main_frame, text="", font=("Arial", 10), anchor="center", justify="center")
        self.countdown_label.pack(pady=5)

        # To call the weather update and clock functions
        self.update_weather()
        self.update_clock()

    # The function used to fetch new weather data every few mins
    def update_weather(self):
        def worker():
            data = fetch_weather(self.city)
            if data:
                self.update_ui_with_weather(data)
                self.next_update = datetime.now() + timedelta(minutes=self.interval_min)
            else:
                messagebox.showerror("Error", "Failed to fetch weather data")
        # To use thread so thet the  UI doesn’t freeze
        threading.Thread(target=worker, daemon=True).start()
        # To schedule the next update automatically
        self.root.after(self.interval_min * 60 * 1000, self.update_weather)

    # The function to update labels and icons with the new weather data
    def update_ui_with_weather(self, d):
        try:
            main = d.get("main", {})
            weather = d.get("weather", [{}])[0]
            wind = d.get("wind", {})
            clouds = d.get("clouds", {}).get("all", "--")

            temp_c = main.get("temp")
            if temp_c is None:
                temp_text = "-- °C / -- °F"
            else:
                temp_f = (temp_c * 9 / 5) + 32  # convert celsius to fahrenheit
                temp_text = f"{temp_c:.1f} °C / {temp_f:.1f} °F"
            self.temp_label.config(text=temp_text)

            cond = weather.get("description", "--").capitalize()
            self.cond_label.config(text=f"Condition: {cond}")

            wind_speed = wind.get("speed", "--")
            humidity = main.get("humidity", "--")
            pressure = main.get("pressure", "--")
            self.extra_label.config(
                text=f"Clouds: {clouds}%   Wind: {wind_speed} m/s   Humidity: {humidity}%   Pressure: {pressure} hPa"
            )

            # To download and show the weather icon
            icon_code = weather.get("icon")
            if icon_code:
                try:
                    img = fetch_icon_image(icon_code)
                    img = img.resize((100, 100), Image.ANTIALIAS)
                    self.icon_photo = ImageTk.PhotoImage(img)
                    self.icon_label.config(image=self.icon_photo)
                except Exception:
                    self.icon_label.config(image="", text="")

        except Exception as e:
            print("Error updating UI:", e, file=sys.stderr)

    # The function that keeps updating the clock and the  countdown
    def update_clock(self):
        now = datetime.now()
        self.datetime_label.config(text=now.strftime("%A, %B %d, %Y  %I:%M:%S %p"))

        # countdown till next refresh
        if self.next_update:
            remaining = self.next_update - now
            if remaining.total_seconds() > 0:
                mins, secs = divmod(int(remaining.total_seconds()), 60)
                self.countdown_label.config(text=f"Next update in: {mins}m {secs}s")
            else:
                self.countdown_label.config(text="Updating...")

        self.root.after(1000, self.update_clock)

# To run the app
if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()
