# Data sources

## ESO household electricity consumption

The main dataset is published by the State Data Agency and supplied by ESO.

- [Dataset 2740 — natural-person electricity consumption](https://data.gov.lt/datasets/2740/?resource_version=841)
- [CSV resource, version 841](https://data.gov.lt/datasets/2740/versions/841/dynamic-resource/FizAsmElektraSuvartojimas/csv/download/)
- Monthly data from January 2019.
- Geographic detail: 1 km grid cells.
- Licence: CC BY 4.0.

Download the source file:

```bash
python scripts/download_household_data.py
```

Inspect the CSV fields:

```bash
python scripts/prepare_household_series.py --describe
```

The raw download is stored in this directory. The processed monthly series is saved in `data/processed/`.

The dataset description notes that negative readings may occur after meter corrections and that recorded consumption may be affected by declarations and household solar generation. These cases should be considered when interpreting the analysis.

## National electricity-system data

- Litgrid: https://www.litgrid.eu/sistemos-duomenys?data-set-category=vartojimas&data-sets=192
- ENTSO-E: https://transparency.entsoe.eu/

The national electricity-system series are processed separately from the household dataset.
