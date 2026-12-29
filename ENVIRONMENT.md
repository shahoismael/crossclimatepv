# Environment and run order

MATLAB R2025b with the Deep Learning Toolbox, and Python 3.10 with the packages in
`requirements.txt`.

Set `CROSSCLIMATEPV_DATA` to the folder that holds the four source archives, or place
them in `data/`:

```
1_DKASC_AliceSprings_AU/   90-Site_DKA-M3_A-Phase.csv (array 14)
2_HKUST_Rooftop_HK/
3_Ausgrid_Sydney_AU/
4_PVDAQ_NREL_US/
```

```powershell
$env:CROSSCLIMATEPV_DATA = "D:\pv_data"
```

Run all scripts from the folder `code/`. Working files are written to the data folder,
results to `results/` and figures to `figures/`.

## 1. Data

| Script | Purpose |
|---|---|
| `import_dkasc.py`, `import_ausgrid.py`, `import_pvdaq.py` | import, clean and split three archives |
| `run_harmonization.m`, `phase2_protocol_design.m` | import and split HKUST |
| `export_protocol.py` | files in `protocol/` |
| `make_series.py` | normalized power of the scored sites |

## 2. Neural networks

| Script | Purpose |
|---|---|
| `phase6a_build_transfer_cache.m` | model inputs, native intervals |
| `phase6b_run_transfer_matrix.m` | transfer matrix with untuned settings (Control G) |
| `phase7_tune_hyperparams.m` | 12 configurations per network, HKUST only |
| `phase6b_run_transfer_matrix.m` | run again; now uses the tuned settings |
| `v4_rows.py`, `build_v4_sets.py`, `run_v4.m` | 30 min data and longer horizons |
| `build_v6_sets.py DKASC HKUST Ausgrid PVDAQ`, `run_v6.m` | remaining networks, more seeds, Controls I and J |

`run_v4.m` and `run_v6.m` can be stopped and started again.

## 3. Gradient boosting and analysis

| Script | Purpose |
|---|---|
| `v6_gbm.py` | gradient boosting for all conditions |
| `v6_rows.py`, `v6_stats.py` | reference forecasts, and squared errors by site and week |
| `v6_tables.py`, `v6_intervals.py` | pooled gaps and 95% intervals |
| `v6_more.py`, `v6_bias.py` | controls A, G and H, errors, variable periods, zones, tests, bias |
| `v6_controls.py c15`, `v6_controls.py m30` | Controls B, D, E and the capacity check |
| `irradiance_control.py`, `weather_inputs.py` | Control F and weather inputs |
| `v6_checks.py` | negative forecasts and Ausgrid homes without output |
| `v6_site_results.py`, `v6_write_tables.py`, `make_figures.py` | site results, tables and figures |

## Names of the data sets

| Prefix | Meaning |
|---|---|
| `c15` | one step ahead, native interval (15 min; 30 min for Ausgrid) |
| `m30` | one step ahead, data averaged to 30 min |
| `h30`, `h60`, `h180` | 30, 60 and 180 min ahead, native interval |
| `g180` | 180 min ahead, data averaged to 30 min |
| `p1`, `p180` | one step and 180 min ahead, 30 min data, site clear-sky profile (Control J) |
| `un` | untuned settings (Control G) |

`LOCO_X` means training on the three archives other than X. A `~` at the end of a test
set means that the day of year was shifted by half a year (Control I).

## Note on this release

The networks were trained in several runs in December 2026. The scripts
here follow the same steps in one order, with paths and comments tidied. The analysis
scripts reproduce the tables and figures of the paper from the stored forecasts. The
whole sequence has not been repeated from the source data in a single run, so small
differences between runs are possible.
