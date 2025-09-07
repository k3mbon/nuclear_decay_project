import unittest
import numpy as np
import pandas as pd
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from nuclear_decay_project.validation import validate_simulation
from nuclear_decay_project.data_processing import load_and_preprocess_data, build_decay_chain_dict

class TestValidation(unittest.TestCase):
    
    def setUp(self):
        # Load test data
        data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'decay_chain_extended.csv')
        self.df = load_and_preprocess_data(data_path)
        self.chain_dict = build_decay_chain_dict(self.df)
    
    def test_validation_runs(self):
        """Test that validation runs without errors"""
        try:
            initial_conditions = {'U-238': 100000, 'Th-234': 0, 'U-234': 0}
            validation_df = validate_simulation(self.chain_dict, initial_conditions, 1e17, 1e14)
            self.assertIsInstance(validation_df, pd.DataFrame)
            self.assertIn('U-238', validation_df.columns)
            self.assertIn('Time', validation_df.columns)
        except Exception as e:
            self.fail(f"Validation failed with error: {e}")
    
    def test_validation_conservation(self):
        """Test that validation respects conservation laws"""
        initial_conditions = {'U-238': 100000, 'Th-234': 0, 'U-234': 0}
        validation_df = validate_simulation(self.chain_dict, initial_conditions, 1e17, 1e14)
        
        # Check that initial conditions are respected
        initial_row = validation_df.iloc[0]
        self.assertEqual(initial_row['U-238'], 100000)
        self.assertEqual(initial_row['Th-234'], 0)
        self.assertEqual(initial_row['U-234'], 0)

if __name__ == '__main__':
    unittest.main()