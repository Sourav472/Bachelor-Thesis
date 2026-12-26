# Data directory

No synthetic or fabricated observations are stored here.

Run `python scripts/fetch_litgrid.py` from the repository root to download current, real records from Litgrid's public API. The downloader saves:
- `litgrid_solar_raw.json` — source response for dataset 102.
- `litgrid_wind_raw.json` — source response for dataset 106.

Then run `python scripts/process_and_plot.py` to create the combined processed CSV and daily summary.

Official source pages:
- Solar (102): https://www.litgrid.eu/atviru-duomenu-rinkiniai/faktine-nacionaline-saules-elektriniu-gamyba
- Wind (106): https://www.litgrid.eu/atviru-duomenu-rinkiniai/faktine-nacionaline-vejo-elektriniu-gamyba

API format and field definitions are documented in Litgrid's API instructions:
https://www.litgrid.eu/wp-content/uploads/2026/05/Open-data-API-instrukcijos.pdf

## Included historical source snapshot

`litgrid_source_snapshot_2026-12-07.csv` contains 26 actual wind and solar observations shown in Litgrid's public dataset table for 7 December 2026, from 09:15 through 15:30. Values are in MW. It is a selected, published webpage excerpt for offline demonstration and validation, not a complete API export and not a live feed. The webpage labels the time column but does not state its time zone in the displayed table, so the snapshot preserves the displayed timestamps without assigning a time zone.

Source page: https://www.litgrid.eu/atviru-duomenu-rinkiniai/faktine-nacionaline-saules-elektriniu-gamyba
