# Task 1: Python Programming & Object-Oriented Programming (OOP)

## Overview
This task implements a modular, clean, and extensible Machine Learning training pipeline and model registry from scratch using advanced Python OOP concepts. 

The implementation avoids using libraries like Scikit-Learn to construct models, proving foundations in numerical optimization and algorithm logic.

## Architecture & OOP Concepts Demonstrated
1. **Abstraction & Interfaces**: Defines an abstract base class `MLModel` using Python's built-in `abc` module. This enforces a consistent interface (`fit`, `predict`, and `evaluate` methods) across all child model implementations.
2. **Inheritance & Polymorphism**:
   - `LinearRegressionModel` inherits from `MLModel` and implements a closed-form Normal Equation regression.
   - `KNearestNeighborsModel` inherits from `MLModel` and implements a vectorized instance-based distance regressor.
   - Both models are used polymorphously in evaluations and registry lookups.
3. **Encapsulation**: 
   - The `Dataset` class encapsulates numpy arrays for features (`X`) and targets (`y`) while protecting attributes and providing clean public properties.
   - The `ModelRegistry` class keeps registered models in a private dictionary structure (`_registry`), exposing methods for registration and retrieval.
4. **Decorators**: Implements a custom `@time_execution` decorator that measures execution speed for training (`fit`) methods, which is useful for analyzing algorithm complexity.
5. **Magic Methods**: Employs `__str__` and `__repr__` for elegant object representations during debugging and console print statements.
6. **Static Methods**: Contains a static utility method `is_compatible_dataset` inside `ModelRegistry` to validate inputs without needing instance instantiation.

## File Contents
- [oop_solution.py](file:///D:/Projects/week1-ai-foundations/task1_python_oop/oop_solution.py): Implementation file containing classes, decorator, and a self-test harness.

## Running the Code
Execute the script using python:
```bash
python task1_python_oop/oop_solution.py
```
