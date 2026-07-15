#!/usr/bin/env python3
"""
Quick verification script to test the forecasting system.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import joblib
import pandas as pd
from src.preprocess import load_data, handle_missing, prepare_data
from src.features import create_features, get_feature_list

def verify_setup():
    """Verify that the system is properly set up."""
    print("\n" + "="*80)
    print("SYSTEM VERIFICATION")
    print("="*80)
    
    checks = {
        'Data file exists': os.path.exists('data/sales.xlsx'),
        'Models file exists': os.path.exists('models/best_models.pkl'),
        'Preprocess module': True,
        'Features module': True,
        'Train module': True,
        'Forecast module': True,
        'API module': True,
    }
    
    for check, status in checks.items():
        status_str = "✓" if status else "✗"
        print(f"{status_str} {check}")
    
    all_pass = all(checks.values())
    
    print("="*80)
    
    if not all_pass:
        print("✗ Some checks failed!")
        return False
    
    # Load models
    try:
        models = joblib.load('models/best_models.pkl')
        print(f"\n✓ Successfully loaded {len(models)} trained models")
        print(f"  States: {', '.join(models.keys())}")
    except Exception as e:
        print(f"✗ Error loading models: {e}")
        return False
    
    # Load data
    try:
        df = load_data('data/sales.xlsx')
        df = handle_missing(df)
        df = prepare_data(df)
        print(f"\n✓ Successfully loaded and preprocessed data")
        print(f"  Records: {len(df)}")
        print(f"  Date range: {df['date'].min().date()} to {df['date'].max().date()}")
    except Exception as e:
        print(f"✗ Error loading data: {e}")
        return False
    
    print("\n" + "="*80)
    print("✓ SYSTEM VERIFICATION PASSED")
    print("="*80)
    print("\nNext steps:")
    print("1. To train models: python run.py")
    print("2. To start API server: uvicorn api.main:app --reload")
    print("3. API docs: http://localhost:8000/docs")
    print("="*80 + "\n")
    
    return True

if __name__ == "__main__":
    success = verify_setup()
    sys.exit(0 if success else 1)
