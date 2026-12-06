from datetime import datetime, timezone
import pandas as pd
from google.cloud import bigquery
import os
import json
import requests

# Configuration&Authentication
key_path = "gcp.json"
dataset_id = "public_transit"

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = key_path
with open(key_path, "r", encoding="utf-8") as f: #read project_id from gcp.json
    key_data = json.load(f)
    project_id = key_data["project_id"]
client = bigquery.Client(project=project_id)

# Extract data from API
def load_raw_transit():
    url = "https://api.citybik.es/v2/networks/velib"
    stations = requests.get(url).json()["network"]["stations"]
    
    records = []
    for station in stations:
        free_bikes = station.get("free_bikes") or 0
        empty_slots = station.get("empty_slots") or 0
        total_capacity = free_bikes + empty_slots
        if total_capacity > 0:
            records.append({
                "station_id": station.get("id"),
                "name": station.get("name"),
                "latitude": station.get("latitude"),
                "longitude": station.get("longitude"),
                "free_bikes": int(free_bikes),
                "empty_slots": int(empty_slots),
                "total_capacity": int(total_capacity),
                "last_update_timestamp": pd.to_datetime(str(station.get("timestamp")).replace("+00:00Z", "Z"),utc=True,),
                "ingested_utc": datetime.now(timezone.utc),
            })
    df = pd.DataFrame(records)
    table_id = f"{project_id}.{dataset_id}.raw_transit"
    job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
    client.load_table_from_dataframe(df, table_id, job_config=job_config).result()

def load_raw_weather():
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": 48.8566, 
        "longitude": 2.3522,
        "hourly": "temperature_2m,precipitation,weathercode,windspeed_10m",
        "timezone": "UTC",
        "past_days": 1,
        "forecast_days": 2,
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    data = response.json()
    if isinstance(data, list):
        data = data[0]
    hourly = data["hourly"]
    
    df = pd.DataFrame({
        "time_utc": pd.to_datetime(hourly["time"], utc=True),
        "temperature": hourly["temperature_2m"],
        "precipitation": hourly["precipitation"],
        "weather_code": hourly["weathercode"],
        "windspeed_kmh": hourly["windspeed_10m"],
        "ingested_utc": datetime.now(timezone.utc),
    })
    table_id = f"{project_id}.{dataset_id}.raw_weather"
    job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
    client.load_table_from_dataframe(df, table_id, job_config=job_config).result()

if __name__ == "__main__":
    load_raw_transit()
    load_raw_weather()
