"""
Feature engineering module for time series forecasting.
Creates lag features, rolling statistics, and temporal features.
"""

import pandas as pd
import numpy as np
import holidays


# Load Indian holidays
india_holidays = holidays.India()


def create_features(df):
    """
    Create comprehensive features for time series prediction.
    
    Features include:
    - Lag features: lag_1, lag_7, lag_30
    - Rolling statistics: rolling_mean_7, rolling_std_7
    - Temporal features: day_of_week, month
    - Holiday indicator: is_holiday
    
    Args:
        df (pd.DataFrame): Dataframe with date and sales columns
        
    Returns:
        pd.DataFrame: Dataframe with engineered features
    """
    df = df.set_index('date')
    
    def engineer_features(group):
        """Engineer features for a single state group."""
        
        # Lag features
        group['lag_1'] = group['sales'].shift(1)
        group['lag_7'] = group['sales'].shift(7)
        group['lag_30'] = group['sales'].shift(30)
        
        # Rolling statistics
        group['rolling_mean_7'] = group['sales'].rolling(window=7, min_periods=1).mean()
        group['rolling_std_7'] = group['sales'].rolling(window=7, min_periods=1).std()
        group['rolling_mean_14'] = group['sales'].rolling(window=14, min_periods=1).mean()
        group['rolling_std_14'] = group['sales'].rolling(window=14, min_periods=1).std()
        
        # Temporal features
        group['day_of_week'] = group.index.dayofweek
        group['month'] = group.index.month
        group['day_of_month'] = group.index.day
        group['quarter'] = group.index.quarter
        
        # Holiday indicator
        group['is_holiday'] = group.index.to_series().apply(
            lambda x: 1 if x in india_holidays else 0
        )
        
        # Weekend indicator
        group['is_weekend'] = (group.index.dayofweek >= 5).astype(int)
        
        # Trend (simple linear trend per group)
        group['trend'] = np.arange(len(group)) / len(group)
        
        return group
    
    df = df.groupby('state', group_keys=False).apply(engineer_features)
    
    print(f"Features created. Shape: {df.shape}")
    return df.reset_index()


def get_feature_list():
    """
    Get list of features to use for modeling.
    
    Returns:
        list: Feature column names
    """
    return [
        'lag_1', 'lag_7', 'lag_30',
        'rolling_mean_7', 'rolling_std_7',
        'rolling_mean_14', 'rolling_std_14',
        'day_of_week', 'month', 'day_of_month', 'quarter',
        'is_holiday', 'is_weekend', 'trend'
    ]
