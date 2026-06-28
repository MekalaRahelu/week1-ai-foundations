# Mini-Project: Weather & Air Quality Analytics Pipeline

## Overview
This mini-project integrates all Week 1 concepts (Python OOP, NumPy vectorization, Pandas cleaning, REST APIs, and SQL querying) into an automated ETL and predictive analytics pipeline.

## Project Structure
- [main.py](file:///D:/Projects/week1-ai-foundations/mini_project/main.py): Master orchestrator to run the complete pipeline.
- [data_pipeline.py](file:///D:/Projects/week1-ai-foundations/mini_project/data_pipeline.py): Extract-Transform-Load (ETL) pipeline query connector.
- [analysis.py](file:///D:/Projects/week1-ai-foundations/mini_project/analysis.py): Feature engineering, scaling, modeling, and plotting routines.
- [report.md](file:///D:/Projects/week1-ai-foundations/mini_project/report.md): Technical report detailing results.

## Running the Pipeline
Execute the pipeline using the virtual environment interpreter:
```bash
python mini_project/main.py
```

This will:
1. Initialize the database schema in MySQL.
2. Populate the database with 7 days of historical weather & air quality telemetry data.
3. Fetch the latest live coordinates data from Open-Meteo API and append it to the database.
4. Load the merged history into Pandas, perform lag and rolling window feature engineering.
5. Scale features using vectorized NumPy Z-score standardization.
6. Train and evaluate the scratch-built OOP models (`LinearRegressionModel` and `KNearestNeighborsModel`).
7. Save the evaluation metrics as `pipeline_metrics.json` and export a validation plot as `predictions_plot.png`.
