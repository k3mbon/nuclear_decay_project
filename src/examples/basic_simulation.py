#!/usr/bin/env python3
"""
Basic example of nuclear decay simulation
"""

import sys
import os
import numpy as np
import matplotlib.pyplot as plt

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from nuclear_decay_project.data_processing import load_and_preprocess_data, build_decay_chain_dict
from nuclear_decay_project.simulation import simulate_decay_chain

def main():
    # Load data
    data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'decay_chain_extended.csv')
    df = load_and_preprocess_data(data_path)
    chain_dict = build_decay_chain_dict(df)
    
    # Run simulation
    print("Running simulation...")
    results_df, activity_df = simulate_decay_chain(
        chain_dict, 'U-238', 100000, 1e18, 1e15
    )
    
    # Plot results
    isotopes_to_plot = ['U-238', 'Th-234', 'U-234', 'Th-230', 'Ra-226', 'Pb-206']
    
    plt.figure(figsize=(12, 6))
    
    # Plot number of atoms
    plt.subplot(1, 2, 1)
    for isotope in isotopes_to_plot:
        if isotope in results_df.columns:
            plt.plot(results_df['Time'], results_df[isotope], label=isotope)
    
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
            plt.plot(activity_df['Time'], activity_df[isotope], label=isotope)
    
    plt.yscale('log')
    plt.xlabel('Time (seconds)')
    plt.ylabel('Activity (Bq)')
    plt.title('Activity of Isotopes')
    plt.legend()
    plt.grid(True)
    
    plt.tight_layout()
    plt.savefig('basic_simulation.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("Simulation completed! Results saved to basic_simulation.png")

if __name__ == "__main__":
    main()