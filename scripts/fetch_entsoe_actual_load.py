"""Optional ENTSO-E actual total load download for Lithuania (requires API token)."""
from pathlib import Path
from datetime import datetime, timedelta, timezone
import argparse
import os
import xml.etree.ElementTree as ET
import requests
import pandas as pd
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "raw"
API_URL = "https://web-api.tp.entsoe.eu/api"
LITHUANIA_EIC = "10YLT-1001A0008Q"

def local_name(tag):
    return tag.rsplit("}", 1)[-1]

def child_text(element, wanted):
    for child in element.iter():
        if local_name(child.tag) == wanted and child.text:
            return child.text.strip()
    return None

def parse_resolution(value):
    # ENTSO-E ISO 8601 durations commonly use PT15M, PT30M or PT60M.
    if not value or not value.startswith("PT"):
        raise ValueError(f"Unsupported ENTSO-E period resolution: {value}")
    duration = value[2:]
    if duration.endswith("M"):
        return timedelta(minutes=int(duration[:-1]))
    if duration.endswith("H"):
        return timedelta(hours=int(duration[:-1]))
    raise ValueError(f"Unsupported ENTSO-E period resolution: {value}")

def parse_xml(xml_text):
    root = ET.fromstring(xml_text)
    rows = []
    for ts in root.iter():
        if local_name(ts.tag) != "TimeSeries":
            continue
        for period in ts.iter():
            if local_name(period.tag) != "Period":
                continue
            start_text = child_text(period, "start")
            resolution = parse_resolution(child_text(period, "resolution"))
            if not start_text:
                continue
            start = pd.to_datetime(start_text, utc=True)
            for point in period.iter():
                if local_name(point.tag) != "Point":
                    continue
                position = child_text(point, "position")
                quantity = child_text(point, "quantity")
                if position is None or quantity is None:
                    continue
                timestamp = start + (int(position) - 1) * resolution
                rows.append({
                    "utc": timestamp,
                    "actual_total_load_mw": float(quantity),
                })
    if not rows:
        raise ValueError("No ENTSO-E time-series points found in XML response.")
    return pd.DataFrame(rows).drop_duplicates(subset=["utc"]).sort_values("utc")

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=7)
    args = parser.parse_args(argv)
    if args.days < 1 or args.days > 30:
        raise SystemExit("--days must be between 1 and 30 for a bounded API request.")

    load_dotenv(ROOT / ".env")
    token = os.getenv("ENTSOE_API_TOKEN")
    if not token:
        raise SystemExit(
            "ENTSOE_API_TOKEN is not set. Create .env from .env.example and add your personal token. "
            "ENTSO-E API access requires registration and API authorisation."
        )

    end = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    start = end - timedelta(days=args.days)
    params = {
        "securityToken": token,
        "documentType": "A65",          # Actual Total Load
        "processType": "A16",           # Realised
        "outBiddingZone_Domain": LITHUANIA_EIC,
        "periodStart": start.strftime("%Y%m%d%H%M"),
        "periodEnd": end.strftime("%Y%m%d%H%M"),
    }
    try:
        response = requests.get(API_URL, params=params, timeout=90)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise SystemExit(f"ENTSO-E API request failed: {exc}") from exc

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = OUT_DIR / "entsoe_actual_total_load.xml"
    raw_path.write_bytes(response.content)
    df = parse_xml(response.text)
    csv_path = OUT_DIR / "entsoe_actual_total_load.csv"
    df.to_csv(csv_path, index=False)
    print(f"Fetched {len(df):,} Lithuania actual-load observations.")
    print("Saved XML:", raw_path.relative_to(ROOT))
    print("Saved CSV:", csv_path.relative_to(ROOT))

if __name__ == "__main__":
    main()
