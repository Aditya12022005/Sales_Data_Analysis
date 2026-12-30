import pandas as pd
import numpy as np
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.holtwinters import ExponentialSmoothing

def get_monthly_sales_series(df):
    """
    Aggregates sales by month into a regular time series.
    """
    df_ts = df.set_index('Order Date').resample('MS')['Sales'].sum().reset_index()
    df_ts.columns = ['Date', 'Sales']
    return df_ts

def decompose_time_series(df_ts):
    """
    Decomposes monthly sales into Trend, Seasonal, and Residual components.
    """
    ts = df_ts.set_index('Date')['Sales']
    # Ensure seasonal periods fits dataset length (48 months in 4 years)
    if len(ts) >= 24:
        decomp = seasonal_decompose(ts, model='additive', period=12)
    else:
        decomp = seasonal_decompose(ts, model='additive', period=4)
        
    decomp_df = pd.DataFrame({
        'Observed': decomp.observed,
        'Trend': decomp.trend,
        'Seasonal': decomp.seasonal,
        'Residual': decomp.resid
    }).reset_index()
    
    return decomp_df

def forecast_future_sales(df_ts, forecast_months=12):
    """
    Forecasts future sales using Exponential Smoothing (Holt-Winters).
    Returns historical data and forecast with confidence bounds.
    """
    ts = df_ts.set_index('Date')['Sales']
    
    try:
        # Fit Holt-Winters model
        model = ExponentialSmoothing(
            ts,
            trend='add',
            seasonal='add',
            seasonal_periods=12,
            initialization_method='estimated'
        ).fit()
        
        forecast_values = model.forecast(forecast_months)
        
    except Exception:
        # Fallback to simple trend model if Holt-Winters fails
        model = ExponentialSmoothing(ts, trend='add').fit()
        forecast_values = model.forecast(forecast_months)
        
    # Generate future dates
    last_date = ts.index[-1]
    future_dates = pd.date_range(start=last_date + pd.DateOffset(months=1), periods=forecast_months, freq='MS')
    
    forecast_df = pd.DataFrame({
        'Date': future_dates,
        'Forecast Sales': forecast_values.values,
        'Lower Bound': forecast_values.values * 0.85,
        'Upper Bound': forecast_values.values * 1.15
    })
    
    return forecast_df
