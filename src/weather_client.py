import requests
from typing import Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


def fetch_weather(city: str, country_code: str) -> Dict[str, Any]:
    """Fetch weather data for a given city and country code."""
    if not API_KEY:
        raise RuntimeError("API_KEY is not set in environment variables.")
    
    params = {
        "q": f"{city},{country_code}",
        "appid": API_KEY,
        "units": "metric"
    }

    resp = requests.get(BASE_URL, params=params, timeout=10)
    if resp.status_code != 200:
        print(f"Error fetching weather data: {resp.status_code} - {resp.text}")
        resp.raise_for_status()
    
    return resp.json()