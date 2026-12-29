"""Import, clean and label the eight PVDAQ systems.

One power signal is used per system: the site total, or the sum of all component
meters when the total is missing. The recorded unit changed in 2018 at systems 34,
1239 and 1283, so each period is converted to kW separately. Power outside -5% to
150% of rated capacity and irradiance outside 0 to 1500 W/m2 are set to missing.
Days on which output never reaches 1% of rated capacity are removed.

Reads   <data>/4_PVDAQ_NREL_US/system_id=<id>/**/*.csv
Writes  <data>/protocol/dataset4_PVDAQ_15min_labeled.csv
"""
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("CROSSCLIMATEPV_DATA", HERE / "data"))
SRC, OUT = DATA / "4_PVDAQ_NREL_US", DATA / "protocol"

RATED = {"4": 1.0, "1283": 408.24, "34": 146.64, "1367": 277.16,
         "4901": 242.5, "1199": 52.92, "1239": 20.16, "1422": 6.0}
TOTAL = {"4": "ac_power__315", "34": "ac_power_hw__2695", "1199": "ac_power__2714",
         "1239": "ac_power_metered_kw__3015", "1283": "ac_power_metered_kw__1040",
         "1367": "ac_power__3091", "4901": "ac_power_inv_14537"}
PARTS = {"1199": [f"inv{i}_ac_power__{c}" for i, c in
                  zip(range(1, 8), (2716, 2721, 2726, 2731, 2736, 2741, 2746))],
         "1367": ["ac_power_1__3083", "ac_power_2__3086", "ac_power_3__3089"],
         "1422": ["inv1_ac_power__4830", "inv2_ac_power__4836"]}
UNIT = {"4": 1e-3, "34": 0.1, "1199": 1e-3, "1239": 1.0, "1283": 1.0,
        "1367": 1e-3, "1422": 1e-3, "4901": 1.0}      # factor to kW, first period
UNIT_CHANGE = ("34", "1239", "1283")                  # recorded in W from 2018


def read_day(path):
    head = pd.read_csv(path, nrows=0).columns
    ts = [c for c in head if c.lower() in ("measured_on", "timestamp")][0]
    ac = [c for c in head if "ac_power" in c.lower()]
    irr = next((c for k in ("poa_irradiance", "ghi", "irradiance")
                for c in head if k in c.lower()), None)
    d = pd.read_csv(path, usecols=[ts] + ac + ([irr] if irr else []), low_memory=False)
    return d.rename(columns={ts: "t", irr: "irr"} if irr else {ts: "t"})


def load(system):
    files = sorted((SRC / f"system_id={system}").rglob("*.csv"))
    with ThreadPoolExecutor(8) as pool:
        d = pd.concat(list(pool.map(read_day, files)), ignore_index=True)
    d["t"] = pd.to_datetime(d["t"], errors="coerce", format="mixed")
    return d.dropna(subset=["t"])


def clean(system, d):
    cap, num = RATED[system], lambda c: pd.to_numeric(d[c], errors="coerce")
    p = num(TOTAL[system]) if system in TOTAL else pd.Series(np.nan, index=d.index)
    if system in PARTS:
        p = p.fillna(sum(num(c) for c in PARTS[system]))   # needs every part
    p = p * UNIT[system]
    day = d["t"].dt.normalize()
    if system in UNIT_CHANGE:
        big = p.groupby(day).max() > 1.5 * cap
        first = big[big & (big.index >= "2018-01-01")].index.min()
        late = day >= first
        p[late] = p[late] / UNIT[system] * 1e-3
    p[(p < -0.05 * cap) | (p > 1.5 * cap)] = np.nan
    p[p.groupby(day).transform("max") < 0.01 * cap] = np.nan
    irr = num("irr") if "irr" in d else pd.Series(np.nan, index=d.index)
    irr[(irr < 0) | (irr > 1500)] = np.nan
    g = pd.DataFrame({"Power_kW": p.values, "Irradiance_Wm2": irr.values}, index=d["t"])
    if system == "1283":
        g = g[g.index < "2021-01-01"]                      # eight isolated days in 2022
    g = g.groupby(level=0).mean().resample("15min").mean()
    return g.loc[g.Power_kW.first_valid_index():g.Power_kW.last_valid_index()]


def label(system, g):
    g = g.reset_index(names="Timestamp")
    n = len(g); a, b = round(.70 * n), round(.15 * n)
    g["Split"] = np.r_[["train"] * a, ["val"] * b, ["test"] * (n - a - b)]
    x = g.Power_kW.to_numpy(); c = np.percentile(x[x > 0], 99.5, method="hazen")
    near = pd.Series(x >= .99 * c).astype(int).rolling(3, min_periods=1).sum().to_numpy() >= 3
    prev = np.r_[np.nan, x[:-1]]
    with np.errstate(all="ignore"):
        drop = (x > 0) & (prev > 0) & ((x - prev) / x < -.5)
    g["IsRareEvent"] = (near | drop).astype(int)
    g["Site_ID"], g["Climate_Zone"] = "ID_" + system, "Mixed_US"
    for c in ("Temp_C", "Humidity_pct", "Wind_ms"):
        g[c] = np.nan
    return g


if __name__ == "__main__":
    cols = ["Timestamp", "Power_kW", "Irradiance_Wm2", "Temp_C", "Humidity_pct", "Wind_ms",
            "Site_ID", "Climate_Zone", "Split", "IsRareEvent"]
    T = pd.concat([label(s, clean(s, load(s))) for s in RATED])[cols]
    OUT.mkdir(parents=True, exist_ok=True)
    T.to_csv(OUT / "dataset4_PVDAQ_15min_labeled.csv", index=False, date_format="%Y-%m-%d %H:%M:%S")
    print(len(T), "rows written")
