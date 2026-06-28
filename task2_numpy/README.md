# Task 2: NumPy for Scientific Computing

## Overview
This task implements key mathematical and algorithmic building blocks in machine learning and data preprocessing using vectorized NumPy operations. 

By eliminating Python `for` loops, these implementations leverage low-level C optimizations inside NumPy, delivering orders-of-magnitude faster execution.

## Vectorized Implementations

1. **Z-Score Standardization**:
   Standardizes data to have a mean of 0 and standard deviation of 1. It employs broad-casted subtraction and division:
   $$\mathbf{X}_{std} = \frac{\mathbf{X} - \boldsymbol{\mu}}{\boldsymbol{\sigma}}$$

2. **No-Loop Pairwise Euclidean Distance Matrix**:
   Calculates distances between all pairs of rows in two matrices $A \in \mathbb{R}^{M \times D}$ and $B \in \mathbb{R}^{N \times D}$.
   Using the algebraic expansion of the Euclidean norm:
   $$\|\mathbf{a} - \mathbf{b}\|^2 = \|\mathbf{a}\|^2 + \|\mathbf{b}\|^2 - 2\mathbf{a} \cdot \mathbf{b}$$
   We calculate this in a single operation without loops via:
   ```python
   sq_sum_A = np.sum(A**2, axis=1, keepdims=True)  # (M, 1)
   sq_sum_B = np.sum(B**2, axis=1, keepdims=True)  # (N, 1)
   dot_product = A @ B.T                           # (M, N)
   sq_dists = sq_sum_A + sq_sum_B.T - 2 * dot_product
   ```
   This is critical for high-performance distance-based models like KNN and K-Means.

3. **Linear Regression Gradient Descent Step**:
   Calculates predictions and updates parameter weights using design matrices and vector dot products:
   $$\mathbf{\theta}_{new} = \mathbf{\theta} - \alpha \nabla_{\mathbf{\theta}} L(\mathbf{\theta})$$
   where the gradient vector is:
   $$\nabla_{\mathbf{\theta}} L(\mathbf{\theta}) = \frac{1}{m} \mathbf{X}^T (\mathbf{X}\mathbf{\theta} - \mathbf{y})$$

4. **Sample Covariance & Pearson Correlation Matrices**:
   Constructs correlation and covariance metrics from scratch to quantify linear relationships.
   - Covariance: 
     $$\mathbf{\Sigma} = \frac{1}{m-1} (\mathbf{X} - \overline{\mathbf{X}})^T(\mathbf{X} - \overline{\mathbf{X}})$$
   - Pearson Correlation:
     $$\mathbf{R}_{ij} = \frac{\mathbf{\Sigma}_{ij}}{\sigma_i \sigma_j}$$

## File Contents
- [numpy_solution.py](file:///D:/Projects/week1-ai-foundations/task2_numpy/numpy_solution.py): Main module code containing scientific functions and verification scripts.

## Running the Code
Execute the script using python:
```bash
python task2_numpy/numpy_solution.py
```
