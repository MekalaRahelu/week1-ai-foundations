-- SQL Script to set up relational schema for Weather & AQI analysis

CREATE DATABASE IF NOT EXISTS week1_ai_db;
USE week1_ai_db;

-- Table for locations dimension
CREATE TABLE IF NOT EXISTS locations (
    location_id INT AUTO_INCREMENT PRIMARY KEY,
    latitude DECIMAL(9, 6) NOT NULL,
    longitude DECIMAL(9, 6) NOT NULL,
    city VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    UNIQUE KEY unique_lat_lon (latitude, longitude)
);

-- Table for weather telemetry
CREATE TABLE IF NOT EXISTS weather_readings (
    reading_id INT AUTO_INCREMENT PRIMARY KEY,
    location_id INT NOT NULL,
    timestamp DATETIME NOT NULL,
    temperature_c DECIMAL(5, 2) NOT NULL,
    relative_humidity_pct INT NOT NULL,
    wind_speed_kmh DECIMAL(5, 2) NOT NULL,
    FOREIGN KEY (location_id) REFERENCES locations(location_id) ON DELETE CASCADE,
    UNIQUE KEY unique_loc_weather_time (location_id, timestamp)
);

-- Table for air quality telemetry
CREATE TABLE IF NOT EXISTS air_quality_readings (
    reading_id INT AUTO_INCREMENT PRIMARY KEY,
    location_id INT NOT NULL,
    timestamp DATETIME NOT NULL,
    pm2_5 DECIMAL(6, 2) NOT NULL,
    pm10 DECIMAL(6, 2) NOT NULL,
    carbon_monoxide_ugm3 DECIMAL(8, 2) NOT NULL,
    FOREIGN KEY (location_id) REFERENCES locations(location_id) ON DELETE CASCADE,
    UNIQUE KEY unique_loc_aqi_time (location_id, timestamp)
);
