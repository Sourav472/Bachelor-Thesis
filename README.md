# Lithuania Wind and Solar Electricity Generation

## Research question
**How do actual wind and solar electricity generation levels in Lithuania vary over time, and how do their generation patterns compare?**

The project uses the public AB Litgrid Open Data API to retrieve actual national wind and solar electricity generation observations, clean the returned records, combine them by timestamp, and create descriptive visualizations.

## Verified data sources
Litgrid provides public, unauthenticated API access. According to its API instructions, requests use the base URL `https://openapi.litgrid.eu/v1`; complete dataset records are retrieved through `GET /kategorijos/{group}/{datasetId}`. Optional date filters are `fromUtc` and `toUtc` (ISO 8601 UTC strings); `order` accepts `asc` or `desc`. The documented records contain `id`, `value`, `ltu`, and `utc` fields. The public API has a shared rate limit, so this project requests each series once per run.

| Series | Litgrid dataset ID | Official page |
|---|---:|---|
| Actual national solar generation | 102 | https://www.litgrid.eu/atviru-duomenu-rinkiniai/faktine-nacionaline-saules-elektriniu-gamyba |
| Actual national wind generation | 106 | https://www.litgrid.eu/atviru-duomenu-rinkiniai/faktine-nacionaline-vejo-elektriniu-gamyba |

API endpoints:
- Solar: https://openapi.litgrid.eu/v1/kategorijos/gamyba/102
- Wind: https://openapi.litgrid.eu/v1/kategorijos/gamyba/106
- API instructions: https://www.litgrid.eu/wp-content/uploads/2026/05/Open-data-API-instrukcijos.pdf
- Open data catalogue: https://www.litgrid.eu/atviru-duomenu-rinkiniai

Litgrid's catalogue describes these series as national generation, including generation in the distribution network. The public chart displays power in MW at 15-minute intervals. The API documentation distinguishes local time (`ltu`) and UTC (`utc`); the analysis retains both where supplied.

## Project structure
```text
Bachelor-Thesis/
├── data/
│   └── README.md
├── notebooks/
│   └── 01_litgrid_wind_solar_analysis.ipynb
├── scripts/
│   ├── config.py
│   ├── fetch_litgrid.py
│   └── process_and_plot.py
├── figures/
│   └── README.md
├── reports/
│   └── README.md
├── requirements.txt
├── .gitignore
└── README.md
```

## Run the analysis
Python 3.10+ is recommended. Run these commands from the repository root.

```bash
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
python scripts/fetch_litgrid.py
python scripts/process_and_plot.py
jupyter notebook
```

Open `notebooks/01_litgrid_wind_solar_analysis.ipynb` and select **Run All**.

The default retrieval window is the most recent 30 complete days in UTC. Change `DAYS_BACK` in `scripts/config.py` to retrieve a different window. The fetch script saves the original API JSON responses in `data/`; the processing script creates:
- `data/litgrid_wind_solar_processed.csv`
- `data/litgrid_source_snapshot_2026-12-07.csv` — dated real-data excerpt for offline validation and exam fallback.\n- `data/daily_summary.csv`
- `figures/wind_solar_generation_timeseries.png`
- `figures/daily_mean_generation.png`

## Offline demonstration fallback\nA selected historical excerpt of 26 real Litgrid table rows (7 December 2026, 09:15–15:30) is included in `data/litgrid_source_snapshot_2026-12-07.csv`. It can be processed without internet using:\n\n```bash\npython scripts/process_source_snapshot.py\n```\n\nThis fallback is explicitly a dated webpage snapshot, not a live API request. It is attributed in `data/README.md`.\n\n## Method\n1. Retrieve the two Litgrid series using their documented dataset IDs and UTC date filters.
2. Preserve each unmodified API response for traceability.
3. Validate and parse the timestamp and measured-value fields.
4. Join wind and solar records by UTC timestamp.
5. Check missing values and duplicate timestamps.
6. Calculate daily mean generation (MW) and create time-series and comparison plots.

## Reproducibility and interpretation
- The code always retrieves live data when run; it does not manufacture sample observations.
- Record the retrieval period and retrieval date for any report or exam demonstration.
- Verify that both API requests succeeded and inspect the first few rows before interpreting the output.
- Interpret negative, zero, or missing values according to Litgrid's metadata; do not silently replace them.
- These are power measurements in MW, not energy totals in MWh.
- The analysis is descriptive and does not establish causal relationships.
- Do not commit credentials or secrets. Litgrid's documented open API does not require an API key.

## What to demonstrate in the exam
1. Open `scripts/fetch_litgrid.py` and explain the two API requests.
2. Run `python scripts/fetch_litgrid.py` and show the raw JSON files created in `data/`.
3. Run `python scripts/process_and_plot.py` and show the processed CSV, daily summary and figures.
4. Open the notebook, run all cells, and explain the research question, data fields, cleaning and plots.

**Execution note:** The repository contains live-data retrieval and processing code. Run it on a computer with internet access before the exam to confirm the API response and generate current data outputs. No analysis results are asserted until the live data have been retrieved and processed.

## References
- AB Litgrid, open data catalogue: https://www.litgrid.eu/atviru-duomenu-rinkiniai
- AB Litgrid, actual national solar generation: https://www.litgrid.eu/atviru-duomenu-rinkiniai/faktine-nacionaline-saules-elektriniu-gamyba
- AB Litgrid, actual national wind generation: https://www.litgrid.eu/atviru-duomenu-rinkiniai/faktine-nacionaline-vejo-elektriniu-gamyba
- AB Litgrid, Open Data API instructions: https://www.litgrid.eu/wp-content/uploads/2026/05/Open-data-API-instrukcijos.pdf
