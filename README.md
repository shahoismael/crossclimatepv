# CrossClimatePV

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21918701.svg)](https://doi.org/10.5281/zenodo.21918701)
[![Release](https://img.shields.io/github/v/release/shahoismael/crossclimatepv)](https://github.com/shahoismael/crossclimatepv/releases)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-split%20labels-yellow)](https://huggingface.co/datasets/shahoismael/crossclimatepv-protocol)
[![Code license](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Data license](https://img.shields.io/badge/derived%20data-CC--BY--4.0-blue.svg)](LICENSE-DATA)
[![MATLAB](https://img.shields.io/badge/MATLAB-R2025b-orange.svg)](ENVIRONMENT.md)
[![Python](https://img.shields.io/badge/Python-3.10-3776AB.svg)](requirements.txt)
[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6403--7748-A6CE39.svg)](https://orcid.org/0000-0002-6403-7748)

An open benchmark that measures how much skill photovoltaic power forecasting
models lose at new sites, and tests why. Models are trained on one public archive
and tested on all four, under one protocol.

> **Use version 2.0.0 or later.** Versions 1.x contained errors in the imported
> data, and their results should not be used. See [CHANGELOG.md](CHANGELOG.md).

## Data

| Archive | Location | Köppen zone | Sites | Scored | Interval | Rows |
|---|---|---|---|---|---|---|
| DKASC (array 14) | Alice Springs, Australia | BWh | 1 | 1 | 15 min | 584,689 |
| HKUST | Hong Kong | Cwa | 60 | 37 | 15 min | 4,711,971 |
| Ausgrid | Sydney region, Australia | Cfa | 300 | 299 | 30 min | 15,778,512 |
| PVDAQ | United States | BSk, BWh, Cfa, Dfb | 8 | 8 | 15 min | 2,326,533 |
| Total | | 5 zones | 369 | 345 | | 23,401,705 |

**No source data are included.** Obtain each archive from its provider. Links and
terms are in [LICENSE-DATA](LICENSE-DATA).

## Protocol

- **Splits:** chronological 70/15/15, no shuffling. Each PVDAQ system is split on its
  own record.
- **Normalization:** power divided by the 99.5th percentile of positive output of the
  site.
- **Models:** MLP, LSTM, Transformer and gradient boosting, with at most 100,000
  training examples.
- **Horizons:** one step (15 or 30 min), 30, 60 and 180 min.
- **References:** persistence, clear-sky persistence, and a combination of clear-sky
  persistence with the average conditions of the site.
- **Skill score:** `1 - RMSE_model / RMSE_reference`, per site, on the same records.
- **Seeds:** 42, 7 and 123, and also 2024 and 99 for the one-step transfer matrix.

## Main results

The transfer gap is the pooled skill in the training archive minus the pooled skill in
the other archives, relative to persistence.

| Condition | MLP | LSTM | Transformer | Gradient boosting |
|---|---|---|---|---|
| One step, native intervals | 0.081 | 0.135 | 0.224 | 0.107 |
| One step, all archives at 30 min | 0.037 | 0.065 | 0.073 | 0.056 |
| 180 min, native intervals | 0.094 | 0.133 | 0.140 | 0.114 |
| 180 min, 30 min data and site clear-sky profile | 0.022 | 0.015 | 0.022 | 0.036 |

All tables are in [results/tables.md](results/tables.md) and
[results/supporting_tables.md](results/supporting_tables.md).

## Contents

```
code/       data import, networks, gradient boosting, controls, statistics, figures
protocol/   split dates, site capacities, list of scored sites
results/    result files, tables, and errors for each site, model and seed
data/       empty; place the source archives here
```

`results/site_results.csv.gz` has one row for each test site, model, seed, training set
and test set. [ENVIRONMENT.md](ENVIRONMENT.md) explains the names of the sets.

The split label of every record is on
[Hugging Face](https://huggingface.co/datasets/shahoismael/crossclimatepv-protocol).

## How to reproduce

1. Download the four archives and place them in `data/`, or set the environment
   variable `CROSSCLIMATEPV_DATA` to their folder.
2. Install the Python packages with `pip install -r requirements.txt`.
3. Run the scripts in the order given in [ENVIRONMENT.md](ENVIRONMENT.md).

## Citation

> Ismael Hassen, S. (2026). *CrossClimatePV* (Version 2.0.0) [Software and data].
> Zenodo. https://doi.org/10.5281/zenodo.21918701

The paper is in preparation, and its reference will be added here. See
[CITATION.cff](CITATION.cff).

## License

Code: [Apache-2.0](LICENSE). Derived protocol and result files:
[CC BY 4.0](LICENSE-DATA), subject to the terms of each source archive.
