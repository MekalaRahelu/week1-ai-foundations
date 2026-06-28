import time
import numpy as np
from abc import ABC, abstractmethod

def time_execution(func):
    """Decorator to measure and log execution time of methods."""
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        elapsed = end_time - start_time
        print(f"[Timer] Executed '{func.__name__}' in {elapsed:.6f} seconds")
        return result
    return wrapper


class Dataset:
    """Class encapsulating dataset features, labels, and metadata."""
    
    def __init__(self, X, y, name="Dataset"):
        self._X = np.array(X, dtype=np.float64)
        self._y = np.array(y, dtype=np.float64)
        self.name = name

    @property
    def X(self):
        return self._X

    @property
    def y(self):
        return self._y

    @property
    def num_samples(self):
        return self._X.shape[0]

    @property
    def num_features(self):
        return self._X.shape[1] if len(self._X.shape) > 1 else 1

    def __str__(self):
        return f"Dataset '{self.name}': {self.num_samples} samples, {self.num_features} features."

    def __repr__(self):
        return f"Dataset(X_shape={self._X.shape}, y_shape={self._y.shape}, name='{self.name}')"


class MLModel(ABC):
    """Abstract base class representing a Machine Learning Model."""
    
    def __init__(self, name):
        self.name = name
        self.is_fitted = False

    @abstractmethod
    def fit(self, dataset: Dataset):
        """Train the model on the provided Dataset."""
        pass

    @abstractmethod
    def predict(self, X):
        """Make predictions for feature matrix X."""
        pass

    @abstractmethod
    def evaluate(self, dataset: Dataset):
        """Evaluate model performance on the dataset and return metrics."""
        pass

    def __str__(self):
        return f"MLModel: {self.name} (Fitted: {self.is_fitted})"

    def __repr__(self):
        return f"MLModel(name='{self.name}', is_fitted={self.is_fitted})"


class LinearRegressionModel(MLModel):
    """Linear Regression model implemented from scratch using normal equations."""
    
    def __init__(self, name="LinearRegression"):
        super().__init__(name)
        self.weights = None

    @time_execution
    def fit(self, dataset: Dataset):
        """Fits the linear regression model using closed-form normal equation: theta = (X^T * X)^-1 * X^T * y"""
        X = dataset.X
        y = dataset.y
        # Add intercept column of ones
        X_design = np.hstack([np.ones((X.shape[0], 1)), X])
        
        # Normal equation computation
        try:
            self.weights = np.linalg.inv(X_design.T @ X_design) @ X_design.T @ y
            self.is_fitted = True
        except np.linalg.LinAlgError:
            # Pseudo-inverse as fallback if matrix is singular
            self.weights = np.linalg.pinv(X_design.T @ X_design) @ X_design.T @ y
            self.is_fitted = True

    def predict(self, X):
        """Predicts labels for feature matrix X."""
        if not self.is_fitted:
            raise ValueError(f"Model '{self.name}' must be fitted before prediction.")
        X = np.array(X, dtype=np.float64)
        X_design = np.hstack([np.ones((X.shape[0], 1)), X])
        return X_design @ self.weights

    def evaluate(self, dataset: Dataset):
        """Computes evaluation metrics (MSE, R2 score)."""
        y_pred = self.predict(dataset.X)
        y_true = dataset.y
        
        mse = np.mean((y_true - y_pred) ** 2)
        variance_y = np.var(y_true)
        r2 = 1.0 - (mse / variance_y) if variance_y != 0 else 0.0
        
        return {"MSE": mse, "R2": r2}


