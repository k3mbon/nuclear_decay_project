import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from .bateman_solver import bateman_solver
from .simulation import simulate_decay_chain

def validate_simulation(chain_dict, initial_conditions, total_time, time_step):
    """
    Validate Monte Carlo simulation against Bateman equations
    
    Parameters:
    chain_dict: Dictionary representing the decay chain
    initial_conditions: Dictionary of initial amounts
    total_time: Total simulation time in seconds
    time_step: Time step for simulation in seconds
    
    Returns:
    validation_df: DataFrame with validation results
    """
    # Run Monte Carlo simulation
    print("Running Monte Carlo simulation...")
    mc_results, _ = simulate_decay_chain(chain_dict, list(initial_conditions.keys())[0], 
                                       list(initial_conditions.values())[0], total_time, time_step)
    
    # Run Bateman solver
    print("Solving Bateman equations...")
    time_points = np.arange(0, total_time + time_step, time_step)
    bateman_results = bateman_solver(chain_dict, initial_conditions, time_points)
    
    # Compare results
    isotopes_to_compare = list(initial_conditions.keys())
    
    # Create figure
    plt.figure(figsize=(12, 8))
    
    validation_data = []
    
    for i, isotope in enumerate(isotopes_to_compare):
        plt.subplot(2, 2, i+1)
        
        # Monte Carlo results
        mc_values = mc_results[isotope].values
        mc_time = mc_results['Time'].values
        
        # Bateman results (interpolated to match MC time points)
        bateman_values = np.interp(mc_time, time_points, bateman_results[isotope])
        
        # Plot both
        plt.plot(mc_time, mc_values, 'b-', label='Monte Carlo', alpha=0.7)
        plt.plot(mc_time, bateman_values, 'r--', label='Bateman', alpha=0.7)
        
        # Calculate and display error
        error = np.mean(np.abs(mc_values - bateman_values) / (bateman_values + 1e-10)) * 100
        plt.title(f'{isotope} (Avg Error: {error:.2f}%)')
        plt.xlabel('Time (seconds)')
        plt.ylabel('Number of Atoms')
        plt.yscale('log')
        plt.legend()
        plt.grid(True)
        
        # Store validation data
        validation_data.append({
            'isotope': isotope,
            'avg_error_percent': error,
            'max_error': np.max(np.abs(mc_values - bateman_values)),
            'rmse': np.sqrt(np.mean((mc_values - bateman_values)**2))
        })
    
    plt.tight_layout()
    plt.savefig('validation_results.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Create validation DataFrame
    validation_df = pd.DataFrame(validation_data)
    
    print("Validation completed! Results saved to validation_results.png")
    
    return validation_df