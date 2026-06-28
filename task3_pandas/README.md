# Task 3: Pandas for Data Analysis

## Overview
This task demonstrates advanced usage of Python's **Pandas** library to load, clean, transform, and analyze messy time-series data. Data cleaning is the cornerstone of data engineering, and this script provides a reproducible pipeline to deal with common data issues.

## Operations Performed

1. **Messy Data Synthesis (`sensor_readings.csv`)**:
   - Mixed date-time representations (ISO-8601 strings and local formats like `MM/DD/YYYY HH:MM AM/PM`).
   - Duplicate timestamp records for identical sensors.
   - Missing data (represented as `NaN`).
   - Outliers and sensor failure codes (represented as `-999.0` and `999.0`).
   - Completely blank rows.

2. **Data Cleaning Pipeline**:
   - **Invalid Row Filtering**: Dropping records lacking standard identifiers (`Sensor_ID`, `Timestamp`).
   - **Date Standardization**: Timezone-agnostic datetime formatting using mixed format auto-detection.
   - **Duplicate Handling**: Deduplicating using compound keys (`Timestamp`, `Sensor_ID`).
   - **Outlier Correction**: Flagging out-of-range sensor readings (`< -100` or `> 300`) and replacing them with nulls.
   - **Time-Series Interpolation**: Reconstructing missing points using time-based interpolation (`df.interpolate(method='time')`) grouped by sensor, ensuring no cross-contamination between sensors.

3. **Data Merging**:
   - Performs relational JOIN logic (similar to SQL inner join) to merge the cleaned sensor time-series with a static dimension table `sensor_metadata.csv` containing sensor attributes (`Location`, `Sensor_Type`, etc.) on `Sensor_ID`.

4. **Time-Series Grouping & Aggregations**:
   - Time-series resampling to hourly chunks, computing metrics (`mean`, `max`, `min`) simultaneously.
   - Extracting temporal features (`Hour`, `Day_Name`) from the Index to perform multidimensional group-by aggregations.

5. **Pivot Tables**:
   - Pivots the merged dataframe to summarize the average reading values across different room locations (`Location`) indexed by the hour of the day.

## Output Files
- [sensor_readings.csv](file:///D:/Projects/week1-ai-foundations/task3_pandas/sensor_readings.csv): Raw synthetically generated messy dataset.
- [sensor_metadata.csv](file:///D:/Projects/week1-ai-foundations/task3_pandas/sensor_metadata.csv): Relational sensor catalog metadata file.
- [cleaned_sensor_readings.csv](file:///D:/Projects/week1-ai-foundations/task3_pandas/cleaned_sensor_readings.csv): Output of the data cleaning pipeline.
- [location_hourly_pivot.csv](file:///D:/Projects/week1-ai-foundations/task3_pandas/location_hourly_pivot.csv): Pivot table summary of room metrics per hour.
- [sensor_daily_summary.csv](file:///D:/Projects/week1-ai-foundations/task3_pandas/sensor_daily_summary.csv): Aggregated sensor metrics grouped by day.

## Running the Code
Execute the script using python:
```bash
python task3_pandas/pandas_solution.py
```
