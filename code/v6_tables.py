"""Pooled gaps with 95% intervals (sites, weeks and seeds resampled), controls and error tables."""
from paths import DATA, PROTOCOL, RESULTS
import pickle, sys, numpy as np, pandas as pd
from pathlib import Path
D = DATA; REF, P = pickle.load(open(D/'v6'/'stats'/'stats.pkl', 'rb')); F = RESULTS; F.mkdir(exist_ok=True)
A = ['DKASC','HKUST','Ausgrid','PVDAQ']; M = ['MLP','LSTM','Transformer','GBM']; REFS = ('pers','cs','cb'); p = lambda x: [f'{x}_{a}' for a in A]
SET = {'one step': p('c15'), '30 min': ['h30_DKASC','h30_HKUST','c15_Ausgrid','h30_PVDAQ'], '60 min': p('h60'), '180 min': p('h180'), 'one step at 30 min': ['m30_DKASC','m30_HKUST','c15_Ausgrid','m30_PVDAQ'], '180 min at 30 min': ['g180_DKASC','g180_HKUST','h180_Ausgrid','g180_PVDAQ'], 'one step profile': p('p1'), '180 min profile': p('p180')}
SD = lambda m, tr, te: [s for s in (42, 7, 123, 2024, 99) if (m, tr, te, s) in P]
def skill(m, tr, te, s, r, k=0, w=None):
    t = te.rstrip('~'); a, b = P[m, tr, te, s][k], REF[t][r][k]
    if w is None: a, b, n = a.sum(1), b.sum(1), REF[t]['n'][k].sum(1)
    else: a, b, n = a@w, b@w, REF[t]['n'][k]@w
    with np.errstate(all='ignore'): return np.where((n >= (20 if k == 2 else 2)) & (b > 0), 1-np.sqrt(a/b), np.nan)
def common(m, S, T2=lambda i, j, te: te): return [s for s in (42, 7, 123, 2024, 99) if all((m, tr, T2(i, j, te), s) in P for i, tr in enumerate(S) for j, te in enumerate(S))]
def cube(m, S, r, k=0, seasons=False, w=None, seeds=None):
    """mean skill per site: [train][test][seed] -> array of sites"""
    out = {}; T2 = lambda i, j, te: te+'~' if seasons and (i in (0, 2)) != (j in (0, 2)) else te
    seeds = seeds or common(m, S, T2)
    for i, tr in enumerate(S):
        for j, te in enumerate(S):
            te2 = te+'~' if seasons and (i in (0, 2)) != (j in (0, 2)) else te
            for s in seeds: out[i, j, s] = skill(m, tr, te2, s, r, k, None if w is None else w[j])
    return out
def pool(c, keep=range(4), idx=None):
    g = lambda same: [np.nanmean(np.concatenate([(v if idx is None else v[idx[j]]) for (i, j, t), v in c.items() if t == s and (i == j) == same and i in keep and j in keep])) for s in sorted({x[2] for x in c})]
    a, b = np.mean(g(True)), np.mean(g(False)); return a, b, a-b
def equal(c):
    d = pd.Series({(i, j, s): np.nanmean(v) for (i, j, s), v in c.items()}).groupby(level=[0, 1]).mean(); a = np.mean([d[i, i] for i in range(4)]); b = np.mean([d[i, j] for i in range(4) for j in range(4) if i != j]); return a, b, a-b, int(sum(d[i, j] > 0 for i in range(4) for j in range(4) if i != j))
def boot(m, S, r, B=1000):
    rng = np.random.default_rng(0); Q = []; ns = [len(REF[t]['names']) for t in S]; seeds = common(m, S); wk = [np.flatnonzero(REF[t]['n'][0].sum(0)) for t in S]
    val = [np.flatnonzero(np.isfinite(skill(m, S[0], t, seeds[0], r))) for t in S]
    for _ in range(B):
        w = [np.bincount(rng.choice(x, len(x)), minlength=53).astype('f4') for x in wk]; idx = [rng.choice(v, len(v)) for v in val]; pick = rng.choice(seeds, len(seeds)); c = {}
        for i, tr in enumerate(S):
            for j, te in enumerate(S):
                for s in set(pick): c[i, j, s] = skill(m, tr, te, s, r, 0, w[j])
        g = lambda same: np.mean([np.nanmean(np.concatenate([c[i, j, s][idx[j]] for i in range(4) for j in range(4) if (i == j) == same])) for s in pick]); Q.append((g(True), g(False)))
    Q = np.array(Q); return np.percentile(Q[:, 0]-Q[:, 1], [2.5, 97.5])
if __name__ == '__main__':
    B = int(sys.argv[1]) if len(sys.argv) > 1 else 0; R = []
    for n, S in SET.items():
        for m in M:
            for r in REFS:
                c = cube(m, S, r); a, b, g = pool(c); e = equal(c); na = pool(c, (0, 1, 3))[2]; dl = pool(cube(m, S, r, 1)); ci = boot(m, S, r, B) if B and r != 'cb' and n in ('one step','180 min','one step at 30 min','180 min at 30 min') else (np.nan, np.nan)
                se = pool(cube(m, S, r, seasons=True))[1:] if n in ('one step','180 min','one step at 30 min','180 min at 30 min') else (np.nan, np.nan)
                R.append(dict(Set=n, Model=m, Ref=r, same=a, transf=b, gap=g, lo=ci[0], hi=ci[1], gap_equal=e[2], positive=e[3], gap_noAus=na, gap_day=dl[2], same_day=dl[0], gap_season=se[1], seeds=len(common(m, S))))
    R = pd.DataFrame(R); R.to_csv(F/'v6_gaps.csv', index=False); pd.set_option('display.width', 250)
    for r in REFS: print(r); print(R[R.Ref == r].drop(columns='Ref').round(3).to_string(index=False))
    L = []
    for q, S in (('native', SET['one step']), ('30 min', SET['one step at 30 min'])):
        for m in M:
            for r in REFS:
                x = {te: np.mean([np.nanmean(skill(m, ('c15' if q == 'native' else 'm30')+'_LOCO_'+A[j], te, s, r)) for s in (42, 7, 123)]) for j, te in enumerate(S)}
                al = np.mean([np.nanmean(np.concatenate([skill(m, ('c15' if q == 'native' else 'm30')+'_LOCO_'+A[j], te, s, r) for j, te in enumerate(S)])) for s in (42, 7, 123)]); a, b, g = pool(cube(m, S, r)); L.append(dict(q=q, Model=m, Ref=r, loco=al, same=a, single=b, recovered=(al-b)/g*100, **{A[j]: x[te] for j, te in enumerate(S)}))
    L = pd.DataFrame(L); L.to_csv(F/'v6_loco.csv', index=False); print(L[L.Ref != 'cb'].round(3).to_string(index=False))
