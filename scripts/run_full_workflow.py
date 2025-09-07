#!/usr/bin/env python3
"""
Complete workflow for nuclear decay simulation and ML analysis
"""

import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
import sys

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nuclear_decay_project.data_processing import load_and_preprocess_data, build_decay_chain_dict
from nuclear_decay_project.simulation import simulate_decay_chain
from nuclear_decay_project.validation import validate_simulation
from nuclear_decay_project.ml_models import train_time_series_model, train_random_forest_model

def main():
    parser = argparse.ArgumentParser(description='Nuclear Decay Chain Simulation with ML')
    parser.add_argument('--atoms', type=int, default=100000, help='Initial number of atoms')
    parser.add_argument('--time', type=float, default=1e18, help='Total simulation time in seconds')
    parser.add_argument('--step', type=float, default=1e15, help='Time step in seconds')
    parser.add_argument('--simulations', type=int, default=100, help='Number of simulations for ML data')
    
    args = parser.parse_args()
    
    print("Nuclear Decay Chain Simulation with ML Analysis")
    print("==============================================")
    
    # Load data
    print("Loading data...")
    df = load_and_preprocess_data("../data/decay_chain_extended.csv")
    chain_dict = build_decay_chain_dict(df)
    
    # Run simulation
    print("Running simulation...")
    results_df, activity_df = simulate_decay_chain(
        chain_dict, 'U-238', args.atoms, args.time, args.step
    )
    
    # Save results
    results_df.to_csv("../data/simulation_results.csv", index=False)
    activity_df.to_csv("../data/activity_results.csv", index=False)
    print("Simulation results saved to simulation_results.csv and activity_results.csv")
    
    # Plot results
    print("Generating plots...")
    isotopes_to_plot = ['U-238', 'Th-234', 'U-234', 'Th-230', 'Ra-226', 'Pb-206']
    
    plt.figure(figsize=(12, 5))
    
    # Plot number of atoms
    plt.subplot(1, 2, 1)
    for isotope in isotopes_to_plot:
        if isotope in results_df.columns:
            plt.plot(results_df['Time'], results_df[isotope], label=isotope, linewidth=2)
    
    plt.yscale('log')
    plt.xlabel('Time (seconds)')
    plt.ylabel('Number of Atoms')
    plt.title('Nuclear Decay Chain Simulation')
    plt.legend()
    plt.grid(True)
    
    # Plot activity
    plt.subplot(1, 2, 2)
    for isotope in isotopes_to_plot:
        if isotope in activity_df.columns:
            plt.plot(activity_df['Time'], activity_df[isotope], label=isotope, linewidth=2)
    
    plt.yscale('log')
    plt.xlabel('Time (seconds)')
    plt.ylabel('Activity (Bq)')
    plt.title('Activity of Isotopes')
    plt.legend()
    plt.grid(True)
    
    plt.tight_layout()
    plt.savefig('../results/decay_chain_results.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Run validation
    print("Running validation...")
    initial_conditions = {'U-238': args.atoms, 'Th-234': 0, 'U-234': 0}
    validation_df = validate_simulation(chain_dict, initial_conditions, args.time/10, args.step/10)
    validation_df.to_csv("../data/validation_results.csv", index=False)
    print("Validation results saved to validation_results.csv")
    
    # Generate ML data
    print("Generating ML data...")
    from nuclear_decay_project.data_processing import generate_synthetic_dataset
    ml_dataset = generate_synthetic_dataset(chain_dict, n_simulations=args.simulations)
    
    # Train ML models
    print("Training ML models...")
    
    # Use later isotopes to predict earlier ones
    X = ml_dataset[['Pb-206', 'Po-210', 'Pb-210', 'Bi-210']].values
    y = ml_dataset[['U-238', 'Th-234', 'U-234']].values
    
    # Train Random Forest model
    rf_model = train_random_forest_model(X, y)
    
    # Make example prediction
    example_input = np.array([[0.85, 0.05, 0.07, 0.03]])  # [Pb-206, Po-210, Pb-210, Bi-210]
    prediction = rf_model.predict(example_input)
    
    print(f"Example prediction for final composition {example_input[0]}:")
    print(f"Predicted initial composition: U-238={prediction[0][0]:.3f}, Th-234={prediction[0][1]:.3f}, U-234={prediction[0][2]:.3f}")
    
    print("\nAnalysis completed successfully!")

if __name__ == "__main__":
    main()