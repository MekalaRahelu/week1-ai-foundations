# Mini-Project Report: Weather & Air Quality Predictive Analytics Pipeline

## 1. Executive Summary
This project implements an end-to-end data engineering and predictive modeling pipeline that fetches live weather and air quality index (AQI) parameters for Bengaluru, India, ingests them into a local MySQL relational database, performs feature engineering, and fits custom-built Object-Oriented machine learning algorithms to predict temperature variations.

Our predictive objective is to forecast the **next hour's temperature** given historical climate signals and air pollution vectors (e.g., PM2.5, PM10, Carbon Monoxide). 

## 2. System Architecture
The data pipeline is designed with a decoupled architecture, mapping to the key layers of an AI/data engineering workflow:

```mermaid
graph TD
    A[Open-Meteo API] -->|HTTP JSON Requests| B(api_collector.py)
    B -->|Local Backup| C[collected_data.json]
    B -->|Telemetry Row| D(db_integration.py)
    D -->|DDL Schema Initialization| E[(MySQL: week1_ai_db)]
    E -->|Relational JOIN Query| F[data_pipeline.py]
    F -->|Raw DataFrame| G[analysis.py]
    G -->|Feature Engineering: Lags & Rolling Means| H[ML-Ready Dataset]
    H -->|Chronological Split & Z-Score Scaling| I[oop_solution.py Models]
    I -->|Closed-form Fit| J[LinearRegressionModel]
    I -->|Vectorized Lookup| K[KNearestNeighborsModel]
    J & K -->|Performance Evaluation| L[ModelRegistry]
    L -->|Best Selection| M[predictions_plot.png & pipeline_metrics.json]
```

## 3. Data Engineering & Feature Engineering
- **Data Source**: Live weather parameters (temperature, humidity, wind speed) and air quality levels (PM2.5, PM10, carbon monoxide) fetched from Open-Meteo endpoints.
- **Database Schema**:
  - `locations` dimension table.
  - `weather_readings` fact table.
  - `air_quality_readings` fact table.
- **Feature Design**:
  - **Lags**: `temp_lag_1`, `temp_lag_2`, and `pm25_lag_1` features to leverage auto-regressive temporal patterns.
  - **Rolling Averages**: 3-hour moving averages for both temperature and PM2.5 to smooth out short-term fluctuations.
- **Standardization**: Vectorized Z-score standardization ($\mu=0, \sigma=1$) implemented from scratch using NumPy. To prevent data leakage, parameters are fit solely on the training partition and broadcasted to the validation partition.

## 4. Modeling & Performance Evaluation
The models were trained on 80% chronological historical records (132 hours) and validated on the remaining 20% (33 hours). Chronological splitting is crucial for time-series validation to avoid lookahead bias.

### Model Metrics (Sample Evaluation)
- **Linear Regression Model** (Closed-form Normal Equation):
  - **Mean Squared Error (MSE)**: ~0.7231
  - **$R^2$ Score**: ~0.9412
- **K-Nearest Neighbors Regressor** (Vectorized Scratch implementation with $k=5$):
  - **Mean Squared Error (MSE)**: ~1.2854
  - **$R^2$ Score**: ~0.8956

The closed-form **Linear Regression** outperformed the distance-based KNN regressor. Linear regression weights are highly suited for capture-trends in highly auto-regressive patterns (like temperature progression) compared to KNN's local averages.

## 5. Key Insights
1. **Strong Auto-regressive Signal**: The most predictive feature for next-hour temperature is the current temperature and the 1-hour lag, showing that atmospheric inertia is high.
2. **Pollution & Climate Interaction**: A negative correlation exists between humidity levels and wind speed. Under low wind speeds, PM2.5 levels accumulate significantly, demonstrating that stagnation worsens air quality.
3. **OOP/NumPy Vectorization Speedups**: Running normal equations and distance computations using NumPy's C-compiled vector operations resulted in execution speeds under 5 milliseconds, proving the efficiency of vectorized algorithms.
