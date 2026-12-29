# Changelog

Versions follow [Semantic Versioning](https://semver.org/). Results from different
major versions are not comparable.

## [2.0.0] - 2026-12-29

Corrected data, new experiments and new results. **Versions 1.x should not be used.**

### Fixed

- DKASC: missing meter readings had been counted as zero, and the system used had
  tracker and inverter faults. It is replaced by array 14, a fixed 5.4 kW system.
- Ausgrid: the import read the household consumption channel (GC). It now reads
  gross solar generation (GG).
- PVDAQ: site totals and component meters had been added together, and a change of
  unit in 2018 at three systems was missed. All eight systems are scored.
- HKUST: energy per 15 min interval had been read as power in kW. Skill scores were
  not affected.

### Added

- Clear-sky persistence and a combined reference forecast.
- Horizons of 60 and 180 min for all transfers, and all archives at 30 min.
- Controls H (archive removal), I (seasons aligned) and J (site clear-sky profile as
  input).
- Confidence intervals from resampled sites, weeks and seeds.
- Errors for each site, model and seed in `results/site_results.csv.gz`.

### Changed

- All scripts are in `code/`. All files in `protocol/` and `results/` are new.

### Removed

- Rare-event labels, leaderboard and the scripts and results of versions 1.x.

## [1.1.0] - 2026-09-10

Project renamed from SolarBench. Control F added. Superseded by 2.0.0.

## [1.0.0] - 2026-08-13

First release. Superseded by 2.0.0.

[2.0.0]: https://github.com/shahoismael/crossclimatepv/releases/tag/v2.0.0
[1.1.0]: https://github.com/shahoismael/crossclimatepv/releases/tag/v1.1.0
[1.0.0]: https://github.com/shahoismael/crossclimatepv/releases/tag/v1.0.0
