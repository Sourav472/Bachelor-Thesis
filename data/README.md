# Data directory

## Primary: ESO household electricity consumption (dataset 2740)

Official source:
https://data.gov.lt/datasets/2740/?resource_version=841

Direct CSV download:
https://data.gov.lt/datasets/2740/versions/841/dynamic-resource/FizAsmElektraSuvartojimas/csv/download/

The portal states monthly records from 1 January 2019 on a 1 km LKS-94 grid. The publisher is the State Data Agency and the original source is ESO. The portal lists CC BY 4.0. It also notes that negative readings may occur due to meter corrections and that rooftop solar/declaration issues may cause reported values to differ from actual consumption.

Run:
```bash
python scripts/download_household_data.py
python scripts/prepare_household_series.py --describe
```

The raw CSV is saved under data/raw/. It is intentionally not committed because the download is large and should be refreshed from the authoritative source. Confirm the exact date, consumption and unit columns against the downloaded header/schema. The preparation script accepts explicit column names if automatic detection is not unambiguous.

## Additional system-level context

- Litgrid actual national consumption dashboard: https://www.litgrid.eu/sistemos-duomenys?data-set-category=vartojimas&data-sets=192
- Litgrid public API: https://openapi.litgrid.eu/v1
- ENTSO-E Transparency Platform: https://transparency.entsoe.eu/

Litgrid and ENTSO-E data represent national system load (MW, typically sub-hourly), not the household monthly consumption target. Keep the sources in separate files and analyses.
