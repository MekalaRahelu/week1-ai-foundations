# Task 5: SQL for AI Engineers

## Overview
This task covers database schema design, data loading pipelines, and advanced analytical queries using a local **MySQL** relational database. 

It connects Python directly to the MySQL database engine using the `mysql-connector-python` library, showing how to load telemetry data and pull results directly into **Pandas DataFrames** using `pd.read_sql`.

## Database Schema Structure
The schema is built on a clean, normalized relational design:
- `locations`: Dimension table containing unique spatial identifiers (`latitude`, `longitude`) along with geographical names (`city`, `country`).
- `weather_readings`: Fact table storing weather metrics linked to a location and timestamp.
- `air_quality_readings`: Fact table storing environmental air quality metrics linked to a location and timestamp.

Refer to the DDL schema script in [schema.sql](file:///D:/Projects/week1-ai-foundations/task5_sql/schema.sql).

## Advanced SQL Queries
The file [queries.sql](file:///D:/Projects/week1-ai-foundations/task5_sql/queries.sql) implements industry-standard data analysis patterns:

1. **Relational Join**: Merges dimension and fact tables on matching coordinate timestamps.
2. **Temperature Moving Average (Window Function)**: 
   Computes a 3-hour rolling average using:
   ```sql
   AVG(w.temperature_c) OVER (
       PARTITION BY w.location_id 
       ORDER BY w.timestamp 
       ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
   )
   ```
3. **PM2.5 Pollution Ranking (Window Function)**:
   Ranks pollution spikes across different periods using the `DENSE_RANK()` window function.
4. **Outlier/Spike Detection (Correlated Subquery)**:
   Filters readings where the current PM2.5 level exceeds the location's historical average.

## Running the Code
Make sure a local MySQL instance is running with username `root` and password `root`. 
Execute the database pipeline using the virtual environment python:
```bash
python task5_sql/db_integration.py
```
This script will auto-initialize the database, populate 7 days of historical readings, fetch and insert the latest live API record, and run the queries.
