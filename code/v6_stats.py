"""Squared-error sums by site and week for every prediction file, for all, daylight and variable daylight records."""
from paths import DATA, PROTOCOL, RESULTS
import glob, pickle, numpy as np
from pathlib import Path
from scipy.io import loadmat
D = DATA; O = D/'v6'/'stats'; Z = {}; REF = {}; P = {}
def rows(t):
    if t not in Z: z = np.load(O/f'rows_{t}.npz'); Z[t] = {k: z[k] for k in z.files}; REF[t] = dict(names=Z[t]['names'], **{r: agg(t, Z[t][r]) for r in ('pers','cs','cb')}, n=agg(t, None))
    return Z[t]
def agg(t, yp):
    z = Z[t]; S = len(z['names']); e = np.ones(len(z['y'])) if yp is None else (z['y']-yp)**2; out = []
    for m in (z['site'] >= 0, (z['site'] >= 0) & z['day'], (z['site'] >= 0) & z['day'] & z['var']): out.append(np.bincount(z['site'][m]*53+z['week'][m], e[m], minlength=S*53).reshape(S, 53).astype('f4'))
    return np.stack(out)
def add(m, tr, te, s, yp): t = te.rstrip('~'); rows(t); P[m, tr, te, int(s)] = agg(t, yp.astype(float))
for f in sorted(glob.glob(str(D/'v4'/'pred'/'*__*.mat')))+sorted(glob.glob(str(D/'v6'/'pred'/'*__*.mat'))):
    a, te = Path(f).stem.split('__'); n, m, s = a.rsplit('_', 2); v4 = '/v4/' in f; n = n.replace('saved_', 'c15_')
    if v4 and ('DKASC' in te or ('DKASC' in n and n != 'c15_LOCO_DKASC') or 'LOCO' in n): continue      # replaced by the new DKASC site
    add(m, n, te, s, loadmat(f)['yp'].ravel())
for f in sorted((D/'v6'/'pred_gbm').glob('*.npz')):
    n, _, s = f.stem.rsplit('_', 2); z = np.load(f)
    for te in z.files: add('GBM', n, te, s, z[te])
pickle.dump((REF, P), open(O/'stats.pkl', 'wb'), 4); print(len(P), len(REF)); 
c = {}
for m, tr, te, s in P: c.setdefault((m, tr, te), set()).add(s)
import collections; print(collections.Counter((m, len(v)) for (m, _, _), v in c.items()))
