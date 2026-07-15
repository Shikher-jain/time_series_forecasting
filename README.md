# Time Series Forecasting System

## Overview

A production-grade time series forecasting system that predicts sales for multiple states using machine learning. The project includes data preprocessing, feature engineering, model training, and a FastAPI web service.

## Features

✨ **Core Capabilities:**
- Multi-state sales forecasting with per-state models
- Comprehensive data preprocessing and missing value handling
- Advanced feature engineering (lags, rolling stats, temporal features, holidays)
- XGBoost model training with hyperparameter tuning
- Recursive 56-day ahead forecasting
- FastAPI REST API for serving predictions
- Model persistence with joblib

📊 **Features Engineered:**
- **Lag features**: 1-day, 7-day, 30-day lags
- **Rolling statistics**: 7-day and 14-day rolling mean and std
- **Temporal features**: day of week, month, day of month, quarter
- **Holiday indicator**: Indian holidays detection
- **Weekend flag**: Weekend vs weekday distinction
- **Trend**: Linear trend normalization

## Project Structure

```
time_series_forecasting/
│
├── data/
│   └── sales.xlsx                 # Input data file
│
├── models/
│   └── best_models.pkl            # Trained models (generated after training)
│
├── src/
│   ├── __init__.py
│   ├── preprocess.py              # Data loading and cleaning
│   ├── features.py                # Feature engineering
│   ├── train.py                   # Model training
│   ├── evaluate.py                # Model evaluation
│   └── forecast.py                # Forecasting logic
│
├── api/
│   ├── __init__.py
│   └── main.py                    # FastAPI application
│
├── requirements.txt               # Python dependencies
├── run.py                         # Main training pipeline
└── README.md                      # This file
```

## Installation

### Prerequisites
- Python 3.8+
- pip

### Setup

1. **Clone/Navigate to project directory:**
   ```bash
   cd time_series_forecasting
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Prepare data:**
   - Place your `sales.xlsx` file in the `data/` directory
   - File should have columns: `[state, date, sales, category]`

## Usage

### Training Models

Run the complete pipeline:

```bash
python run.py
```

This will:
1. Load and preprocess data
2. Handle missing values
3. Engineer features
4. Train XGBoost models for each state
5. Generate 56-day forecasts
6. Save models to `models/best_models.pkl`

### Starting the API Server

```bash
uvicorn api.main:app --reload
```

The API will be available at: `http://localhost:8000`

**API Documentation:**
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### API Endpoints

#### 1. Health Check
```bash
GET /health
```

#### 2. Get Available States
```bash
GET /states
```

Example response:
```json
{
  "states": ["California", "Texas", "New York"],
  "count": 3
}
```

#### 3. Predict for Single State
```bash
GET /predict/{state}?days=56
```

Example:
```bash
curl http://localhost:8000/predict/California?days=56
```

Example response:
```json
{
  "state": "California",
  "forecast_days": 56,
  "forecast_count": 56,
  "forecast": [
    {
      "date": "2024-05-08",
      "predicted_sales": 15234.5
    },
    ...
  ]
}
```

#### 4. Forecast All States
```bash
GET /forecast_all?days=56
```

## Model Details

### Algorithm
- **Model**: XGBoost Regressor
- **Strategy**: Per-state independent models
- **Forecasting**: Recursive multi-step ahead

### Hyperparameters
```python
{
    'n_estimators': 200,
    'max_depth': 6,
    'learning_rate': 0.1,
    'subsample': 0.8,
    'colsample_bytree': 0.8,
    'random_state': 42
}
```

### Performance Metrics
- **RMSE**: Root Mean Squared Error
- **MAE**: Mean Absolute Error
- **MAPE**: Mean Absolute Percentage Error
- **R²**: Coefficient of Determination

## Data Format

**Input (sales.xlsx):**
| state | date | sales | category |
|-------|------|-------|----------|
| California | 2023-01-01 | 10000 | Electronics |
| California | 2023-01-02 | 12000 | Electronics |
| ... | ... | ... | ... |

**The system will:**
1. Aggregate by state and date
2. Handle missing dates with daily frequency
3. Interpolate missing values
4. Create engineered features
5. Train per-state models

## Configuration

### Modifying Training Parameters

Edit `src/train.py`:
```python
model = XGBRegressor(
    n_estimators=200,      # Increase for better accuracy
    max_depth=6,           # Control model complexity
    learning_rate=0.1,     # Lower = slower but potentially better
    ...
)
```

### Modifying Forecast Horizon

Edit `run.py` or use API parameter:
```python
# In run.py
forecasts = forecast_all_states(models, df, n_days=56)  # Change 56 to desired days

# Via API
curl http://localhost:8000/predict/California?days=90
```

## Example Workflow

### 1. Prepare Data
Create `data/sales.xlsx` with historical sales data

### 2. Train Models
```bash
python run.py
```

Output:
```
================================================================================
TRAINING MODELS FOR 5 STATES
================================================================================
✓ California          | RMSE:  1234.50 | MAE:   856.20 | R²: 0.845
✓ Texas               | RMSE:  1456.30 | MAE:   923.10 | R²: 0.823
...
✓ Saved 5 models to models/best_models.pkl
```

### 3. Start API
```bash
uvicorn api.main:app --reload
```

### 4. Make Predictions
```bash
curl http://localhost:8000/predict/California?days=56
```

## Performance Optimization

### Tips for Better Results

1. **More historical data**: Ideally 2+ years of data
2. **Handle outliers**: Remove anomalies before training
3. **Feature selection**: Use feature importance from XGBoost
4. **Hyperparameter tuning**: Use GridSearchCV or Optuna
5. **Ensemble methods**: Combine multiple models

### Scaling to Production

- Use a proper database instead of Excel
- Implement caching for frequently accessed forecasts
- Set up scheduled retraining (daily/weekly)
- Add monitoring and alerting
- Use Docker for containerization
- Deploy on cloud (AWS/GCP/Azure)

## Requirements

```
pandas==2.0.3
numpy==1.24.3
scikit-learn==1.3.0
xgboost==2.0.1
statsmodels==0.14.0
prophet==1.1.4
fastapi==0.103.1
uvicorn==0.23.2
joblib==1.3.2
openpyxl==3.1.2
holidays==0.35
torch==2.0.1
python-multipart==0.0.6
```

## Troubleshooting

### Issue: "No models found"
**Solution**: Run `python run.py` first to train models

### Issue: "File not found: sales.xlsx"
**Solution**: Place data file at `data/sales.xlsx`

### Issue: "Port 8000 already in use"
**Solution**: Use different port:
```bash
uvicorn api.main:app --port 8001
```

### Issue: Memory errors with large datasets
**Solution**: 
- Reduce `n_estimators` in XGBoost
- Train on subset of data
- Use data sampling

## License

MIT License

## Author

Shikher Jain  
Email: shikherjain786@gmail.com

## Future Enhancements

- [ ] Multi-model ensemble (SARIMA, Prophet, LSTM)
- [ ] Automated hyperparameter tuning
- [ ] Confidence intervals for predictions
- [ ] Anomaly detection
- [ ] Real-time model updates
- [ ] Web dashboard for visualization
- [ ] Database backend (PostgreSQL)
- [ ] Docker containerization
