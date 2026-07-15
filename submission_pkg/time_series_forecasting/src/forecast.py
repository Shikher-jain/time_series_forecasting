"""
Forecasting module for generating future predictions.
Supports recursive multi-step ahead forecasting.
"""

import pandas as pd
import numpy as np
from src.features import get_feature_list


FEATURES = get_feature_list()


def forecast_next_n_days(model, data, state_name, n_days=56):
    """
    Generate n-day ahead forecast using recursive approach.
    
    Args:
        model: Trained XGBoost model
        data (pd.DataFrame): Historical data for the state
        state_name (str): Name of the state
        n_days (int): Number of days to forecast
        
    Returns:
        dict: Dictionary with forecast data and dates
    """
    df = data[data['state'] == state_name].copy()
    df = df.sort_values('date')
    
    predictions = []
    dates = []
    
    last_date = pd.to_datetime(df['date'].max())
    
    print(f"\nForecasting {n_days} days for {state_name}...")
    
    for day in range(1, n_days + 1):
        # Create features for the last known date
        df_features = __import__('src.features', fromlist=['create_features']).create_features(
            df.copy()
        )
        
        # Get the most recent row with all features
        last_row = df_features.dropna().iloc[-1:]
        
        if len(last_row) == 0:
            print(f"  Warning: Could not generate features for day {day}")
            break
        
        # Make prediction
        try:
            pred = model.predict(last_row[FEATURES])[0]
            pred = max(0, pred)  # Ensure non-negative
        except Exception as e:
            print(f"  Error predicting day {day}: {e}")
            break
        
        # Calculate next date
        next_date = last_date + pd.Timedelta(days=day)
        
        # Create new row
        new_row = pd.DataFrame({
            'date': [next_date],
            'sales': [pred],
            'state': [state_name]
        })
        
        df = pd.concat([df, new_row], ignore_index=True)
        
        predictions.append(max(0, pred))
        dates.append(next_date)
    
    print(f"  ✓ Generated {len(predictions)} forecasts")
    
    return {
        'state': state_name,
        'forecast_dates': dates,
        'forecast_values': predictions,
        'forecast_count': len(predictions)
    }


def forecast_all_states(models, data, n_days=56):
    """
    Generate forecasts for all states.
    
    Args:
        models (dict): Dictionary of trained models by state
        data (pd.DataFrame): Historical data
        n_days (int): Number of days to forecast
        
    Returns:
        dict: Forecast results for all states
    """
    forecasts = {}
    
    print(f"\n{'='*80}")
    print(f"Generating {n_days}-day forecasts for {len(models)} states")
    print(f"{'='*80}")
    
    for state, model in models.items():
        try:
            forecast = forecast_next_n_days(model, data, state, n_days)
            forecasts[state] = forecast
        except Exception as e:
            print(f"✗ Error forecasting {state}: {e}")
    
    print(f"\n✓ Completed forecasts for {len(forecasts)} states")
    return forecasts


def forecast_summary(forecasts):
    """
    Generate summary statistics for all forecasts.
    
    Args:
        forecasts (dict): Forecast results from forecast_all_states
        
    Returns:
        pd.DataFrame: Summary statistics
    """
    summary = []
    
    for state, forecast in forecasts.items():
        values = forecast['forecast_values']
        
        if len(values) > 0:
            summary.append({
                'state': state,
                'avg_forecast': np.mean(values),
                'min_forecast': np.min(values),
                'max_forecast': np.max(values),
                'std_forecast': np.std(values),
                'days_forecast': forecast['forecast_count']
            })
    
    return pd.DataFrame(summary)
