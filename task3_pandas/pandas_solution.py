import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_messy_data():
    """Generates synthetic messy sensor readings and sensor metadata CSV files."""
    print("[Data Generation] Generating messy sensor datasets...")
    np.random.seed(42)
    
    # 1. Generate messy sensor readings
    base_time = datetime(2026, 6, 1, 0, 0, 0)
    timestamps = [base_time + timedelta(minutes=15 * i) for i in range(200)]
    
    # Create duplicate records
    timestamps = timestamps + timestamps[:10]  # Add 10 duplicates
    
    sensor_ids = ['S_101', 'S_102']
    data = []
    
    for ts in timestamps:
        for sid in sensor_ids:
            # Base reading value with some noise
            val = 20.0 + np.random.randn() * 2.0 if sid == 'S_101' else 50.0 + np.random.randn() * 5.0
            status = "OK"
            
            # Inject missing values (approx 8%)
            if np.random.rand() < 0.08:
                val = np.nan
                status = "MISSING"
                
            # Inject outliers (approx 4%)
            elif np.random.rand() < 0.04:
                val = -999.0 if np.random.rand() < 0.5 else 999.0
                status = "ERROR"
                
            # Inject messy date formats (some as ISO, some as MM/DD/YYYY HH:MM)
            if np.random.rand() < 0.15:
                ts_str = ts.strftime('%m/%d/%Y %I:%M %p')
            else:
                ts_str = ts.isoformat()
                
            data.append({
                "Timestamp": ts_str,
                "Sensor_ID": sid,
                "Reading_Value": val,
                "Status": status
            })
            
    # Add fully empty/null rows
    for _ in range(5):
        data.append({"Timestamp": np.nan, "Sensor_ID": np.nan, "Reading_Value": np.nan, "Status": np.nan})
        
    df_readings = pd.DataFrame(data)
    df_readings.to_csv("task3_pandas/sensor_readings.csv", index=False)
    print("  - Saved: task3_pandas/sensor_readings.csv")
    
    # 2. Generate Sensor Metadata
    metadata = [
        {"Sensor_ID": "S_101", "Location": "Server_Room_A", "Sensor_Type": "Temperature", "Install_Date": "2024-01-15"},
        {"Sensor_ID": "S_102", "Location": "Server_Room_B", "Sensor_Type": "Humidity", "Install_Date": "2024-03-22"},
        {"Sensor_ID": "S_103", "Location": "Storage_Room", "Sensor_Type": "Temperature", "Install_Date": "2025-05-10"} # Extra sensor
    ]
    df_meta = pd.DataFrame(metadata)
    df_meta.to_csv("task3_pandas/sensor_metadata.csv", index=False)
    print("  - Saved: task3_pandas/sensor_metadata.csv")


