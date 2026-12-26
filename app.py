"""Interactive dashboard for the household monthly consumption forecast."""
from pathlib import Path
import json
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
MONTHLY = ROOT / "data" / "processed" / "monthly_household_consumption.csv"
FORECAST = ROOT / "data" / "processed" / "forecast_next_12_months.csv"
METRICS = ROOT / "reports" / "model_metrics.json"
LITGRID = ROOT / "data" / "raw" / "litgrid_actual_national_consumption.csv"

st.set_page_config(page_title="Lithuania Electricity Consumption", layout="wide")
st.title("Lithuania Household Electricity Consumption")
st.caption("Interactive analysis and 12-month forecasting prototype")

if not MONTHLY.exists() or not FORECAST.exists() or not METRICS.exists():
    st.warning(
        "No processed results found yet. From the repository root, run: "
        "python scripts/download_household_data.py, "
        "python scripts/prepare_household_series.py, "
        "python scripts/train_forecast.py."
    )
    st.stop()

monthly = pd.read_csv(MONTHLY, parse_dates=["period"])
forecast = pd.read_csv(FORECAST, parse_dates=["period"])
metrics = json.loads(METRICS.read_text(encoding="utf-8"))
unit_note = "source dataset unit — verify the resource schema"

left, mid, right = st.columns(3)
left.metric("Historical monthly points", f"{len(monthly):,}")
mid.metric("Selected model", metrics.get("selected_model", "not available").replace("_", " ").title())
right.metric("Forecast horizon", f"{len(forecast)} months")

st.subheader("Historical consumption and forecast")
fig = go.Figure()
fig.add_trace(go.Scatter(
    x=monthly["period"], y=monthly["consumption_value"],
    mode="lines", name="Historical monthly household consumption"
))
fig.add_trace(go.Scatter(
    x=forecast["period"], y=forecast["forecast_consumption_value"],
    mode="lines+markers", name="12-month forecast"
))
fig.update_layout(
    xaxis_title="Month",
    yaxis_title=f"Consumption value ({unit_note})",
    hovermode="x unified",
    legend=dict(orientation="h"),
    height=520,
)
st.plotly_chart(fig, use_container_width=True)

st.subheader("Validation results")
m1, m2 = st.columns(2)
m1.json(metrics.get("random_forest", {}))
m2.json(metrics.get("seasonal_naive", {}))
st.caption(
    "The holdout period is chronological. The winning model is selected by validation MAE. "
    "Forecast values remain in the original dataset's unit; verify it before interpretation."
)

with st.expander("View processed monthly data"):
    st.dataframe(monthly, use_container_width=True)
with st.expander("View 12-month forecast"):
    st.dataframe(forecast, use_container_width=True)

if LITGRID.exists():
    st.subheader("Separate Litgrid national system-consumption series")
    litgrid = pd.read_csv(LITGRID, parse_dates=["utc"])
    st.caption(
        "Context only: Litgrid national system load is a separate series in MW at sub-hourly "
        "frequency. It is not the household monthly billing-consumption target."
    )
    lfig = go.Figure()
    lfig.add_trace(go.Scatter(x=litgrid["utc"], y=litgrid["value_mw"], mode="lines", name="Litgrid actual national consumption"))
    lfig.update_layout(xaxis_title="UTC time", yaxis_title="MW", height=380)
    st.plotly_chart(lfig, use_container_width=True)
