import numpy as np
import pandas as pd
import tensorflow as tf  # type: ignore
from tensorflow.keras import layers, models  # type: ignore
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt

def prepare_time_series_data(simulation_results, window_size=10):
    """
    Prepare time series data for ML training
    
    Parameters:
    simulation_results: DataFrame with simulation results
    window_size: Size of the time window for input sequences
    
    Returns:
    X: Input sequences
    y: Target values
    isotopes: List of isotope names
    """
    # Extract time series for each isotope
    isotopes = [col for col in simulation_results.columns if col != 'Time']
    n_isotopes = len(isotopes)
    
    # Create sequences
    X, y = [], []
    for i in range(len(simulation_results) - window_size):
        # Input: window of activity measurements
        window = simulation_results[isotopes].iloc[i:i+window_size].values
        X.append(window)
        
        # Output: next time step for all isotopes
        next_step = simulation_results[isotopes].iloc[i+window_size].values
        y.append(next_step)
    
    return np.array(X), np.array(y), isotopes

def create_time_series_model(input_shape, output_dim):
    """
    Create a neural network for time series prediction
    
    Parameters:
    input_shape: Shape of input sequences
    output_dim: Number of output values
    
    Returns:
    model: Compiled Keras model
    """
    model = models.Sequential([
        layers.LSTM(64, return_sequences=True, input_shape=input_shape),
        layers.Dropout(0.2),
        layers.LSTM(32),
        layers.Dropout(0.2),
        layers.Dense(32, activation='relu'),
        layers.Dense(output_dim)
    ])
    
    model.compile(optimizer='adam', loss='mse', metrics=['mae'])
    return model

def train_time_series_model(data, window_size=10):
    """
    Train a time series model on simulation data
    
    Parameters:
    data: DataFrame with simulation results
    window_size: Size of the time window for input sequences
    
    Returns:
    model: Trained model
    scaler_X: Scaler for input features
    scaler_y: Scaler for target values
    isotopes: List of isotope names
    """
    # Prepare data
    X, y, isotopes = prepare_time_series_data(data, window_size)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Scale data
    scaler_X = StandardScaler()
    scaler_y = StandardScaler()
    
    # Reshape for scaling
    n_samples, n_timesteps, n_features = X_train.shape
    X_train_reshaped = X_train.reshape(-1, n_features)
    X_test_reshaped = X_test.reshape(-1, n_features)
    
    # Scale
    X_train_scaled = scaler_X.fit_transform(X_train_reshaped).reshape(n_samples, n_timesteps, n_features)
    X_test_scaled = scaler_X.transform(X_test_reshaped).reshape(X_test.shape[0], n_timesteps, n_features)
    
    y_train_scaled = scaler_y.fit_transform(y_train)
    y_test_scaled = scaler_y.transform(y_test)
    
    # Create and train model
    model = create_time_series_model((window_size, len(isotopes)), len(isotopes))
    history = model.fit(
        X_train_scaled, y_train_scaled,
        epochs=50, batch_size=32, validation_split=0.2, verbose=1
    )
    
    # Evaluate model
    y_pred_scaled = model.predict(X_test_scaled)
    y_pred = scaler_y.inverse_transform(y_pred_scaled)
    
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Time Series Model - MSE: {mse:.4f}, R²: {r2:.4f}")
    
    # Plot training history
    plt.figure(figsize=(12, 4))
    plt.subplot(1, 2, 1)
    plt.plot(history.history['loss'], label='Training Loss')
    plt.plot(history.history['val_loss'], label='Validation Loss')
    plt.title('Model Loss')
    plt.ylabel('Loss')
    plt.xlabel('Epoch')
    plt.legend()
    
    plt.subplot(1, 2, 2)
    plt.plot(history.history['mae'], label='Training MAE')
    plt.plot(history.history['val_mae'], label='Validation MAE')
    plt.title('Model MAE')
    plt.ylabel('MAE')
    plt.xlabel('Epoch')
    plt.legend()
    
    plt.tight_layout()
    plt.savefig('time_series_training.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return model, scaler_X, scaler_y, isotopes

def train_random_forest_model(X, y):
    """
    Train a Random Forest model
    
    Parameters:
    X: Input features
    y: Target values
    
    Returns:
    model: Trained Random Forest model
    """
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Train model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate model
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Random Forest Model - MSE: {mse:.4f}, R²: {r2:.4f}")
    
    return model