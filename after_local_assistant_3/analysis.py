import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np
from prophet import Prophet
def filter_by_district(df, district_name):
    """Filter the DataFrame for a specific district."""
    return df[df["District"].str.lower() == district_name.lower()]

def prepare_trend_data(df):
    """
    Sort data by month for consistent trend analysis.
    Assumes columns: Month, Antenatal_Target, Antenatal_Achieved, Antenatal_Per
    """
    month_order = [
        "january_2025", "february_2025", "march_2025", "april_2025",
        "may_2025", "june_2025", "july_2025", "august_2025",
        "september_2025", "october_2025", "november_2025", "december_2025"
    ]
    df["Month"] = pd.Categorical(df["Month"].str.lower(), categories=month_order, ordered=True)
    df = df.sort_values("Month")

    # Convert to numeric safely
    for col in ["Antenatal_Target", "Antenatal_Achieved", "Antenatal_Per"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    return df
def calculate_moving_average(df, window=3):
    """
    Add moving average columns for Antenatal metrics.
    Default: 3-month rolling average.
    """
    df = df.copy()
    for col in ["Antenatal_Target", "Antenatal_Achieved", "Antenatal_Per"]:
        if col in df.columns:
            df[f"{col}_MA"] = df[col].rolling(window=window, min_periods=1).mean()
    return df
def forecast_trend(df, metric="Antenatal_Achieved", months_ahead=3):
    """
    Forecast next few months using simple linear regression.
    Returns extended DataFrame with forecasted values.
    """
    df = df.copy()
    df = df.dropna(subset=[metric])

    # Convert month category to numeric index (1, 2, 3...)
    df = df.reset_index(drop=True)
    df["Month_Index"] = np.arange(1, len(df) + 1)

    # Fit simple linear regression model
    model = LinearRegression()
    X = df[["Month_Index"]]
    y = df[metric]
    model.fit(X, y)

    # Predict for future months
    future_idx = np.arange(len(df) + 1, len(df) + months_ahead + 1)
    y_pred = model.predict(future_idx.reshape(-1, 1))

    # Add forecasted rows
    future_months = [f"forecast_{i}" for i in range(1, months_ahead + 1)]
    forecast_df = pd.DataFrame({
        "Month": future_months,
        metric: y_pred,
        "Forecast": True
    })

    df["Forecast"] = False
    combined = pd.concat([df, forecast_df], ignore_index=True)
    return combined
def forecast_trend_prophet(df, metric="Antenatal_Achieved", months_ahead=3):
    """
    Forecast future values using Facebook Prophet.
    Works on any numeric metric like Antenatal_Achieved or Antenatal_Per.
    """

    # ✅ Step 1: Prepare Data
    if "Month" not in df.columns or metric not in df.columns:
        return pd.DataFrame()

    # Convert month names (like may_2025) to actual datetime
    df = df.copy()
    df["ds"] = pd.to_datetime(df["Month"].str.replace("_", " "), format="%B %Y", errors='coerce')
    df["y"] = pd.to_numeric(df[metric], errors="coerce")

    df = df.dropna(subset=["ds", "y"])

    if len(df) < 2:
        return pd.DataFrame()  # not enough data to forecast

    # ✅ Step 2: Fit Prophet model
    model = Prophet(interval_width=0.9, yearly_seasonality=True)
    model.fit(df[["ds", "y"]])

    # ✅ Step 3: Create future dataframe
    future = model.make_future_dataframe(periods=months_ahead, freq="M")

    # ✅ Step 4: Make predictions
    forecast = model.predict(future)

    # ✅ Step 5: Merge results
    forecast_df = forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]]
    forecast_df.columns = ["Date", "Forecast", "Lower_Bound", "Upper_Bound"]

    # Add type column (Actual vs Forecast)
    forecast_df["Type"] = ["Actual"] * len(df) + ["Forecast"] * months_ahead

    return forecast_df