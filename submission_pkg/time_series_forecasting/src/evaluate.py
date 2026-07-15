"""
Model evaluation module for performance analysis and reporting.
"""

import pandas as pd
import numpy as np
from sklearn.metrics import mean_squared_error, mean_absolute_error, mean_absolute_percentage_error, r2_score


def calculate_metrics(y_true, y_pred):
    """
    Calculate comprehensive evaluation metrics.
    
    Args:
        y_true: True values
        y_pred: Predicted values
        
    Returns:
        dict: Dictionary with all metrics
    """
    mse = mean_squared_error(y_true, y_pred)
    rmse = np.sqrt(mse)
    mae = mean_absolute_error(y_true, y_pred)
    mape = mean_absolute_percentage_error(y_true, y_pred)
    r2 = r2_score(y_true, y_pred)
    
    return {
        'mse': mse,
        'rmse': rmse,
        'mae': mae,
        'mape': mape,
        'r2': r2
    }


def evaluate_by_state(models, data, features):
    """
    Evaluate models for each state.
    
    Args:
        models (dict): Trained models by state
        data (pd.DataFrame): Data with features
        features (list): Feature columns
        
    Returns:
        pd.DataFrame: Evaluation results by state
    """
    results = []
    
    for state, model in models.items():
        state_data = data[data['state'] == state].dropna()
        
        if len(state_data) == 0:
            continue
        
        X = state_data[features]
        y = state_data['sales']
        
        preds = model.predict(X)
        metrics = calculate_metrics(y, preds)
        
        results.append({
            'state': state,
            'data_points': len(state_data),
            'rmse': metrics['rmse'],
            'mae': metrics['mae'],
            'mape': metrics['mape'],
            'r2': metrics['r2']
        })
    
    return pd.DataFrame(results)


def print_evaluation_report(eval_df):
    """
    Print formatted evaluation report.
    
    Args:
        eval_df (pd.DataFrame): Evaluation dataframe
    """
    print("\n" + "="*90)
    print("MODEL EVALUATION REPORT")
    print("="*90)
    print(eval_df.to_string(index=False))
    print("="*90)
    print(f"Average RMSE:  {eval_df['rmse'].mean():.2f}")
    print(f"Average MAE:   {eval_df['mae'].mean():.2f}")
    print(f"Average MAPE:  {eval_df['mape'].mean():.2f}%")
    print(f"Average R²:    {eval_df['r2'].mean():.3f}")
    print("="*90)
