import requests
import json
import csv
import time
import os
from datetime import datetime

def fetch_with_retries(url, params, max_retries=3, backoff_factor=2):
    """
    Fetches data from a URL with retries, exponential backoff, and timeouts.
    """
    for attempt in range(1, max_retries + 1):
        try:
            print(f"[API Collector] Attempt {attempt} to fetch URL: {url}")
            response = requests.get(url, params=params, timeout=10)
            
            # Raise exception for bad HTTP status codes (e.g. 4xx, 5xx)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.HTTPError as http_err:
            print(f"  - HTTP Error: {http_err}")
        except requests.exceptions.ConnectionError as conn_err:
            print(f"  - Connection Error: {conn_err}")
        except requests.exceptions.Timeout as timeout_err:
            print(f"  - Timeout Error: {timeout_err}")
        except requests.exceptions.RequestException as req_err:
            print(f"  - Request Exception: {req_err}")
            
        if attempt < max_retries:
            sleep_time = backoff_factor ** attempt
            print(f"  - Retrying in {sleep_time} seconds...")
            time.sleep(sleep_time)
            
    raise RuntimeError(f"Failed to fetch data from {url} after {max_retries} attempts.")


def collect_weather_and_aqi(latitude=12.9716, longitude=77.5946):
    """
    Collects weather and air quality data for the given coordinates (default is Bengaluru, India).
    """
    weather_url = "https://api.open-meteo.com/v1/forecast"
    aqi_url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    
    weather_params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "timezone": "auto"
    }
    
    aqi_params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "pm2_5,pm10,carbon_monoxide",
        "timezone": "auto"
    }
    
    # 1. Fetch data
    weather_data = fetch_with_retries(weather_url, weather_params)
    aqi_data = fetch_with_retries(aqi_url, aqi_params)
    
    # 2. Save raw responses as JSON (for audit/debugging)
    raw_payload = {
        "collected_at": datetime.now().isoformat(),
        "weather_raw": weather_data,
        "aqi_raw": aqi_data
    }
    
    output_dir = "task4_apis"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    json_path = os.path.join(output_dir, "collected_data.json")
    with open(json_path, "w") as f:
        json.dump(raw_payload, f, indent=4)
    print(f"[API Collector] Saved raw response to {json_path}")
    
    # 3. Parse JSON structures
    weather_current = weather_data.get("current", {})
    aqi_current = aqi_data.get("current", {})
    
    # Extract values
    timestamp = weather_current.get("time") # ISO format datetime string
    temp_c = weather_current.get("temperature_2m")
    humidity = weather_current.get("relative_humidity_2m")
    wind_speed = weather_current.get("wind_speed_10m")
    
    pm25 = aqi_current.get("pm2_5")
    pm10 = aqi_current.get("pm10")
    co = aqi_current.get("carbon_monoxide")
    
    parsed_record = {
        "Timestamp": timestamp,
        "Latitude": latitude,
        "Longitude": longitude,
        "Temperature_C": temp_c,
        "Humidity_Pct": humidity,
        "WindSpeed_Kmh": wind_speed,
        "PM2_5": pm25,
        "PM10": pm10,
        "CarbonMonoxide_ugm3": co
    }
    
    print("\n--- Parsed API Record ---")
    for k, v in parsed_record.items():
        print(f"  {k}: {v}")
    print("-------------------------\n")
    
    # 4. Save to CSV
    csv_path = os.path.join(output_dir, "weather_aqi_metrics.csv")
    file_exists = os.path.exists(csv_path)
    
    # If the file exists, we append. If not, we write new with headers
    with open(csv_path, mode="a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=parsed_record.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(parsed_record)
        
    print(f"[API Collector] Saved parsed record to CSV: {csv_path}")
    return parsed_record


if __name__ == "__main__":
    print("=== Testing Task 4: APIs & Data Collection ===")
    collect_weather_and_aqi()
