"""Gradient boosting on the windows of the final network run. Finished files are skipped, so the script can be restarted."""
from paths import DATA, PROTOCOL, RESULTS
import sys, time, h5py, numpy as np
from pathlib import Path
from scipy.io import loadmat
from sklearn.ensemble import HistGradientBoostingRegressor as H
D = DATA; O = D/'v6'/'pred_gbm'; A = ['DKASC','HKUST','Ausgrid','PVDAQ']; F = ['DKASC','HKUST','PVDAQ']; t0 = time.time(); LIM = float(sys.argv[1]) if len(sys.argv) > 1 else 1e9
G = dict(max_iter=400, learning_rate=.06, early_stopping=True, validation_fraction=.15, n_iter_no_change=25)
C = {}
def get(n):
    if n in C: return C[n]
    if n.startswith('c15_') and n != 'c15_DKASC':
        f = h5py.File(D/'transfer_cache'/f'transfer_cache_{n[4:]}.mat', 'r'); X = lambda p: (lambda x: x if x.shape[1] == 8 and x.shape[0] != 8 else x.T)(np.array(f[p]['Xmlp'])); r = X('train'), np.array(f['train']['y']).ravel(), X('test')
    else:
        p = D/'v6'/'sets'/f'{n}.mat'; p = p if p.exists() else D/'v4'/'sets'/f'{n}.mat'; m = loadmat(p, variable_names=['trXm','trY','teXm']); r = m['trXm'], m['trY'].ravel(), m['teXm']
    C[n] = r; return r
def test(n):
    if not n.endswith('~'): return get(n)[2]
    X = get(n[:-1])[2].copy(); X[:, 6:8] *= -1; return X
south = lambda s: 'DKASC' in s or 'Ausgrid' in s; flip = lambda T, s: [x+'~' for x in T if south(x) != south(s)]
P = lambda p: [f'{p}_{a}' for a in A]; c15, h180, h60, p1, p180 = map(P, ('c15','h180','h60','p1','p180')); m30 = ['m30_DKASC','m30_HKUST','c15_Ausgrid','m30_PVDAQ']; g180 = ['g180_DKASC','g180_HKUST','h180_Ausgrid','g180_PVDAQ']; h30 = ['h30_DKASC','h30_HKUST','c15_Ausgrid','h30_PVDAQ']
u = lambda *x: list(dict.fromkeys(sum(x, []))); S3 = [42, 7, 123]; S5 = S3 + [2024, 99]; J = []
for i, a in enumerate(A):
    au = a == 'Ausgrid'
    J += [(c15[i], [c15[i]], u(c15, m30, flip(c15, a), flip(m30, a) if au else [], h30 if au else []), S5), (h180[i], [h180[i]], u(h180, flip(h180, a), g180 if au else [], flip(g180, a) if au else []), S3), (p1[i], [p1[i]], p1, S3), (p180[i], [p180[i]], p180, S3), (h60[i], [h60[i]], h60, S3)]
    if not au: J += [(m30[i], [m30[i]], u(m30, c15, flip(m30, a)), S5), (g180[i], [g180[i]], u(g180, flip(g180, a)), S3), (h30[i], [h30[i]], h30, S3)]
    J += [(f'c15_LOCO_{a}', [x for x in c15 if x != c15[i]], [c15[i]], S3), (f'm30_LOCO_{a}', [x for x in m30 if x != m30[i]], [m30[i]], S3)]
n = 0
for name, tr, te, seeds in J:
    for s in seeds:
        f = O/f'{name}_GBM_{s}.npz'
        if f.exists(): continue
        if time.time() - t0 > LIM: print('stopped, run again'); sys.exit()
        X = np.vstack([get(x)[0] for x in tr]); y = np.concatenate([get(x)[1] for x in tr]); k = np.random.default_rng(s).permutation(len(y))[:100000]
        g = H(random_state=s, **G).fit(X[k], y[k]); q = {t: g.predict(test(t)).astype('f4') for t in te}; np.savez_compressed(O/'tmp.npz', **q); (O/'tmp.npz').replace(f); n += 1
print('ALL DONE', n)
