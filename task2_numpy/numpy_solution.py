import numpy as np

def z_score_standardization(X):
    """
    Standardize features by removing the mean and scaling to unit variance.
    X_std = (X - mean) / std
    
    Parameters:
        X (numpy.ndarray): Feature matrix of shape (m, n)
    Returns:
        X_std (numpy.ndarray): Standardized matrix of shape (m, n)
        mean (numpy.ndarray): Means of features, shape (n,)
        std (numpy.ndarray): Standard deviations of features, shape (n,)
    """
    mean = np.mean(X, axis=0)
    std = np.std(X, axis=0)
    
    # Avoid division by zero if std is 0
    std_replaced = np.where(std == 0, 1.0, std)
    
    X_std = (X - mean) / std_replaced
    return X_std, mean, std


def pairwise_euclidean_distances(A, B):
    """
    Compute the pairwise Euclidean distance matrix between matrix A and matrix B
    WITHOUT using any loops.
    
    Formula:
    ||a - b||^2 = ||a||^2 + ||b||^2 - 2 * a . b
    
    Parameters:
        A (numpy.ndarray): Matrix of shape (M, D)
        B (numpy.ndarray): Matrix of shape (N, D)
    Returns:
        dists (numpy.ndarray): Distance matrix of shape (M, N)
    """
    # Sum of squares along rows: shape (M, 1) and (N, 1)
    sq_sum_A = np.sum(A**2, axis=1, keepdims=True)
    sq_sum_B = np.sum(B**2, axis=1, keepdims=True)
    
    # Dot product: shape (M, N)
    dot_product = A @ B.T
    
    # Combined terms: shape (M, N) using broadcasting
    # Max with 0 prevents negative values due to floating-point errors
    sq_dists = np.maximum(sq_sum_A + sq_sum_B.T - 2 * dot_product, 0.0)
    
    return np.sqrt(sq_dists)


def linear_regression_gradient_descent_step(X, y, theta, learning_rate):
    """
    Perform a single gradient descent update step for multi-variable linear regression.
    
    Hypothesis: h_theta(X) = X * theta
    Loss: MSE = 1 / (2*m) * sum((h_theta(x) - y)^2)
    Gradient: grad = 1/m * X^T * (h_theta(X) - y)
    
    Parameters:
        X (numpy.ndarray): Design matrix of shape (m, n) with intercept column
        y (numpy.ndarray): Target vector of shape (m,)
        theta (numpy.ndarray): Current parameter vector of shape (n,)
        learning_rate (float): Step size
    Returns:
        theta_new (numpy.ndarray): Updated parameters, shape (n,)
        cost (float): Mean Squared Error cost *before* the step
    """
    m = X.shape[0]
    predictions = X @ theta
    errors = predictions - y
    
    # Cost (MSE divided by 2 is standard in mathematical derivations of gradient descent)
    cost = np.sum(errors ** 2) / (2 * m)
    
    # Gradient computation
    gradient = (X.T @ errors) / m
    
    # Update step
    theta_new = theta - learning_rate * gradient
    
    return theta_new, cost


def covariance_matrix(X):
    """
    Compute the covariance matrix from scratch.
    Sigma_ij = 1/(m - 1) * sum((X_ik - mean_i) * (X_jk - mean_j))
    
    Parameters:
        X (numpy.ndarray): Feature matrix of shape (m, n)
    Returns:
        cov (numpy.ndarray): Covariance matrix of shape (n, n)
    """
    m = X.shape[0]
    if m <= 1:
        raise ValueError("Covariance requires at least 2 samples.")
        
    mean = np.mean(X, axis=0)
    # Center the matrix
    X_centered = X - mean
    
    # Matrix product to get sum of products of centered features
    cov = (X_centered.T @ X_centered) / (m - 1)
    return cov


