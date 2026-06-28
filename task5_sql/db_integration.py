import mysql.connector
from mysql.connector import Error
import pandas as pd
import numpy as np
import os
import sys
from datetime import datetime, timedelta

# Append parent directory to path to allow importing task4_apis.api_collector
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from task4_apis.api_collector import collect_weather_and_aqi


def get_db_connection():
    """Establishes connection to the local MySQL server."""
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root"
    )


def initialize_database():
    """Initializes the database and tables using schema.sql."""
    print("[Database] Initializing MySQL database...")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Read schema file
        with open("task5_sql/schema.sql", "r") as f:
            schema_sql = f.read()
            
        # Split by semicolon and run queries individually
        # Filter out empty statements
        queries = [q.strip() for q in schema_sql.split(";") if q.strip()]
        
        for query in queries:
            cursor.execute(query)
            
        conn.commit()
        print("  - Database 'week1_ai_db' and tables initialized successfully.")
        
    except Error as e:
        print(f"  - Database Initialization Error: {e}")
        raise
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()


def populate_historical_data(city="Bengaluru", country="India", lat=12.9716, lon=77.5946):
    """Populates locations and generates 7 days of hourly weather/AQI readings."""
    print("[Database] Populating historical/synthetic data for queries...")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("USE week1_ai_db;")
        
        # 1. Insert Location
        insert_loc_query = """
        INSERT INTO locations (latitude, longitude, city, country)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE city=city;
        """
        cursor.execute(insert_loc_query, (lat, lon, city, country))
        
        # Get Location ID
        cursor.execute("SELECT location_id FROM locations WHERE latitude = %s AND longitude = %s;", (lat, lon))
        location_id = cursor.fetchone()[0]
        
        # 2. Generate 7 days of historical readings (hourly)
        np.random.seed(42)
        base_time = datetime.now() - timedelta(days=7)
        
        # Check if we already have records to avoid duplicate inserts
        cursor.execute("SELECT COUNT(*) FROM weather_readings WHERE location_id = %s;", (location_id,))
        count = cursor.fetchone()[0]
        if count > 50:
            print(f"  - Table already has {count} records. Skipping historical population.")
            return location_id
            
        weather_records = []
        aqi_records = []
        
        print("  - Generating 168 hours of historical readings...")
        for hour_offset in range(168):
            ts = base_time + timedelta(hours=hour_offset)
            # Format datetime for MySQL
            ts_str = ts.strftime('%Y-%m-%d %H:%M:%S')
            
            # Weather variables (diurnal pattern for temp)
            hour_of_day = ts.hour
            temp_base = 22.0 + 5.0 * np.sin((hour_of_day - 6) / 24.0 * 2.0 * np.pi)
            temp = temp_base + np.random.randn() * 1.0
            humidity = int(np.clip(80.0 - 15.0 * np.sin((hour_of_day - 6) / 24.0 * 2.0 * np.pi) + np.random.randn() * 5.0, 30, 100))
            wind = max(5.0 + np.random.randn() * 3.0, 0.0)
            
            # AQI variables
            pm25 = max(15.0 + 10.0 * np.sin((hour_of_day - 8) / 24.0 * 2.0 * np.pi) + np.random.randn() * 4.0, 1.0)
            pm10 = pm25 * 1.5 + np.random.randn() * 2.0
            co = 300.0 + 150.0 * np.sin((hour_of_day - 8) / 24.0 * 2.0 * np.pi) + np.random.randn() * 50.0
            
            weather_records.append((location_id, ts_str, float(temp), int(humidity), float(wind)))
            aqi_records.append((location_id, ts_str, float(pm25), float(pm10), float(co)))
            
        # Bulk Insert
        insert_weather_query = """
        INSERT INTO weather_readings (location_id, timestamp, temperature_c, relative_humidity_pct, wind_speed_kmh)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE temperature_c=VALUES(temperature_c);
        """
        insert_aqi_query = """
        INSERT INTO air_quality_readings (location_id, timestamp, pm2_5, pm10, carbon_monoxide_ugm3)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE pm2_5=VALUES(pm2_5);
        """
        
        cursor.executemany(insert_weather_query, weather_records)
        cursor.executemany(insert_aqi_query, aqi_records)
        
        conn.commit()
        print(f"  - Inserted {len(weather_records)} weather and aqi records.")
        return location_id
        
    except Error as e:
        print(f"  - Populating Historical Data Error: {e}")
        raise
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()


