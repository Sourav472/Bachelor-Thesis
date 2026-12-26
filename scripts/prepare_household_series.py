"""Inspect the ESO source CSV and aggregate household consumption by month."""
from pathlib import Path
import argparse
import re
import unicodedata
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "household_electricity_raw.csv"
OUTPUT_FILE = ROOT / "data" / "processed" / "monthly_household_consumption.csv"

def normalise_name(value):
    value = unicodedata.normalize("NFKD", str(value).lower())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "_", value).strip("_")

def read_source(path):
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run: python scripts/download_household_data.py"
        )
    # The portal may publish UTF-8 or a legacy Baltic encoding and may use
    # either comma or semicolon delimiters.
    last_error = None
    for encoding in ("utf-8-sig", "cp1257", "latin-1"):
        try:
            return pd.read_csv(path, sep=None, engine="python", encoding=encoding)
        except Exception as exc:
            last_error = exc
    raise RuntimeError(f"Unable to parse the source CSV: {last_error}")

def detect_month_column(df):
    candidates = []
    for col in df.columns:
        name = normalise_name(col)
        score = 0
        if any(term in name for term in ("laikotarp", "period", "month", "menesis", "menuo")):
            score += 5
        if name in ("data", "date", "men", "month"):
            score += 3
        if "metai" in name or name == "year":
            score -= 2
        if score:
            candidates.append((score, col))
    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates

def detect_value_column(df):
    candidates = []
    excluded = ("kodas", "code", "ident", "telefon", "email", "past", "gardel", "grid", "nr")
    positive = ("suvart", "consumption", "consumed", "kwh", "kiekis", "amount", "reiksme", "value")
    for col in df.columns:
        name = normalise_name(col)
        if any(term in name for term in excluded):
            continue
        score = sum(5 if term in name else 0 for term in positive)
        if score:
            numeric = pd.to_numeric(
                df[col].astype(str).str.replace(" ", "", regex=False).str.replace(",", ".", regex=False),
                errors="coerce",
            )
            if numeric.notna().any():
                candidates.append((score, col))
    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates

