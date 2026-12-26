from datetime import datetime, timedelta, timezone

BASE_URL = "https://openapi.litgrid.eu/v1/kategorijos/gamyba"
DATASETS = {
    "solar": 102,  # Litgrid: actual national solar generation
    "wind": 106,   # Litgrid: actual national wind generation
}
DAYS_BACK = 30
REQUEST_TIMEOUT_SECONDS = 60

def query_dates():
    """Return UTC bounds covering the last DAYS_BACK complete days."""
    now = datetime.now(timezone.utc)
    end = now.replace(hour=0, minute=0, second=0, microsecond=0)
    start = end - timedelta(days=DAYS_BACK)
    fmt = lambda value: value.strftime("%Y-%m-%dT%H:%M:%SZ")
    return fmt(start), fmt(end)
