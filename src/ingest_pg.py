from dotenv import load_dotenv
import os
import pandas as pd
import io
from psycopg2 import connect
from psycopg2.extras import execute_values
from src.mongo_client import get_skylogix_collection
from datetime import datetime, time

load_dotenv()

def get_pg_connection():
    return connect(
        dbname=os.getenv("PG_NAME"),
        user=os.getenv("PG_USER"),
        password=os.getenv("PG_PASS"),
        host=os.getenv("PG_HOST"),
        port=os.getenv("PG_PORT")
    )

def fetch_mongo():
    try:
        # Define the start and end of "today"
        today_start = datetime.combine(datetime.now(), time.min)
        today_end = datetime.combine(datetime.now(), time.max)
        
        mongo_collection = get_skylogix_collection()
        
        # Filter using $gte (greater than or equal) and $lte (less than or equal)
        # Replace 'observed_at' with the field name in your MongoDB documents
        query = {
            "observed_at": {
                "$gte": today_start,
                "$lte": today_end
            }
        }
        
        # Return a list so callers can safely iterate and check length
        return list(mongo_collection.find(query))
    except Exception as e:
        print(f"An unexpected error occured: {e}")
        # Return empty list on error to avoid NoneType iteration errors
        return []


def write_clean_to_pg(table_name: str, first_run=False):
    # 1. Fetch and Transform Data (Common to both runs)
    mongo_docs = fetch_mongo()
    processed_data = [
        {
            "city": doc.get("city"),
            "country": doc.get("country"),
            "longitude": doc.get("coordinates", {}).get("lon"),
            "latitude": doc.get("coordinates", {}).get("lat"),
            "temperature": doc.get("metrics", {}).get("temperature"),
            "humidity": doc.get("metrics", {}).get("humidity"),
            "pressure": doc.get("metrics", {}).get("pressure"),
            "wind_speed": doc.get("metrics", {}).get("wind_speed"),
            "wind_direction": doc.get("metrics", {}).get("wind_direction"),
            "observed_at": doc.get("observed_at")
        }
        for doc in mongo_docs
    ]
    
    if not processed_data:
        print("No data found to insert.")
        return

    df = pd.DataFrame(processed_data)
    data_values = [tuple(x) for x in df.to_numpy()]

    # 2. Manage Connection and Execute
    try:
        with get_pg_connection() as conn:
            with conn.cursor() as pg_cursor:
                # Run setup only if requested
                if first_run:
                    pg_cursor.execute(f"""
                        CREATE TABLE IF NOT EXISTS {table_name} (
                            id SERIAL PRIMARY KEY,
                            city VARCHAR(32), country VARCHAR(32),
                            longitude DECIMAL(10,2), latitude DECIMAL(10,2),
                            temperature DECIMAL(10,2), humidity DECIMAL(10,2),
                            pressure DECIMAL(10,2), wind_speed DECIMAL(10,2),
                            wind_direction INT, observed_at TIMESTAMP
                        );
                    """)
                # Bulk Insert
                query = f"""
                    INSERT INTO {table_name} (city, country, longitude, latitude, 
                    temperature, humidity, pressure, wind_speed, wind_direction, observed_at)
                    VALUES %s
                """
                execute_values(pg_cursor, query, data_values)
                print(f"Successfully inserted {len(data_values)} rows into {table_name}.")
                
    except Exception as e:
        print(f"Database error: {e}")

