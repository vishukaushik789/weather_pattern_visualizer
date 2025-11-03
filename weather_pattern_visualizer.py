import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import requests
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import random

# ---------------- CONFIG ----------------
API_KEY = "YOUR_API_KEY"  # Replace with your real key
CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"

# ---------------- THEME ----------------
dark_theme = {"bg": "#1e1e1e", "fg": "#ffffff", "card": "#2d2d2d"}
light_theme = {"bg": "#e3f2fd", "fg": "#000000", "card": "#ffffff"}
theme = light_theme
is_dark = False


# ---------------- FETCH DATA ----------------
def get_weather(city):
    """Fetch current weather, else fallback to demo data."""
    params = {"q": city, "appid": API_KEY, "units": "metric"}
    try:
        r = requests.get(CURRENT_URL, params=params, timeout=5)
        data = r.json()
        if data["cod"] != 200:
            raise Exception(data["message"])
        return data
    except Exception:
        return {
            "main": {"temp": random.randint(15, 40), "humidity": random.randint(30, 90), "pressure": 1010},
            "wind": {"speed": round(random.uniform(1, 5), 1)},
            "weather": [{"description": random.choice(["clear sky", "rainy", "cloudy", "sunny"])}],
        }


def get_forecast(city):
    """Fetch forecast data, else fallback to demo."""
    params = {"q": city, "appid": API_KEY, "units": "metric"}
    try:
        r = requests.get(FORECAST_URL, params=params, timeout=5)
        data = r.json()
        if data["cod"] != "200":
            raise Exception(data["message"])
        return data
    except Exception:
        # Generate fake 5-day temperature data
        demo_data = {"list": []}
        base_temp = random.randint(20, 35)
        for i in range(0, 40, 8):
            demo_data["list"].append({
                "main": {"temp": base_temp + random.randint(-3, 3)},
                "dt_txt": f"2025-11-{3 + (i // 8)} 12:00:00"
            })
        return demo_data


# ---------------- DISPLAY DATA ----------------
def display_weather():
    city = city_entry.get().strip() or "Unknown"
    data = get_weather(city)
    forecast = get_forecast(city)

    temp = data["main"]["temp"]
    humidity = data["main"]["humidity"]
    pressure = data["main"]["pressure"]
    wind = data["wind"]["speed"]
    desc = data["weather"][0]["description"].capitalize()

    info_label.config(
        text=f"📍 City: {city}\n🌤 Condition: {desc}\n🌡 Temp: {temp}°C\n💧 Humidity: {humidity}%\n"
             f"🌪 Pressure: {pressure} hPa\n💨 Wind Speed: {wind} m/s",
        bg=theme["card"], fg=theme["fg"]
    )

    draw_bar_chart(temp, humidity, pressure, wind)
    draw_forecast_chart(forecast)


# ---------------- CHARTS ----------------
def draw_bar_chart(temp, humidity, pressure, wind):
    for widget in chart_frame.winfo_children():
        widget.destroy()

    categories = ["Temp (°C)", "Humidity (%)", "Pressure (hPa)", "Wind (m/s)"]
    values = [temp, humidity, pressure, wind]
    colors = ["#ff7043", "#42a5f5", "#ffeb3b", "#66bb6a"]

    fig, ax = plt.subplots(figsize=(4.8, 3.2), dpi=100)
    ax.bar(categories, values, color=colors)
    ax.set_title("Current Weather Stats", fontsize=13, color=theme["fg"])
    ax.set_facecolor(theme["card"])
    fig.patch.set_facecolor(theme["card"])
    ax.tick_params(colors=theme["fg"])
    ax.spines[:].update({"color": theme["fg"]})

    canvas = FigureCanvasTkAgg(fig, master=chart_frame)
    canvas.draw()
    canvas.get_tk_widget().pack()


def draw_forecast_chart(forecast):
    for widget in forecast_frame.winfo_children():
        widget.destroy()

    temps, times = [], []
    for i in range(0, 40, 8):
        temps.append(forecast["list"][i]["main"]["temp"])
        times.append(forecast["list"][i]["dt_txt"].split(" ")[0])

    fig, ax = plt.subplots(figsize=(5, 3), dpi=100)
    ax.plot(times, temps, marker="o", color="#ff7043", linewidth=2)
    ax.fill_between(times, temps, color="#ffccbc", alpha=0.4)
    ax.set_title("5-Day Temperature Trend", fontsize=13, color=theme["fg"])
    ax.set_facecolor(theme["card"])
    fig.patch.set_facecolor(theme["card"])
    ax.tick_params(colors=theme["fg"])
    ax.spines[:].update({"color": theme["fg"]})

    canvas = FigureCanvasTkAgg(fig, master=forecast_frame)
    canvas.draw()
    canvas.get_tk_widget().pack()


# ---------------- THEME SWITCH ----------------
def toggle_theme():
    global is_dark, theme
    is_dark = not is_dark
    theme = dark_theme if is_dark else light_theme
    update_theme()


def update_theme():
    root.config(bg=theme["bg"])
    title_label.config(bg=theme["card"], fg=theme["fg"])
    frame.config(bg=theme["bg"])
    info_label.config(bg=theme["card"], fg=theme["fg"])
    chart_frame.config(bg=theme["bg"])
    forecast_frame.config(bg=theme["bg"])
    toggle_btn.config(bg="#4caf50" if not is_dark else "#8bc34a", fg="white")


# ---------------- GUI ----------------
root = tk.Tk()
root.title("🌦 Weather Pattern Visualizer (Offline Mode)")
root.geometry("700x650")
root.config(bg=theme["bg"])

title_label = tk.Label(
    root,
    text="🌤 Weather Pattern Visualizer (Offline Mode Ready)",
    font=("Helvetica", 18, "bold"),
    bg=theme["card"],
    fg=theme["fg"],
    pady=10,
)
title_label.pack(fill=tk.X, pady=10)

frame = tk.Frame(root, bg=theme["bg"])
frame.pack(pady=15)

city_entry = tk.Entry(frame, width=25, font=("Arial", 14))
city_entry.grid(row=0, column=0, padx=10)
city_entry.insert(0, "Enter City Name")

fetch_btn = tk.Button(
    frame,
    text="Get Weather",
    command=display_weather,
    bg="#2196f3",
    fg="white",
    font=("Arial", 12, "bold"),
    relief="flat",
    padx=10,
    pady=5,
)
fetch_btn.grid(row=0, column=1)

toggle_btn = tk.Button(
    root, text="🌗 Toggle Theme", command=toggle_theme,
    bg="#4caf50", fg="white", font=("Arial", 12, "bold"), relief="flat"
)
toggle_btn.pack(pady=5)

info_label = tk.Label(root, text="", font=("Arial", 13), bg=theme["card"], fg=theme["fg"], justify="left")
info_label.pack(pady=10, fill=tk.X, padx=30)

chart_frame = tk.Frame(root, bg=theme["bg"])
chart_frame.pack(pady=5)

forecast_frame = tk.Frame(root, bg=theme["bg"])
forecast_frame.pack(pady=10)

root.mainloop()