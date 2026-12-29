"""Controls B, D, E and the capacity check, transfer between single PVDAQ systems. Gradient boosting, one step, native interval and 30 min."""
from paths import DATA, PROTOCOL, RESULTS
import sys, pickle, h5py, numpy as np, pandas as pd
from pathlib import Path
from scipy.io import loadmat
from sklearn.ensemble import HistGradientBoostingRegressor as H
src = (Path(__file__).parent/'build_v4_sets.py').read_text(); exec(src[src.index('def agg'):src.index('def profile')])
D = DATA; A = ['DKASC','HKUST','Ausgrid','PVDAQ']; G = dict(max_iter=400, learning_rate=.06, early_stopping=True, validation_fraction=.15, n_iter_no_change=25); iv = sys.argv[1]
P = {a: pickle.load(open(D/'series'/f'{a}.pkl', 'rb')) for a in A}
if iv == 'm30': P = {a: P[a] if a == 'Ausgrid' else [agg(s) for s in P[a]] for a in A}
def rows(a):
    n = f'c15_{a}' if iv == 'c15' or a == 'Ausgrid' else f'm30_{a}'; z = np.load(D/'v6'/'stats'/f'rows_{n}.npz'); m = z['site'] >= 0
    if n.startswith('c15') and a != 'DKASC': X = np.array(h5py.File(D/'transfer_cache'/f'transfer_cache_{a}.mat', 'r')['test']['Xmlp']); X = X if X.shape[1] == 8 and X.shape[0] != 8 else X.T
    else: q = D/'v6'/'sets'/f'{n}.mat'; X = loadmat(q if q.exists() else D/'v4'/'sets'/f'{n}.mat', variable_names=['teXm'])['teXm']
    return dict(X=X[m].astype(float), y=z['y'][m], pers=z['pers'][m], cs=z['cs'][m], site=z['site'][m], names=[str(x) for x in z['names']])
R = {a: rows(a) for a in A}
def feat(s, rng, m, scale=1.0):
    p = s['p']*scale; t = pd.DatetimeIndex(s['t']); i = np.arange(4, len(p)); ok = (s['split'][i] == 0) & np.isfinite(p[i])
    for k in range(1, 5): ok &= np.isfinite(p[i-k])
    i = i[ok]; i = np.sort(rng.choice(i, m, replace=False)) if len(i) > m else i; h = (t.hour+t.minute/60).to_numpy()[i]; d = t.dayofyear.to_numpy()[i]
    return np.column_stack([p[i-1], p[i-2], p[i-3], p[i-4], np.sin(2*np.pi*h/24), np.cos(2*np.pi*h/24), np.sin(2*np.pi*d/365.25), np.cos(2*np.pi*d/365.25)]), p[i]
def train(S, seed, scale=None):
    rng = np.random.default_rng(seed); m = int(np.ceil(100000/len(S))); B = [feat(s, rng, m, 1 if scale is None else scale[s['site']]) for s in S]; X = np.vstack([b[0] for b in B]); y = np.concatenate([b[1] for b in B]); k = rng.permutation(len(y))[:100000]; return H(random_state=seed, **G).fit(X[k], y[k])
out = []
def score(g, a, keep, lab, src, tgt, seed, same, scale=None):
    r = R[a]; sel = np.isin(r['site'], [j for j, n in enumerate(r['names']) if n in keep]); X = r['X'][sel].copy(); st = r['site'][sel]; f = np.ones(len(X)) if scale is None else np.array([scale.get(n, 1) for n in r['names']])[st]; X[:, :4] *= f[:, None]; yp = g.predict(X)/f
    for j in np.unique(st):
        m = st == j; e = lambda z: np.sqrt(np.mean((r['y'][sel][m]-z[m])**2)); q = e(yp); b, c = e(r['pers'][sel]), e(r['cs'][sel])
        if m.sum() > 1 and b > 0: out.append((lab, src, tgt, seed, r['names'][j], same, 1-q/b, 1-q/c))
ids = {a: [s['site'] for s in P[a]] for a in A}; rg = np.random.default_rng(0); sub = set(rg.choice(ids['Ausgrid'], 37, replace=False)); half = {a: (lambda q: (set(q[:len(q)//2]), set(q[len(q)//2:])))(list(rg.permutation(ids[a]))) for a in ('HKUST','Ausgrid','PVDAQ')}
cap = pd.read_csv(PROTOCOL/'capacity_PVDAQ.csv').set_index('site_id').capacity_kw; big = set(cap[cap > cap.median()].index); size = (set(ids['PVDAQ'])-big, big)
c99 = lambda s: (lambda v: 1/np.percentile(v, 99.5) if len(v) > 100 else 1.0)(s['p'][(s['split'] == 0) & (s['p'] > 0)]); ctr = {a: {s['site']: c99(s) for s in P[a]} for a in A}; pick = lambda a, k: [s for s in P[a] if s['site'] in k]
for seed in (42, 7, 123):
    for a in A:
        g0, gk = train(P[a], seed), train(P[a], seed, ctr[a]); gb = train(pick(a, sub), seed) if a == 'Ausgrid' else g0
        for b in A:
            k = sub if b == 'Ausgrid' else ids[b]; score(g0, b, ids[b], 'base', a, b, seed, a == b); score(g0, b, k, 'base, 37 homes scored', a, b, seed, a == b); score(gb, b, k, 'B sites', a, b, seed, a == b); score(gk, b, ids[b], 'capacity', a, b, seed, a == b, ctr[b])
    for lab, a, k in [('D halves', a, half[a]) for a in half]+[('E size', 'PVDAQ', size)]:
        for u in (0, 1):
            g = train(pick(a, k[u]), seed)
            for v in (0, 1): score(g, a, k[v], lab, a, a, seed, u == v)
    for s in ids['PVDAQ']:
        g = train(pick('PVDAQ', {s}), seed)
        for q in ids['PVDAQ']: score(g, 'PVDAQ', {q}, 'single systems', s, q, seed, s == q)
        score(g, 'DKASC', ids['DKASC'], 'single to DKASC', s, 'DKASC', seed, False)
    for a in ('DKASC','Ausgrid'): 
        g = train(P[a], seed); score(g, 'PVDAQ', ids['PVDAQ'], 'archive to systems', a, 'PVDAQ', seed, False)
    print(seed, flush=True)
o = pd.DataFrame(out, columns=['cond','src','tgt','seed','site','same','pers','cs']); o.to_csv(RESULTS/f'v6_controls_{iv}.csv', index=False)
for c, x in o.groupby('cond'):
    f = lambda z, k: z.groupby('seed')[k].mean().mean(); print(c, *[f'{k}: {f(x[x.same],k):+.3f} {f(x[~x.same],k):+.3f} gap {f(x[x.same],k)-f(x[~x.same],k):.3f}' for k in ('pers','cs')])
x = o[o.cond == 'single systems']; print(x.pivot_table(index='src', columns='tgt', values='pers').round(2) if 0 else x.groupby(['src','site']).pers.mean().unstack().round(2)); print(o[o.cond.isin(['archive to systems','single to DKASC'])].groupby(['cond','src','site']).pers.mean().round(3).to_string()); print('sizes', sorted(size[0]), sorted(size[1]), cap.to_dict())
