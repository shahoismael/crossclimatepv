"""Windows for the final network run (v6). New DKASC site; 180 min ahead from 30 min data (g180); inputs with the site clear-sky profile (p1, p180).
Row selection repeats build_v4_sets.py, so test records of unchanged sets are identical (checked against the stored files)."""
from paths import DATA, PROTOCOL, RESULTS
import pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.io import savemat, loadmat
H = Path(__file__).resolve().parent; D = DATA; O = D/'v6'/'sets'; V4 = D/'v4'/'sets'; sys.path.insert(0, str(H))
from build_v4_profile import profile_table
src = (H/'build_v4_sets.py').read_text(); exec(src[src.index('def agg'):src.index('def profile')])
NS = dict(DKASC=1, HKUST=60, Ausgrid=300, PVDAQ=8); L = 8

def build(arch, sites, step, k, base, prof, cap=2000):
    rng = np.random.default_rng(0); quota = int(np.ceil(100000/NS[arch])); B = {0: [], 2: []}
    T = [profile_table(s, step) for s in sites]; mean = np.nanmean(np.stack(T), axis=0); nofill = 0
    for n, s in enumerate(sites):
        p = s['p']; N = len(p); t = pd.DatetimeIndex(s['t']); h = (t.hour + t.minute/60).to_numpy(); d = t.dayofyear.to_numpy()
        tf = np.column_stack([np.sin(2*np.pi*h/24), np.cos(2*np.pi*h/24), np.sin(2*np.pi*d/365.25), np.cos(2*np.pi*d/365.25)]).astype('f4'); F = np.column_stack([p, tf]).astype('f4')
        sl = ((t.hour*60 + t.minute)//step).to_numpy(); b = np.minimum((d - 1)//10, 35); q = T[n][b, sl]; qf = np.where(np.isfinite(q), q, mean[b, sl]).astype('f4'); nofill += int(~np.isfinite(T[n]).any())
        last = np.arange(L-1, N-k); bad = np.r_[0, np.cumsum(~np.isfinite(p))]; ok = (bad[last+1] - bad[last-L+1] == 0) & np.isfinite(p[last+k])
        for sp, m in ((0, quota), (2, cap)):
            i = last[ok & (s['split'][last+k] == sp)]
            if len(i) > m: i = np.sort(rng.choice(i, m, replace=False))
            if len(i) < 2 or (sp == 2 and np.sum((p[i+k]-p[i])**2) == 0): continue
            r = dict(y=p[i+k], site=np.full(len(i), n), Xs=np.stack([F[i-L+1+j] for j in range(L)], axis=1), Xm=np.column_stack([p[i], p[i-1], p[i-2], p[i-3], tf[i+k]]),
                     Ps=np.stack([np.column_stack([p[i-L+1+j], qf[i-L+1+j], qf[i+k]]) for j in range(L)], axis=1), Pm=np.column_stack([p[i], p[i-1], p[i-2], p[i-3], qf[i], qf[i-1], qf[i-2], qf[i-3], qf[i+k]]))
            if sp == 2:
                c0, c1 = q[i], q[i+k]; cs = np.where((c0 > .03) & np.isfinite(c0) & np.isfinite(c1), np.clip(p[i]*np.clip(c1/np.maximum(c0, 1e-6), 0, 4), 0, 1.3), p[i])
                r.update(pers=p[i], cs=cs, q0=c0, q1=c1, t=s['t'][i+k].astype('datetime64[s]').astype('i8'))
            B[sp].append(r)
    c = lambda sp, f: np.concatenate([r[f] for r in B[sp]]); names = np.array([s['site'] for s in sites])
    for nm, a, m in ((base, 'Xs', 'Xm'), (prof, 'Ps', 'Pm')):
        if nm is None: continue
        old = V4/f'{nm}_{arch}_rows.npz'; f = f'{nm}_{arch}'
        if arch != 'DKASC' and nm in ('m30', 'h180'):                      # stored set exists: only check that the rows are the same
            z = np.load(old); assert np.array_equal(z['y'], c(2, 'y')) and np.array_equal(z['site'], c(2, 'site')), f; print(f, 'same rows as v4'); continue
        savemat(O/f'{f}.mat', dict(trXs=c(0, a).astype('f4').transpose(1, 2, 0), trXm=c(0, m).astype('f4'), trY=c(0, 'y').astype('f4')[:, None], teXs=c(2, a).astype('f4').transpose(1, 2, 0), teXm=c(2, m).astype('f4'), teY=c(2, 'y').astype('f4')[:, None]))
        assert np.isfinite(c(0, m)).all() and np.isfinite(c(2, m)).all() and np.isfinite(c(0, a)).all() and np.isfinite(c(2, a)).all(), f
        np.savez_compressed(O/f'{f}_rows.npz', **{x: c(2, x) for x in ('y', 'pers', 'q0', 'q1', 't', 'site')}, cs=c(2, 'cs').astype('f4'), names=names)
        print(f, 'train', len(c(0, 'y')), 'test', len(c(2, 'y')), 'sites', len(B[2]), 'sites without own profile', nofill, flush=True)

for a in sys.argv[1:]:
    S = pickle.load(open(D/'series'/f'{a}.pkl', 'rb'))
    if a == 'Ausgrid': build(a, S, 30, 1, None, 'p1'); build(a, S, 30, 6, 'h180', 'p180'); continue
    if a == 'DKASC':
        for nm, k in (('c15', 1), ('h30', 2), ('h60', 4), ('h180', 12)): build(a, S, 15, k, nm, None, 20000)
    M = [agg(s) for s in S]; cap = 20000 if a == 'DKASC' else 2000; build(a, M, 30, 1, 'm30', 'p1', cap); build(a, M, 30, 6, 'g180', 'p180', cap)
