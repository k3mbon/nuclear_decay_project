import unittest
import numpy as np
import pandas as pd
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from nuclear_decay_project.simulation import simulate_decay_chain
from nuclear_decay_project.data_processing import load_and_preprocess_data, build_decay_chain_dict

class TestSimulation(unittest.TestCase):
    
    def setUp(self):
        # Load test data
        data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'decay_chain_extended.csv')
        self.df = load_and_preprocess_data(data_path)
        self.chain_dict = build_decay_chain_dict(self.df)
    
    def test_simulation_runs(self):
        """Test that simulation runs without errors"""
        try:
            results_df, activity_df = simulate_decay_chain(
                self.chain_dict, 'U-238', 100000, 1e18, 1e15
            )
            self.assertIsInstance(results_df, pd.DataFrame)
            self.assertIsInstance(activity_df, pd.DataFrame)
            self.assertIn('U-238', results_df.columns)
            self.assertIn('Time', results_df.columns)
        except Exception as e:
            self.fail(f"Simulation failed with error: {e}")
    
    def test_simulation_conservation(self):
        """Test that total number of atoms is conserved (except for decay)"""
        results_df, _ = simulate_decay_chain(
            self.chain_dict, 'U-238', 100000, 1e18, 1e15
        )
        
        # Sum of all isotopes should be less than or equal to initial amount
        total_atoms = results_df.drop('Time', axis=1).sum(axis=1)
        self.assertTrue((total_atoms <= 100000).all())
        
        # Final amount should be less than initial amount (due to decay)
        self.assertLess(total_atoms.iloc[-1], 100000)

if __name__ == '__main__':
    unittest.main()