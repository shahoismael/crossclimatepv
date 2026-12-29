"""Windows for the last neural-network run (v4). m30: DKASC, HKUST, PVDAQ averaged to 30 min.
h30, h60, h180: forecasts 30, 60 and 180 min ahead. Rows, persistence and clear-sky references are stored."""
from paths import DATA, PROTOCOL, RESULTS
import pickle, sys
import numpy as np, pandas as pd
from scipy.io import savemat
SRC, OUT = DATA/'series', DATA/'v4'/'sets'
NS = dict(DKASC=1, HKUST=60, Ausgrid=300, PVDAQ=8); STEP = dict(DKASC=15, HKUST=15, Ausgrid=30, PVDAQ=15)

def agg(s):
    q = pd.DataFrame({'p': s['p'], 's': s['split']}, index=s['t']); r = q.p.resample('30min').mean(); sp = q.s.resample('30min').first().reindex(r.index); ok = sp.notna()
    return dict(site=s['site'], p=r[ok].to_numpy('f4'), t=r.index[ok].to_numpy(), split=sp[ok].to_numpy('i1'))

def profile(s, step):
    """90th percentile of training power by time of day and 10-day period (three-period window)."""
    t = pd.DatetimeIndex(s['t']); sl = ((t.hour*60 + t.minute)//step).to_numpy(); b = np.minimum((t.dayofyear - 1)//10, 35).to_numpy(); tr = s['split'] == 0
    q = pd.DataFrame({'sl': sl[tr], 'b': b[tr], 'p': s['p'][tr]}).dropna(); C = np.full((36, 1440//step), np.nan)
    g = pd.concat([q.assign(b=(q.b + k) % 36) for k in (-1, 0, 1)]).groupby(['b', 'sl']).p.quantile(.9); C[g.index.get_level_values(0), g.index.get_level_values(1)] = g.values
    return C[b, sl]

def build(name, sites, arch, step, k):
    rng = np.random.default_rng(0); quota = int(np.ceil(100000/NS[arch])); B = {0: [], 2: []}; L = 8
    for n, s in enumerate(sites):
        p = s['p']; N = len(p); t = pd.DatetimeIndex(s['t']); h = (t.hour + t.minute/60).to_numpy(); d = t.dayofyear.to_numpy()
        tf = np.column_stack([np.sin(2*np.pi*h/24), np.cos(2*np.pi*h/24), np.sin(2*np.pi*d/365.25), np.cos(2*np.pi*d/365.25)]).astype('f4'); F = np.column_stack([p, tf]).astype('f4')
        last = np.arange(L-1, N-k); bad = np.r_[0, np.cumsum(~np.isfinite(p))]; ok = (bad[last+1] - bad[last-L+1] == 0) & np.isfinite(p[last+k]); C = None
        for sp, m in ((0, quota), (2, 2000)):
            i = last[ok & (s['split'][last+k] == sp)]
            if len(i) > m: i = np.sort(rng.choice(i, m, replace=False))
            if len(i) < 2 or (sp == 2 and np.sum((p[i+k]-p[i])**2) == 0): continue
            Xs = np.stack([F[i-L+1+j] for j in range(L)], axis=1); Xm = np.column_stack([p[i], p[i-1], p[i-2], p[i-3], tf[i+k]]); r = dict(Xs=Xs, Xm=Xm, y=p[i+k], site=np.full(len(i), n))
            if sp == 2:
                C = profile(s, step) if C is None else C; c0, c1 = C[i], C[i+k]
                cs = np.where((c0 > .03) & np.isfinite(c0) & np.isfinite(c1), np.clip(p[i]*np.clip(c1/np.maximum(c0, 1e-6), 0, 4), 0, 1.3), p[i]); r.update(pers=p[i], cs=cs, t=s['t'][i+k].astype('datetime64[s]').astype('i8'))
            B[sp].append(r)
    c = lambda sp, f: np.concatenate([r[f] for r in B[sp]])
    savemat(f'{OUT}/{name}.mat', dict(trXs=c(0, 'Xs').transpose(1, 2, 0), trXm=c(0, 'Xm').astype('f4'), trY=c(0, 'y').astype('f4')[:, None], teXs=c(2, 'Xs').transpose(1, 2, 0), teXm=c(2, 'Xm').astype('f4'), teY=c(2, 'y').astype('f4')[:, None]))
    np.savez_compressed(f'{OUT}/{name}_rows.npz', y=c(2, 'y'), pers=c(2, 'pers'), cs=c(2, 'cs').astype('f4'), t=c(2, 't'), site=c(2, 'site'), names=np.array([s['site'] for s in sites]))
    print(name, 'train', len(c(0, 'y')), 'test', len(c(2, 'y')), 'sites', len(B[2]), flush=True)

for a in STEP:
    S = pickle.load(open(f'{SRC}/{a}.pkl', 'rb'))
    if STEP[a] == 15: build(f'm30_{a}', [agg(s) for s in S], a, 30, 1); build(f'h30_{a}', S, a, 15, 2)
    for H in (60, 180): build(f'h{H}_{a}', S, a, STEP[a], H//STEP[a])
