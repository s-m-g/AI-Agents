import datetime
import sys
import requests
import os

def get_current_time():
    """Returns the current date and time. Use this when the user asks 'what time is it'."""
    return str(datetime.datetime.now())

def get_python_version():
    """Returns the version of Python currently running. Use this for technical queries."""
    return sys.version

def calculate_travel_budget(days, daily_budget):
    """Returns the total travel budget for a given number of days and daily budget."""
    total_budget = days * daily_budget
    return f"The total travel budget for {days} days is {total_budget}."

def get_weather(city):
    """Returns current weather for a city. Use this when user asks about weather/temperature."""
    try:
        url = f"https://wttr.in/{city}"
        params = {"format": "j1"}  # JSON output
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        current = data["current_condition"][0]
        desc = current["weatherDesc"][0]["value"]
        temp_c = current["temp_C"]
        feels_like_c = current["FeelsLikeC"]
        humidity = current["humidity"]
        wind_kmph = current["windspeedKmph"]
        return (
            f"Current weather in {city}: {desc}, {temp_c}°C "
            f"(feels like {feels_like_c}°C), humidity {humidity}%, "
            f"wind {wind_kmph} km/h."
        )
    except Exception as e:
        return f"Unable to fetch weather for {city}. Error: {str(e)}"


# We put them in a list to export them easily
tools_list = [get_current_time, get_python_version, calculate_travel_budget, get_weather]
tools_map = {
    "get_current_time": get_current_time,
    "get_python_version": get_python_version,
    "calculate_travel_budget" : calculate_travel_budget,
    "get_weather" : get_weather
}