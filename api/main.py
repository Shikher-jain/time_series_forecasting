"""
FastAPI application for serving time series forecasts.
Provides REST API endpoints for predictions.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import joblib
import pandas as pd
from typing import Dict, List, Optional
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.preprocess import load_data, handle_missing, prepare_data
from src.features import create_features, get_feature_list
from src.forecast import forecast_next_n_days, forecast_all_states

# Initialize FastAPI app
app = FastAPI(
    title="Time Series Forecasting API",
    description="API for sales forecasting by state",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for caching
models = None
df = None
features = None


def initialize_app():
    """Initialize app by loading models and data."""
    global models, df, features
    
    try:
        # Load trained models
        models = joblib.load("models/best_models.pkl")
        print(f"✓ Loaded {len(models)} trained models")
        
        # Load and preprocess data
        df = load_data("data/sales.xlsx")
        df = handle_missing(df)
        df = prepare_data(df)
        df = create_features(df)
        
        # Get feature list
        features = get_feature_list()
        print(f"✓ Loaded data with {len(df)} records")
        print(f"✓ Ready to serve {len(models)} states")
        
    except FileNotFoundError as e:
        print(f"✗ Error initializing app: {e}")
        print("  Please ensure 'data/sales.xlsx' and 'models/best_models.pkl' exist")
        raise


@app.on_event("startup")
async def startup_event():
    """Initialize app on startup."""
    initialize_app()


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "status": "running",
        "api": "Time Series Forecasting",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "states": "/states",
            "predict": "/predict/{state}",
            "forecast": "/forecast/{state}",
            "forecast_all": "/forecast_all"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "models_loaded": len(models) if models else 0,
        "data_shape": df.shape if df is not None else None
    }


@app.get("/states")
async def get_states():
    """Get list of available states."""
    if models is None:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    return {
        "states": list(models.keys()),
        "count": len(models)
    }


@app.get("/predict/{state}")
async def predict(state: str, days: int = 56):
    """
    Generate forecast for a specific state.
    
    Args:
        state (str): State name
        days (int): Number of days to forecast (default: 56)
        
    Returns:
        dict: Forecast results
    """
    if models is None or df is None:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    if state not in models:
        raise HTTPException(
            status_code=404,
            detail=f"State '{state}' not found. Available states: {list(models.keys())}"
        )
    
    if days < 1 or days > 365:
        raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
    
    try:
        forecast = forecast_next_n_days(
            models[state],
            df,
            state,
            n_days=days
        )
        
        return {
            "state": state,
            "forecast_days": days,
            "forecast_count": forecast['forecast_count'],
            "forecast": [
                {
                    "date": str(date.date()),
                    "predicted_sales": round(value, 2)
                }
                for date, value in zip(forecast['forecast_dates'], forecast['forecast_values'])
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Forecasting error: {str(e)}")


@app.post("/forecast/{state}")
async def forecast(state: str, days: int = 56):
    """
    POST endpoint for forecasting (alternative to GET).
    
    Args:
        state (str): State name
        days (int): Number of days to forecast
        
    Returns:
        dict: Forecast results
    """
    return await predict(state, days)


@app.get("/forecast_all")
async def forecast_all(days: int = 56):
    """
    Generate forecasts for all states.
    
    Args:
        days (int): Number of days to forecast
        
    Returns:
        dict: Forecast results for all states
    """
    if models is None or df is None:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    try:
        forecasts = forecast_all_states(models, df, n_days=days)
        
        return {
            "forecast_days": days,
            "states_count": len(forecasts),
            "forecasts": {
                state: {
                    "forecast_count": forecast['forecast_count'],
                    "forecast": [
                        {
                            "date": str(date.date()),
                            "predicted_sales": round(value, 2)
                        }
                        for date, value in zip(forecast['forecast_dates'], forecast['forecast_values'])
                    ]
                }
                for state, forecast in forecasts.items()
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Forecasting error: {str(e)}")


# For development/testing
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
