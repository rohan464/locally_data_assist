import plotly.express as px
import plotly.graph_objects as go

def plot_trend(df, district_name):
    """Plot trend for target, achieved, and percentage."""
    fig = px.line(
        df,
        x=df["Month"].astype(str),
        y=["Antenatal_Target", "Antenatal_Achieved", "Antenatal_Per"],
        markers=True,
        title=f"Antenatal Care Trend - {district_name}",
        labels={"value": "Values", "variable": "Metrics"}
    )
    fig.update_layout(legend_title_text="Metrics", xaxis_title="Month", yaxis_title="Value")
    return fig
def plot_moving_average(df, district_name):
    """Plot 3-month moving average trend."""
    ma_cols = [
        "Antenatal_Target_MA", 
        "Antenatal_Achieved_MA", 
        "Antenatal_Per_MA"
    ]
    available_cols = [c for c in ma_cols if c in df.columns]

    fig = px.line(
        df,
        x=df["Month"].astype(str),
        y=available_cols,
        markers=True,
        title=f"3-Month Moving Average - {district_name}",
        labels={"value": "Moving Average", "variable": "Metrics (MA)"}
    )
    fig.update_layout(legend_title_text="Metrics (MA)", xaxis_title="Month", yaxis_title="Value")
    return fig

def plot_forecast(df, metric, district_name):
    """Plot historical + forecasted trend."""
    fig = px.line(
        df,
        x="Month",
        y=metric,
        color="Forecast",
        title=f"{metric} Forecast - {district_name}",
        markers=True
    )

    fig.update_traces(
        line=dict(dash="solid"),
        selector=dict(name="False")
    )
    fig.update_traces(
        line=dict(dash="dot"),
        selector=dict(name="True")
    )

    fig.update_layout(
        xaxis_title="Month",
        yaxis_title="Value",
        legend_title="Data Type"
    )
    return fig
def plot_prophet_forecast(forecast_df, metric, district_name):
    """Plot Prophet forecast with confidence interval."""
    if forecast_df.empty:
        return go.Figure()

    fig = go.Figure()

    # Actual data
    actual_df = forecast_df[forecast_df["Type"] == "Actual"]
    forecast_part = forecast_df[forecast_df["Type"] == "Forecast"]

    # Add actual line
    fig.add_trace(go.Scatter(
        x=actual_df["Date"], y=actual_df["Forecast"],
        mode="lines+markers", name="Actual", line=dict(color="blue")
    ))

    # Add forecast line
    fig.add_trace(go.Scatter(
        x=forecast_part["Date"], y=forecast_part["Forecast"],
        mode="lines+markers", name="Forecast", line=dict(color="orange", dash="dash")
    ))

    # Add confidence interval
    fig.add_trace(go.Scatter(
        x=list(forecast_part["Date"]) + list(forecast_part["Date"])[::-1],
        y=list(forecast_part["Upper_Bound"]) + list(forecast_part["Lower_Bound"])[::-1],
        fill="toself", fillcolor="rgba(255, 165, 0, 0.2)",
        line=dict(color="rgba(255,255,255,0)"),
        hoverinfo="skip", showlegend=True, name="Confidence Interval"
    ))

    fig.update_layout(
        title=f"📈 Prophet Forecast — {metric} for {district_name}",
        xaxis_title="Month",
        yaxis_title=metric,
        legend_title="Legend",
        template="plotly_white"
    )

    return fig