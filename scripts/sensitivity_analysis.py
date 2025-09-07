# scripts/sensitivity_analysis.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import sys

# Add the parent directory to the path so we can import nuclear_decay_ml
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Now import the modules
from nuclear_decay_project.data_processing import load_and_preprocess_data, build_decay_chain_dict
from nuclear_decay_project.simulation import simulate_decay_chain

def run_sensitivity_analysis():
    """Test how simulation results vary with different parameters"""
    # Load decay chain data
    df = load_and_preprocess_data("../data/decay_chain_extended.csv")
    chain_dict = build_decay_chain_dict(df)
    
    # Test different parameters
    n_atoms_options = [1000, 10000, 100000]
    time_step_options = [1e14, 1e15, 1e16]  # seconds
    results = []
    
    for n_atoms in n_atoms_options:
        for time_step in time_step_options:
            print(f"Testing: n_atoms={n_atoms}, time_step={time_step}")
            
            # Run simulation
            results_df, activity_df = simulate_decay_chain(
                chain_dict, 'U-238', n_atoms, 1e18, time_step
            )
            
            # Calculate half-life for U-238 (simple method)
            counts = results_df['U-238'].values
            time_values = results_df['Time'].values
            
            # Find when count drops to half
            half_count = counts[0] / 2
            half_time_idx = np.where(counts <= half_count)[0]
            
            if len(half_time_idx) > 0:
                half_time = time_values[half_time_idx[0]]
                known_half_life = 4.468e17
                error_pct = abs(half_time - known_half_life) / known_half_life * 100
                
                results.append({
                    'n_atoms': n_atoms,
                    'time_step': time_step,
                    'half_life': half_time,
                    'error_pct': error_pct
                })
    
    # Create results DataFrame
    results_df = pd.DataFrame(results)
    
    # Plot results
    plt.figure(figsize=(12, 5))
    
    plt.subplot(1, 2, 1)
    for n_atoms in n_atoms_options:
        subset = results_df[results_df['n_atoms'] == n_atoms]
        plt.plot(subset['time_step'], subset['error_pct'], 'o-', label=f'n_atoms={n_atoms}')
    plt.xscale('log')
    plt.xlabel('Time Step (s)')
    plt.ylabel('Error (%)')
    plt.title('Effect of Time Step on Accuracy')
    plt.legend()
    plt.grid(True)
    
    plt.subplot(1, 2, 2)
    for time_step in time_step_options:
        subset = results_df[results_df['time_step'] == time_step]
        plt.plot(subset['n_atoms'], subset['error_pct'], 'o-', label=f'time_step={time_step:.1e}')
    plt.xscale('log')
    plt.xlabel('Number of Atoms')
    plt.ylabel('Error (%)')
    plt.title('Effect of Number of Atoms on Accuracy')
    plt.legend()
    plt.grid(True)
    
    plt.tight_layout()
    plt.savefig('../results/sensitivity_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return results_df

if __name__ == "__main__":
    # Create results directory if it doesn't exist
    os.makedirs('../results', exist_ok=True)
    
    results = run_sensitivity_analysis()
    results.to_csv('../results/sensitivity_analysis.csv', index=False)