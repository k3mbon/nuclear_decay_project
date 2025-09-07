# scripts/statistical_analysis.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import os
import sys

def perform_statistical_analysis():
    """Perform comprehensive statistical analysis of simulation results"""
    
    # Determine the correct path based on current working directory
    if os.path.basename(os.getcwd()) == 'scripts':
        # Running from scripts directory
        results_path = "../results/"
    else:
        # Running from root directory
        results_path = "results/"
    
    # Check if required files exist
    half_life_file = os.path.join(results_path, "half_life_analysis.csv")
    sensitivity_file = os.path.join(results_path, "sensitivity_analysis.csv")
    
    if not os.path.exists(half_life_file):
        print(f"Error: {half_life_file} not found.")
        print("Please run the half-life analysis first: python scripts/half_life_analysis.py")
        return None, None
    
    if not os.path.exists(sensitivity_file):
        print(f"Error: {sensitivity_file} not found.")
        print("Please run the sensitivity analysis first: python scripts/sensitivity_analysis.py")
        return None, None
    
    # Load all your results
    try:
        half_life_df = pd.read_csv(half_life_file)
        sensitivity_df = pd.read_csv(sensitivity_file)
    except Exception as e:
        print(f"Error loading data files: {e}")
        return None, None
    
    print("Statistical Analysis of Simulation Results")
    print("=" * 50)
    
    print(f"\nLoaded data:")
    print(f"- Half-life analysis: {len(half_life_df)} isotopes")
    print(f"- Sensitivity analysis: {len(sensitivity_df)} parameter combinations")
    
    # 1. Half-life accuracy analysis
    print("\n1. Half-Life Accuracy Analysis:")
    print(f"Average Error: {half_life_df['Error (%)'].mean():.2f}%")
    
    if len(half_life_df) > 1:
        print(f"Standard Deviation: {half_life_df['Error (%)'].std():.2f}%")
    else:
        print("Standard Deviation: N/A (only one data point)")
        
    print(f"Minimum Error: {half_life_df['Error (%)'].min():.2f}%")
    print(f"Maximum Error: {half_life_df['Error (%)'].max():.2f}%")
    
    # 2. Correlation analysis
    print("\n2. Correlation Analysis:")
    if len(half_life_df) > 1:
        # Check if there's correlation between known half-life and error
        correlation = half_life_df['Known Half-Life (s)'].corr(half_life_df['Error (%)'])
        print(f"Correlation between half-life and error: {correlation:.3f}")
    else:
        print("Correlation analysis requires more than one data point")
    
    # 3. Sensitivity analysis summary
    print("\n3. Sensitivity Analysis Summary:")
    for param in ['n_atoms', 'time_step']:
        grouped = sensitivity_df.groupby(param)['error_pct'].agg(['mean', 'std'])
        print(f"\n{param} effect on error:")
        for value, stats in grouped.iterrows():
            print(f"  {param}={value}: {stats['mean']:.2f}% ± {stats['std']:.2f}% error")
    
    # 4. Create comprehensive visualization
    plt.figure(figsize=(15, 10))
    
    # Half-life accuracy by isotope
    plt.subplot(2, 2, 1)
    plt.bar(half_life_df['Isotope'], half_life_df['Error (%)'])
    plt.xticks(rotation=45, ha='right')
    plt.ylabel('Error (%)')
    plt.title('Half-Life Prediction Error by Isotope')
    plt.grid(True, alpha=0.3)
    
    # Error distribution
    plt.subplot(2, 2, 2)
    if len(half_life_df) > 1:
        plt.hist(half_life_df['Error (%)'], bins=min(10, len(half_life_df)), alpha=0.7)
        plt.xlabel('Error (%)')
        plt.ylabel('Frequency')
        plt.title('Distribution of Prediction Errors')
    else:
        plt.bar(['U-238'], [half_life_df['Error (%)'].iloc[0]], alpha=0.7)
        plt.ylabel('Error (%)')
        plt.title('Prediction Error (Single Isotope)')
    plt.grid(True, alpha=0.3)
    
    # Sensitivity to number of atoms
    plt.subplot(2, 2, 3)
    for time_step in sensitivity_df['time_step'].unique():
        subset = sensitivity_df[sensitivity_df['time_step'] == time_step]
        plt.plot(subset['n_atoms'], subset['error_pct'], 'o-', 
                label=f'time_step={time_step:.1e}')
    plt.xscale('log')
    plt.xlabel('Number of Atoms')
    plt.ylabel('Error (%)')
    plt.title('Sensitivity to Number of Atoms')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Sensitivity to time step
    plt.subplot(2, 2, 4)
    for n_atoms in sensitivity_df['n_atoms'].unique():
        subset = sensitivity_df[sensitivity_df['n_atoms'] == n_atoms]
        plt.plot(subset['time_step'], subset['error_pct'], 'o-', 
                label=f'n_atoms={n_atoms}')
    plt.xscale('log')
    plt.xlabel('Time Step (s)')
    plt.ylabel('Error (%)')
    plt.title('Sensitivity to Time Step')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    output_file = os.path.join(results_path, "statistical_analysis.png")
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.show()
    
    print(f"\nStatistical analysis plots saved to: {output_file}")
    
    return half_life_df, sensitivity_df

if __name__ == "__main__":
    perform_statistical_analysis()