def parse_month_values(values):
    parsed = pd.to_datetime(values, errors="coerce", dayfirst=True)
    if parsed.notna().sum() < max(1, int(len(values) * 0.5)):
        text = (values.astype(str).str.lower().str.normalize("NFKD")
                .str.encode("ascii", errors="ignore").str.decode("ascii"))
        # Support common Lithuanian month names if the source displays names.
        replacements = {
            "sausio": "january", "sausis": "january",
            "vasario": "february", "vasaris": "february",
            "kovo": "march", "kovas": "march",
            "balandzio": "april", "balandis": "april",
            "geguze": "may", "geguzes": "may",
            "birzelio": "june", "birzelis": "june",
            "liepos": "july", "liepa": "july",
            "rugpjucio": "august", "rugpjutis": "august",
            "rugsejo": "september", "rugsejis": "september",
            "spalio": "october", "spalis": "october",
            "lapkricio": "november", "lapkritis": "november",
            "gruodzio": "december", "gruodis": "december",
        }
        for old, new in replacements.items():
            text = text.str.replace(old, new, regex=False)
        parsed = pd.to_datetime(text, errors="coerce", dayfirst=True)
    return parsed

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--describe", action="store_true", help="Print source columns and sample rows only.")
    parser.add_argument("--month-column", help="Exact column containing a date/month value.")
    parser.add_argument("--year-column", help="Optional year field when year and month are separate columns.")
    parser.add_argument("--month-number-column", help="Optional numeric month field when year and month are separate columns.")
    parser.add_argument("--value-column", help="Exact numeric consumption column.")
    parser.add_argument("--grid-column", help="Optional grid/location column (documented in output).")
    parser.add_argument("--grid-code", help="Optional one-grid filter; requires --grid-column.")
    args = parser.parse_args(argv)

    df = read_source(RAW_FILE)
    print("Source rows:", f"{len(df):,}")
    print("Source columns:")
    for col in df.columns:
        print(f" - {col} ({df[col].dtype})")
    if args.describe:
        print("\nFirst five records:")
        print(df.head().to_string(index=False))
        return

    month_candidates = detect_month_column(df)
    value_candidates = detect_value_column(df)
    month_col = args.month_column
    value_col = args.value_column

    if month_col is None:
        if len(month_candidates) == 1 or (
            len(month_candidates) > 1 and month_candidates[0][0] > month_candidates[1][0]
        ):
            month_col = month_candidates[0][1]
    if value_col is None:
        if len(value_candidates) == 1 or (
            len(value_candidates) > 1 and value_candidates[0][0] > value_candidates[1][0]
        ):
            value_col = value_candidates[0][1]

    if args.year_column or args.month_number_column:
        if not (args.year_column and args.month_number_column):
            raise SystemExit("Supply both --year-column and --month-number-column.")
        if args.year_column not in df.columns or args.month_number_column not in df.columns:
            raise SystemExit("The supplied year/month columns were not found in the CSV header.")
        month_col = f"{args.year_column} + {args.month_number_column}"
    elif month_col not in df.columns if month_col else True:
        raise SystemExit(
            "Could not safely identify the month column. Available columns are printed above. "
            "Re-run with --month-column \"EXACT COLUMN NAME\" or supply --year-column and --month-number-column."
        )
    if value_col not in df.columns if value_col else True:
        raise SystemExit(
            "Could not safely identify the consumption column. Available columns are printed above. "
            "Re-run with --value-column \"EXACT COLUMN NAME\"."
        )
    if args.grid_code and not args.grid_column:
        raise SystemExit("--grid-code requires --grid-column.")
    if args.grid_column and args.grid_column not in df.columns:
        raise SystemExit(f"Grid column not found: {args.grid_column}")

    if args.grid_code:
        before = len(df)
        df = df[df[args.grid_column].astype(str) == str(args.grid_code)].copy()
        print(f"Filtered grid {args.grid_code}: {len(df):,} of {before:,} rows")

    if args.year_column and args.month_number_column:
        year_values = pd.to_numeric(df[args.year_column], errors="coerce")
        month_values = pd.to_numeric(df[args.month_number_column], errors="coerce")
        valid_months = month_values.between(1, 12)
        dates = pd.to_datetime(
            {"year": year_values, "month": month_values.where(valid_months), "day": 1},
            errors="coerce",
        )
    else:
        dates = parse_month_values(df[month_col])
    numeric_values = pd.to_numeric(
        df[value_col].astype(str).str.replace(" ", "", regex=False).str.replace(",", ".", regex=False),
        errors="coerce",
    )
    work = pd.DataFrame({"period": dates, "consumption_value": numeric_values})
    invalid_rows = int(work[["period", "consumption_value"]].isna().any(axis=1).sum())
    work = work.dropna(subset=["period", "consumption_value"]).copy()
    if work.empty:
        raise SystemExit(
            "No valid date/value rows after parsing. Check the source schema, unit, "
            "and the explicit column names supplied."
        )

    work["period"] = work["period"].dt.to_period("M").dt.to_timestamp()
    negative_count = int((work["consumption_value"] < 0).sum())
    # The source explicitly warns that negative corrections can occur. Keep them
    # in the primary series and report their count; do not silently discard them.
    monthly = (
        work.groupby("period", as_index=False)["consumption_value"]
        .sum(min_count=1)
        .sort_values("period")
    )
    monthly["source_value_unit"] = "verify in source schema"
    monthly["source_dataset_id"] = 2740

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    monthly.to_csv(OUTPUT_FILE, index=False)
    print("\nSelected month column:", month_col)
    print("Selected value column:", value_col)
    print("Rows with invalid month/value removed:", invalid_rows)
    print("Negative source values retained:", negative_count)
    print("Monthly observations:", len(monthly))
    print("Period:", monthly["period"].min().date(), "to", monthly["period"].max().date())
    print("Saved:", OUTPUT_FILE.relative_to(ROOT))
    if args.grid_column:
        print("Grid column available:", args.grid_column)
    print("Check the original dataset schema for the exact target unit before interpreting values.")

if __name__ == "__main__":
    main()
