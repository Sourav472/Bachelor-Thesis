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
