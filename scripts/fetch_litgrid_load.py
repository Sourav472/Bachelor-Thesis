"""Fetch Litgrid actual national electricity consumption from its public API."""
from pathlib import Path
from datetime import datetime, timedelta, timezone
import argparse
import json
import requests
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "https://openapi.litgrid.eu/v1"
DATASET_ID = "192"  # Actual national electricity consumption dashboard series
OUT_DIR = ROOT / "data" / "raw"

def unwrap_list(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("data", "items", "results", "records"):
            if isinstance(payload.get(key), list):
                return payload[key]
    return []

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=14, help="Number of days to request (default: 14).")
    args = parser.parse_args(argv)
    if args.days < 1 or args.days > 365:
        raise SystemExit("--days must be between 1 and 365.")

    end = datetime.now(timezone.utc).replace(second=0, microsecond=0)
    start = end - timedelta(days=args.days)
    params = {
        "fromUtc": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "toUtc": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "order": "asc",
    }
    session = requests.Session()
    session.headers.update({"Accept": "application/json", "User-Agent": "Bachelor-Thesis/1.0"})

    # Litgrid documents /kategorijos/{group}/{datasetId}. The dashboard query
    # identifies dataset 192 in the consumption category.
    groups_url = f"{BASE_URL}/kategorijos"
    try:
        groups_response = session.get(groups_url, timeout=45)
        groups_response.raise_for_status()
        groups = unwrap_list(groups_response.json())
        group_id = None
        for group in groups:
            label = " ".join(str(group.get(k, "")) for k in ("id", "name", "description")).lower()
            if "vartoj" in label or "consum" in label or "load" in label:
                group_id = str(group.get("id", ""))
                if group_id:
                    break
        if not group_id:
            group_id = "vartojimas"
        endpoint = f"{BASE_URL}/kategorijos/{group_id}/{DATASET_ID}"
        response = session.get(endpoint, params=params, timeout=90)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise SystemExit(
            f"Litgrid API request failed: {exc}\n"
            f"Check the current API docs and dashboard: "
            f"https://www.litgrid.eu/sistemos-duomenys?data-set-category=vartojimas&data-sets=192"
        ) from exc
    except ValueError as exc:
        raise SystemExit(f"Litgrid API did not return valid JSON: {exc}") from exc

    records = unwrap_list(payload)
    if not records:
        raise SystemExit(
            "Litgrid returned no records in the requested period or the response schema changed. "
            f"Inspect the dataset page: https://www.litgrid.eu/sistemos-duomenys?data-set-category=vartojimas&data-sets=192"
        )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = OUT_DIR / "litgrid_actual_national_consumption.json"
    raw_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    df = pd.DataFrame(records)
    if "utc" not in df.columns or "value" not in df.columns:
        raise SystemExit(f"Unexpected Litgrid columns: {list(df.columns)}. Raw JSON has been saved.")
    df["utc"] = pd.to_datetime(df["utc"], errors="coerce", utc=True)
    df["value_mw"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["utc", "value_mw"]).sort_values("utc")
    csv_path = OUT_DIR / "litgrid_actual_national_consumption.csv"
    df[["utc", "ltu", "value_mw"] if "ltu" in df.columns else ["utc", "value_mw"]].to_csv(csv_path, index=False)

    print(f"Fetched {len(df):,} Litgrid observations.")
    print("Requested UTC period:", params["fromUtc"], "to", params["toUtc"])
    print("Dataset:", DATASET_ID, "| system-level actual national consumption")
    print("Unit shown by the Litgrid system dashboard: MW")
    print("Saved raw JSON:", raw_path.relative_to(ROOT))
    print("Saved cleaned CSV:", csv_path.relative_to(ROOT))

if __name__ == "__main__":
    main()
