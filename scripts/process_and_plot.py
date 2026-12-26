"""Validate, combine and visualize Litgrid wind and solar generation records."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
FIGURES_DIR = ROOT / "figures"

def load_series(name):
    path = DATA_DIR / f"litgrid_{name}_raw.json"
    if not path.exists():
        raise FileNotFoundError(f"{path.name} not found. Run: python scripts/fetch_litgrid.py")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError(f"{path.name} must contain a JSON list.")

    if not payload:
        return pd.DataFrame(columns=["timestamp_utc", "timestamp_ltu", f"{name}_mw"])

    df = pd.DataFrame(payload)
    required = {"value"}
    if not required.issubset(df.columns):
        raise ValueError(f"{path.name} lacks 'value'. API fields received: {list(df.columns)}")
    time_col = "utc" if "utc" in df.columns else ("ltu" if "ltu" in df.columns else None)
    if time_col is None:
        raise ValueError(f"{path.name} has no 'utc' or 'ltu' timestamp field.")

    df["timestamp_utc"] = pd.to_datetime(df["utc"], errors="coerce", utc=True) if "utc" in df.columns else pd.NaT
    if "ltu" in df.columns:
        df["timestamp_ltu"] = df["ltu"].astype("string")
    else:
        df["timestamp_ltu"] = pd.NA

    df[f"{name}_mw"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["timestamp_utc", f"{name}_mw"])
    if df.empty and time_col == "ltu":
        # Fallback only if UTC was absent/unparseable: retain local timestamps.
        df = pd.DataFrame(payload)
        df["timestamp_utc"] = pd.to_datetime(df["ltu"], errors="coerce").dt.tz_localize(
            "Europe/Vilnius", ambiguous="NaT", nonexistent="NaT"
        ).dt.tz_convert("UTC")
        df[f"{name}_mw"] = pd.to_numeric(df["value"], errors="coerce")
        df["timestamp_ltu"] = df["ltu"].astype("string")
        df = df.dropna(subset=["timestamp_utc", f"{name}_mw"])

    if df.empty:
        raise ValueError(f"No valid timestamp/value rows found in {path.name}. Inspect the raw JSON.")
    result = df[["timestamp_utc", "timestamp_ltu", f"{name}_mw"]].copy()
    result = result.drop_duplicates(subset=["timestamp_utc"]).sort_values("timestamp_utc")
    return result

def main():
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    solar = load_series("solar")
    wind = load_series("wind")
    combined = pd.merge(wind, solar, on="timestamp_utc", how="outer", suffixes=("_wind", "_solar"))
    combined = combined.sort_values("timestamp_utc").reset_index(drop=True)
    combined["date_utc"] = combined["timestamp_utc"].dt.date.astype(str)

    processed_path = DATA_DIR / "litgrid_wind_solar_processed.csv"
    combined.to_csv(processed_path, index=False)

    value_cols = ["wind_mw", "solar_mw"]
    summary = combined[value_cols].describe().T
    summary["missing_count"] = combined[value_cols].isna().sum()
    summary_path = DATA_DIR / "daily_summary.csv"
    daily = combined.groupby("date_utc")[value_cols].mean().reset_index()
    daily.to_csv(summary_path, index=False)

    print("\nCombined data shape:", combined.shape)
    print("\nFirst rows:")
    print(combined.head(10).to_string(index=False))
    print("\nDescriptive statistics (MW):")
    print(summary.to_string())
    print("\nDaily averages saved to:", summary_path.relative_to(ROOT))
    print("Processed observations saved to:", processed_path.relative_to(ROOT))

    ax = combined.set_index("timestamp_utc")[value_cols].plot(figsize=(13, 6), linewidth=1)
    ax.set_title("Lithuania: actual wind and solar generation")
    ax.set_xlabel("Time (UTC)")
    ax.set_ylabel("Power (MW)")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "wind_solar_generation_timeseries.png", dpi=160)
    plt.close()

    ax = daily.set_index("date_utc")[value_cols].plot(figsize=(13, 6), marker="o")
    ax.set_title("Daily mean wind and solar generation")
    ax.set_xlabel("Date (UTC)")
    ax.set_ylabel("Mean power (MW)")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "daily_mean_generation.png", dpi=160)
    plt.close()
    print("\nFigures saved in figures/.")

if __name__ == "__main__":
    main()
