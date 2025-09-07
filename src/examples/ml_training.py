#!/usr/bin/env python3
"""
Example of ML training on nuclear decay data
"""

import sys
import os
import numpy as np
import pandas as pd

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from nuclear_decay_project.data_processing import load_and_preprocess_data, build_decay_chain_dict, generate_synthetic_dataset
from nuclear_decay_project.simulation import simulate_decay_chain
from nuclear_decay_project.ml_models import train_time_series_model

def main():
    # Load data
    data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'decay_chain_extended.csv')
    df = load_and_preprocess_data(data_path)
    chain_dict = build_decay_chain_dict(df)
    
    # Generate synthetic data if needed
    data_file = os.path.join(os.path.dirname(__file__), "synthetic_decay_data.csv")
    if not os.path.exists(data_file):
        print("Generating synthetic data...")
        generate_synthetic_dataset(chain_dict, n_simulations=1000, output_file=data_file)
    
    # Load synthetic data
    synthetic_df = pd.read_csv(data_file)
    print(f"Loaded synthetic data with {len(synthetic_df)} samples")
    
    # Train ML model
    print("Training ML model...")
    
    # Use later isotopes to predict earlier ones
    X = synthetic_df[['Pb-206', 'Po-210', 'Pb-210', 'Bi-210']].values
    y = synthetic_df[['U-238', 'Th-234', 'U-234']].values
    
    # Split data
    from sklearn.model_selection import train_test_split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Train Random Forest model
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.metrics import mean_squared_error, r2_score
    
    rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
    rf_model.fit(X_train, y_train)
    
    # Evaluate model
    y_pred = rf_model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Random Forest Model - MSE: {mse:.4f}, R²: {r2:.4f}")
    
    # Make example prediction
    example_input = np.array([[0.85, 0.05, 0.07, 0.03]])  # [Pb-206, Po-210, Pb-210, Bi-210]
    prediction = rf_model.predict(example_input)
    
    print(f"Example prediction for final composition {example_input[0]}:")
    print(f"Predicted initial composition: U-238={prediction[0][0]:.3f}, Th-234={prediction[0][1]:.3f}, U-234={prediction[0][2]:.3f}")

if __name__ == "__main__":
    main()