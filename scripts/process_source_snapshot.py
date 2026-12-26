"""Process a dated, real Litgrid webpage excerpt for an offline exam fallback.

This is NOT a live API download. For live data, run fetch_litgrid.py first.
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "litgrid_source_snapshot_2026-12-07.csv"
FIGURES_DIR = ROOT / "figures"

def main():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Missing source snapshot: {DATA_PATH}")
    df = pd.read_csv(DATA_PATH, parse_dates=["time_as_displayed"])
    required = {"time_as_displayed", "wind_generation_mw", "solar_generation_mw"}
    if not required.issubset(df.columns):
        raise ValueError(f"Snapshot is missing required columns: {required - set(df.columns)}")

    for col in ("wind_generation_mw", "solar_generation_mw"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["time_as_displayed", "wind_generation_mw", "solar_generation_mw"])
    df = df.drop_duplicates(subset=["time_as_displayed"]).sort_values("time_as_displayed")
    if df.empty:
        raise ValueError("No valid observations in the Litgrid snapshot.")

    print(f"Loaded {len(df)} real published Litgrid rows.")
    print("Period:", df["time_as_displayed"].min(), "to", df["time_as_displayed"].max())
    print("\nSummary statistics (MW):")
    print(df[["wind_generation_mw", "solar_generation_mw"]].describe().to_string())

    FIGURES_DIR.mkdir(exist_ok=True)
    ax = df.set_index("time_as_displayed")[["wind_generation_mw", "solar_generation_mw"]].plot(
        figsize=(12, 6), marker="o"
    )
    ax.set_title("Litgrid published snapshot: actual wind and solar generation")
    ax.set_xlabel("Time as displayed by Litgrid")
    ax.set_ylabel("Power (MW)")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    out = FIGURES_DIR / "litgrid_snapshot_demo.png"
    plt.savefig(out, dpi=160)
    plt.close()
    print(f"Saved chart: {out.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
