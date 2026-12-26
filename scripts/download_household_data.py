"""Download the public ESO household electricity CSV from data.gov.lt."""
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "raw"
OUT_FILE = OUT_DIR / "household_electricity_raw.csv"
SOURCE_URL = (
    "https://data.gov.lt/datasets/2740/versions/841/dynamic-resource/"
    "FizAsmElektraSuvartojimas/csv/download/"
)

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("Downloading ESO household electricity dataset 2740...")
    print("Source:", SOURCE_URL)
    try:
        with requests.get(
            SOURCE_URL,
            headers={"User-Agent": "Bachelor-Thesis-Reproducible-Research/1.0"},
            stream=True,
            timeout=(20, 300),
        ) as response:
            response.raise_for_status()
            content_type = response.headers.get("Content-Type", "")
            first_chunk = True
            total = 0
            with OUT_FILE.open("wb") as target:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        target.write(chunk)
                        total += len(chunk)
                        if first_chunk:
                            first_chunk = False
                            # HTML often indicates an expired/invalid download link.
                            if chunk.lstrip().lower().startswith((b"<!doctype html", b"<html")):
                                raise RuntimeError(
                                    "The portal returned an HTML page instead of CSV. "
                                    "Open the dataset page and use its CSV download link."
                                )
    except requests.RequestException as exc:
        raise SystemExit(f"Download failed: {exc}") from exc

    if total < 100:
        raise SystemExit("The downloaded file is unexpectedly small; check the source page.")
    print(f"Saved {total:,} bytes to {OUT_FILE.relative_to(ROOT)}")
    print("Content-Type:", content_type or "not supplied")
    print("Next: python scripts/prepare_household_series.py --describe")

if __name__ == "__main__":
    main()
