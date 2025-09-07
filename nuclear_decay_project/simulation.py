import numpy as np
import pandas as pd

def simulate_decay_chain(chain_dict, start_isotope, n_atoms, total_time, time_step):
    """
    Simulate nuclear decay using Monte Carlo method
    
    Parameters:
    chain_dict: Dictionary representing the decay chain
    start_isotope: Starting isotope
    n_atoms: Initial number of atoms
    total_time: Total simulation time in seconds
    time_step: Time step for simulation in seconds
    
    Returns:
    results_df: DataFrame with isotope counts over time
    activity_df: DataFrame with activity of isotopes over time
    """
    # Get all isotopes in the chain
    all_isotopes = set()
    for parent, data in chain_dict.items():
        all_isotopes.add(parent)
        for daughter in data['daughters'].keys():
            all_isotopes.add(daughter)
    
    all_isotopes = sorted(list(all_isotopes))
    
    # Initialize results
    n_steps = int(total_time / time_step) + 1
    results = {iso: np.zeros(n_steps) for iso in all_isotopes}
    activity_results = {iso: np.zeros(n_steps) for iso in all_isotopes}
    
    # Initialize current counts
    current_counts = {iso: 0 for iso in all_isotopes}
    current_counts[start_isotope] = n_atoms
    results[start_isotope][0] = n_atoms
    
    # Calculate initial activity
    for isotope in all_isotopes:
        if isotope in chain_dict:
            decay_constant = chain_dict[isotope]['decay_constant']
            activity_results[isotope][0] = decay_constant * current_counts[isotope]
    
    # Simulation loop
    for step in range(1, n_steps):
        # Copy current counts for updating
        new_counts = current_counts.copy()
        
        # Process each isotope
        for isotope in all_isotopes:
            count = current_counts[isotope]
            
            # Skip if no atoms or stable isotope
            if count <= 0 or isotope not in chain_dict or chain_dict[isotope]['decay_constant'] <= 0:
                continue
            
            # Calculate decay probability for this time step
            decay_constant = chain_dict[isotope]['decay_constant']
            decay_prob = 1 - np.exp(-decay_constant * time_step)
            
            # Determine how many atoms decay
            n_decay = np.random.binomial(count, decay_prob)
            
            if n_decay > 0:
                # Remove decayed atoms from parent
                new_counts[isotope] -= n_decay
                
                # Distribute decayed atoms to daughters based on branching ratios
                daughters = chain_dict[isotope]['daughters']
                daughter_isotopes = list(daughters.keys())
                branching_ratios = list(daughters.values())
                
                # Normalize branching ratios to sum to 1
                total_br = sum(branching_ratios)
                if total_br > 0:
                    normalized_br = [br / total_br for br in branching_ratios]
                    
                    # Determine how many atoms go to each daughter
                    decays_per_daughter = np.random.multinomial(n_decay, normalized_br)
                    
                    # Add atoms to daughters
                    for i, daughter in enumerate(daughter_isotopes):
                        new_counts[daughter] += decays_per_daughter[i]
        
        # Update current counts and store results
        current_counts = new_counts
        for isotope in all_isotopes:
            results[isotope][step] = current_counts[isotope]
            
            # Calculate activity
            if isotope in chain_dict:
                decay_constant = chain_dict[isotope]['decay_constant']
                activity_results[isotope][step] = decay_constant * current_counts[isotope]
    
    # Create DataFrames
    time_points = np.arange(0, total_time + time_step, time_step)
    results_df = pd.DataFrame(results)
    results_df['Time'] = time_points[:len(results_df)]
    
    activity_df = pd.DataFrame(activity_results)
    activity_df['Time'] = time_points[:len(activity_df)]
    
    return results_df, activity_df

def simulate_with_production(chain_dict, produced_isotope, production_rate, 
                           initial_conditions, total_time, time_step):
    """
    Simulate decay with continuous production of an isotope
    
    Parameters:
    chain_dict: Dictionary representing the decay chain
    produced_isotope: Isotope being produced
    production_rate: Atoms per second of production
    initial_conditions: Dictionary of initial amounts
    total_time: Total simulation time in seconds
    time_step: Time step for simulation in seconds
    
    Returns:
    results_df: DataFrame with isotope counts over time
    """
    # Get all isotopes
    all_isotopes = set()
    for parent, data in chain_dict.items():
        all_isotopes.add(parent)
        for daughter in data['daughters'].keys():
            all_isotopes.add(daughter)
    
    all_isotopes = sorted(list(all_isotopes))
    
    # Initialize results
    n_steps = int(total_time / time_step) + 1
    results = {iso: np.zeros(n_steps) for iso in all_isotopes}
    
    # Initialize current counts
    current_counts = {iso: 0 for iso in all_isotopes}
    for iso, count in initial_conditions.items():
        current_counts[iso] = count
    
    # Store initial conditions
    for iso in all_isotopes:
        results[iso][0] = current_counts[iso]
    
    # Simulation loop
    for step in range(1, n_steps):
        new_counts = current_counts.copy()
        
        # Add production
        new_counts[produced_isotope] += production_rate * time_step
        
        # Process decay for each isotope
        for isotope in all_isotopes:
            count = current_counts[isotope]
            
            if count <= 0 or isotope not in chain_dict or chain_dict[isotope]['decay_constant'] <= 0:
                continue
            
            decay_constant = chain_dict[isotope]['decay_constant']
            decay_prob = 1 - np.exp(-decay_constant * time_step)
            n_decay = np.random.binomial(count, decay_prob)
            
            if n_decay > 0:
                new_counts[isotope] -= n_decay
                
                daughters = chain_dict[isotope]['daughters']
                daughter_isotopes = list(daughters.keys())
                branching_ratios = list(daughters.values())
                
                total_br = sum(branching_ratios)
                if total_br > 0:
                    normalized_br = [br / total_br for br in branching_ratios]
                    decays_per_daughter = np.random.multinomial(n_decay, normalized_br)
                    
                    for i, daughter in enumerate(daughter_isotopes):
                        new_counts[daughter] += decays_per_daughter[i]
        
        current_counts = new_counts
        for isotope in all_isotopes:
            results[isotope][step] = current_counts[isotope]
    
    # Create DataFrame
    time_points = np.arange(0, total_time + time_step, time_step)
    results_df = pd.DataFrame(results)
    results_df['Time'] = time_points[:len(results_df)]
    
    return results_df