def pearson_correlation_matrix(X):
    """
    Compute the Pearson correlation matrix from scratch.
    R_ij = Cov(Xi, Xj) / (std_i * std_j)
    
    Parameters:
        X (numpy.ndarray): Feature matrix of shape (m, n)
    Returns:
        corr (numpy.ndarray): Correlation matrix of shape (n, n)
    """
    cov = covariance_matrix(X)
    
    # Extract standard deviations (diagonal of covariance multiplied by (m-1)/m and sqrt)
    # Or simply calculate sample std devs from scratch:
    std = np.std(X, axis=0, ddof=1) # ddof=1 for sample standard deviation
    
    # Outer product of standard deviations: shape (n, n)
    std_outer = np.outer(std, std)
    
    # Avoid division by zero
    std_outer = np.where(std_outer == 0, 1.0, std_outer)
    
    corr = cov / std_outer
    return corr


# Self-test harness
if __name__ == "__main__":
    print("=== Testing Task 2: NumPy for Scientific Computing ===")
    
    # 1. Test Z-score standardization
    np.random.seed(10)
    X = np.random.randn(100, 3) * 5.0 + 10.0 # random values centered at 10 with std 5
    X_std, mean, std = z_score_standardization(X)
    print("\n1. Z-Score Standardization:")
    print(f"Original Mean: {np.mean(X, axis=0)}")
    print(f"Original Std: {np.std(X, axis=0)}")
    print(f"Standardized Mean (should be near 0): {np.mean(X_std, axis=0)}")
    print(f"Standardized Std (should be near 1): {np.std(X_std, axis=0)}")
    
    # 2. Test Pairwise Euclidean Distances (Vectorized vs Loop)
    A = np.random.randn(10, 4)
    B = np.random.randn(15, 4)
    dists_vectorized = pairwise_euclidean_distances(A, B)
    
    # Loop-based verification
    dists_loop = np.zeros((10, 15))
    for i in range(10):
        for j in range(15):
            dists_loop[i, j] = np.linalg.norm(A[i] - B[j])
            
    is_close = np.allclose(dists_vectorized, dists_loop)
    print("\n2. Vectorized Pairwise Euclidean Distance Matrix:")
    print(f"Dists Shape: {dists_vectorized.shape}")
    print(f"Matches loop implementation: {is_close}")
    
    # 3. Test Gradient Descent Step
    # y = 2*x + 1 + noise
    x = np.random.rand(50, 1) * 10
    X_design = np.hstack([np.ones((50, 1)), x]) # Add intercept column
    y = 2 * x.squeeze() + 1 + np.random.randn(50) * 0.1
    
    theta = np.array([0.0, 0.0]) # init weights [intercept, slope]
    print("\n3. Gradient Descent Step:")
    print(f"Initial weights: {theta}")
    
    # Run 5 steps to show cost decreasing
    for step in range(5):
        theta, cost = linear_regression_gradient_descent_step(X_design, y, theta, learning_rate=0.01)
        print(f"Step {step+1}: Cost = {cost:.4f}, Weights = {theta}")
        
    # 4. Test Covariance and Correlation Matrix
    # Features with correlation: x1, x2 = x1 + noise, x3 = random
    x1 = np.random.randn(100)
    x2 = x1 + np.random.randn(100) * 0.5
    x3 = np.random.randn(100)
    X_corr = np.column_stack([x1, x2, x3])
    
    cov_scratch = covariance_matrix(X_corr)
    cov_np = np.cov(X_corr, rowvar=False)
    
    corr_scratch = pearson_correlation_matrix(X_corr)
    corr_np = np.corrcoef(X_corr, rowvar=False)
    
    print("\n4. Covariance and Pearson Correlation Matrix (from scratch vs numpy):")
    print(f"Covariance matrix matches np.cov: {np.allclose(cov_scratch, cov_np)}")
    print(f"Correlation matrix matches np.corrcoef: {np.allclose(corr_scratch, corr_np)}")
    print("Correlation Matrix Scratch:\n", np.round(corr_scratch, 4))
