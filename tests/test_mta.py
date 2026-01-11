import unittest
import pandas as pd
import numpy as np
import sys
import os

# Ensure we can import from src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.mta_model import AttributionModel

class TestMTA(unittest.TestCase):
    
    def setUp(self):
        """Prepares standard datasets for testing."""
        pass

    def test_efficiency_axiom(self):
        """
        AXIOM: The sum of Shapley values must equal the total value (1.0 or 100%).
        """
        # Create random data
        df = pd.DataFrame([
            {'path': 'A > B', 'conversion': 1},
            {'path': 'A', 'conversion': 0},
            {'path': 'B', 'conversion': 1}
        ])
        
        model = AttributionModel(df)
        results = model.run_shapley_value()
        
        total_attribution = sum(results.values())
        self.assertAlmostEqual(total_attribution, 1.0, places=5, 
                               msg="Shapley values must sum to 1.0")

    def test_symmetry_axiom(self):
        """
        AXIOM: If two players (channels) contribute equally, they must receive equal credit.
        """
        # Scenario: A and B are perfectly symmetric
        # Path A converts 1 time. Path B converts 1 time.
        # Path A > B converts 1 time.
        df = pd.DataFrame([
            {'path': 'Channel_A', 'conversion': 1},
            {'path': 'Channel_B', 'conversion': 1},
            {'path': 'Channel_A > Channel_B', 'conversion': 1}
        ])
        
        model = AttributionModel(df)
        results = model.run_shapley_value()
        
        print(f"\nSymmetry Test Results: {results}")
        self.assertAlmostEqual(results['Channel_A'], results['Channel_B'], places=5,
                               msg="Identical channels should have identical Shapley values")

    def test_null_player_axiom(self):
        """
        AXIOM: A player with zero marginal contribution to any coalition receives zero payoff.
        """
        # Scenario: Channel_C exists but NEVER leads to a conversion and NEVER helps.
        df = pd.DataFrame([
            {'path': 'A', 'conversion': 1},      # A converts alone
            {'path': 'A > C', 'conversion': 1},  # Adding C adds no value (still 1)
            {'path': 'C', 'conversion': 0}       # C alone fails
        ])
        
        model = AttributionModel(df)
        results = model.run_shapley_value()
        
        self.assertAlmostEqual(results['C'], 0.0, places=5,
                               msg="Null player (Channel C) should receive 0 credit.")

if __name__ == '__main__':
    unittest.main()