def insert_live_reading(location_id, record):
    """Inserts a single live parsed API record into MySQL."""
    print("[Database] Inserting live API record...")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("USE week1_ai_db;")
        
        # Format the API timestamp (e.g. 2026-06-27T23:00 -> 2026-06-27 23:00:00)
        ts_parsed = datetime.strptime(record["Timestamp"], "%Y-%m-%dT%H:%M")
        ts_str = ts_parsed.strftime('%Y-%m-%d %H:%M:%S')
        
        # Insert weather
        insert_w = """
        INSERT INTO weather_readings (location_id, timestamp, temperature_c, relative_humidity_pct, wind_speed_kmh)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE temperature_c=VALUES(temperature_c), relative_humidity_pct=VALUES(relative_humidity_pct), wind_speed_kmh=VALUES(wind_speed_kmh);
        """
        cursor.execute(insert_w, (location_id, ts_str, record["Temperature_C"], record["Humidity_Pct"], record["WindSpeed_Kmh"]))
        
        # Insert AQI
        insert_a = """
        INSERT INTO air_quality_readings (location_id, timestamp, pm2_5, pm10, carbon_monoxide_ugm3)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE pm2_5=VALUES(pm2_5), pm10=VALUES(pm10), carbon_monoxide_ugm3=VALUES(carbon_monoxide_ugm3);
        """
        cursor.execute(insert_a, (location_id, ts_str, record["PM2_5"], record["PM10"], record["CarbonMonoxide_ugm3"]))
        
        conn.commit()
        print(f"  - Successfully inserted live reading for {ts_str}")
        
    except Error as e:
        print(f"  - Inserting Live Reading Error: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()


def run_sql_queries_and_export():
    """Runs queries from queries.sql and prints them using Pandas."""
    print("\n[Database Queries] Running advanced analytical queries...")
    try:
        conn = get_db_connection()
        
        # Query 1: Join Weather and AQI
        query_join = """
        SELECT l.city, w.timestamp, w.temperature_c, w.relative_humidity_pct, w.wind_speed_kmh, a.pm2_5, a.pm10, a.carbon_monoxide_ugm3
        FROM week1_ai_db.weather_readings w
        INNER JOIN week1_ai_db.air_quality_readings a ON w.location_id = a.location_id AND w.timestamp = a.timestamp
        INNER JOIN week1_ai_db.locations l ON w.location_id = l.location_id
        ORDER BY w.timestamp DESC LIMIT 5;
        """
        df_join = pd.read_sql(query_join, conn)
        print("\n1. Weather & AQI Joined (Recent 5 records):")
        print(df_join)
        
        # Query 2: Rolling 3-hour Moving Average of Temperature
        query_rolling = """
        SELECT l.city, w.timestamp, w.temperature_c,
               ROUND(AVG(w.temperature_c) OVER (PARTITION BY w.location_id ORDER BY w.timestamp ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS rolling_3h_temp_avg
        FROM week1_ai_db.weather_readings w
        INNER JOIN week1_ai_db.locations l ON w.location_id = l.location_id
        ORDER BY w.timestamp ASC LIMIT 5;
        """
        df_rolling = pd.read_sql(query_rolling, conn)
        print("\n2. Rolling 3-hour moving average of temperature:")
        print(df_rolling)
        
        # Query 3: DENSE_RANK() of PM2.5 readings
        query_rank = """
        SELECT l.city, a.timestamp, a.pm2_5,
               DENSE_RANK() OVER (PARTITION BY a.location_id ORDER BY a.pm2_5 DESC) AS pm2_5_rank_desc
        FROM week1_ai_db.air_quality_readings a
        INNER JOIN week1_ai_db.locations l ON a.location_id = l.location_id
        ORDER BY pm2_5_rank_desc ASC LIMIT 5;
        """
        df_rank = pd.read_sql(query_rank, conn)
        print("\n3. Top 5 Ranked High PM2.5 readings:")
        print(df_rank)
        
        # Query 4: Subquery finding readings exceeding location average
        query_sub = """
        SELECT l.city, a.timestamp, a.pm2_5, ROUND(sub.avg_pm2_5, 2) as historical_avg_pm2_5
        FROM week1_ai_db.air_quality_readings a
        INNER JOIN week1_ai_db.locations l ON a.location_id = l.location_id
        INNER JOIN (
            SELECT location_id, AVG(pm2_5) as avg_pm2_5 
            FROM week1_ai_db.air_quality_readings 
            GROUP BY location_id
        ) sub ON a.location_id = sub.location_id
        WHERE a.pm2_5 > sub.avg_pm2_5
        ORDER BY a.pm2_5 DESC LIMIT 5;
        """
        df_sub = pd.read_sql(query_sub, conn)
        print("\n4. Records exceeding location average PM2.5 (Top 5):")
        print(df_sub)
        
    except Error as e:
        print(f"  - Database Query Error: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    print("=== Testing Task 5: SQL & DB Integration ===")
    try:
        initialize_database()
        loc_id = populate_historical_data()
        
        # Fetch current live reading from API and save to DB
        live_record = collect_weather_and_aqi()
        insert_live_reading(loc_id, live_record)
        
        # Run SQL queries
        run_sql_queries_and_export()
    except Exception as e:
        print(f"\n[Execution Failure] Script encountered an error: {e}")
        print("Please check that MySQL Server is running locally with user 'root' and password 'root'.")
