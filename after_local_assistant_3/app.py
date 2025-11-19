import streamlit as st
import pandas as pd
from data_utils import load_all_data, get_districts
from analysis import filter_by_district, prepare_trend_data, calculate_moving_average
from viz import plot_trend,plot_moving_average
from analysis import filter_by_district, prepare_trend_data, forecast_trend
from viz import plot_trend, plot_forecast
from analysis import forecast_trend_prophet
from viz import plot_prophet_forecast
from nl_parser import parse_and_answer
st.set_page_config(page_title="Local Data Assistant", layout="wide")

st.title("📊 Local Data Assistant — Trend Analysis")

# 1️⃣ Load data
data_folder = "data"
df = load_all_data(data_folder)

if df.empty:
    st.warning("No Excel files found in 'data/' folder. Please add your monthly files.")
else:
    st.success(f"Loaded {len(df)} rows from {len(df['Month'].unique())} month(s).")

    # 2️⃣ District selection
    districts = get_districts(df)
    district_name = st.selectbox("Select District", districts)

    # 3️⃣ Filter and prepare data
    district_df = filter_by_district(df, district_name)
    district_df = prepare_trend_data(district_df)

    # 4️⃣ Display data
    st.subheader(f"Data Preview for {district_name}")
    st.dataframe(district_df)

    # 5️⃣ Plot trend
    st.subheader("Trend Analysis")
    fig = plot_trend(district_df, district_name)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("📈 Moving Average Analysis")
    window = st.slider("Select Moving Average Window (in months)", 2, 6, 3)
    ma_df = calculate_moving_average(district_df, window=window)
    fig_ma = plot_moving_average(ma_df, district_name)
    st.plotly_chart(fig_ma, use_container_width=True)

    # 6️⃣ Forecasting section
    st.subheader("📈 Forecasting")

    metric = st.selectbox(
        "Select Metric to Forecast",
        ["Antenatal_Achieved", "Antenatal_Per"],
        key="forecast_metric_select"
    )

    months_ahead = st.slider(
        "Months Ahead to Forecast",
        1, 6, 3,
        key="forecast_month_slider"
    )

    model_choice = st.radio(
        "Choose Forecasting Model",
        ["Linear (Basic)", "Prophet (Advanced)"],
        key="forecast_model_radio"
    )

    if model_choice == "Linear (Basic)":
        forecast_df = forecast_trend(district_df, metric=metric, months_ahead=months_ahead)
        forecast_fig = plot_forecast(forecast_df, metric, district_name)
    else:
        forecast_df = forecast_trend_prophet(district_df, metric=metric, months_ahead=months_ahead)
        forecast_fig = plot_prophet_forecast(forecast_df, metric, district_name)

    st.plotly_chart(forecast_fig, use_container_width=True)

    # Tiny natural language Q&A
    st.subheader("Ask a question (rule-based)")
    question = st.text_input("Try: 'total achieved', 'average', 'top 5', 'monthly achievement'")

    if question:
        answer = parse_and_answer(question, df)
        st.write("Answer:")
        st.write(answer)