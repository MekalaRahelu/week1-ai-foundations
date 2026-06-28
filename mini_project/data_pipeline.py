import mysql.connector
import pandas as pd
import sys
import os

# Include project root in python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from task5_sql.db_integration import initialize_database, populate_historical_data, get_db_connection

def load_consolidated_data():
    """
    Connects to MySQL and retrieves weather and air quality data joined as a single DataFrame.
    """
    print("[Pipeline] Querying consolidated data from MySQL database...")
    try:
        conn = get_db_connection()
        
        # SQL query to join weather and air quality readings
        query = """
        SELECT 
            w.timestamp,
            w.temperature_c,
            w.relative_humidity_pct,
            w.wind_speed_kmh,
            a.pm2_5,
            a.pm10,
            a.carbon_monoxide_ugm3
        FROM week1_ai_db.weather_readings w
        INNER JOIN week1_ai_db.air_quality_readings a 
            ON w.location_id = a.location_id AND w.timestamp = a.timestamp
        ORDER BY w.timestamp ASC;
        """
        
        df = pd.read_sql(query, conn)
        print(f"  - Loaded {len(df)} records from MySQL successfully.")
        return df
        
    except Exception as e:
        print(f"  - Error loading consolidated data: {e}")
        raise
    finally:
        if 'conn' in locals() and conn.is_connected():
            conn.close()


def run_etl_pipeline():
    """Runs database setup, population, and loads the data."""
    # Ensure tables are set up and populated
    initialize_database()
    populate_historical_data()
    
    # Load and return df
    df = load_consolidated_data()
    return df


if __name__ == "__main__":
    df = run_etl_pipeline()
    print(df.head())
