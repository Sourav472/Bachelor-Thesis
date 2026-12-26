"""Download real wind and solar observations from Litgrid's public Open Data API."""
import json
from pathlib import Path

import requests

from config import BASE_URL, DATASETS, REQUEST_TIMEOUT_SECONDS, query_dates

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    from_utc, to_utc = query_dates()
    session = requests.Session()
    session.headers.update({"Accept": "application/json", "User-Agent": "Bachelor-Thesis-Reproducible-Research/1.0"})

    for name, dataset_id in DATASETS.items():
        url = f"{BASE_URL}/{dataset_id}"
        params = {"fromUtc": from_utc, "toUtc": to_utc, "order": "asc"}
        print(f"\nDownloading {name} series (dataset {dataset_id})")
        print(f"GET {url}  params={params}")
        try:
            response = session.get(url, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
            response.raise_for_status()
            payload = response.json()
        except requests.RequestException as exc:
            raise RuntimeError(f"Litgrid API request failed for {name}: {exc}") from exc
        except ValueError as exc:
            raise RuntimeError(f"Litgrid returned a non-JSON response for {name}.") from exc

        if isinstance(payload, dict):
            # Some APIs wrap the result array. Accept common wrapper names.
            for key in ("data", "items", "results", "records"):
                if isinstance(payload.get(key), list):
                    payload = payload[key]
                    break
        if not isinstance(payload, list):
            raise ValueError(f"Unexpected {name} response: expected a JSON array, got {type(payload).__name__}.")
        if payload and not all(isinstance(row, dict) for row in payload):
            raise ValueError(f"Unexpected {name} response: array entries are not JSON objects.")

        out = DATA_DIR / f"litgrid_{name}_raw.json"
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Saved {len(payload):,} records to {out.relative_to(ROOT)}")
        if payload:
            print("Example record:", payload[0])
        else:
            print("Warning: API returned zero records for this period.")

    print(f"\nRequested period UTC: {from_utc} through {to_utc}")
    print("Next step: python scripts/process_and_plot.py")

if __name__ == "__main__":
    main()
