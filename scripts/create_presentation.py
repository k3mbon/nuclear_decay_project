# scripts/create_presentation.py
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

def create_thesis_presentation():
    """Create a PDF presentation of your research findings"""
    # Load your key results
    half_life_df = pd.read_csv("../results/half_life_analysis.csv")
    sensitivity_df = pd.read_csv("../results/sensitivity_analysis.csv")
    
    # Create PDF presentation
    with PdfPages('../results/thesis_presentation.pdf') as pdf:
        # Title slide
        fig, ax = plt.subplots(figsize=(10, 8))
        ax.text(0.5, 0.7, 'Computational Modeling of Nuclear Decay Chains\nUsing Monte Carlo Simulations and Machine Learning', 
               ha='center', va='center', fontsize=16, fontweight='bold')
        ax.text(0.5, 0.5, 'Master of Physics Thesis Defense', 
               ha='center', va='center', fontsize=14)
        ax.text(0.5, 0.3, 'Your Name\nUniversity Name\nDate', 
               ha='center', va='center', fontsize=12)
        ax.axis('off')
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
        
        # Introduction slide
        fig, ax = plt.subplots(figsize=(10, 8))
        ax.text(0.1, 0.8, 'Research Objectives:', fontsize=14, fontweight='bold')
        ax.text(0.1, 0.7, '1. Develop a Monte Carlo simulator for nuclear decay chains', fontsize=12)
        ax.text(0.1, 0.6, '2. Validate against analytical Bateman solutions', fontsize=12)
        ax.text(0.1, 0.5, '3. Apply machine learning to predict nuclear properties', fontsize=12)
        ax.text(0.1, 0.4, '4. Create an accessible computational tool for research and education', fontsize=12)
        ax.axis('off')
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
        
        # Methodology slide
        fig, ax = plt.subplots(figsize=(10, 8))
        ax.text(0.1, 0.8, 'Methodology:', fontsize=14, fontweight='bold')
        ax.text(0.1, 0.7, '- Python-based Monte Carlo simulation', fontsize=12)
        ax.text(0.1, 0.6, '- Bateman equation solver for validation', fontsize=12)
        ax.text(0.1, 0.5, '- Machine learning for parameter prediction', fontsize=12)
        ax.text(0.1, 0.4, '- Comprehensive statistical analysis', fontsize=12)
        ax.text(0.1, 0.3, '- Multiple validation approaches', fontsize=12)
        ax.axis('off')
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
        
        # Key results slide
        fig, ax = plt.subplots(figsize=(10, 8))
        ax.text(0.1, 0.8, 'Key Results:', fontsize=14, fontweight='bold')
        ax.text(0.1, 0.7, f'- Average prediction error: {half_life_df["Error (%)"].mean():.2f}%', fontsize=12)
        ax.text(0.1, 0.6, f'- Best prediction: {half_life_df["Error (%)"].min():.2f}% error', fontsize=12)
        ax.text(0.1, 0.5, f'- Optimal parameters: {sensitivity_df.loc[sensitivity_df["error_pct"].idxmin(), "n_atoms"]} atoms, '
                         f'{sensitivity_df.loc[sensitivity_df["error_pct"].idxmin(), "time_step"]:.1e} s time step', fontsize=12)
        ax.text(0.1, 0.4, '- Successful ML application for parameter prediction', fontsize=12)
        ax.text(0.1, 0.3, '- Comprehensive validation against known data', fontsize=12)
        ax.axis('off')
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
        
        # Add your most important plots
        for plot_file in ['half_life_comparison.png', 'sensitivity_analysis.png', 
                         'statistical_analysis.png', 'method_comparison.png']:
            try:
                img = plt.imread(f'../results/{plot_file}')
                fig, ax = plt.subplots(figsize=(10, 8))
                ax.imshow(img)
                ax.axis('off')
                ax.set_title(plot_file.replace('.png', '').replace('_', ' ').title(), fontsize=14)
                pdf.savefig(fig, bbox_inches='tight')
                plt.close()
            except FileNotFoundError:
                continue
        
        # Conclusion slide
        fig, ax = plt.subplots(figsize=(10, 8))
        ax.text(0.1, 0.8, 'Conclusions:', fontsize=14, fontweight='bold')
        ax.text(0.1, 0.7, '- Monte Carlo methods accurately simulate nuclear decay chains', fontsize=12)
        ax.text(0.1, 0.6, '- Machine learning can predict nuclear properties from simulation data', fontsize=12)
        ax.text(0.1, 0.5, '- The developed tools are valuable for research and education', fontsize=12)
        ax.text(0.1, 0.4, '- Computational approaches complement traditional analytical methods', fontsize=12)
        ax.axis('off')
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
        
        # Future work slide
        fig, ax = plt.subplots(figsize=(10, 8))
        ax.text(0.1, 0.8, 'Future Work:', fontsize=14, fontweight='bold')
        ax.text(0.1, 0.7, '- Extend to more complex decay networks', fontsize=12)
        ax.text(0.1, 0.6, '- Implement web-based interface for accessibility', fontsize=12)
        ax.text(0.1, 0.5, '- Apply to specific use cases (medical isotopes, waste management)', fontsize=12)
        ax.text(0.1, 0.4, '- Incorporate more advanced ML techniques', fontsize=12)
        ax.text(0.1, 0.3, '- Validate with experimental data from nuclear facilities', fontsize=12)
        ax.axis('off')
        pdf.savefig(fig, bbox_inches='tight')
        plt.close()
    
    print("Thesis presentation created: ../results/thesis_presentation.pdf")

if __name__ == "__main__":
    create_thesis_presentation()