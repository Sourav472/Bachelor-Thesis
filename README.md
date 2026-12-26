# Lithuanian Electricity Generation: Reproducible Data Analysis

## Research question
**How does Lithuania's national electricity generation change over time, and what contribution do wind and solar power make to the generation mix?**

This project retrieves real, public electricity-generation observations from AB Litgrid, documents the source, cleans the downloaded data, and creates exploratory outputs.

## Data source
- Provider: AB Litgrid.
- Official open-data catalogue: https://www.litgrid.eu/atviru-duomenu-rinkiniai
- Dataset: **Faktinė nacionalinė saulės elektrinių gamyba** (Litgrid dataset ID 102). The page's embedded table describes the national generation series and its component series, including planned and actual national production, wind, solar, hydro, pumped-storage, storage, thermal and other sources.
- Official dataset page: https://www.litgrid.eu/atviru-duomenu-rinkiniai/faktine-nacionaline-saules-elektriniu-gamyba
- API endpoint documented by Litgrid: https://openapi.litgrid.eu/v1/kategorijos/gamyba/102
- Additional official source: ENTSO-E Transparency Platform, https://transparency.entsoe.eu/

The Litgrid page displays measurements in MW at 15-minute intervals. Confirm the exact API response schema and available period when running the code; do not infer units or series labels from column position alone.

## Research objectives
1. Retrieve the Litgrid public data.
2. Preserve the raw response and document retrieval metadata.
3. Inspect and normalize the time and measurement fields.
4. Calculate descriptive summaries for the observed series.
5. Visualize generation patterns over time and compare the available generation categories.

## Repository structure
```text
Bachelor-Thesis/
├── data/
│   └── README.md
├── notebooks/
│   └── 01_litgrid_generation_analysis.ipynb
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

## Run locally
Python 3.10 or newer is recommended.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python scripts/fetch_litgrid.py
python scripts/process_and_plot.py
jupyter notebook
```

Then open `notebooks/01_litgrid_generation_analysis.ipynb` and run all cells.

## Reproducibility notes
- Edit date range and dataset settings in `scripts/config.py`.
- The original API response is retained in `data/`; processing output is saved separately.
- The script records retrieval details and prints the resulting columns, row count and missing-value summary.
- Generated figures are saved in `figures/`.
- Commit code and analysis changes with meaningful Git messages.
- Never commit API keys, passwords, or other credentials.

## Limitations
This is a descriptive time-series study, not a causal analysis. Availability and schema of public API data may change. Always validate the live response, field descriptions, units, timestamps and time zone before reporting results. A successful download is not itself a research finding; interpretations must be based on the observations retrieved when the analysis is run.

## References
- AB Litgrid, Open data sets: https://www.litgrid.eu/atviru-duomenu-rinkiniai
- AB Litgrid, Actual national solar generation dataset page: https://www.litgrid.eu/atviru-duomenu-rinkiniai/faktine-nacionaline-saules-elektriniu-gamyba
- Litgrid API endpoint: https://openapi.litgrid.eu/v1/kategorijos/gamyba/102
- ENTSO-E Transparency Platform: https://transparency.entsoe.eu/
