# Task 4: APIs & Data Collection

## Overview
This task demonstrates how to connect to public external HTTP endpoints using Python's `requests` library to harvest live weather and air quality telemetry data. 

The implementation features resilient design paradigms such as error handling, timeout configurations, and exponential backoff retry cycles.

## API Integration Details
- **Weather API**: [Open-Meteo Weather Forecast API](https://open-meteo.com/)
  - Target variables: `temperature_2m` (°C), `relative_humidity_2m` (%), `wind_speed_10m` (km/h).
- **Air Quality API**: [Open-Meteo Air Quality API](https://open-meteo.com/)
  - Target variables: `pm2_5` ($\mu\text{g/m}^3$), `pm10` ($\mu\text{g/m}^3$), `carbon_monoxide` ($\mu\text{g/m}^3$).
- **Default Location**: Bengaluru, India (`latitude=12.9716`, `longitude=77.5946`).

## Resiliency Implementation
1. **Timeouts**: Configured with a `timeout=10` constraint on connection requests to prevent blocking indefinitely if the endpoint is unresponsive.
2. **Robust HTTP Checks**: Employs `response.raise_for_status()` to cleanly catch non-200 HTTP statuses (e.g. rate limits, invalid coordinates, internal server errors).
3. **Retry with Exponential Backoff**:
   If a network glitch or a transient timeout is encountered, the script pauses and retries with increasing delay intervals ($2^{\text{attempt}}$ seconds) up to 3 times before raising a final runtime error.

## Output Structure
- [collected_data.json](file:///D:/Projects/week1-ai-foundations/task4_apis/collected_data.json): Raw JSON payload returned from both API endpoints including metadata.
- [weather_aqi_metrics.csv](file:///D:/Projects/week1-ai-foundations/task4_apis/weather_aqi_metrics.csv): Tabular dataset of parsed historical collection events containing weather parameters alongside air quality measurements.

## Running the Code
Execute the collector script using the virtual environment python:
```bash
python task4_apis/api_collector.py
```
