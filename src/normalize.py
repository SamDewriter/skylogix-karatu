from datetime import datetime
from typing import Dict, Any

PROVIDER = "openweathermap"


def normalize_weather_data(raw_data: Dict[str, Any],
                           city: str,
                           country_code: str) -> Dict[str, Any]:
   
    observed_at = raw_data.get("dt")
    
    # Change to datetime object
    observed_at_dt = datetime.utcfromtimestamp(observed_at)
    print("Observed at (UTC):", observed_at_dt)

    doc = {
        "city": city,
        "country": country_code,
        "coordinates": {
            "lon": raw_data["coord"]["lon"],
            "lat": raw_data["coord"]["lat"]
        },
        "provider": PROVIDER,
        "observed_at": observed_at_dt,
        "metrics": {
            "temperature": raw_data["main"]["temp"],
            "humidity": raw_data["main"]["humidity"],
            "pressure": raw_data["main"]["pressure"],
            "wind_speed": raw_data["wind"]["speed"],
            "wind_direction": raw_data["wind"]["deg"]
        },
        "conditions":{
            "description": raw_data["weather"][0]["description"],
            "icon": raw_data["weather"][0]["icon"]
        },
        "raw": raw_data
    }
    return doc