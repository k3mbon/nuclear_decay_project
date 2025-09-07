"""
This module provides functions to solve the Bateman equations for nuclear decay chains.
It includes a solver for systems of differential equations representing decay and a utility
function to load decay chain data from a CSV file.
"""

from scipy.integrate import odeint
import numpy as np  # Import numpy for array operations and dot product
import pandas as pd

def bateman_solver(chain_dict, initial_conditions, time_points):
    """
    Solve the Bateman equations for a decay chain.

    The Bateman equations are a set of first-order differential equations that describe
    the concentrations of nuclides in a radioactive decay chain as a function of time.
    This function uses `scipy.integrate.odeint` to numerically solve these equations.
    
    Parameters:
    chain_dict (dict): Dictionary representing the decay chain. Expected format:
                       `{parent_isotope: {'decay_constant': lambda, 'daughters': {daughter_isotope: branching_ratio}}}`
    initial_conditions (dict): Dictionary of initial amounts for each isotope.
                               Format: `{isotope: initial_amount}`
    time_points (array-like): Array of time points (e.g., in seconds) at which to solve for the amounts.
    
    Returns:
    solutions (dict): Dictionary of solutions where keys are isotope names and values are
                      arrays of their amounts over the specified `time_points`.
    """
    # Get all isotopes in order from the initial conditions to maintain consistent indexing
    isotopes = list(initial_conditions.keys())
    n_isotopes = len(isotopes)
    
    # Create a matrix of decay constants (A in dN/dt = AN)
    # This matrix will hold the decay constants and branching ratios
    decay_matrix = np.zeros((n_isotopes, n_isotopes))
    
    # Fill the decay matrix based on the decay chain definition
    for i, parent in enumerate(isotopes):
        if parent in chain_dict:
            # Diagonal element: represents the decay of the parent isotope itself
            # It's negative because the amount of the parent decreases due to decay
            decay_matrix[i, i] = -chain_dict[parent]['decay_constant']
            
            # Off-diagonal elements: represent the production of daughter isotopes
            # from the decay of the parent, considering branching ratios
            for daughter, branching_ratio in chain_dict[parent]['daughters'].items():
                if daughter in isotopes:
                    # Find the index of the daughter isotope
                    j = isotopes.index(daughter)
                    # Add the production term to the matrix
                    decay_matrix[j, i] = chain_dict[parent]['decay_constant'] * branching_ratio
    
    # Define the system of differential equations (dN/dt = A * N)
    # `y` represents the amounts of isotopes at a given time `t`
    def decay_system(y, t):
        return np.dot(decay_matrix, y)
    
    # Prepare initial conditions as a list in the same order as `isotopes`
    y0 = [initial_conditions[iso] for iso in isotopes]
    
    # Solve the system of ordinary differential equations using odeint
    solution = odeint(decay_system, y0, time_points)
    
    # Organize the solutions into a dictionary for easier access
    solutions = {}
    for i, iso in enumerate(isotopes):
        # Each column in the `solution` array corresponds to an isotope
        solutions[iso] = solution[:, i]
    
    return solutions

def load_decay_chain(csv_file):
    """
    Load decay chain data from a CSV file.

    The CSV file is expected to have columns like 'Parent Isotope', 'Daughter Isotope',
    'Decay Constant (1/s)', and 'Branching Ratio'.
    
    Parameters:
    csv_file (str): Path to the CSV file containing decay chain data.
    
    Returns:
    chain_dict (dict): Dictionary representing the decay chain, suitable for `bateman_solver`.
                       Format: `{parent_isotope: {'decay_constant': lambda, 'daughters': {daughter_isotope: branching_ratio}}}`
    """
    # Read the CSV file into a pandas DataFrame
    df = pd.read_csv(csv_file)
    chain_dict = {}
    
    # Iterate over each row in the DataFrame to construct the decay chain dictionary
    for _, row in df.iterrows():
        parent = row['Parent Isotope']
        daughter = row['Daughter Isotope']
        
        # If the parent isotope is not yet in the dictionary, initialize its entry
        if parent not in chain_dict:
            chain_dict[parent] = {
                'decay_constant': float(row['Decay Constant (1/s)']),
                'daughters': {} # Initialize an empty dictionary for daughters
            }
        
        # Add the daughter isotope and its branching ratio to the parent's entry
        chain_dict[parent]['daughters'][daughter] = float(row['Branching Ratio'])
    
    return chain_dict