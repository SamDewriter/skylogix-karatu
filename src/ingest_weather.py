from typing import List
from .mongo_client import get_skylogix_collection
from .weather_client import fetch_weather
from .normalize import normalize_weather_data
from pymongo import UpdateOne, ASCENDING, errors as pymongo_errors


CITIES = [
    {"city": "Nairobi", "country_code": "KE"},
    {"city": "Lagos", "country_code": "NG"},
    {"city": "Accra", "country_code": "GH"},
    {"city": "Johannesburg", "country_code": "ZA"},
]

def ensure_indexes():
    col = get_skylogix_collection()
    col.create_index("updatedAt")
    col.create_index([("city", ASCENDING), ("observed_at", ASCENDING)])


def ingest_once(cities: List[dict] = None):
    if cities is None:
        cities = CITIES
    
    if not cities:
        print("No cities provided for ingestion.")
        return
    
    col = get_skylogix_collection()
    
    operations = []

    for c in cities: 
        city = c["city"]
        country_code = c["country_code"]
        print(f"Fetching weather data for {city}, {country_code}...")
        try:
            raw_data = fetch_weather(city, country_code)
            normalized_doc = normalize_weather_data(raw_data, city, country_code)
            
            filter_query = {
                "city": city,
                "country": country_code,
                "observed_at": normalized_doc["observed_at"]
            }
            update_doc = {
                "$set": normalized_doc,
                "$currentDate": {"updatedAt": True}
            }
            operations.append(UpdateOne(filter_query, update_doc, upsert=True))
        except Exception as e:
            print(f"Error processing {city}, {country_code}: {e}")

        if operations:
            try:
                result = col.bulk_write(operations, ordered=False)
                print(f"Upserted: {result.upserted_count}, Modified: {result.modified_count}")
            except pymongo_errors.BulkWriteError as bwe:
                print(f"Bulk write error: {bwe.details}")