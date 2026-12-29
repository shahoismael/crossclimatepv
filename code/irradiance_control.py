#!/usr/bin/env python3
"""Control F. Effect of adding measured irradiance at the target step (DKASC, HKUST, PVDAQ).
Both conditions use the same records with valid irradiance and differ by one input.
Lag features are built on the full series before records are selected.

Writes  results/v6_irradiance.csv
"""

import os
import sys
import time

import numpy as np
import pandas as pd

try:
    from sklearn.ensemble import HistGradientBoostingRegressor
except ImportError:
    sys.exit("scikit-learn required:  pip install scikit-learn")

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("CROSSCLIMATEPV_DATA", os.path.join(HERE, "..", "data"))
PROTO = os.path.join(DATA, "protocol")          # labeled series, built by the pipeline
RESULTS = os.path.join(HERE, "..", "results")

FILES = [
    ("DKASC", "dataset1_DKASC_15min_labeled.csv"),
    ("HKUST", "dataset2_HKUST_15min_labeled.csv"),
    ("PVDAQ", "dataset4_PVDAQ_15min_labeled.csv"),
]
CLIM = [c for c, _ in FILES]

N_LAGS = 4
SEEDS = [42, 7, 123]
MAX_TRAIN = 100_000
MAX_TEST_PER_SITE = 2_000
RNG = 0
GBM = dict(max_iter=400, learning_rate=0.06, early_stopping=True,
           validation_fraction=0.15, n_iter_no_change=25)

USECOLS = ["Timestamp", "Power_kW", "Irradiance_Wm2", "Site_ID", "Split", "IsRareEvent"]

# (feature key, complete-case?, label)
CONDITIONS = [
    ("base", False, "common"),
    ("base", True,  "common_cc"),
    ("wide", True,  "common+irr_cc"),
]


def load(tag, fname):
    """Per-site arrays over the FULL protocol row set. Features and the
    persistence reference are built on the contiguous series; the complete-case
    mask is carried alongside and applied later, never here."""
    path = os.path.join(PROTO, fname)
    if not os.path.exists(path):
        sys.exit(f"missing input file: {path}")
    df = pd.read_csv(path, usecols=USECOLS, dtype={"Site_ID": str}, low_memory=False)
    df["Site_ID"] = df["Site_ID"].str.replace("^ID_", "", regex=True)
    df["Timestamp"] = pd.to_datetime(df["Timestamp"])
    if df["IsRareEvent"].dtype != bool:
        df["IsRareEvent"] = df["IsRareEvent"].astype(bool)

    sites, cov = [], []
    for site, g in df.groupby("Site_ID", sort=False):
        g = g.sort_values("Timestamp")
        p = g["Power_kW"].to_numpy(dtype=float)
        n = len(p)
        if n <= N_LAGS + 2:
            continue
        pos = p[p > 0]
        cap = np.percentile(pos, 99.5) if pos.size else np.nan
        if not np.isfinite(cap) or cap <= 0:
            continue
        pn = p / cap
        ts = g["Timestamp"]
        hf = ts.dt.hour.to_numpy() + ts.dt.minute.to_numpy() / 60.0
        doy = ts.dt.dayofyear.to_numpy()
        tf = np.column_stack([np.sin(2*np.pi*hf/24), np.cos(2*np.pi*hf/24),
                              np.sin(2*np.pi*doy/365.25), np.cos(2*np.pi*doy/365.25)])
        irr = g["Irradiance_Wm2"].to_numpy(dtype=float)

        idx = np.arange(N_LAGS, n)                       # contiguous; lags intact
        lags = np.column_stack([pn[idx - k] for k in range(1, N_LAGS + 1)])
        base = np.column_stack([lags, tf[idx]])
        wide = np.column_stack([base, irr[idx]])
        has_irr = np.isfinite(irr[idx])

        cov.append(has_irr.mean())
        sites.append(dict(
            tag=tag, site=str(site), cap=cap,
            base=base, wide=wide, has_irr=has_irr,
            y=pn[idx], naive=pn[idx - 1],
            split=g["Split"].to_numpy()[idx],
            rare=g["IsRareEvent"].to_numpy()[idx].astype(bool)))
    print(f"  {tag:<7} sites {len(sites):3d} | mean irradiance coverage "
          f"{100*np.mean(cov):.1f}% | no rows dropped at load", flush=True)
    return sites


