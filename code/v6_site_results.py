"""Errors of every network and gradient-boosting model at every site (normalized RMSE, all and daylight records)."""
import numpy as np, pandas as pd
from v6_tables import P, REF, RESULTS
out = []; e = lambda a, n: np.where(n >= 2, np.sqrt(a/np.maximum(n, 1)), np.nan)
for (m, tr, te, s), a in P.items():
    r = REF[te.rstrip('~')]; n = [r['n'][k].sum(1) for k in (0, 1)]; d = dict(train_set=tr, test_set=te, model=m, seed=s, site=r['names'], n_all=n[0].astype(int), n_day=n[1].astype(int))
    for k, l in ((0, 'all'), (1, 'day')): d.update({f'nrmse_model_{l}': e(a[k].sum(1), n[k]), **{f'nrmse_{c}_{l}': e(r[x][k].sum(1), n[k]) for x, c in (('pers', 'persistence'), ('cs', 'clearsky'), ('cb', 'combined'))}})
    out.append(pd.DataFrame(d))
o = pd.concat(out, ignore_index=True); o = o[o.n_all >= 2].round(6); o.to_csv(RESULTS/'site_results.csv.gz', index=False, compression=dict(method='gzip', mtime=0)); print(len(o), 'rows')
