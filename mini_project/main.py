import json
import os
import sys

# Add project root to python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mini_project.data_pipeline import run_etl_pipeline
from mini_project.analysis import perform_feature_engineering, run_predictive_analysis

def main():
    print("=========================================================")
    print("   STARTING INTEGRATED WEATHER & AQI ANALYTICS PIPELINE   ")
    print("=========================================================\n")
    
    # 1. Run Data ingestion and extraction (ETL)
    df_raw = run_etl_pipeline()
    
    # 2. Run feature engineering
    df_ml = perform_feature_engineering(df_raw)
    
    # 3. Run predictive modeling & evaluation
    results = run_predictive_analysis(df_ml)
    
    # 4. Save results metadata
    metrics_path = "mini_project/pipeline_metrics.json"
    with open(metrics_path, "w") as f:
        json.dump(results, f, indent=4)
        
    print("\n=========================================================")
    print("   PIPELINE COMPLETED SUCCESSFULLY!                      ")
    print(f"   Metrics saved to: {metrics_path}              ")
    print("=========================================================")


if __name__ == "__main__":
    main()