def clean_and_analyze():
    """Reads, cleans, merges, aggregates and pivots the sensor data."""
    print("\n[Data Processing] Cleaning and analyzing sensor datasets...")
    
    # 1. Load Data
    df_raw = pd.read_csv("task3_pandas/sensor_readings.csv")
    df_meta = pd.read_csv("task3_pandas/sensor_metadata.csv")
    
    print(f"Raw readings shape: {df_raw.shape}")
    
    # 2. Cleaning Pipeline
    # A. Drop rows where critical identifiers are missing (Timestamp or Sensor_ID)
    df_clean = df_raw.dropna(subset=['Timestamp', 'Sensor_ID']).copy()
    
    # B. Robust Datetime Parsing (mix of ISO and custom formats)
    df_clean['Timestamp'] = pd.to_datetime(df_clean['Timestamp'], format='mixed')
    
    # C. Handle Duplicates
    duplicates_count = df_clean.duplicated(subset=['Timestamp', 'Sensor_ID']).sum()
    print(f"  - Found {duplicates_count} duplicate timestamp-sensor combinations. Removing them...")
    df_clean = df_clean.drop_duplicates(subset=['Timestamp', 'Sensor_ID'])
    
    # D. Sort by timestamp and set as Index
    df_clean = df_clean.sort_values(by='Timestamp').set_index('Timestamp')
    
    # E. Handle Outliers (replace extreme values with NaN for interpolation)
    # We define outliers as values outside a reasonable range (e.g. temperature [0, 45], humidity [0, 100])
    # For a general approach, let's replace values outside 3 standard deviations or hard boundaries.
    # In this dataset, outliers are -999.0 and 999.0.
    outliers_mask = (df_clean['Reading_Value'] < -100.0) | (df_clean['Reading_Value'] > 300.0)
    outliers_count = outliers_mask.sum()
    print(f"  - Found {outliers_count} outliers (e.g., -999 or 999). Replacing with NaN...")
    df_clean.loc[outliers_mask, 'Reading_Value'] = np.nan
    
    # F. Handle Missing Values using Interpolation (grouped by Sensor)
    # We group by Sensor_ID so we don't interpolate between different sensors' values
    print("  - Interpolating missing sensor values...")
    df_clean['Reading_Value'] = df_clean.groupby('Sensor_ID')['Reading_Value'].transform(
        lambda grp: grp.interpolate(method='time').ffill().bfill()
    )
    
    # G. Update Status column for corrected rows
    df_clean.loc[df_clean['Status'].isin(['MISSING', 'ERROR']), 'Status'] = 'CLEANED'
    
    print(f"Cleaned readings shape: {df_clean.shape}")
    df_clean.to_csv("task3_pandas/cleaned_sensor_readings.csv")
    print("  - Saved cleaned readings to: task3_pandas/cleaned_sensor_readings.csv")
    
    # 3. Merging
    print("\n[Merging] Merging readings with sensor metadata...")
    # Merge cleaned readings (reset index to retain Timestamp column, merge, then set index back)
    df_merged = df_clean.reset_index().merge(df_meta, on='Sensor_ID', how='inner')
    df_merged = df_merged.set_index('Timestamp')
    print(f"Merged DataFrame shape: {df_merged.shape}")
    
    # 4. Aggregations & Time-Series Operations
    print("\n[Aggregations] Performing resampling and group-by calculations...")
    # Resample to hourly and compute mean, max, min per sensor
    df_hourly = df_clean.groupby('Sensor_ID').resample('h')['Reading_Value'].agg(['mean', 'max', 'min'])
    print("\nHourly Aggregations (First 5 rows):")
    print(df_hourly.head())
    
    # Extract temporal properties
    df_merged['Hour'] = df_merged.index.hour
    df_merged['Day_Name'] = df_merged.index.day_name()
    
    # Compute mean readings by Day and Sensor ID
    day_sensor_summary = df_merged.groupby(['Day_Name', 'Sensor_ID'])['Reading_Value'].mean().unstack()
    print("\nDaily Average Value per Sensor:")
    print(day_sensor_summary)
    
    # 5. Pivot Tables
    print("\n[Pivot Tables] Constructing pivot tables...")
    # Pivot to show average reading per location by hour of the day
    pivot_location_hour = df_merged.pivot_table(
        values='Reading_Value',
        index='Hour',
        columns='Location',
        aggfunc='mean'
    )
    print("\nPivot Table: Average Reading per Location by Hour of Day (First 5 hours):")
    print(pivot_location_hour.head())
    
    # Save the reports/summaries
    pivot_location_hour.to_csv("task3_pandas/location_hourly_pivot.csv")
    day_sensor_summary.to_csv("task3_pandas/sensor_daily_summary.csv")
    
    return df_clean, df_merged


if __name__ == "__main__":
    print("=== Testing Task 3: Pandas for Data Analysis ===")
    import os
    if not os.path.exists("task3_pandas"):
        os.makedirs("task3_pandas")
        
    generate_messy_data()
    clean_and_analyze()
