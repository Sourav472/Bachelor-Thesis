"""Compare a Random Forest model with a seasonal-naive monthly forecast."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "processed" / "monthly_household_consumption.csv"
FORECAST_FILE = ROOT / "data" / "processed" / "forecast_next_12_months.csv"
METRICS_FILE = ROOT / "reports" / "model_metrics.json"
FIGURE_FILE = ROOT / "figures" / "household_consumption_forecast.png"
HORIZON = 12

def feature_vector(history, target_date):
    h = np.asarray(history, dtype=float)
    if len(h) < 12:
        raise ValueError("At least 12 prior monthly values are needed for lag features.")
    month_angle = 2 * np.pi * target_date.month / 12.0
    return [
        h[-1], h[-2], h[-3], h[-6], h[-12],
        float(np.mean(h[-3:])), float(np.mean(h[-12:])),
        float(np.sin(month_angle)), float(np.cos(month_angle)),
        float(len(h)),
    ]

def fit_matrix(values, dates, stop):
    x, y = [], []
    for idx in range(12, stop):
        x.append(feature_vector(values[:idx], dates[idx]))
        y.append(values[idx])
    return np.asarray(x), np.asarray(y)

def smape(actual, predicted):
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    denominator = np.abs(actual) + np.abs(predicted)
    valid = denominator > 0
    if not np.any(valid):
        return None
    return float(np.mean(2 * np.abs(predicted[valid] - actual[valid]) / denominator[valid]) * 100)

def scores(actual, predicted):
    return {
        "mae": float(mean_absolute_error(actual, predicted)),
        "rmse": float(np.sqrt(mean_squared_error(actual, predicted))),
        "smape_percent": smape(actual, predicted),
    }

def main():
    if not INPUT.exists():
        raise SystemExit("Processed monthly series missing. Run scripts/prepare_household_series.py first.")
    df = pd.read_csv(INPUT, parse_dates=["period"]).sort_values("period")
    if not {"period", "consumption_value"}.issubset(df.columns):
        raise SystemExit("Input CSV must contain period and consumption_value columns.")
    series = df.set_index("period")["consumption_value"].astype(float).sort_index()
    series = series[~series.index.duplicated(keep="last")]
    if len(series) < 30:
        raise SystemExit(
            f"Only {len(series)} monthly points are available. At least 30 are required "
            "for a 12-month lag model and a meaningful holdout test."
        )

    full_index = pd.date_range(series.index.min(), series.index.max(), freq="MS")
    missing_months = int(len(full_index.difference(series.index)))
    series = series.reindex(full_index)
    missing_values = int(series.isna().sum())
    if missing_values:
        # Transparent time interpolation is used only for gaps in the monthly
        # series; the number of filled months is written to the metrics report.
        series = series.interpolate(method="time", limit_area="inside")
    if series.isna().any():
        raise SystemExit("Unfilled gaps remain at the start/end of the monthly series; inspect the source data.")

    values = series.to_numpy(dtype=float)
    dates = list(series.index)
    test_size = min(HORIZON, max(6, int(round(len(series) * 0.2))))
    cutoff = len(series) - test_size
    x_train, y_train = fit_matrix(values, dates, cutoff)
    if len(y_train) < 12:
        raise SystemExit("Not enough training rows after creating the 12-month lag features.")

    model = RandomForestRegressor(
        n_estimators=300, min_samples_leaf=2, max_features=0.9,
        random_state=42, n_jobs=-1
    )
    model.fit(x_train, y_train)

    # Recursive holdout: predictions, not future actuals, feed later test steps.
    rf_history = list(values[:cutoff])
    naive_history = list(values[:cutoff])
    rf_test, naive_test = [], []
    for idx in range(cutoff, len(values)):
        rf_pred = float(model.predict([feature_vector(rf_history, dates[idx])])[0])
        naive_pred = float(naive_history[-12])
        rf_test.append(rf_pred)
        naive_test.append(naive_pred)
        rf_history.append(rf_pred)
        naive_history.append(naive_pred)

    actual_test = values[cutoff:]
    rf_metrics = scores(actual_test, rf_test)
    naive_metrics = scores(actual_test, naive_test)
    selected_model = "random_forest" if rf_metrics["mae"] < naive_metrics["mae"] else "seasonal_naive"

    # Refit Random Forest on all historical data before forecasting the future.
    x_all, y_all = fit_matrix(values, dates, len(values))
    final_rf = RandomForestRegressor(
        n_estimators=300, min_samples_leaf=2, max_features=0.9,
        random_state=42, n_jobs=-1
    )
    final_rf.fit(x_all, y_all)

    future_dates = pd.date_range(series.index[-1] + pd.offsets.MonthBegin(1), periods=HORIZON, freq="MS")
    history = list(values)
    forecast_values = []
    for dt in future_dates:
        if selected_model == "random_forest":
            prediction = float(final_rf.predict([feature_vector(history, dt)])[0])
        else:
            prediction = float(history[-12])
        forecast_values.append(prediction)
        history.append(prediction)

    forecast = pd.DataFrame({
        "period": future_dates,
        "forecast_consumption_value": forecast_values,
        "selected_model": selected_model,
    })
    FORECAST_FILE.parent.mkdir(parents=True, exist_ok=True)
    forecast.to_csv(FORECAST_FILE, index=False)

    metrics = {
        "selected_model": selected_model,
        "test_period_start": str(series.index[cutoff].date()),
        "test_period_end": str(series.index[-1].date()),
        "test_months": int(test_size),
        "monthly_observations": int(len(series)),
        "missing_months_interpolated": missing_values,
        "missing_months_absent_from_index": missing_months,
        "random_forest": rf_metrics,
        "seasonal_naive": naive_metrics,
        "forecast_horizon_months": HORIZON,
        "interpretation_note": "Values remain in the source dataset's consumption unit; verify that unit in the dataset schema.",
    }
    METRICS_FILE.parent.mkdir(parents=True, exist_ok=True)
    METRICS_FILE.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    FIGURE_FILE.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(series.index, series.values, label="Historical monthly consumption")
    ax.plot(future_dates, forecast_values, marker="o", linestyle="--", label=f"12-month forecast ({selected_model})")
    ax.axvline(series.index[-1], linestyle=":", linewidth=1)
    ax.set_title("Lithuania household electricity consumption — forecast")
    ax.set_xlabel("Month")
    ax.set_ylabel("Consumption value (source unit; verify metadata)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIGURE_FILE, dpi=160)
    plt.close(fig)

    print("Random Forest validation:", rf_metrics)
    print("Seasonal-naive validation:", naive_metrics)
    print("Selected model:", selected_model)
    print("Forecast saved:", FORECAST_FILE.relative_to(ROOT))
    print("Metrics saved:", METRICS_FILE.relative_to(ROOT))
    print("Figure saved:", FIGURE_FILE.relative_to(ROOT))

if __name__ == "__main__":
    main()
