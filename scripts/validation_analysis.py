# validation_analysis.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import sys

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def validate_against_known_data():
    # Load your simulation results
    results_df = pd.read_csv("../data/simulation_results.csv")
    
    # Known half-lives (in seconds) for validation
    known_half_lives = {
        'U-238': 4.468e17,
        'Th-234': 24.10,
        'U-234': 7.75e12,
        'Th-230': 2.38e12,
        'Ra-226': 5.05e10,
        'Rn-222': 3.30e5,
        'Pb-210': 7.04e8,
        'Po-210': 1.19e7
    }
    
    # Calculate apparent half-lives from your simulation
    simulated_half_lives = {}
    for isotope in known_half_lives.keys():
        if isotope in results_df.columns:
            # Find time when count drops to half of initial
            initial_count = results_df[isotope].iloc[0]
            half_count = initial_count / 2
            
            # Find where it crosses the half-count
            cross_index = np.where(results_df[isotope] <= half_count)[0]
            if len(cross_index) > 0:
                half_time = results_df['Time'].iloc[cross_index[0]]
                simulated_half_lives[isotope] = half_time
    
    # Compare known vs simulated
    comparison_data = []
    for isotope, known_hl in known_half_lives.items():
        if isotope in simulated_half_lives:
            sim_hl = simulated_half_lives[isotope]
            error_pct = abs(sim_hl - known_hl) / known_hl * 100
            comparison_data.append({
                'Isotope': isotope,
                'Known Half-Life (s)': known_hl,
                'Simulated Half-Life (s)': sim_hl,
                'Error (%)': error_pct
            })
    
    # Create comparison DataFrame
    comparison_df = pd.DataFrame(comparison_data)
    print("Half-Life Validation Results:")
    print(comparison_df.to_string(index=False))
    
    # Plot comparison
    plt.figure(figsize=(10, 6))
    plt.loglog(comparison_df['Known Half-Life (s)'], 
               comparison_df['Simulated Half-Life (s)'], 'o')
    plt.loglog([1e0, 1e18], [1e0, 1e18], 'r--')  # Perfect agreement line
    plt.xlabel('Known Half-Life (s)')
    plt.ylabel('Simulated Half-Life (s)')
    plt.title('Validation of Simulated Half-Lives')
    plt.grid(True, which="both", ls="--")
    plt.savefig('../results/half_life_validation.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return comparison_df

if __name__ == "__main__":
    validate_against_known_data()