import requests
import datetime
from datetime import timezone
from google.cloud import bigquery
import os
import pandas as pd

# 1. CONFIGURATION
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = ".......json"
API_KEY = "API_KEYYY"
CITIES = ["Oran", "Paris", "London", "Dubai", "Montreal"]
PROJECT_ID = "solid-coral"
DATASET_ID = "weather_raw_data"
TABLE_ID = "real_time_weather"

def fetch_weather(city):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            return {
                "city": data["name"],
                "temp": float(data["main"]["temp"]),
                "humidity": int(data["main"]["humidity"]),
                "description": data["weather"][0]["description"],
                "timestamp": datetime.datetime.now(timezone.utc)
            }
    except Exception as e:
        print(f"Erreur lors de la récupération pour {city}: {e}")
    return None

def load_batch_to_bigquery(data_list):
    if not data_list:
        print("Aucune donnée à charger.")
        return

    client = bigquery.Client()
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"
    
  
    df = pd.DataFrame(data_list)
    
    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_APPEND",
    )

    print(f"Envoi d'un batch de {len(data_list)} lignes vers BigQuery...")
    job = client.load_table_from_dataframe(df, table_ref, job_config=job_config)
    job.result()  
    print("Succès : Toutes les données ont été chargées!")

# EXÉCUTION
if __name__ == "__main__":
    all_weather_data = []
    
    for city in CITIES:
        print(f"Extraction : {city}...")
        weather_data = fetch_weather(city)
        if weather_data:
            all_weather_data.append(weather_data)

   
    load_batch_to_bigquery(all_weather_data)
