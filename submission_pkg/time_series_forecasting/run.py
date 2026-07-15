"""
Main entry point for training and evaluation pipeline.
Runs the complete time series forecasting workflow.
"""

import sys
import os

# Ensure src is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.preprocess import load_data, handle_missing, prepare_data
from src.features import create_features
from src.train import train_models
from src.evaluate import evaluate_by_state, print_evaluation_report
from src.forecast import forecast_all_states, forecast_summary


def main():
    """
    Main pipeline:
    1. Load and preprocess data
    2. Create features
    3. Train models
    4. Evaluate performance
    5. Generate forecasts
    """
    
    print("\n" + "="*80)
    print("TIME SERIES FORECASTING PIPELINE")
    print("="*80)
    
    # Step 1: Load data
    print("\n[1/5] Loading data...")
    df = load_data("data/sales.xlsx")
    
    # Step 2: Handle missing values
    print("[2/5] Handling missing values...")
    df = handle_missing(df)
    df = prepare_data(df)
    
    # Step 3: Feature engineering
    print("[3/5] Engineering features...")
    df = create_features(df)
    
    # Step 4: Train models
    print("[4/5] Training models...")
    models = train_models(df, test_size=0.2)
    
    # Step 5: Generate forecasts
    print("[5/5] Generating forecasts...")
    forecasts = forecast_all_states(models, df, n_days=56)
    
    # Summary
    print("\n" + "="*80)
    print("FORECAST SUMMARY")
    print("="*80)
    summary_df = forecast_summary(forecasts)
    print(summary_df.to_string(index=False))
    
    print("\n" + "="*80)
    print("✓ PIPELINE COMPLETE")
    print("="*80)
    print("\nModels saved to: models/best_models.pkl")
    print("\nTo start API server, run:")
    print("  uvicorn api.main:app --reload")
    print("\nThen visit: http://localhost:8000/docs")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
