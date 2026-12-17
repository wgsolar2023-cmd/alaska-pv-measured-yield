# Scripts and derived tables for "Measured multi-community yield and monthly availability of photovoltaics in Alaska's diesel microgrids"

Author: Gang Wang, WG Solar Pte Ltd, Singapore.

## Licences
- Author-created tables, README and text: CC BY 4.0.
- Scripts in `scripts/`: MIT (see `LICENSE-scripts.txt`).
- `reference_cache/` holds outputs of third-party services (NREL PVWatts, NASA POWER). They are cached so that the run can be repeated; they stay under those providers' terms and are not covered by the author's licences.

## Environment tested
Python 3.13, pandas 3.1, NumPy 2.5. Run each script from any folder; all paths are arguments.

## Raw data (not redistributed)
Public PCE monthly reports: Alaska Center for Energy and Power, `acep-uaf/ak-energy-statistics`, commit d1ab98a0323b059e45ff0b2dae0f322da5d7cb27 (8 December 2026). Clone it and pass its folder to the scripts. Borough assembly packets and the DOE report used for a few months are cited in the paper.

## Reproduce
```
mkdir out
python scripts/07_yield_loss_v4.py <PCE clone> reference_cache data/village_years_gate_v4.csv out
python scripts/pv_share.py <PCE clone> out/village_year_results_v4.csv out
python scripts/table4_extra_scenarios.py out reference_cache data/noorvik_azimuth_60tilt.csv out/table4_extra_scenarios.csv
python scripts/fuel_per_sold.py <PCE clone> out/pv_share_v7.csv out
```
Checked on 17 December 2026: the outputs of `07_yield_loss_v4.py` for `village_results_v4.csv`, `village_year_results_v4.csv` and `sensitivity_v4.csv` were byte-identical to `tables/`, `pv_share.py` reproduced `tables/pv_share_by_community_v7.csv` byte for byte and writes `tables/pv_share_v7.csv` (community-year values, 6 decimals), and `fuel_per_sold.py`, reading that file, reproduced `tables/fuel_per_sold_v8.csv` byte for byte, and `table4_extra_scenarios.py` reproduced the five extra rows of Table 4 to the printed precision.

## What each paper result comes from
| Paper item | Source in this deposit |
|---|---|
| Table 1 (capacities and sources) | `tables/capacity_sources.csv` |
| Fig. 1, monthly ratios | `tables/monthly_ratios_210_community_months.csv` (ratios to 2 decimals) |
| Tables 2-3, community results | `tables/village_results_v4.csv`, `tables/village_year_results_v4.csv` (script 07) |
| Table 4, sensitivity | All rows are reproduced: thresholds, tilt 30 and 60, no weather adjustment, Deering 59.6 kW, Noorvik 23 kW alone, the doubtful years, leave-one-out, borough months and Noatak 2025 from `tables/sensitivity_v4.csv` (script 07); PVGIS-ERA5, Noorvik semicircle and full circle, Noorvik 23 kW with Shungnak-Kobuk 233 kW, and the sample without the nine seasons with PV filed as wind from `tables/table4_extra_scenarios.csv` (script `table4_extra_scenarios.py`). The PVWatts values for azimuth 225 and 270 degrees at 60 degree tilt in `data/noorvik_azimuth_60tilt.csv` were entered by hand from PVWatts output; the cache holds no JSON for them. |
| Table 5 | `tables/pv_share_by_community_v7.csv`, `tables/pv_share_v7.csv` (community-year values; script `pv_share.py`) |
| Table 6 | `tables/fuel_per_sold_v8.csv` (script `fuel_per_sold.py`) |

The analysis log `provenance_log_NOT_RUNNABLE.py` is only in the Zenodo deposit (https://doi.org/10.5281/zenodo.25321112). It is a record and cannot be run.

## Reference method
PVWatts v8.5.0 (NSRDB, south-facing, 45 degree tilt, open rack, 14 % losses) per kW, multiplied by the monthly NASA POWER GHI factor (year-month GHI divided by the 2005-2025 mean of the same month).
