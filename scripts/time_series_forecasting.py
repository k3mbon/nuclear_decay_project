# time_series_forecasting.py
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
import sys
import tensorflow as tf  # type: ignore
from tensorflow.keras.models import Sequential  # type: ignore
from tensorflow.keras.layers import LSTM, Dense, Dropout  # type: ignore
from sklearn.preprocessing import StandardScaler

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def prepare_time_series_data(results_df, n_steps=10):
    """Prepare data for time series forecasting"""
    isotopes = [col for col in results_df.columns if col != 'Time']
    X, y = [], []
    
    for i in range(len(results_df) - n_steps):
        # Input: sequence of previous values
        X.append(results_df[isotopes].iloc[i:i+n_steps].values)
        # Output: next values
        y.append(results_df[isotopes].iloc[i+n_steps].values)
    
    return np.array(X), np.array(y), isotopes

def create_lstm_model(input_shape, output_dim):
    """Create an LSTM model for time series forecasting"""
    model = Sequential([
        LSTM(50, return_sequences=True, input_shape=input_shape),
        Dropout(0.2),
        LSTM(50, return_sequences=False),
        Dropout(0.2),
        Dense(25),
        Dense(output_dim)
    ])
    
    model.compile(optimizer='adam', loss='mse')
    return model

def run_time_series_forecasting():
    """Run time series forecasting on nuclear decay data"""
    try:
        # Load your results
        results_df = pd.read_csv("../data/simulation_results.csv")
        print(f"Loaded simulation results with {len(results_df)} time points")
    except FileNotFoundError:
        print("Error: Simulation results not found. Please run the main workflow first.")
        return None
    
    # Check if we have enough data
    if len(results_df) < 20:
        print("Error: Not enough data points for time series forecasting (need at least 20)")
        return None
    
    # Prepare time series data
    X, y, isotopes = prepare_time_series_data(results_df, n_steps=10)
    
    if len(X) == 0:
        print("Error: Could not prepare time series data")
        return None
    
    print(f"Prepared time series data: {X.shape} -> {y.shape}")
    print(f"Analyzing isotopes: {isotopes}")
    
    # Split into train and test
    split_idx = max(1, int(0.8 * len(X)))
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    if len(X_train) == 0 or len(X_test) == 0:
        print("Error: Not enough data for train/test split")
        return None
    
    print(f"Train/test split: {len(X_train)}/{len(X_test)}")
    
    # Scale the data
    scaler_X = StandardScaler()
    scaler_y = StandardScaler()
    
    X_train_reshaped = X_train.reshape(-1, X_train.shape[2])
    X_test_reshaped = X_test.reshape(-1, X_test.shape[2])
    
    X_train_scaled = scaler_X.fit_transform(X_train_reshaped).reshape(X_train.shape)
    X_test_scaled = scaler_X.transform(X_test_reshaped).reshape(X_test.shape)
    
    y_train_scaled = scaler_y.fit_transform(y_train)
    y_test_scaled = scaler_y.transform(y_test)
    
    # Create and train model
    print("Creating and training LSTM model...")
    model = create_lstm_model((X_train.shape[1], X_train.shape[2]), y_train.shape[1])
    
    history = model.fit(X_train_scaled, y_train_scaled, 
                       epochs=20, batch_size=min(32, len(X_train)), 
                       validation_split=0.2, verbose=1)
    
    # Make predictions
    print("Making predictions...")
    y_pred_scaled = model.predict(X_test_scaled)
    y_pred = scaler_y.inverse_transform(y_pred_scaled)
    
    # Calculate error
    mse = np.mean((y_pred - y_test)**2)
    print(f"Time Series Forecasting MSE: {mse:.4f}")
    
    # Plot results
    plt.figure(figsize=(15, 10))
    for i, isotope in enumerate(isotopes[:6]):  # Plot first 6 isotopes
        plt.subplot(2, 3, i+1)
        plt.plot(y_test[:, i], label='Actual', alpha=0.7)
        plt.plot(y_pred[:, i], label='Predicted', alpha=0.7)
        plt.title(f'{isotope} - Time Series Forecast')
        plt.xlabel('Time Step')
        plt.ylabel('Count')
        plt.yscale('log')
        plt.legend()
        plt.grid(True)
    
    plt.tight_layout()
    plt.savefig('../results/time_series_forecasting.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return model, mse

# Main execution
if __name__ == "__main__":
    print("Starting time series forecasting...")
    
    # Create results directory if it doesn't exist
    os.makedirs('../results', exist_ok=True)
    
    result = run_time_series_forecasting()
    if result is not None:
        print("Time series forecasting completed successfully!")
    else:
        print("Time series forecasting failed. Please check the error messages above.")