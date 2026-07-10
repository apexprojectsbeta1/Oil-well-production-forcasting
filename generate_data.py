import pandas as pd
import numpy as np
import os

def generate_production_data(months=60, qi=1000.0, Di=0.1, b=0.5, noise_std=0.05):
    """
    Generate synthetic historical oil production data using a Hyperbolic decline model.
    """
    # Time vector (months)
    t = np.arange(1, months + 1)
    
    # Hyperbolic decline equation
    # q(t) = qi / (1 + b * Di * t)^(1/b)
    q_ideal = qi / ((1 + b * Di * t) ** (1/b))
    
    # Add some realistic multiplicative noise
    np.random.seed(42) # For reproducibility
    noise = np.random.normal(1.0, noise_std, size=months)
    q_noisy = q_ideal * noise
    
    # Ensure no negative production rates
    q_noisy = np.maximum(q_noisy, 0)
    
    # Create a DataFrame
    dates = pd.date_range(start='2018-01-01', periods=months, freq='MS')
    df = pd.DataFrame({
        'Date': dates,
        'Time_Months': t,
        'Production_bbl_day': q_noisy
    })
    
    return df

if __name__ == "__main__":
    print("Generating synthetic historical production data...")
    df = generate_production_data()
    
    # Ensure data directory exists
    os.makedirs('data', exist_ok=True)
    
    # Save to CSV
    output_path = os.path.join('data', 'historical_production.csv')
    df.to_csv(output_path, index=False)
    print(f"Data successfully generated and saved to '{output_path}'.")
    print(df.head())
