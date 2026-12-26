# Research methodology

## Research question

How accurately can monthly household electricity consumption in Lithuania be forecast from historical consumption patterns, and how can the results be presented in an interactive analysis dashboard?

## Data

The main source is the State Data Agency dataset of ESO electricity consumption by natural persons (dataset 2740, resource version 841). The data are reported monthly and use 1 km geographic grid cells. The published time coverage begins on 1 January 2019.

The date and consumption fields, together with the measurement unit, are identified from the downloaded CSV and its metadata before analysis.

Litgrid's actual national electricity-consumption series and, where API access is available, ENTSO-E actual total load are used for separate national-system comparisons. These sources are not combined with the monthly household records because their coverage, aggregation level and measurement interval differ.

## Data preparation

1. Download and retain the original household dataset.
2. Inspect the CSV fields and identify the date and consumption columns.
3. Convert the observations to a monthly time index.
4. Convert consumption values to numeric values and report invalid records.
5. Identify negative observations and retain them for review.
6. Aggregate the selected consumption values by month and save the processed series.

## Forecasting

A Random Forest regression model is developed using monthly lag values, moving averages and calendar-month features. The model is compared with a seasonal-naive benchmark that uses the observation from 12 months earlier.

The final 12 available observations are reserved for chronological evaluation. Forecasts over this period are generated recursively. Model performance is compared using MAE, RMSE and sMAPE. The model with the lower validation MAE is then used to forecast the next 12 months.

## Dashboard

The Streamlit dashboard presents the historical monthly series, the 12-month forecast and model evaluation metrics. When Litgrid data have been downloaded, the dashboard also displays the national electricity-consumption series separately.

## Scope

The household dataset is aggregated by month and 1 km grid cell; it does not represent a continuous smart-meter record for an individual household. Litgrid and ENTSO-E describe national system load and are used as contextual data sources rather than as household-consumption observations.
