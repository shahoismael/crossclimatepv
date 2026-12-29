"""95% intervals of the pooled gaps: sites, calendar weeks and seeds resampled 1,000 times."""
import multiprocessing as mp, pandas as pd, v6_tables as v
def f(a): n, m, r = a; lo, hi = v.boot(m, v.SET[n], r, 1000); return dict(Set=n, Model=m, Ref=r, lo=lo, hi=hi)
if __name__ == '__main__':
    J = [(n, m, r) for n in ('one step', 'one step at 30 min', '180 min', '180 min at 30 min') for m in v.M for r in ('pers', 'cs')]
    with mp.get_context('fork').Pool(4) as p: o = pd.DataFrame(p.map(f, J, chunksize=1))
    o.to_csv(v.F/'v6_intervals.csv', index=False); print(o.round(3).to_string())
