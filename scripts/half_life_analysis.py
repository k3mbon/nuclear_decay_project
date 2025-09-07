import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import os
import sys
import glob

# Add the package to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def find_simulation_files():
    """Find simulation files in various possible locations"""
    
    # Determine the correct base path based on current working directory
    if os.path.basename(os.getcwd()) == 'scripts':
        base_path = ".."
    else:
        base_path = "."
    
    possible_locations = [
        os.path.join(base_path, "data", "simulation_results.csv"),
        os.path.join(base_path, "simulation_results.csv"),
        "simulation_results.csv",
        os.path.join(base_path, "data", "activity_results.csv"),
        os.path.join(base_path, "activity_results.csv"),
        "activity_results.csv"
    ]
    
    simulation_files = {}
    
    print(f"Current working directory: {os.getcwd()}")
    print(f"Base path for search: {base_path}")
    
    for location in possible_locations:
        abs_path = os.path.abspath(location)
        print(f"Checking: {abs_path}")
        if os.path.exists(location):
            print(f"  Found: {location}")
            if "simulation_results" in location:
                simulation_files["simulation"] = location
            elif "activity_results" in location:
                simulation_files["activity"] = location
    
    return simulation_files

def exponential_decay(t, N0, lambda_val):
    """Exponential decay function for curve fitting"""
    return N0 * np.exp(-lambda_val * t)

def calculate_half_life(lambda_val):
    """Calculate half-life from decay constant"""
    return np.log(2) / lambda_val

def analyze_half_lives():
    """Analyze half-lives from simulation results"""
    print("Loading simulation results...")
    
    # Find simulation files
    simulation_files = find_simulation_files()
    
    if "simulation" not in simulation_files:
        print("Error: Simulation results not found. Please run the main workflow first.")
        return None
    
    # Load simulation results
    results_df = pd.read_csv(simulation_files["simulation"])
    print(f"[OK] Loaded simulation results from: {simulation_files['simulation']}")
    
    # Create results directory if it doesn't exist
    base_path = ".." if os.path.basename(os.getcwd()) == 'scripts' else "."
    results_dir = os.path.join(base_path, "results")
    os.makedirs(results_dir, exist_ok=True)
    
    # Load simulation results
    results_df = pd.read_csv(simulation_files["simulation"])
    print(f"Loaded simulation results from: {simulation_files['simulation']}")
    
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
    
    # Isotopes to analyze (excluding Time column)
    isotopes = [col for col in results_df.columns if col != 'Time']
    
    # Time values
    time_values = results_df['Time'].values
    
    # Results storage
    analysis_results = []
    
    # Create figure for plotting
    plt.figure(figsize=(15, 10))
    
    # Analyze each isotope
    plot_index = 1
    for isotope in isotopes:
        if isotope not in known_half_lives:
            continue
            
        print(f"Analyzing {isotope}...")
        
        # Get counts for this isotope
        counts = results_df[isotope].values
        initial_count = counts[0]
        
        # Skip if initial count is zero or doesn't change
        if initial_count <= 0 or np.all(counts == counts[0]):
            print(f"  Skipping {isotope}: no decay observed")
            continue
        
        # Fit exponential decay curve
        try:
            # Initial guess: N0 = initial count, lambda = ln(2)/known_half_life
            initial_guess = [initial_count, np.log(2) / known_half_lives[isotope]]
            
            # Fit the curve
            params, covariance = curve_fit(
                exponential_decay, 
                time_values, 
                counts, 
                p0=initial_guess,
                maxfev=10000
            )
            
            # Extract parameters
            N0_fit, lambda_fit = params
            half_life_fit = calculate_half_life(lambda_fit)
            
            # Calculate R-squared
            counts_array = np.array(counts)
            residuals = counts_array - exponential_decay(time_values, *params)
            ss_res = np.sum(residuals**2)
            ss_tot = np.sum((counts_array - np.mean(counts_array))**2)
            r_squared = 1 - (ss_res / ss_tot)
            
            # Store results
            analysis_results.append({
                'Isotope': isotope,
                'Known Half-Life (s)': known_half_lives[isotope],
                'Fitted Half-Life (s)': half_life_fit,
                'Decay Constant (1/s)': lambda_fit,
                'R-squared': r_squared,
                'Error (%)': abs(half_life_fit - known_half_lives[isotope]) / known_half_lives[isotope] * 100
            })
            
            print(f"  Known half-life: {known_half_lives[isotope]:.2e} s")
            print(f"  Fitted half-life: {half_life_fit:.2e} s")
            print(f"  Error: {analysis_results[-1]['Error (%)']:.2f}%")
            print(f"  R-squared: {r_squared:.4f}")
            
            # Plot the results
            plt.subplot(3, 3, plot_index)
            plt.plot(time_values, counts, 'b-', label='Simulation Data', alpha=0.7)
            plt.plot(time_values, exponential_decay(time_values, *params), 'r--', 
                    label=f'Fit: T½={half_life_fit:.2e}s\nR²={r_squared:.3f}')
            plt.xlabel('Time (s)')
            plt.ylabel('Number of Atoms')
            plt.title(f'{isotope} Decay')
            plt.yscale('log')
            plt.legend()
            plt.grid(True, which="both", ls="--", alpha=0.3)
            
            plot_index += 1
            
        except Exception as e:
            print(f"  Error fitting {isotope}: {str(e)}")
            continue
    
    # Create results DataFrame
    results_df = pd.DataFrame(analysis_results)
    
    # Create results directory if it doesn't exist
    os.makedirs('../results', exist_ok=True)
    
    # Save results
    results_file = os.path.join(results_dir, "half_life_analysis.csv")
    results_df.to_csv(results_file, index=False)
    print(f"\nAnalysis results saved to {results_file}")
    
    # Plot comparison of known vs fitted half-lives
    plt.tight_layout()
    fitting_plot = os.path.join(results_dir, "half_life_fitting.png")
    plt.savefig(fitting_plot, dpi=300, bbox_inches='tight')
    plt.show()
    
    # Create a separate plot for comparison
    if not results_df.empty:
        plt.figure(figsize=(10, 6))
        plt.loglog(results_df['Known Half-Life (s)'], 
                  results_df['Fitted Half-Life (s)'], 'o', markersize=8)
        min_val = min(min(results_df['Known Half-Life (s)']), min(results_df['Fitted Half-Life (s)']))
        max_val = max(max(results_df['Known Half-Life (s)']), max(results_df['Fitted Half-Life (s)']))
        plt.loglog([min_val, max_val], [min_val, max_val], 'r--', label='Perfect agreement')
        
        # Add labels for each point
        for i, row in results_df.iterrows():
            plt.annotate(row['Isotope'], 
                        (row['Known Half-Life (s)'], row['Fitted Half-Life (s)']),
                        xytext=(5, 5), textcoords='offset points')
        
        plt.xlabel('Known Half-Life (s)')
        plt.ylabel('Fitted Half-Life (s)')
        plt.title('Comparison of Known vs Fitted Half-Lives')
        plt.grid(True, which="both", ls="--", alpha=0.3)
        plt.legend()
        comparison_plot = os.path.join(results_dir, "half_life_comparison.png")
        plt.savefig(comparison_plot, dpi=300, bbox_inches='tight')
        plt.show()
    
    # Print summary
    print("\nHalf-Life Analysis Summary:")
    print("=" * 50)
    if not results_df.empty:
        print(results_df.to_string(index=False))
        
        avg_error = results_df['Error (%)'].mean()
        max_error = results_df['Error (%)'].max()
        min_error = results_df['Error (%)'].min()
        
        print(f"\nAverage Error: {avg_error:.2f}%")
        print(f"Maximum Error: {max_error:.2f}%")
        print(f"Minimum Error: {min_error:.2f}%")
        
        # Check if errors are within acceptable range (< 10%)
        if avg_error < 10:
            print("\n[EXCELLENT] Simulation accuracy is excellent (average error < 10%)")
        elif avg_error < 20:
            print("\n[GOOD] Simulation accuracy is good (average error < 20%)")
        else:
            print("\n[WARNING] Simulation accuracy needs improvement (average error > 20%)")
    else:
        print("No isotopes were successfully analyzed.")
    
    return results_df

