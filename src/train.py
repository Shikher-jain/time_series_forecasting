"""
Model training module for time series forecasting.
Trains XGBoost models for each state independently.
"""

import numpy as np
import joblib
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from xgboost import XGBRegressor
from src.features import get_feature_list


FEATURES = get_feature_list()


def train_models(df, test_size=0.2):
    """
    Train separate XGBoost models for each state.
    
    Args:
        df (pd.DataFrame): Dataframe with features and sales
        test_size (float): Proportion of data for validation
        
    Returns:
        dict: Dictionary with state as key and trained model as value
    """
    states = df['state'].unique()
    best_models = {}
    performance_log = []
    
    print(f"\nTraining models for {len(states)} states...")
    print("=" * 80)
    
    for state in states:
        # Get state-specific data
        data = df[df['state'] == state].dropna()
        
        if len(data) < 30:
            print(f"⚠️  Skipping {state}: insufficient data ({len(data)} records)")
            continue
        
        # Train-validation split
        split = int(len(data) * (1 - test_size))
        train = data[:split]
        val = data[split:]
        
        X_train = train[FEATURES]
        y_train = train['sales']
        X_val = val[FEATURES]
        y_val = val['sales']
        
        # Train XGBoost model
        model = XGBRegressor(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            verbosity=0
        )
        
        model.fit(X_train, y_train, verbose=False)
        
        # Validation predictions
        preds = model.predict(X_val)
        
        # Calculate metrics
        rmse = np.sqrt(mean_squared_error(y_val, preds))
        mae = mean_absolute_error(y_val, preds)
        r2 = r2_score(y_val, preds)
        
        best_models[state] = model
        
        performance_log.append({
            'state': state,
            'rmse': rmse,
            'mae': mae,
            'r2': r2,
            'train_size': len(train),
            'val_size': len(val)
        })
        
        print(f"✓ {state:20s} | RMSE: {rmse:8.2f} | MAE: {mae:8.2f} | R²: {r2:6.3f}")
    
    print("=" * 80)
    
    # Save models
    joblib.dump(best_models, "models/best_models.pkl")
    print(f"\n✓ Saved {len(best_models)} models to models/best_models.pkl")
    
    # Summary statistics
    if performance_log:
        perf_df = __import__('pandas').DataFrame(performance_log)
        print("\nPerformance Summary:")
        print(f"  Average RMSE: {perf_df['rmse'].mean():.2f}")
        print(f"  Average MAE:  {perf_df['mae'].mean():.2f}")
        print(f"  Average R²:   {perf_df['r2'].mean():.3f}")
    
    return best_models


def evaluate_models(models, df, features):
    """
    Evaluate models on validation set.
    
    Args:
        models (dict): Dictionary of trained models
        df (pd.DataFrame): Test dataframe
        features (list): Feature columns
        
    Returns:
        dict: Evaluation metrics by state
    """
    results = {}
    
    for state, model in models.items():
        state_data = df[df['state'] == state].dropna()
        
        if len(state_data) == 0:
            continue
        
        X = state_data[features]
        y = state_data['sales']
        
        preds = model.predict(X)
        
        results[state] = {
            'rmse': np.sqrt(mean_squared_error(y, preds)),
            'mae': mean_absolute_error(y, preds),
            'r2': r2_score(y, preds)
        }
    
    return results