class KNearestNeighborsModel(MLModel):
    """K-Nearest Neighbors Regressor implemented from scratch using vectorized computations."""
    
    def __init__(self, k=3, name="KNNRegressor"):
        super().__init__(name)
        self.k = k
        self.X_train = None
        self.y_train = None

    @time_execution
    def fit(self, dataset: Dataset):
        """Fits the model by storing training data."""
        self.X_train = dataset.X
        self.y_train = dataset.y
        self.is_fitted = True

    def predict(self, X):
        """Predicts labels by finding the average label of k-nearest training samples."""
        if not self.is_fitted:
            raise ValueError(f"Model '{self.name}' must be fitted before prediction.")
        X = np.array(X, dtype=np.float64)
        predictions = []
        
        # Vectorized distance matrix calculation: D^2 = X_train^2 + X_test^2 - 2 * X_train * X_test^T
        for x_query in X:
            # Distance from x_query to all training samples
            distances = np.sqrt(np.sum((self.X_train - x_query) ** 2, axis=1))
            # Find indices of k nearest neighbors
            nearest_indices = np.argsort(distances)[:self.k]
            # Average the target values of these neighbors
            predictions.append(np.mean(self.y_train[nearest_indices]))
            
        return np.array(predictions)

    def evaluate(self, dataset: Dataset):
        """Computes evaluation metrics (MSE, R2 score)."""
        y_pred = self.predict(dataset.X)
        y_true = dataset.y
        
        mse = np.mean((y_true - y_pred) ** 2)
        variance_y = np.var(y_true)
        r2 = 1.0 - (mse / variance_y) if variance_y != 0 else 0.0
        
        return {"MSE": mse, "R2": r2}


class ModelRegistry:
    """Registry class for saving models, logging and comparison."""
    
    def __init__(self):
        self._registry = {}

    def register_model(self, model: MLModel):
        """Registers a trained model."""
        if not model.is_fitted:
            raise ValueError(f"Only fitted models can be registered. Model '{model.name}' is not fitted.")
        self._registry[model.name] = model
        print(f"[Registry] Registered model: {model.name}")

    def get_model(self, name) -> MLModel:
        """Retrieves a model by name."""
        return self._registry.get(name)

    def list_models(self):
        """Returns registered model names."""
        return list(self._registry.keys())

    @staticmethod
    def is_compatible_dataset(dataset: Dataset, expected_features: int) -> bool:
        """Static method to verify dataset dimensionality compatibility."""
        return dataset.num_features == expected_features

    def get_best_model(self, evaluation_dataset: Dataset, metric="R2") -> tuple:
        """Finds the best performing model on the evaluation dataset based on the chosen metric."""
        if not self._registry:
            raise ValueError("No models registered in the registry.")
        
        best_model = None
        best_score = -float('inf') if metric == "R2" else float('inf')
        
        for name, model in self._registry.items():
            metrics = model.evaluate(evaluation_dataset)
            score = metrics[metric]
            
            if metric == "R2":
                if score > best_score:
                    best_score = score
                    best_model = model
            else: # MSE or similar error metrics (lower is better)
                if score < best_score:
                    best_score = score
                    best_model = model
                    
        return best_model, {metric: best_score}


# Example execution and self-testing
if __name__ == "__main__":
    print("=== Testing Task 1: Python Programming & OOP ===")
    
    # Generate simple synthetic dataset: y = 2*x1 + 3*x2 + 5 + noise
    np.random.seed(42)
    X_train = np.random.randn(100, 2)
    weights_true = np.array([2.0, 3.0])
    y_train = X_train @ weights_true + 5.0 + np.random.randn(100) * 0.1
    
    X_val = np.random.randn(20, 2)
    y_val = X_val @ weights_true + 5.0 + np.random.randn(20) * 0.1
    
    train_ds = Dataset(X_train, y_train, name="Synthetic Train")
    val_ds = Dataset(X_val, y_val, name="Synthetic Validation")
    
    print(train_ds)
    print(repr(train_ds))
    
    # Instantiate models
    lr_model = LinearRegressionModel("LinearRegressionScratch")
    knn_model = KNearestNeighborsModel(k=5, name="KNNRegressorScratch")
    
    print("\n--- Training Models ---")
    lr_model.fit(train_ds)
    knn_model.fit(train_ds)
    
    print(lr_model)
    print(knn_model)
    
    # Evaluate models
    print("\n--- Evaluating Models ---")
    lr_metrics = lr_model.evaluate(val_ds)
    knn_metrics = knn_model.evaluate(val_ds)
    
    print(f"Linear Regression Validation metrics: {lr_metrics}")
    print(f"KNN Regressor Validation metrics: {knn_metrics}")
    
    # Register models
    print("\n--- Model Registry ---")
    registry = ModelRegistry()
    registry.register_model(lr_model)
    registry.register_model(knn_model)
    
    # Find best model
    best_model, best_perf = registry.get_best_model(val_ds, metric="R2")
    print(f"Best model based on R2 score is: {best_model.name} with score {best_perf['R2']:.4f}")
