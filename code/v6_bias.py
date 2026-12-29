"""Mean bias of daylight forecasts 180 min ahead in percent of site capacity, by training and test archive (mean of sites, models and seeds)."""
from paths import DATA, PROTOCOL, RESULTS
import glob, collections, numpy as np, pandas as pd
from pathlib import Path
from scipy.io import loadmat
D = DATA; A = ['DKASC','HKUST','Ausgrid','PVDAQ']; B = collections.defaultdict(list); R = {a: (lambda z: {k: z[k] for k in ('y','site','day')})(np.load(D/'v6'/'stats'/f'rows_h180_{a}.npz')) for a in A}
def add(tr, te, yp):
    r = R[te]; m = (r['site'] >= 0) & r['day']; s = r['site'][m]; n = np.bincount(s); e = np.bincount(s, (yp-r['y'])[m]); B[tr, te].append(100*np.mean((e/np.maximum(n, 1))[n > 1]))
for f in glob.glob(str(D/'v6'/'pred'/'h180_*__h180_*.mat'))+glob.glob(str(D/'v4'/'pred'/'h180_*__h180_*.mat')):
    a, t = Path(f).stem.split('__'); tr, te = a.split('_')[1], t[5:]
    if te.endswith('~') or ('/v4/' in f and 'DKASC' in (tr, te)): continue
    add(tr, te, loadmat(f)['yp'].ravel())
for f in (D/'v6'/'pred_gbm').glob('h180_*.npz'):
    z = np.load(f); [add(f.stem.split('_')[1], a, z['h180_'+a]) for a in A]
o = pd.DataFrame({k: {a: np.mean(B[a, k]) for a in A} for k in A}); o.to_csv(RESULTS/'v6_bias.csv'); print(o.round(1))
