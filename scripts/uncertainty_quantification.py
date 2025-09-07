# scripts/uncertainty_quantification.py
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
import sys

# Add the parent directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def quantify_uncertainty():
    """Quantify uncertainty in simulation results"""
    # Load simulation results
    try:
        results_df = pd.read_csv("../data/simulation_results.csv")
    except FileNotFoundError:
        print("Error: Simulation results not found. Please run the main workflow first.")
        return None
    
    print(f"Loaded simulation results with {len(results_df)} time points")
    
    # Calculate statistical uncertainty (Poisson statistics)
    # Uncertainty in atom count is sqrt(N)
    isotopes = [col for col in results_df.columns if col != 'Time']
    
    print(f"Analyzing uncertainty for isotopes: {isotopes}")
    
    # Choose isotopes to plot (max 6 for visibility)
    isotopes_to_plot = isotopes[:6] if len(isotopes) > 6 else isotopes
    
    plt.figure(figsize=(15, 10))
    
    for i, isotope in enumerate(isotopes_to_plot):
        counts = results_df[isotope].values
        # Avoid sqrt(0) and ensure we have positive counts
        counts_safe = np.maximum(counts, 1)
        uncertainty = np.sqrt(counts_safe)
        
        plt.subplot(2, 3, i+1)
        plt.plot(results_df['Time'], counts, 'b-', label='Count', linewidth=2)
        plt.fill_between(results_df['Time'], 
                        np.maximum(counts - uncertainty, 0), 
                        counts + uncertainty, 
                        alpha=0.3, label='±1σ Uncertainty', color='lightblue')
        plt.xlabel('Time (s)')
        plt.ylabel('Number of Atoms')
        plt.title(f'{isotope} with Statistical Uncertainty')
        plt.yscale('log')
        plt.xscale('log')
        plt.legend()
        plt.grid(True, which="both", ls="--", alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('../results/uncertainty_quantification.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Calculate relative uncertainties
    rel_uncertainties = {}
    for isotope in isotopes:
        counts = results_df[isotope].values
        # Only calculate for non-zero counts
        non_zero_counts = counts[counts > 0]
        if len(non_zero_counts) > 0:
            uncertainty = np.sqrt(non_zero_counts)
            rel_uncertainty = np.mean(uncertainty / non_zero_counts) * 100
            rel_uncertainties[isotope] = rel_uncertainty
        else:
            rel_uncertainties[isotope] = 0.0
    
    print("\nAverage Relative Uncertainties (where counts > 0):")
    for isotope, uncertainty in rel_uncertainties.items():
        print(f"{isotope}: {uncertainty:.2f}%")
    
    # Save results
    uncertainty_df = pd.DataFrame([
        {'Isotope': isotope, 'Relative_Uncertainty_Percent': uncertainty}
        for isotope, uncertainty in rel_uncertainties.items()
    ])
    uncertainty_df.to_csv('../results/uncertainty_analysis.csv', index=False)
    print("\nUncertainty analysis saved to ../results/uncertainty_analysis.csv")
    
    return rel_uncertainties

if __name__ == "__main__":
    # Create results directory if it doesn't exist
    os.makedirs('../results', exist_ok=True)
    
    quantify_uncertainty()