# Scripts and derived tables for "Measured multi-community yield and monthly availability of photovoltaics in Alaska's diesel microgrids"

Author: Gang Wang, WG Solar Pte Ltd, Singapore.

Full deposit (scripts, derived tables, cached reference data): Zenodo DOI 10.5281/zenodo.25321112 — https://zenodo.org/records/25321112

Measured April–September PV output in nine remote Alaskan diesel communities (35 community-years, 2013–2026) from public Power Cost Equalization monthly reports, compared with a weather-adjusted PVWatts reference. Median measured output was 86% of expected; energy-weighted, 92%.

Contents: scripts/ (analysis code), tables/ (monthly measured-to-expected ratios for 210 community-months, village and community-year results), data/ (community-year gate table). Raw PCE reports are not redistributed.

Licence: derived tables CC BY 4.0; scripts MIT (see LICENSE-scripts.txt).

Run: see `REPRODUCTION.md`. The scripts need Python 3 with numpy and pandas, and a clone of the public PCE repository.

Check (17 December 2026): the four scripts were run on commit d1ab98a of that repository. The seven tables they write are byte-identical to the files in `tables/`.

AI tools, including Claude, helped write the code and this documentation; see `AI_ASSISTANCE.md`.
