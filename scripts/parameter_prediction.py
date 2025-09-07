# parameter_prediction.py
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
import sys
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def predict_missing_parameters(ml_dataset):
    """Predict missing decay parameters from activity curves"""
    # Features: later isotopes to predict earlier ones
    # Target: earlier isotopes in the decay chain
    
    # For demonstration, we'll predict U-238 from later isotopes
    # Use final decay products to predict initial conditions
    available_features = ['Pb-206', 'Po-210', 'Pb-210', 'Bi-210', 'Ra-226', 'Th-230']
    available_targets = ['U-238', 'Th-234', 'U-234']
    
    # Check which columns are actually available
    features_to_use = [col for col in available_features if col in ml_dataset.columns]
    targets_to_use = [col for col in available_targets if col in ml_dataset.columns]
    
    if not features_to_use or not targets_to_use:
        print("Not enough columns available for parameter prediction")
        print(f"Available columns: {ml_dataset.columns.tolist()}")
        return None, None, None
    
    # Use available features and targets
    features = ml_dataset[features_to_use]
    target = ml_dataset[targets_to_use[0]]  # Predict the first available target
    
    print(f"Using features: {features_to_use}")
    print(f"Predicting: {targets_to_use[0]}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        features, target, test_size=0.2, random_state=42
    )
    
    # Train model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = model.score(X_test, y_test)
    
    print(f"Parameter Prediction - MSE: {mse:.4e}, R²: {r2:.4f}")
    
    # Compare predicted vs actual
    plt.figure(figsize=(8, 6))
    plt.scatter(y_test, y_pred, alpha=0.7)
    plt.plot([min(y_test), max(y_test)], [min(y_test), max(y_test)], 'r--')
    plt.xlabel(f'Actual {targets_to_use[0]}')
    plt.ylabel(f'Predicted {targets_to_use[0]}')
    plt.title(f'Prediction of {targets_to_use[0]} from Later Isotopes')
    plt.grid(True)
    plt.savefig('../results/parameter_prediction.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return model, mse, r2

if __name__ == "__main__":
    # Load ML dataset
    try:
        ml_dataset = pd.read_csv("../data/ml_training_data.csv")
        predict_missing_parameters(ml_dataset)
    except FileNotFoundError:
        print("ML training data not found. Please run the full workflow first to generate the dataset.")