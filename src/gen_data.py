import pandas as pd
import numpy as np
import os
from src.utils import setup_logger, ensure_directory

logger = setup_logger("DataGenerator")

def generate_synthetic_data(n_journeys: int = 100000, output_path: str = 'data/journeys.csv') -> pd.DataFrame:
    """
    Generates a synthetic dataset of user journeys with ground-truth causal logic
    embedded to simulate a Rewarded Ad platform environment.
    """
    channels = ['Rewarded Video', 'In-Game Task', 'Push Notification', 'Social Ad']
    data = []
    
    logger.info(f"Generating {n_journeys} user journeys...")
    
    # Vectorized simulation for speed could be used, but loop is clearer for logic demonstration
    for i in range(n_journeys):
        # Journey length varies between 1 and 5 touchpoints
        journey_len = np.random.randint(1, 6)
        path = np.random.choice(channels, size=journey_len, replace=True)
        unique_channels = set(path)
        
        # --- Conversion Logic (The "Hidden Truth") ---
        # Base conversion rate
        prob = 0.05
        
        # specific interactions increase probability
        if 'Rewarded Video' in unique_channels:
            prob += 0.15  # High assist value
        if 'In-Game Task' in unique_channels:
            prob += 0.10  # High closing value
        if 'Social Ad' in unique_channels and 'Push Notification' in unique_channels:
            prob += 0.05  # Synergy effect
            
        # Add noise and clamp probability
        prob = min(max(prob + np.random.normal(0, 0.01), 0), 1.0)
        
        conversion = 1 if np.random.rand() < prob else 0
        
        data.append({
            'user_id': f"u_{i}",
            'path': ' > '.join(path),
            'conversion': conversion
        })
        
    df = pd.DataFrame(data)
    
    # Save Data
    ensure_directory(os.path.dirname(output_path))
    df.to_csv(output_path, index=False)
    logger.info(f"Data generated and saved to {output_path}. Shape: {df.shape}")
    
    return df

if __name__ == "__main__":
    generate_synthetic_data()