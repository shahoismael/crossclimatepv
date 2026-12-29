"""Normalized power, time and split of every scored site, saved for the Python steps."""
import pickle, numpy as np, pandas as pd
from paths import DATA, PROTOCOL
F = {'DKASC': 'dataset1_DKASC_15min_labeled.csv', 'HKUST': 'dataset2_HKUST_15min_labeled.csv', 'Ausgrid': 'dataset3_Ausgrid_raw_harmonized_labeled.csv', 'PVDAQ': 'dataset4_PVDAQ_15min_labeled.csv'}
K = pd.read_csv(PROTOCOL/'scored_sites.csv', dtype=str); (DATA/'series').mkdir(exist_ok=True)
for a, f in F.items():
    d = pd.concat(pd.read_csv(DATA/'protocol'/f, usecols=['Timestamp','Power_kW','Site_ID','Split'], dtype={'Site_ID': 'category', 'Split': 'category'}, parse_dates=['Timestamp'], chunksize=2000000), ignore_index=True)
    d['Site_ID'] = d.Site_ID.astype(str); out = []
    for k, g in d[d.Site_ID.isin(K[K.archive == a].site)].groupby('Site_ID'):
        g = g.sort_values('Timestamp'); p = g.Power_kW.to_numpy(float); c = np.percentile(p[p > 0], 99.5)
        out.append(dict(site=k, p=(p/c).astype('f4'), t=g.Timestamp.to_numpy(), split=g.Split.astype(str).map({'train': 0, 'val': 1, 'test': 2}).to_numpy('i1')))
    pickle.dump(out, open(DATA/'series'/f'{a}.pkl', 'wb'), 4); print(a, len(out), flush=True)