def assemble(sites, featkey, complete_case, rng):
    """Row mask uses the base features plus, when complete_case, the presence of
    irradiance. It never depends on the irradiance VALUE, so conditions 2 and 3
    select exactly the same rows."""
    tr_X, tr_y = [], []
    te = dict(X=[], y=[], naive=[], cap=[], site=[], rare=[])
    for s in sites:
        ok = np.isfinite(s["base"]).all(axis=1) & np.isfinite(s["y"]) & np.isfinite(s["naive"])
        if complete_case:
            ok = ok & s["has_irr"]
        i_tr = np.flatnonzero((s["split"] == "train") & ok)
        i_te = np.flatnonzero((s["split"] == "test") & ok)
        if i_tr.size:
            tr_X.append(s[featkey][i_tr]); tr_y.append(s["y"][i_tr])
        if i_te.size:
            if i_te.size > MAX_TEST_PER_SITE:
                i_te = np.sort(rng.choice(i_te, MAX_TEST_PER_SITE, replace=False))
            te["X"].append(s[featkey][i_te]);  te["y"].append(s["y"][i_te])
            te["naive"].append(s["naive"][i_te])
            te["cap"].append(np.full(i_te.size, s["cap"]))
            te["site"].append(np.full(i_te.size, s["site"], dtype=object))
            te["rare"].append(s["rare"][i_te])
    if not tr_X or not te["X"]:
        return None, None
    return (np.vstack(tr_X), np.concatenate(tr_y)), \
           {k: np.concatenate(v) for k, v in te.items()}


def rmse_by_site(y, yhat, cap, site):
    out = {}
    for s in np.unique(site):
        m = site == s
        if m.sum() < 2:
            continue
        e = (y[m] - yhat[m]) * cap[m]
        out[s] = float(np.sqrt(np.nanmean(e ** 2)))
    return out


def main():
    t0 = time.time()
    print("=" * 70)
    print("Control F: measured irradiance as an extra input")
    print("=" * 70, flush=True)

    data = {tag: load(tag, fname) for tag, fname in FILES}

    rows, sitecount = [], {}
    for featkey, cc, label in CONDITIONS:
        print(f"\n{'='*70}\nCONDITION: {label}"
              f"{'   [complete-case rows]' if cc else ''}\n{'='*70}", flush=True)
        rng = np.random.default_rng(RNG)
        tr, te = {}, {}
        for tag in CLIM:
            tr[tag], te[tag] = assemble(data[tag], featkey, cc, rng)

        ref = {}
        for tag in CLIM:
            t = te[tag]
            ref[tag] = rmse_by_site(t["y"], t["naive"], t["cap"], t["site"])
            sitecount[(label, tag)] = len(ref[tag])
            for s, r in ref[tag].items():
                rows.append(dict(Features=label, Source="-", Target=tag,
                                 Model="Persistence_naive", Seed=0, Site_ID=s,
                                 RMSE_kW=r, Skill=0.0))
        print("  scored sites: " + ", ".join(
            f"{t} {sitecount[(label,t)]}" for t in CLIM), flush=True)

        for src in CLIM:
            if tr[src] is None:
                continue
            Xtr, ytr = tr[src]
            for seed in SEEDS:
                r0 = np.random.default_rng(seed)
                idx = np.arange(len(ytr))
                if idx.size > MAX_TRAIN:
                    idx = r0.choice(idx, MAX_TRAIN, replace=False)
                m = HistGradientBoostingRegressor(random_state=seed, **GBM)
                m.fit(Xtr[idx], ytr[idx])
                for tgt in CLIM:
                    t = te[tgt]
                    yh = m.predict(t["X"])
                    for s, r in rmse_by_site(t["y"], yh, t["cap"], t["site"]).items():
                        b = ref[tgt].get(s)
                        rows.append(dict(Features=label, Source=src, Target=tgt,
                                         Model="GBM", Seed=seed, Site_ID=s,
                                         RMSE_kW=r, Skill=(1 - r/b) if b else np.nan))
                print(f"  {src:<7} -> all  seed {seed:<4} [{time.time()-t0:6.0f}s]", flush=True)

    res = pd.DataFrame(rows)
    out_csv = os.path.join(RESULTS, "v6_irradiance.csv")
    res.to_csv(out_csv, index=False)
    print(f"\nwrote {out_csv}")


if __name__ == "__main__":
    main()