def plot_activity_half_lives():
    """Plot activity curves and highlight half-lives"""
    print("\nPlotting activity curves with half-lives...")
    
    # Find activity files
    simulation_files = find_simulation_files()
    
    if "activity" not in simulation_files:
        print("Error: Activity results not found.")
        return
    
    # Load activity results
    activity_df = pd.read_csv(simulation_files["activity"])
    print(f"[OK] Loaded activity results from: {simulation_files['activity']}")
    
    # Create results directory if it doesn't exist
    base_path = ".." if os.path.basename(os.getcwd()) == 'scripts' else "."
    results_dir = os.path.join(base_path, "results")
    os.makedirs(results_dir, exist_ok=True)
    
    # Known half-lives (in seconds)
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
    
    # Time values
    time_values = activity_df['Time'].values
    
    # Create figure
    plt.figure(figsize=(15, 10))
    
    # Plot each isotope
    isotopes = [col for col in activity_df.columns if col != 'Time' and col in known_half_lives]
    
    plot_index = 1
    for isotope in isotopes:
        activity = activity_df[isotope].values
        
        # Skip if no activity
        if np.max(np.array(activity)) <= 0:
            continue
        
        plt.subplot(3, 3, plot_index)
        plt.plot(time_values, activity, 'b-', label='Activity', alpha=0.7)
        
        # Mark the known half-life
        half_life = known_half_lives[isotope]
        plt.axvline(x=half_life, color='r', linestyle='--', 
                   label=f'Known T½ = {half_life:.2e}s')
        
        plt.xlabel('Time (s)')
        plt.ylabel('Activity (Bq)')
        plt.title(f'{isotope} Activity')
        plt.yscale('log')
        plt.xscale('log')
        plt.legend()
        plt.grid(True, which="both", ls="--", alpha=0.3)
        
        plot_index += 1
    
    plt.tight_layout()
    activity_plot = os.path.join(results_dir, "activity_with_half_lives.png")
    plt.savefig(activity_plot, dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == "__main__":
    # Run half-life analysis
    results = analyze_half_lives()
    
    # Plot activity curves with half-lives
    plot_activity_half_lives()
    
    print("\nHalf-life analysis completed!")