import pandas as pd
import numpy as np
import os
import sys
import matplotlib.pyplot as plt

# Include project root in python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from task1_python_oop.oop_solution import Dataset, LinearRegressionModel, KNearestNeighborsModel, ModelRegistry
from task2_numpy.numpy_solution import z_score_standardization


def perform_feature_engineering(df):
    """
    Applies feature engineering on weather & AQI dataframe.
    Creates lag features, rolling features, and target labels.
    """
    print("[Analysis] Performing feature engineering (lags, rolling averages)...")
    
    # Ensure dataframe is sorted by timestamp
    df = df.sort_values(by='timestamp').copy()
    
    # Create lag features (1-hour lag)
    df['temp_lag_1'] = df['temperature_c'].shift(1)
    df['humidity_lag_1'] = df['relative_humidity_pct'].shift(1)
    df['pm25_lag_1'] = df['pm2_5'].shift(1)
    
    # Create lag features (2-hour lag)
    df['temp_lag_2'] = df['temperature_c'].shift(2)
    df['pm25_lag_2'] = df['pm2_5'].shift(2)
    
    # Create rolling averages (3-hour window)
    df['temp_roll_mean_3h'] = df['temperature_c'].rolling(window=3).mean()
    df['pm25_roll_mean_3h'] = df['pm2_5'].rolling(window=3).mean()
    
    # Target: Predict next hour's temperature (Temperature lead 1)
    df['target_next_temp'] = df['temperature_c'].shift(-1)
    
    # Drop rows with NaN (from shifting/rolling)
    df_ml = df.dropna().copy()
    
    print(f"  - Original records: {len(df)}, ML-ready records: {len(df_ml)}")
    return df_ml


def run_predictive_analysis(df_ml):
    """
    Trains and compares OOP models to predict next hour's temperature.
    """
    print("[Analysis] Preparing datasets and training models...")
    
    # Define features (X) and target (y)
    feature_cols = [
        'temperature_c', 'relative_humidity_pct', 'wind_speed_kmh',
        'pm2_5', 'temp_lag_1', 'temp_lag_2', 'temp_roll_mean_3h',
        'pm25_lag_1', 'pm25_roll_mean_3h'
    ]
    
    X = df_ml[feature_cols].values
    y = df_ml['target_next_temp'].values
    timestamps = df_ml['timestamp'].values
    
    # Chronological Split (Train: 80%, Test: 20%) to avoid lookahead bias
    split_idx = int(len(X) * 0.8)
    
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    ts_test = timestamps[split_idx:]
    
    # Standardize Features using Z-score standardization from Task 2 (from scratch)
    # Fit scaler on training set, apply to test set to avoid data leakage
    X_train_std, mean_train, std_train = z_score_standardization(X_train)
    
    # Apply training mean/std to test set
    std_train_replaced = np.where(std_train == 0, 1.0, std_train)
    X_test_std = (X_test - mean_train) / std_train_replaced
    
    # Instantiate custom OOP Datasets
    train_dataset = Dataset(X_train_std, y_train, name="Weather Train")
    test_dataset = Dataset(X_test_std, y_test, name="Weather Test")
    
    # Instantiate custom OOP Models
    lr_model = LinearRegressionModel(name="LinearRegressionModel")
    knn_model = KNearestNeighborsModel(k=5, name="KNearestNeighborsModel")
    
    # Fit Models
    lr_model.fit(train_dataset)
    knn_model.fit(test_dataset) # For KNN fitting is just storing the points
    
    # Re-fit KNN on train to evaluate on test
    knn_model.fit(train_dataset)
    
    # Register models in ModelRegistry
    registry = ModelRegistry()
    registry.register_model(lr_model)
    registry.register_model(knn_model)
    
    # Evaluate on test set
    lr_metrics = lr_model.evaluate(test_dataset)
    knn_metrics = knn_model.evaluate(test_dataset)
    
    print("\n--- Model Evaluation Results ---")
    print(f"Linear Regression: {lr_metrics}")
    print(f"K-Nearest Neighbors: {knn_metrics}")
    
    # Identify best model
    best_model, best_perf = registry.get_best_model(test_dataset, metric="R2")
    print(f"\nBest Model: {best_model.name} (R2: {best_perf['R2']:.4f})")
    
    # Predictions for plotting
    lr_preds = lr_model.predict(test_dataset.X)
    knn_preds = knn_model.predict(test_dataset.X)
    
    # Generate visualization comparison
    generate_predictions_plot(ts_test, y_test, lr_preds, knn_preds, best_model.name)
    
    return {
        "best_model_name": best_model.name,
        "lr_metrics": lr_metrics,
        "knn_metrics": knn_metrics,
        "num_records_train": len(X_train),
        "num_records_test": len(X_test)
    }


def generate_predictions_plot(timestamps, y_true, lr_preds, knn_preds, best_name):
    """Generates and saves a performance validation plot."""
    print("[Analysis] Generating prediction visualization...")
    plt.figure(figsize=(12, 6))
    
    # Format timestamps for plotting
    ts_plot = [pd.to_datetime(t) for t in timestamps]
    
    # Plot true values vs predictions
    plt.plot(ts_plot, y_true, label='True Temperature', color='#1a1a1a', linewidth=2, linestyle='-')
    plt.plot(ts_plot, lr_preds, label='Linear Regression Preds', color='#1f77b4', linewidth=1.5, linestyle='--')
    plt.plot(ts_plot, knn_preds, label='KNN Preds', color='#ff7f0e', linewidth=1.5, linestyle=':')
    
    plt.title(f'Next-Hour Temperature Prediction Comparison (Best Model: {best_name})', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Time (Testing Period)', fontsize=12)
    plt.ylabel('Temperature (°C)', fontsize=12)
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.legend(frameon=True, facecolor='white', edgecolor='none')
    
    # Rotate date labels
    plt.xticks(rotation=15)
    plt.tight_layout()
    
    # Save file
    plot_path = "mini_project/predictions_plot.png"
    plt.savefig(plot_path, dpi=150)
    plt.close()
    print(f"  - Plot saved to: {plot_path}")
