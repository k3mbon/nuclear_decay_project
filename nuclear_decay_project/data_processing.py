import numpy as np
import pandas as pd
from .simulation import simulate_decay_chain

def load_and_preprocess_data(csv_file):
    """
    Load and preprocess nuclear decay data from CSV file
    
    Parameters:
    csv_file: Path to CSV file
    
    Returns:
    df: Preprocessed DataFrame
    """
    df = pd.read_csv(csv_file)
    
    # Clean column names
    df.columns = [col.strip() for col in df.columns]
    
    # Ensure correct data types
    numeric_cols = ['Half-life (s)', 'Branching Ratio', 'Decay Constant (1/s)']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Handle stable isotopes
    df['Decay Constant (1/s)'] = df['Decay Constant (1/s)'].fillna(0)
    df['Branching Ratio'] = df['Branching Ratio'].fillna(1.0)
    
    # Clean isotope names
    df['Parent Isotope'] = df['Parent Isotope'].astype(str).str.strip()
    df['Daughter Isotope'] = df['Daughter Isotope'].astype(str).str.strip()
    
    return df

def build_decay_chain_dict(df):
    """
    Build a dictionary representing the decay chain from DataFrame
    
    Parameters:
    df: DataFrame with decay chain data
    
    Returns:
    chain_dict: Dictionary representing the decay chain
    """
    chain_dict = {}
    
    for _, row in df.iterrows():
        parent = row['Parent Isotope']
        daughter = row['Daughter Isotope']
        
        if parent not in chain_dict:
            chain_dict[parent] = {
                'half_life': row['Half-life (s)'],
                'decay_constant': row['Decay Constant (1/s)'],
                'decay_mode': row['Decay Mode'],
                'daughters': {}  # daughter: branching_ratio
            }
        
        # Add daughter information
        chain_dict[parent]['daughters'][daughter] = row['Branching Ratio']
    
    return chain_dict

def generate_synthetic_dataset(chain_dict, n_simulations=1000, output_file="synthetic_decay_data.csv"):
    """
    Generate a large synthetic dataset for ML training
    
    Parameters:
    chain_dict: Dictionary representing the decay chain
    n_simulations: Number of simulations to run
    output_file: Path to output CSV file
    
    Returns:
    synthetic_df: DataFrame with synthetic data
    """
    all_data = []
    
    for i in range(n_simulations):
        # Vary parameters
        n_atoms = np.random.randint(50000, 200000)
        total_time = 10**np.random.uniform(16, 19)  # 10^16 to 10^19 seconds
        time_step = total_time / np.random.randint(500, 2000)
        
        # Vary decay constants slightly (within 10% of actual values)
        varied_chain = chain_dict.copy()
        for iso, data in varied_chain.items():
            if data['decay_constant'] > 0:  # Skip stable isotopes
                variation = np.random.uniform(0.9, 1.1)
                varied_chain[iso]['decay_constant'] = data['decay_constant'] * variation
        
        # Run simulation
        results_df, _ = simulate_decay_chain(varied_chain, 'U-238', n_atoms, total_time, time_step)
        
        # Extract features (normalized final amounts)
        features = {}
        for iso in results_df.columns:
            if iso != 'Time':
                features[iso] = results_df[iso].iloc[-1] / n_atoms
        
        # Add parameters to features
        features['n_atoms'] = n_atoms
        features['total_time'] = total_time
        features['time_step'] = time_step
        
        all_data.append(features)
        
        if (i+1) % 100 == 0:
            print(f"Generated {i+1}/{n_simulations} simulations")
    
    # Create DataFrame and save
    synthetic_df = pd.DataFrame(all_data)
    synthetic_df.to_csv(output_file, index=False)
    print(f"Synthetic dataset saved to {output_file}")
    
    return synthetic_df