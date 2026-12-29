"""Rows (truth, persistence, clear-sky persistence, site) for the 15 min cache tests."""
from paths import DATA, PROTOCOL, RESULTS
import sys, pickle, h5py, numpy as np, pandas as pd
from pathlib import Path
from build_v4_profile import profile_table
D = DATA; SRC = D/'series'
raw = pd.read_csv(D/'results'/'phase6_transfer_matrix_results_tuned.csv')
for a in ('DKASC','HKUST','Ausgrid','PVDAQ'):
    f = h5py.File(D/'transfer_cache'/f'transfer_cache_{a}.mat', 'r')['test']; X = np.array(f['Xmlp']); X = X if X.shape[1] == 8 and X.shape[0] != 8 else X.T
    y, pe, sid = (np.array(f[k]).ravel() for k in ('y','persist','siteIdx')); st = 30 if a == 'Ausgrid' else 15
    h = (np.arctan2(X[:,4], X[:,5])*24/2/np.pi) % 24; d = np.round((np.arctan2(X[:,6], X[:,7])*365.25/2/np.pi) % 365.25); d[d < 1] = 365
    names = raw[(raw.Target == a) & (raw.Model == 'MLP') & (raw.Seed == 42) & (raw.Source == 'DKASC')].Site_ID.tolist(); u = np.unique(sid); assert len(u) == len(names)
    P = {s['site']: s for s in pickle.load(open(f'{SRC}/{a}.pkl', 'rb'))}; cs = pe.copy(); site = np.full(len(y), -1); sl = np.round(h*60/st).astype(int) % (1440//st); b = np.minimum((d-1)//10, 35).astype(int)
    for j, (k, n) in enumerate(zip(u, names)):
        m = sid == k
        if n not in P: continue
        site[m] = j; C = profile_table(P[n], st); c1 = C[b[m], sl[m]]; c0 = C[b[m], (sl[m]-1) % C.shape[1]]
        cs[m] = np.where((c0 > .03) & np.isfinite(c0) & np.isfinite(c1), np.clip(pe[m]*np.clip(c1/np.maximum(c0, 1e-6), 0, 4), 0, 1.3), pe[m])
    np.savez_compressed(D/'v4'/'sets'/f'c15_{a}_rows.npz', y=y, pers=pe, cs=cs.astype('f4'), site=site, names=np.array(names)); print(a, len(y), (site < 0).sum())
