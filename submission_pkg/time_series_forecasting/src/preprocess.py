"""
Data preprocessing module for time series forecasting.
Handles data loading, cleaning, and missing value imputation.
"""

import pandas as pd
import numpy as np


def load_data(path):
    """
    Load sales data from Excel file.
    
    Args:
        path (str): Path to Excel file
        
    Returns:
        pd.DataFrame: Cleaned dataframe with columns [state, date, sales]
    """
    df = pd.read_excel(path)
    df.columns = ['state', 'date', 'sales', 'category']
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values(['state', 'date'])
    df = df.drop(columns=['category'])
    
    print(f"Loaded {len(df)} records from {len(df['state'].unique())} states")
    return df


def handle_missing(df):
    """
    Handle missing values using forward fill and interpolation.
    Creates a complete daily frequency for each state.
    
    Args:
        df (pd.DataFrame): Dataframe with sales data
        
    Returns:
        pd.DataFrame: Dataframe with missing values handled
    """
    df = df.set_index('date')
    
    def fill_gaps(group):
        """Fill gaps to ensure daily frequency for each state."""
        group = group.asfreq('D')
        group['state'] = group['state'].iloc[0]
        return group
    
    df = df.groupby('state', group_keys=False).apply(fill_gaps)
    
    # Interpolate sales values
    df['sales'] = df.groupby('state')['sales'].transform(
        lambda x: x.interpolate(method='linear')
    )
    
    # Forward fill for any remaining NaNs
    df['sales'] = df.groupby('state')['sales'].transform(
        lambda x: x.fillna(method='ffill').fillna(method='bfill')
    )
    
    print(f"Missing values handled. Final shape: {df.shape}")
    return df.reset_index()


def prepare_data(df):
    """
    Prepare data for modeling by ensuring valid data types and ranges.
    
    Args:
        df (pd.DataFrame): Preprocessed dataframe
        
    Returns:
        pd.DataFrame: Data ready for feature engineering
    """
    df['sales'] = pd.to_numeric(df['sales'], errors='coerce')
    df = df[df['sales'] >= 0]  # Remove negative sales
    
    print(f"Data prepared. Shape: {df.shape}")
    return df
