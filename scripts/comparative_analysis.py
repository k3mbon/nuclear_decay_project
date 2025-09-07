# scripts/comparative_analysis.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import sys

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nuclear_decay_project.bateman_solver import bateman_solver
from nuclear_decay_project.simulation import simulate_decay_chain
from nuclear_decay_project.data_processing import load_and_preprocess_data, build_decay_chain_dict

def compare_methods():
    """Compare Monte Carlo vs Bateman equation solutions"""
    
    # Determine the correct path based on current working directory
    if os.path.basename(os.getcwd()) == 'scripts':
        data_path = "../data/decay_chain_extended.csv"
        results_path = "../results/"
    else:
        data_path = "data/decay_chain_extended.csv"
        results_path = "results/"
    
    # Load decay chain
    try:
        df = load_and_preprocess_data(data_path)
        chain_dict = build_decay_chain_dict(df)
    except FileNotFoundError:
        print(f"Error: Could not find decay chain data at {data_path}")
        print("Please ensure the data file exists and run from the correct directory.")
        return None
    
    # Parameters for comparison (use smaller time scale to avoid numerical issues)
    initial_conditions = {'U-238': 100000, 'Th-234': 0, 'U-234': 0}
    total_time = 1e16  # Reduced time scale
    time_step = 1e13   # Smaller time steps
    
    print(f"Comparison parameters:")
    print(f"- Initial U-238: {initial_conditions['U-238']:,} atoms")
    print(f"- Total time: {total_time:.1e} seconds")
    print(f"- Time step: {time_step:.1e} seconds")
    
    # Run Monte Carlo simulation
    print("\nRunning Monte Carlo simulation...")
    try:
        mc_results, mc_activity = simulate_decay_chain(
            chain_dict, 'U-238', initial_conditions['U-238'], total_time, time_step
        )
        print(f"Monte Carlo simulation completed with {len(mc_results)} time points")
    except Exception as e:
        print(f"Error in Monte Carlo simulation: {e}")
        return None
    
    # Solve Bateman equations
    print("Solving Bateman equations...")
    try:
        time_points = mc_results['Time'].values  # Use same time points as MC
        bateman_results = bateman_solver(chain_dict, initial_conditions, time_points)
        print("Bateman equations solved successfully")
    except Exception as e:
        print(f"Error in Bateman solver: {e}")
        return None
    
    # Create comparison DataFrame
    comparison_data = []
    isotopes = ['U-238', 'Th-234', 'U-234']  # Focus on main isotopes
    
    print("\nComparing results for isotopes:", isotopes)
    
    for isotope in isotopes:
        if isotope not in mc_results.columns or isotope not in bateman_results:
            print(f"Skipping {isotope}: not found in results")
            continue
            
        mc_values = mc_results[isotope].values
        bateman_values = bateman_results[isotope]
        
        # Ensure same length
        min_len = min(len(mc_values), len(bateman_values))
        mc_values = mc_values[:min_len]
        bateman_values = bateman_values[:min_len]
        
        # Calculate metrics with error handling
        try:
            # Avoid overflow by using relative differences for large numbers
            relative_diff = np.abs((mc_values - bateman_values) / np.maximum(mc_values, 1))
            mae = np.mean(relative_diff) * 100  # As percentage
            rmse = np.sqrt(np.mean(relative_diff**2)) * 100  # As percentage
            
            # Calculate correlation safely
            if np.std(mc_values) > 0 and np.std(bateman_values) > 0:
                correlation = np.corrcoef(mc_values, bateman_values)[0, 1]
            else:
                correlation = np.nan
                
            comparison_data.append({
                'Isotope': isotope,
                'Mean Relative Error (%)': mae,
                'RMS Relative Error (%)': rmse,
                'Correlation': correlation,
                'MC Final Count': mc_values[-1],
                'Bateman Final Count': bateman_values[-1]
            })
            
            print(f"{isotope}: MAE={mae:.2f}%, RMSE={rmse:.2f}%, Corr={correlation:.3f}")
            
        except Exception as e:
            print(f"Error calculating metrics for {isotope}: {e}")
            continue
    
    if not comparison_data:
        print("No valid comparisons could be made")
        return None
        
    comparison_df = pd.DataFrame(comparison_data)
    print("\nMethod Comparison Results:")
    print(comparison_df.to_string(index=False))
    
    # Plot comparison
    plt.figure(figsize=(15, 10))
    
    plot_isotopes = [item['Isotope'] for item in comparison_data]
    
    for i, isotope in enumerate(plot_isotopes):
        plt.subplot(2, 2, i+1)
        
        mc_values = mc_results[isotope].values
        bateman_values = bateman_results[isotope]
        time_vals = mc_results['Time'].values
        
        # Plot with error handling
        try:
            plt.plot(time_vals, mc_values, 'b-', label='Monte Carlo', alpha=0.7, linewidth=2)
            plt.plot(time_vals, bateman_values, 'r--', label='Bateman', alpha=0.7, linewidth=2)
            
            plt.xlabel('Time (s)')
            plt.ylabel('Number of Atoms')
            plt.title(f'{isotope} - Method Comparison')
            plt.yscale('log')
            plt.xscale('log')
            plt.legend()
            plt.grid(True, alpha=0.3)
            
        except Exception as e:
            print(f"Error plotting {isotope}: {e}")
            plt.text(0.5, 0.5, f'Error plotting {isotope}', 
                    transform=plt.gca().transAxes, ha='center', va='center')
    
    try:
        plt.tight_layout()
        output_file = os.path.join(results_path, "method_comparison.png")
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.show()
        print(f"\nComparison plots saved to: {output_file}")
    except Exception as e:
        print(f"Error saving plot: {e}")
        plt.show()
    
    # Save comparison results
    try:
        csv_file = os.path.join(results_path, "method_comparison.csv")
        comparison_df.to_csv(csv_file, index=False)
        print(f"Comparison results saved to: {csv_file}")
    except Exception as e:
        print(f"Error saving CSV: {e}")
    
    return comparison_df

if __name__ == "__main__":
    # Create results directory if it doesn't exist
    if os.path.basename(os.getcwd()) == 'scripts':
        results_dir = "../results/"
    else:
        results_dir = "results/"
    
    os.makedirs(results_dir, exist_ok=True)
    
    result = compare_methods()
    if result is not None:
        print("\nComparative analysis completed successfully!")
    else:
        print("Comparative analysis failed. Please check the error messages above.")