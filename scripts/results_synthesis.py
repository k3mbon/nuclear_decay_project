# scripts/results_synthesis.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import os
import sys

def create_results_summary():
    """Create a comprehensive summary of all research results"""
    
    # Determine the correct path based on current working directory
    if os.path.basename(os.getcwd()) == 'scripts':
        results_path = "../results/"
    else:
        results_path = "results/"
    
    print("Nuclear Decay Research Results Synthesis")
    print("=" * 50)
    print(f"Looking for results in: {os.path.abspath(results_path)}")
    
    # Check for required files and load what's available
    required_files = {
        'half_life_analysis.csv': None,
        'sensitivity_analysis.csv': None,
        'method_comparison.csv': None,
        'uncertainty_analysis.csv': None
    }
    
    for filename in required_files.keys():
        filepath = os.path.join(results_path, filename)
        if os.path.exists(filepath):
            try:
                required_files[filename] = pd.read_csv(filepath)
                print(f"[OK] Loaded {filename}")
            except Exception as e:
                print(f"[ERROR] Error loading {filename}: {e}")
        else:
            print(f"⚠️  {filename} not found")
    
    # Check if we have enough data to proceed
    if required_files['half_life_analysis.csv'] is None:
        print("\n[ERROR] Cannot proceed without half-life analysis results.")
        print("Please run: python scripts/half_life_analysis.py")
        return None
    
    half_life_df = required_files['half_life_analysis.csv']
    sensitivity_df = required_files['sensitivity_analysis.csv']
    comparison_df = required_files['method_comparison.csv']
    uncertainty_df = required_files['uncertainty_analysis.csv']
    
    # Create a comprehensive summary
    summary_data = {
        'Analysis Date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'Total Isotopes Analyzed': len(half_life_df),
        'Average Half-Life Error': f"{half_life_df['Error (%)'].mean():.2f}%",
        'Best Prediction': f"{half_life_df['Isotope'].iloc[half_life_df['Error (%)'].argmin()]} "
                          f"({half_life_df['Error (%)'].min():.2f}% error)",
        'Worst Prediction': f"{half_life_df['Isotope'].iloc[half_life_df['Error (%)'].argmax()]} "
                           f"({half_life_df['Error (%)'].max():.2f}% error)",
    }
    
    # Add sensitivity analysis data if available
    if sensitivity_df is not None:
        best_params = sensitivity_df.loc[sensitivity_df['error_pct'].idxmin()]
        summary_data.update({
            'Optimal Number of Atoms': f"{best_params['n_atoms']:,}",
            'Optimal Time Step': f"{best_params['time_step']:.1e} s",
            'Minimum Achievable Error': f"{sensitivity_df['error_pct'].min():.2f}%"
        })
    
    # Add comparison data if available
    if comparison_df is not None:
        summary_data['Method Comparison Available'] = f"{len(comparison_df)} isotopes compared"
    
    # Add uncertainty data if available
    if uncertainty_df is not None:
        summary_data['Uncertainty Analysis'] = f"{len(uncertainty_df)} isotopes analyzed"
    
    # Create summary DataFrame
    summary_df = pd.DataFrame(list(summary_data.items()), columns=['Metric', 'Value'])
    
    # Save summary
    summary_file = os.path.join(results_path, 'research_summary.csv')
    summary_df.to_csv(summary_file, index=False)
    print(f"\n[FILE] Research summary saved to: {summary_file}")
    
    # Create a visual summary dashboard
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Half-life accuracy by isotope
    if len(half_life_df) > 1:
        axes[0, 0].bar(half_life_df['Isotope'], half_life_df['Error (%)'])
        axes[0, 0].set_xticklabels(half_life_df['Isotope'], rotation=45, ha='right')
    else:
        # Single isotope case
        axes[0, 0].bar([half_life_df['Isotope'].iloc[0]], [half_life_df['Error (%)'].iloc[0]])
    
    axes[0, 0].set_ylabel('Error (%)')
    axes[0, 0].set_title('Half-Life Prediction Accuracy')
    axes[0, 0].grid(True, alpha=0.3)
    
    # Sensitivity analysis (if available)
    if sensitivity_df is not None:
        for n_atoms in sensitivity_df['n_atoms'].unique():
            subset = sensitivity_df[sensitivity_df['n_atoms'] == n_atoms]
            axes[0, 1].plot(subset['time_step'], subset['error_pct'], 'o-', label=f'n_atoms={n_atoms:,}')
        axes[0, 1].set_xscale('log')
        axes[0, 1].set_xlabel('Time Step (s)')
        axes[0, 1].set_ylabel('Error (%)')
        axes[0, 1].set_title('Parameter Sensitivity Analysis')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)
    else:
        axes[0, 1].text(0.5, 0.5, 'Sensitivity Analysis\nData Not Available\n\nRun: python sensitivity_analysis.py', 
                       ha='center', va='center', transform=axes[0, 1].transAxes)
        axes[0, 1].set_title('Parameter Sensitivity Analysis')
    
    # Error distribution
    if len(half_life_df) > 1:
        axes[1, 0].hist(half_life_df['Error (%)'], bins=min(10, len(half_life_df)), alpha=0.7, edgecolor='black')
        axes[1, 0].axvline(half_life_df['Error (%)'].mean(), color='red', linestyle='--', 
                          label=f'Mean: {half_life_df["Error (%)"].mean():.2f}%')
        axes[1, 0].legend()
    else:
        # Single data point
        axes[1, 0].bar(['Error'], [half_life_df['Error (%)'].iloc[0]], alpha=0.7, edgecolor='black')
        axes[1, 0].text(0, half_life_df['Error (%)'].iloc[0] + 0.1, 
                       f'{half_life_df["Error (%)"].iloc[0]:.2f}%', ha='center')
    
    axes[1, 0].set_xlabel('Error (%)')
    axes[1, 0].set_ylabel('Frequency')
    axes[1, 0].set_title('Error Distribution')
    axes[1, 0].grid(True, alpha=0.3)
    
    # Method comparison or uncertainty analysis
    if comparison_df is not None and len(comparison_df) > 0:
        # Use correlation data if available
        if 'Correlation' in comparison_df.columns:
            valid_corr = comparison_df.dropna(subset=['Correlation'])
            if len(valid_corr) > 0:
                axes[1, 1].bar(valid_corr['Isotope'], valid_corr['Correlation'])
                axes[1, 1].set_xticklabels(valid_corr['Isotope'], rotation=45, ha='right')
                axes[1, 1].set_ylabel('Correlation Coefficient')
                axes[1, 1].set_title('Monte Carlo vs Bateman Correlation')
            else:
                axes[1, 1].text(0.5, 0.5, 'Method Comparison\nCorrelation Data Invalid', 
                               ha='center', va='center', transform=axes[1, 1].transAxes)
        else:
            axes[1, 1].text(0.5, 0.5, 'Method Comparison\nData Available\nBut No Correlation Column', 
                           ha='center', va='center', transform=axes[1, 1].transAxes)
        axes[1, 1].grid(True, alpha=0.3)
    elif uncertainty_df is not None:
        # Show uncertainty data instead
        if len(uncertainty_df) <= 10:  # Only show if manageable number
            axes[1, 1].bar(uncertainty_df['Isotope'], uncertainty_df['Relative_Uncertainty_Percent'])
            axes[1, 1].set_xticklabels(uncertainty_df['Isotope'], rotation=45, ha='right')
            axes[1, 1].set_ylabel('Relative Uncertainty (%)')
            axes[1, 1].set_title('Statistical Uncertainty by Isotope')
        else:
            # Too many isotopes, show histogram
            axes[1, 1].hist(uncertainty_df['Relative_Uncertainty_Percent'], bins=20, alpha=0.7)
            axes[1, 1].set_xlabel('Relative Uncertainty (%)')
            axes[1, 1].set_ylabel('Frequency')
            axes[1, 1].set_title('Uncertainty Distribution')
        axes[1, 1].grid(True, alpha=0.3)
    else:
        axes[1, 1].text(0.5, 0.5, 'Additional Analysis\nData Not Available\n\nRun comparison or\nuncertainty analysis', 
                       ha='center', va='center', transform=axes[1, 1].transAxes)
        axes[1, 1].set_title('Additional Analysis')
    
    plt.tight_layout()
    dashboard_file = os.path.join(results_path, 'research_dashboard.png')
    plt.savefig(dashboard_file, dpi=300, bbox_inches='tight')
    plt.show()
    print(f"[CHART] Research dashboard saved to: {dashboard_file}")
    
    print("Research Summary:")
    print("=" * 50)
    for metric, value in summary_data.items():
        print(f"{metric}: {value}")
    
    return summary_df

if __name__ == "__main__":
    print("[RESEARCH] Nuclear Decay Research Results Synthesis")
    print("="*50)
    
    try:
        create_results_summary()
        print("\n[SUCCESS] Results synthesis completed successfully!")
    except Exception as e:
        print(f"\n[ERROR] Error during results synthesis: {e}")
        import traceback
        traceback.print_exc()