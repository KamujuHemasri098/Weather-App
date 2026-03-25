import streamlit as st
import requests

st.set_page_config(page_title="Weather App", page_icon=":sunny:", layout="wide")

# API CALLS
def geocode(city):
    r = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 5, "language": "en", "format": "json"},
        timeout=8,
    )
    r.raise_for_status()
    return r.json().get("results", [])

def fetch_weather(lat, lon):
    r = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lat,
            "longitude": lon,
            "current": [
                "temperature_2m",
                "apparent_temperature",
                "relative_humidity_2m",
                "wind_speed_10m",
                "wind_direction_10m",
                "weather_code",
                "precipitation",
                "uv_index",
            ],
            "daily": [
                "temperature_2m_max",
                "temperature_2m_min",
                "precipitation_sum",
                "uv_index_max",
                "weather_code",
            ],
            "hourly": [
                "temperature_2m",
                "precipitation_probability",
            ],
            "timezone": [],
            "forecast_days": 7,
        },
        timeout=10,
    )
    r.raise_for_status()
    return r.json()

# Helper functions
def wind_direction(deg):
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return dirs[round((deg % 360) / 45) % 8]

def get_WMO(code):
    # Add WMO code mapping here
    return "Weather condition"

# UI COMPONENTS
st.title("Weather app :sunny:")
st.caption("Get the current weather and 7-day forecast for any city in the world.")
city_input = st.text_input("Enter a city name", placeholder="e.g. New York, Tokyo, Paris")
unit = st.radio("Select temperature unit", ("Celsius", "Fahrenheit"), horizontal=True)

if not city_input:
    st.info("Please enter a city name to get the weather information.")
    st.stop()

with st.spinner("Fetching location data..."):
    try:
        results = geocode(city_input)
    except Exception as e:
        st.error(f"Geocode Failed: {e}")
        st.stop()

if not results:
    st.error("No location found. Please check the city name and try again.")
    st.stop()

options = [
    f"{r['name']},{r.get('admin1','')}, {r['country']}"
    for r in results
]
selected = st.selectbox("Select the correct location", range(len(options)), format_func=lambda x: options[x])
loc = results[selected]

with st.spinner("Fetching weather data..."):
    try:
        data = fetch_weather(loc["latitude"], loc["longitude"])
    except Exception as e:
        st.error(f"Weather Fetch Failed: {e}")
        st.stop()

cur = data["current"]
daily = data["daily"]
hourly = data["hourly"]

def fmt(c):
    return round(c * 9 / 5 + 32, 1) if unit == "Fahrenheit" else c

# Current Weather
st.divider()
st.subheader(f"Current Weather -- {options[selected]}")
st.metric("Temperature", f"{fmt(cur['temperature_2m'])}°{unit}", f"Feels like {fmt(cur['apparent_temperature'])}°{unit}")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Humidity", f"{cur['relative_humidity_2m']}%")
with col2:
    st.metric("Wind Speed", f"{cur['wind_speed_10m']} km/h ({wind_direction(cur['wind_direction_10m'])})")
with col3:
    st.metric("Precipitation", f"{cur['precipitation']} mm")
with col4:
    st.metric("UV Index", f"{cur['uv_index']}")
st.caption(f"Conditions: {get_WMO(cur['weather_code'])}")