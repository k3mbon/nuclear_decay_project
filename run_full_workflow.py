#!/usr/bin/env python3
"""
Complete workflow for nuclear decay simulation and ML analysis
"""

# This script runs the entire nuclear decay simulation and machine learning analysis workflow.

# We start by importing all the necessary tools and modules.
import argparse # This helps us handle command-line arguments for our script.
import numpy as np # A powerful library for numerical operations, especially with arrays.
import pandas as pd # Great for working with data tables (DataFrames).
import matplotlib.pyplot as plt # Used for creating plots and visualizations.
# These are custom modules from our project:
from nuclear_decay_project.data_processing import load_and_preprocess_data, build_decay_chain_dict # For handling our decay data.
from nuclear_decay_project.simulation import simulate_decay_chain # For running the decay simulations.
from nuclear_decay_project.validation import validate_simulation # For checking if our simulations are accurate.
from nuclear_decay_project.ml_models import train_time_series_model, train_random_forest_model # For training our machine learning models.

def main():
    # This is the main function where our workflow begins.
    # We set up how our script will take inputs from the command line.
    parser = argparse.ArgumentParser(description='Nuclear Decay Chain Simulation with ML')
    # We define different settings (arguments) that users can change:
    parser.add_argument('--atoms', type=int, default=100000, help='Initial number of atoms') # How many atoms to start with.
    parser.add_argument('--time', type=float, default=1e18, help='Total simulation time in seconds') # How long the simulation runs.
    parser.add_argument('--step', type=float, default=1e15, help='Time step in seconds') # The size of each time jump in the simulation.
    parser.add_argument('--simulations', type=int, default=100, help='Number of simulations for ML data') # How many simulations to run for ML data.
    
    args = parser.parse_args() # We grab all the arguments provided by the user.
    
    print("Nuclear Decay Chain Simulation with ML Analysis") # A friendly message to start.
    print("==============================================") # A separator for neatness.
    
    # Step 1: Load and prepare our decay data.
    print("Loading data...")
    df = load_and_preprocess_data("data/decay_chain_extended.csv") # Load the decay chain data from a CSV file.
    chain_dict = build_decay_chain_dict(df) # Organize the data into a dictionary for easy use.
    
    # Step 2: Run the nuclear decay simulation.
    print("Running simulation...")
    results_df, activity_df = simulate_decay_chain(
        chain_dict, 'U-238', args.atoms, args.time, args.step
    ) # Run the simulation with our chosen parameters.
    
    # Step 3: Save the simulation results.
    results_df.to_csv("data/simulation_results.csv", index=False) # Save the atom count results to a CSV.
    activity_df.to_csv("data/activity_results.csv", index=False) # Save the activity results to a CSV.
    print("Simulation results saved to simulation_results.csv and activity_results.csv") # Confirm saving.
    
    # Step 4: Plot the simulation results to visualize them.
    print("Generating plots...")
    isotopes_to_plot = ['U-238', 'Th-234', 'U-234', 'Th-230', 'Ra-226', 'Pb-206'] # Choose which isotopes to show on the plot.
    
    plt.figure(figsize=(12, 5)) # Create a figure for our plots, setting its size.
    
    # Plot 1: Number of atoms over time.
    plt.subplot(1, 2, 1) # Set up the first plot in a 1x2 grid.
    for isotope in isotopes_to_plot:
        if isotope in results_df.columns:
            plt.plot(results_df['Time'], results_df[isotope], label=isotope, linewidth=2) # Plot each isotope's atom count.
    
    plt.yscale('log') # Use a logarithmic scale for the y-axis (number of atoms).
    plt.xlabel('Time (seconds)') # Label the x-axis.
    plt.ylabel('Number of Atoms') # Label the y-axis.
    plt.title('Nuclear Decay Chain Simulation') # Give the plot a title.
    plt.legend() # Show the legend to identify isotopes.
    plt.grid(True) # Add a grid for readability.
    
    # Plot 2: Activity of isotopes over time.
    plt.subplot(1, 2, 2) # Set up the second plot in the 1x2 grid.
    for isotope in isotopes_to_plot:
        if isotope in activity_df.columns:
            plt.plot(activity_df['Time'], activity_df[isotope], label=isotope, linewidth=2) # Plot each isotope's activity.
    
    plt.yscale('log') # Use a logarithmic scale for the y-axis (activity).
    plt.xlabel('Time (seconds)') # Label the x-axis.
    plt.ylabel('Activity (Bq)') # Label the y-axis.
    plt.title('Activity of Isotopes') # Give the plot a title.
    plt.legend() # Show the legend.
    plt.grid(True) # Add a grid.
    
    plt.tight_layout() # Adjust plot to prevent labels from overlapping.
    plt.savefig('results/decay_chain_results.png', dpi=300, bbox_inches='tight') # Save the combined plot as an image.
    plt.show() # Display the plot.
    
    # Step 5: Validate the simulation against known conditions.
    print("Running validation...")
    initial_conditions = {'U-238': args.atoms, 'Th-234': 0, 'U-234': 0} # Define some starting conditions for validation.
    validation_df = validate_simulation(chain_dict, initial_conditions, args.time/10, args.step/10) # Run the validation.
    validation_df.to_csv("data/validation_results.csv", index=False) # Save the validation results.
    print("Validation results saved to validation_results.csv") # Confirm saving.
    
    # Step 6: Generate data for machine learning.
    print("Generating ML data...")
    from nuclear_decay_project.data_processing import generate_synthetic_dataset # Import the function for generating synthetic data.
    ml_dataset = generate_synthetic_dataset(chain_dict, n_simulations=args.simulations) # Create a dataset for ML training.
    
    # Step 7: Train machine learning models.
    print("Training ML models...")
    
    # We'll use the amounts of later isotopes to predict the amounts of earlier ones.
    X = ml_dataset[['Pb-206', 'Po-210', 'Pb-210', 'Bi-210']].values # These are our input features (later isotopes).
    y = ml_dataset[['U-238', 'Th-234', 'U-234']].values # These are what we want to predict (earlier isotopes).
    
    # Train a Random Forest model, which is good for complex relationships.
    rf_model = train_random_forest_model(X, y) # Train the model using our data.
    
    # Let's make an example prediction to see how well it works.
    example_input = np.array([[0.85, 0.05, 0.07, 0.03]])  # [Pb-206, Po-210, Pb-210, Bi-210] # A sample input for prediction.
    prediction = rf_model.predict(example_input) # Get the model's prediction.
    
    print(f"Example prediction for final composition {example_input[0]}:") # Show the input composition.
    print(f"Predicted initial composition: U-238={prediction[0][0]:.3f}, Th-234={prediction[0][1]:.3f}, U-234={prediction[0][2]:.3f}") # Show the predicted initial composition.
    
    print("\nAnalysis completed successfully!") # A final message indicating completion.

# This ensures that the `main()` function runs when the script is executed.
if __name__ == "__main__":
    main() # Call the main function to start the workflow.