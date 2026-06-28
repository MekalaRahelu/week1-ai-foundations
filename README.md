# Week 1 Assignment: Python, Data Engineering & AI Foundations
**AI Engineer Foundation Program — M.Tech Curriculum**

---

## 🌟 Overview
This repository contains the complete submission for the **Week 1 Assignment: Python, Data Engineering & AI Foundations**. The assignment encompasses a collection of specialized tasks and an integrated end-to-end mini-project demonstrating key competencies required for modern AI and Data Engineering.

---

## 📂 Folder Structure
The codebase follows a modular and clean structure separating individual tasks and outputs:

```
week1-ai-foundations/
├── README.md                           # Top-level assignment documentation
├── requirements.txt                     # Project dependencies
├── .gitignore                           # Git exclusions
├── task1_python_oop/                    # Task 1: Python OOP
│   ├── oop_solution.py                 # Abstract base class, models & registry
│   └── README.md                       # OOP task details & architecture
├── task2_numpy/                         # Task 2: NumPy Scientific Computing
│   ├── numpy_solution.py               # Vectorized operations (no loops)
│   └── README.md                       # NumPy vectorization explanations
├── task3_pandas/                        # Task 3: Pandas Data Analysis
│   ├── pandas_solution.py              # Data cleaning, merges & pivots
│   ├── sensor_readings.csv             # Messy raw dataset
│   ├── cleaned_sensor_readings.csv     # Cleaned telemetry output
│   ├── sensor_metadata.csv             # Relational sensor metadata
│   ├── location_hourly_pivot.csv       # Hourly average values per room
│   ├── sensor_daily_summary.csv        # Daily sensor summaries
│   └── README.md                       # Pandas cleaning pipeline docs
├── task4_apis/                          # Task 4: API Data Collection
│   ├── api_collector.py                # Resilient weather & AQI collector
│   ├── collected_data.json             # Raw API response payload
│   ├── weather_aqi_metrics.csv         # Tabular data compiled from API calls
│   └── README.md                       # API parameters & retry strategies
├── task5_sql/                           # Task 5: SQL for AI Engineers
│   ├── schema.sql                      # Relational schema (DDL)
│   ├── queries.sql                     # Analytical queries (window functions, subqueries)
│   ├── db_integration.py               # DB setup, loading, & Pandas retrieval
│   └── README.md                       # DB normalization & query notes
└── mini_project/                        # Task 6: Integrated Mini-Project
    ├── main.py                         # Master orchestration runner
    ├── data_pipeline.py                # ETL pipeline connector
    ├── analysis.py                     # ML pipeline (splitting, scaling, training)
    ├── report.md                       # Mini-project report (metrics, architecture)
    ├── predictions_plot.png            # Model visualization plot
    ├── pipeline_metrics.json           # Evaluation metrics JSON output
    └── README.md                       # Mini-project run instructions
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- MySQL Server (running locally with username `root` and password `root`)

### Installation & Setup

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/your-username/week1-ai-foundations.git
   cd week1-ai-foundations
   ```

2. **Initialize Python Virtual Environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate the Environment**:
   * **Windows Powershell**:
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   * **Linux/macOS**:
     ```bash
     source .venv/bin/activate
     ```

4. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🛠️ Running the Tasks

You can run individual modules or run the complete end-to-end pipeline:

- **Run Task 1 (OOP ML Pipeline & Registry)**:
  ```bash
  python task1_python_oop/oop_solution.py
  ```
- **Run Task 2 (NumPy Vectorized Calculations)**:
  ```bash
  python task2_numpy/numpy_solution.py
  ```
- **Run Task 3 (Pandas Cleaning & Analytics)**:
  ```bash
  python task3_pandas/pandas_solution.py
  ```
- **Run Task 4 (API Climate Collection)**:
  ```bash
  python task4_apis/api_collector.py
  ```
- **Run Task 5 (MySQL Connector & Queries)**:
  ```bash
  python task5_sql/db_integration.py
  ```
- **Run Task 6 (Integrated Mini-Project Orchestrator)**:
  ```bash
  python mini_project/main.py
  ```

---

## 📊 Summary of Results

### 1. Pandas Data Cleaning (Task 3)
- **Deduplication**: Removed 20 duplicate timestamp-sensor combinations.
- **Outlier Clamping**: Detected 21 telemetry sensor spikes/failures (-999 and 999), replacing them with interpolated values.
- **Null Interpolation**: Implemented group-by sensor time-based interpolation to cleanly restore missing records.

### 2. SQL Window Functions & Analytics (Task 5)
Our database pipeline loaded 168 hours of historical readings into MySQL and evaluated:
- **Rolling averages**: Calculated 3-hour temperature moving averages to smooth sensor variance.
- **Dense Ranking**: Ordered peak PM2.5 readings per day.
- **Correlated Subqueries**: Cleanly isolated timestamp segments where pollution levels crossed historical regional means.

### 3. Mini-Project Model Performance (Task 6)
We trained custom OOP models to predict Bengaluru's **next-hour temperature**:
- **Linear Regression Model** (Closed-form Normal Equation):
  - **MSE**: `1.79`
  - **$R^2$ Score**: `0.8514`
- **K-Nearest Neighbors Regressor** ($k=5$ Euclidean distance matrix):
  - **MSE**: `3.81`
  - **$R^2$ Score**: `0.6841`

#### Prediction Comparison Plot
The validation chart below compares true temperature trends against model predictions:
![Model Predictions Plot](mini_project/predictions_plot.png)
"# week1-ai-foundations" 
"# week1-ai-foundations" 
# week1-ai-foundations
