# Development of an Interactive Electricity Consumption Analysis and Forecasting System in Lithuania

## Research aim

The project examines household electricity-consumption patterns in Lithuania and develops a model for forecasting monthly consumption. The analysis is presented through an interactive dashboard.

**Research question:** How accurately can monthly household electricity consumption in Lithuania be forecast from historical consumption patterns, and how can the results be presented in an interactive analysis dashboard?

### Objectives

1. Obtain and prepare monthly household electricity-consumption data.
2. Explore long-term and seasonal consumption patterns.
3. Build and evaluate a forecasting model against a seasonal-naive benchmark.
4. Present the historical data and forecast in an interactive dashboard.
5. Compare household-level data with national electricity-system consumption data.

## Data sources

### Household electricity consumption — primary dataset

The main dataset is published by the State Data Agency and supplied by ESO.

- Dataset: [Electricity consumption data of natural persons](https://data.gov.lt/datasets/2740/?resource_version=841)
- Dataset ID: 2740; resource version: 841.
- Coverage: from January 2019.
- Frequency: monthly.
- Geographic detail: 1 km grid cells in the LKS-94 coordinate system.
- Licence: Creative Commons Attribution 4.0.
- [Download CSV](https://data.gov.lt/datasets/2740/versions/841/dynamic-resource/FizAsmElektraSuvartojimas/csv/download/)

The dataset includes aggregated household-consumption information. The portal notes that negative values may occur after meter corrections and that reported values can be affected by incorrect declarations or household solar installations. These observations are retained for inspection during data preparation.

The downloaded file is inspected before processing. The date and consumption fields are selected from the actual CSV column names, and the measurement unit is checked against the dataset documentation.

### Litgrid — national electricity consumption

Litgrid data are used for a separate analysis of electricity demand in the national power system.

- [Litgrid system data](https://www.litgrid.eu/sistemos-duomenys?data-set-category=vartojimas&data-sets=192)
- [Litgrid Open Data API](https://openapi.litgrid.eu/v1)
- [API instructions](https://www.litgrid.eu/wp-content/uploads/2026/05/Open-data-API-instrukcijos.pdf)

The selected series is actual national electricity consumption (dataset 192). The Litgrid dashboard presents this series in MW at 15-minute intervals. It is analysed separately from monthly household consumption.

### ENTSO-E — optional comparison

ENTSO-E provides actual total-load data for Lithuania through its [Transparency Platform](https://transparency.entsoe.eu/).

- API: https://web-api.tp.entsoe.eu/api
- Lithuania bidding zone: 10YLT-1001A0008Q.
- Actual Total Load: document type A65, process type A16.

An ENTSO-E API token is required. Add it to a local `.env` file using the format shown in `.env.example`. Do not upload the token to GitHub.

## Project structure

```text
Bachelor-Thesis/
├── app.py
├── data/
│   ├── raw/
│   └── processed/
├── figures/
├── notebooks/
│   └── 01_household_consumption_forecasting.ipynb
├── reports/
│   ├── methodology.md
│   └── literature_references.md
├── scripts/
│   ├── download_household_data.py
│   ├── prepare_household_series.py
│   ├── train_forecast.py
│   ├── fetch_litgrid_load.py
│   └── fetch_entsoe_actual_load.py
├── .env.example
├── .gitignore
└── requirements.txt
```

## Installation

Python 3.10 or later is required.

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Household data analysis

Run the following commands from the repository directory:

```powershell
python scripts/download_household_data.py
python scripts/prepare_household_series.py --describe
python scripts/prepare_household_series.py
python scripts/train_forecast.py
streamlit run app.py
```

The first preparation command displays the CSV column names and sample records. If the date or consumption columns are not identified automatically, specify their exact names:

```powershell
python scripts/prepare_household_series.py --month-column "column_name" --value-column "column_name"
```

The preparation script also supports separate year and month columns using `--year-column` and `--month-number-column`.

## Litgrid data processing

To retrieve the latest 14 days of actual national electricity consumption:

```powershell
python scripts/fetch_litgrid_load.py --days 14
```

The script saves the original API response and a processed CSV in `data/raw/`.

## ENTSO-E data processing

After obtaining an API token, create a local `.env` file containing:

```text
ENTSOE_API_TOKEN=your_token
```

Then run:

```powershell
python scripts/fetch_entsoe_actual_load.py --days 7
```

## Forecasting approach

Monthly observations are used to create lag and calendar features. A Random Forest regression model is evaluated against a seasonal-naive forecast, which uses the value from the same month in the previous year. The final 12 months are used for chronological testing.

The models are compared using mean absolute error (MAE), root mean squared error (RMSE) and symmetric mean absolute percentage error (sMAPE). The model with the lower validation MAE is used to produce a 12-month forecast.

## Generated files

- `data/raw/household_electricity_raw.csv`
- `data/processed/monthly_household_consumption.csv`
- `data/processed/forecast_next_12_months.csv`
- `reports/model_metrics.json`
- `figures/household_consumption_forecast.png`
- `data/raw/litgrid_actual_national_consumption.csv` (after the Litgrid script)
- `data/raw/entsoe_actual_total_load.csv` (after the ENTSO-E script)

## References

The research literature and data-source links are listed in [reports/literature_references.md](reports/literature_references.md).
