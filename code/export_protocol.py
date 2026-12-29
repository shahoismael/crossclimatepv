#!/usr/bin/env python3
"""Writes the derived protocol files in protocol/: split dates and site capacities.
No measurements are exported."""

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROTOCOL_IN = Path(os.environ.get("CROSSCLIMATEPV_DATA", HERE.parent / "data")) / "protocol"
OUT = HERE.parent / "protocol"

DATASETS = {
    "DKASC":   "dataset1_DKASC_15min_labeled.csv",
    "HKUST":   "dataset2_HKUST_15min_labeled.csv",
    "Ausgrid": "dataset3_Ausgrid_raw_harmonized_labeled.csv",
    "PVDAQ":   "dataset4_PVDAQ_15min_labeled.csv",
}

KOPPEN = {
    "DKASC":   "BWh",
    "HKUST":   "Cwa",
    "Ausgrid": "Cfa",
    "PVDAQ":   "BSk, BWh, Cfa, Dfb",
}
NATIVE_RES_MIN = {"DKASC": 15, "HKUST": 15, "Ausgrid": 30, "PVDAQ": 15}

USECOLS = ["Timestamp", "Power_kW", "Site_ID", "Split"]
CHUNK = 2_000_000

# The capacity constant is the 99.5th percentile of strictly positive power.
# Streaming an exact percentile over 15 M rows is not worth the memory, so
# positive values are accumulated per site and the percentile taken at the end.
# Ausgrid is the only file where that matters and it stays under ~1 GB of
# float32 because most rows are zero (night) and are discarded.
CAPACITY_PCTILE = 99.5


def process(name: str, path: Path):
    split_rows = {}
    pos_power = {}
    n_total = 0

    reader = pd.read_csv(
        path, usecols=USECOLS, chunksize=CHUNK,
        parse_dates=["Timestamp"], dtype={"Site_ID": "str", "Split": "str"},
    )
    for chunk in reader:
        n_total += len(chunk)

        g = chunk.groupby(["Site_ID", "Split"], sort=False)
        for key, sub in g:
            ts = sub["Timestamp"]
            if key in split_rows:
                prev = split_rows[key]
                split_rows[key] = (
                    prev[0] + len(sub),
                    min(prev[1], ts.min()),
                    max(prev[2], ts.max()),
                )
            else:
                split_rows[key] = (len(sub), ts.min(), ts.max())

        pos = chunk.loc[chunk["Power_kW"] > 0, ["Site_ID", "Power_kW"]]
        for site, sub in pos.groupby("Site_ID", sort=False):
            pos_power.setdefault(site, []).append(
                sub["Power_kW"].to_numpy(dtype=np.float32))

    splits = pd.DataFrame(
        [(s, sp, n, a, b) for (s, sp), (n, a, b) in split_rows.items()],
        columns=["site_id", "split", "n_rows", "start", "end"],
    ).sort_values(["site_id", "split"])

    cap = pd.DataFrame(
        [(s, float(np.percentile(np.concatenate(v), CAPACITY_PCTILE)), len(np.concatenate(v)))
         for s, v in pos_power.items()],
        columns=["site_id", "capacity_kw", "n_positive_rows"],
    ).sort_values("site_id")
    cap["capacity_kw"] = cap["capacity_kw"].round(6)

    assert (cap["capacity_kw"] > 0).all(), f"{name}: non-positive capacity constant"

    OUT.mkdir(parents=True, exist_ok=True)
    splits.to_csv(OUT / f"splits_{name}.csv", index=False)
    cap.to_csv(OUT / f"capacity_{name}.csv", index=False)

    summary = {
        "dataset": name,
        "koppen": KOPPEN[name],
        "native_resolution_min": NATIVE_RES_MIN[name],
        "sites": splits["site_id"].nunique(),
        "rows": n_total,
        "train_rows": int(splits.loc[splits["split"] == "train", "n_rows"].sum()),
        "val_rows": int(splits.loc[splits["split"] == "val", "n_rows"].sum()),
        "test_rows": int(splits.loc[splits["split"] == "test", "n_rows"].sum()),
        "start": splits["start"].min(),
        "end": splits["end"].max(),
        "capacity_min_kw": round(cap["capacity_kw"].min(), 4),
        "capacity_max_kw": round(cap["capacity_kw"].max(), 4),
    }
    print(f"  {name:8s} sites={summary['sites']:4d} rows={n_total:,} "
          f"cap=[{summary['capacity_min_kw']}, {summary['capacity_max_kw']}] kW")
    return summary


def main() -> None:
    rows = []
    for name, fn in DATASETS.items():
        path = PROTOCOL_IN / fn
        if not path.exists():
            sys.exit(f"missing: {path}")
        print(f"scanning {fn} ...")
        rows.append(process(name, path))

    summary = pd.DataFrame(rows)
    summary.to_csv(OUT / "protocol_summary.csv", index=False)
    print(f"\ntotal rows: {summary['rows'].sum():,}")
    print(f"total sites: {summary['sites'].sum()}")
    print(f"written to {OUT}")


if __name__ == "__main__":
    main()
