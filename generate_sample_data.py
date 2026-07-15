"""
Sample data generator for testing the forecasting system.
Creates realistic synthetic sales data for multiple states.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def generate_sample_data(output_path="data/sales.xlsx", 
                        start_date="2022-01-01", 
                        end_date="2024-05-07",
                        states=None,
                        categories=None):
    """
    Generate synthetic sales data.
    
    Args:
        output_path (str): Path to save Excel file
        start_date (str): Start date for data generation
        end_date (str): End date for data generation
        states (list): List of state names
        categories (list): List of product categories
    """
    
    if states is None:
        states = ['California', 'Texas', 'New York', 'Florida', 'Pennsylvania']
    
    if categories is None:
        categories = ['Electronics', 'Clothing', 'Food', 'Home', 'Sports']
    
    # Generate date range
    date_range = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Create synthetic data
    records = []
    
    for state in states:
        # Base sales for state (different for each state)
        base_sales = np.random.uniform(8000, 15000)
        trend = np.random.uniform(0.5, 2.0)  # Growth trend
        
        for i, date in enumerate(date_range):
            # Trend component
            trend_value = base_sales * (1 + trend * i / len(date_range) / 100)
            
            # Seasonality (weekly pattern)
            day_of_week = date.dayofweek
            weekly_factor = 0.8 + 0.4 * np.sin(2 * np.pi * day_of_week / 7)
            
            # Seasonality (monthly pattern)
            month = date.month
            monthly_factor = 0.9 + 0.3 * np.sin(2 * np.pi * month / 12)
            
            # Random noise
            noise = np.random.normal(0, 500)
            
            # Calculate sales
            sales = trend_value * weekly_factor * monthly_factor + noise
            sales = max(1000, sales)  # Ensure positive
            
            # Randomly assign category
            category = np.random.choice(categories)
            
            records.append({
                'state': state,
                'date': date,
                'sales': sales,
                'category': category
            })
    
    # Create DataFrame
    df = pd.DataFrame(records)
    
    # Save to Excel
    df.to_excel(output_path, index=False, sheet_name='sales')
    
    print(f"✓ Generated {len(df)} records across {len(states)} states")
    print(f"  Date range: {date_range[0].date()} to {date_range[-1].date()}")
    print(f"  States: {', '.join(states)}")
    print(f"  Categories: {', '.join(categories)}")
    print(f"  Saved to: {output_path}")
    
    return df


def print_data_summary(df):
    """Print summary statistics of generated data."""
    print("\n" + "="*80)
    print("DATA SUMMARY")
    print("="*80)
    print(f"Total records: {len(df)}")
    print(f"Date range: {df['date'].min().date()} to {df['date'].max().date()}")
    print(f"States: {df['state'].nunique()}")
    print(f"Categories: {df['category'].nunique()}")
    print("\nSales statistics:")
    print(f"  Mean:   ${df['sales'].mean():,.2f}")
    print(f"  Median: ${df['sales'].median():,.2f}")
    print(f"  Std:    ${df['sales'].std():,.2f}")
    print(f"  Min:    ${df['sales'].min():,.2f}")
    print(f"  Max:    ${df['sales'].max():,.2f}")
    print("\nSales by state:")
    for state in df['state'].unique():
        state_sales = df[df['state'] == state]['sales'].sum()
        print(f"  {state:15s}: ${state_sales:>12,.2f}")
    print("="*80 + "\n")


if __name__ == "__main__":
    print("\nGenerating sample sales data...")
    print("="*80)
    
    df = generate_sample_data()
    print_data_summary(df)
    
    print("✓ Ready to train models!")
    print("  Run: python run.py")
