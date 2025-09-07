# scripts/predict_missing_parameters.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import os
import sys

# Add the parent directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def predict_missing_parameters():
    """Predict missing decay parameters using ML"""
    # Load your ML dataset
    try:
        ml_dataset = pd.read_csv("../data/ml_training_data.csv")
    except FileNotFoundError:
        print("Error: ML training data not found. Please run the main workflow first.")
        return None, None, None
    
    print(f"Available columns: {ml_dataset.columns.tolist()}")
    
    # Use available isotope concentrations as features to predict others
    available_isotopes = [col for col in ml_dataset.columns if col in [
        'U-238', 'Th-234', 'U-234', 'Th-230', 'Ra-226', 'Rn-222', 'Pb-210', 'Po-210', 'Pb-206'
    ]]
    
    if len(available_isotopes) < 2:
        print("Error: Not enough isotope data available for prediction")
        return None, None, None
    
    # Use later isotopes to predict earlier ones
    features = [col for col in available_isotopes if col in ['Pb-206', 'Po-210', 'Pb-210', 'Ra-226']]
    targets = [col for col in available_isotopes if col in ['U-238', 'Th-234', 'U-234']]
    
    # Filter to only use columns that exist
    features = [col for col in features if col in ml_dataset.columns]
    targets = [col for col in targets if col in ml_dataset.columns]
    
    if not features or not targets:
        print("Error: Required columns not found for parameter prediction")
        print(f"Available features: {features}")
        print(f"Available targets: {targets}")
        return None, None, None
    
    # Use first available target
    target_col = targets[0]
    
    X = ml_dataset[features]
    y = ml_dataset[target_col]
    
    print(f"Using features: {features}")
    print(f"Predicting: {target_col}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Parameter Prediction - MSE: {mse:.4e}, R²: {r2:.4f}")
    
    # Plot results
    plt.figure(figsize=(8, 6))
    plt.scatter(y_test, y_pred, alpha=0.7)
    plt.plot([min(y_test), max(y_test)], [min(y_test), max(y_test)], 'r--')
    plt.xlabel(f'Actual {target_col}')
    plt.ylabel(f'Predicted {target_col}')
    plt.title(f'Prediction of {target_col} from Later Isotopes')
    plt.grid(True)
    plt.savefig('../results/missing_parameter_prediction.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': features,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\nFeature Importance:")
    print(feature_importance.to_string(index=False))
    
    return model, mse, r2

if __name__ == "__main__":
    # Create results directory if it doesn't exist
    os.makedirs('../results', exist_ok=True)
    
    predict_missing_parameters()