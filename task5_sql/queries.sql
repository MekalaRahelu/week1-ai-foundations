-- SQL Queries demonstrating advanced Data Engineering operations

USE week1_ai_db;

-- 1. Combine Weather & Air Quality datasets using relational JOINs
SELECT 
    l.city,
    w.timestamp,
    w.temperature_c,
    w.relative_humidity_pct,
    w.wind_speed_kmh,
    a.pm2_5,
    a.pm10,
    a.carbon_monoxide_ugm3
FROM weather_readings w
INNER JOIN air_quality_readings a 
    ON w.location_id = a.location_id AND w.timestamp = a.timestamp
INNER JOIN locations l 
    ON w.location_id = l.location_id
ORDER BY w.timestamp DESC;


-- 2. Rolling 3-hour Moving Average of Temperature using WINDOW function
SELECT 
    l.city,
    w.timestamp,
    w.temperature_c,
    ROUND(
        AVG(w.temperature_c) OVER (
            PARTITION BY w.location_id 
            ORDER BY w.timestamp 
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 2
    ) AS rolling_3h_temp_avg
FROM weather_readings w
INNER JOIN locations l ON w.location_id = l.location_id
ORDER BY w.timestamp ASC;


-- 3. Rankings of PM2.5 readings by City using DENSE_RANK() WINDOW function
SELECT 
    l.city,
    a.timestamp,
    a.pm2_5,
    DENSE_RANK() OVER (
        PARTITION BY a.location_id 
        ORDER BY a.pm2_5 DESC
    ) AS pm2_5_rank_desc
FROM air_quality_readings a
INNER JOIN locations l ON a.location_id = l.location_id
ORDER BY pm2_5_rank_desc ASC;


-- 4. Find readings where PM2.5 exceeds the location's historical average (correlated SUBQUERY)
SELECT 
    l.city,
    a.timestamp,
    a.pm2_5,
    ROUND(sub.avg_pm2_5, 2) as historical_avg_pm2_5
FROM air_quality_readings a
INNER JOIN locations l ON a.location_id = l.location_id
INNER JOIN (
    SELECT location_id, AVG(pm2_5) as avg_pm2_5 
    FROM air_quality_readings 
    GROUP BY location_id
) sub ON a.location_id = sub.location_id
WHERE a.pm2_5 > sub.avg_pm2_5
ORDER BY a.pm2_5 DESC;
