"""Archive removal, same-site interval test, untuned settings, errors in daylight, variable periods, zones, significance tests."""
import numpy as np, pandas as pd, itertools; from scipy import stats
from v6_tables import *
pd.set_option('display.width', 230); S1, S3, H1, H3 = SET['one step'], SET['one step at 30 min'], SET['180 min'], SET['180 min at 30 min']
R = [(n, m, r, z, pool(cube(m, SET[n], r), [i for i in range(4) if A[i] != z])[2]) for n in ('one step','one step at 30 min','180 min') for m in M for r in ('pers','cs') for z in ['none']+A]
R = pd.DataFrame(R, columns=['Set','Model','Ref','Removed','gap']); R.to_csv(F/'v6_archive_removal.csv', index=False); print(R.pivot_table(index=['Set','Ref','Removed'], columns='Model', values='gap').round(3).to_string())
I = [(m, a, x, y, *[np.mean([np.nanmean(skill(m, f'{x}_{a}', f'{y}_{a}', s, r)) for s in (42, 7, 123)]) for r in ('pers','cs')]) for m in M for a in ('DKASC','HKUST','PVDAQ') for x in ('c15','m30') for y in ('c15','m30')]
I = pd.DataFrame(I, columns=['Model','Archive','train','test','pers','cs']); I.to_csv(F/'v6_interval_test.csv', index=False); print(I.pivot_table(index=['Model','train','test'], columns='Archive', values='pers').assign(mean=lambda d: d.mean(axis=1)).round(3).to_string())
u = pd.read_csv(D/'results'/'phase6_transfer_matrix_results.csv'); u = u[~u.Source.str.contains('LOCO') & (u.Source != 'DKASC') & (u.Target != 'DKASC')]; ok = {a: {str(n) for n, v in zip(REF[f'c15_{a}']['names'], REF[f'c15_{a}']['n'][0].sum(1)) if v > 1} for a in A}; u = u[[s in ok[t] for s, t in zip(u.Site_ID, u.Target)]]
UT = []
for m in M[:3]:
    x = [(r.Source == r.Target, r.Seed, r.SkillScore) for r in u[u.Model == m].itertuples()]
    for (mm, tr, te, s) in P:
        if mm == m and tr.startswith('un_'): x += [(tr[3:] == te[4:], s, v) for v in skill(m, tr, te, s, 'pers') if np.isfinite(v)]
    x = pd.DataFrame(x, columns=['same','s','k']); g = x.groupby(['same','s']).k.mean().groupby('same').mean(); print('untuned', m, g.round(3).to_dict(), 'gap', round(g[True]-g[False], 3), 'n', len(x)); UT.append((m, g[True], g[False], g[True]-g[False]))
pd.DataFrame(UT, columns=['Model','same','transferred','gap']).to_csv(F/'v6_untuned.csv', index=False)
def nr(m, tr, te, s, k): a, n = P[m, tr, te, s][k].sum(1), REF[te]['n'][k].sum(1); return np.where(n >= 2, np.sqrt(a/np.maximum(n, 1)), np.nan)
def nf(te, r, k): a, n = REF[te][r][k].sum(1), REF[te]['n'][k].sum(1); return np.nanmean(np.where(n >= 2, np.sqrt(a/np.maximum(n, 1)), np.nan))*100
E = []
for n in ('one step','180 min'):
    for k, kn in ((0, 'all'), (1, 'daylight')):
        for j, te in enumerate(SET[n]):
            f = lambda i: 100*np.mean([np.nanmean(nr(m, SET[n][i], te, s, k)) for m in M for s in (42, 7, 123)]); o = {f'from {A[i]}': f(i) for i in range(4)}; E.append(dict(Set=n, records=kn, Test=A[j], **{r: nf(te, r, k) for r in REFS}, own=f(j), other=np.mean([f(i) for i in range(4) if i != j]), **o))
E = pd.DataFrame(E); E.to_csv(F/'v6_errors.csv', index=False); print(E.round(2).to_string(index=False))
V = []
for n in ('one step','180 min'):
    for j, te in enumerate(SET[n]):
        nn = REF[te]['n'].sum(2); good = nn[2] >= 20
        g = lambda a, k: np.sqrt(a[k].sum(1)[good]/nn[k][good]); V.append(dict(Set=n, Test=A[j], sites=int(good.sum()), pers=np.median(g(REF[te]['pers'], 2)/g(REF[te]['pers'], 1)), cs=np.median(g(REF[te]['cs'], 2)/g(REF[te]['cs'], 1)), own=np.median(np.concatenate([g(P[m, te, te, s], 2)/g(P[m, te, te, s], 1) for m in M for s in (42, 7, 123)])), other=np.median(np.concatenate([g(P[m, tr, te, s], 2)/g(P[m, tr, te, s], 1) for m in M for s in (42, 7, 123) for tr in SET[n] if tr != te])), share=100*nn[2].sum()/nn[1].sum()))
V = pd.DataFrame(V); V.to_csv(F/'v6_variable.csv', index=False); print(V.round(2).to_string(index=False))
Z = {'ID_4':'BSk','ID_1283':'BSk','ID_34':'BWh','ID_1367':'BWh','ID_1199':'Cfa','ID_4901':'Cfa','ID_1239':'Dfb','ID_1422':'Dfb'}; W = []
for n in ('one step at 30 min','180 min at 30 min'):
    te = SET[n][3]; nm = [str(x) for x in REF[te]['names']]; own = np.mean([nr(m, te, te, s, 0) for m in M for s in (42, 7, 123)], 0)
    for i in range(3): e = np.mean([nr(m, SET[n][i], te, s, 0) for m in M for s in (42, 7, 123)], 0); W += [(n, A[i], Z[x], 100*(e[q]/own[q]-1)) for q, x in enumerate(nm)]
W = pd.DataFrame(W, columns=['Set','Trained','Zone','extra']); W.to_csv(F/'v6_zones.csv', index=False); print(W.pivot_table(index=['Set','Trained'], columns='Zone', values='extra').round(1).to_string())
def holm(p): p = np.array(p); o = np.argsort(p); q = np.empty(len(p)); q[o] = np.minimum(1, np.maximum.accumulate((len(p)-np.arange(len(p)))*p[o])); return q
def rb(d): d = d[d != 0]; r = stats.rankdata(abs(d)); return (r[d > 0].sum()-r[d < 0].sum())/r.sum()
T = []
for n in ('one step','one step at 30 min','180 min'):
    for r in ('pers','cs'):
        K = {(m, j): (np.mean([skill(m, SET[n][j], SET[n][j], s, r) for s in common(m, SET[n])], 0), np.mean([skill(m, SET[n][i], SET[n][j], s, r) for s in common(m, SET[n]) for i in range(4) if i != j], 0)) for m in M for j in (1, 2, 3)}
        L = [('same vs transferred', m, A[j], a-b, a, b) for (m, j), (a, b) in K.items()]+[('between models', f'{x} vs {y}', A[j], K[x, j][1]-K[y, j][1], K[x, j][1], K[y, j][1]) for j in (1, 2, 3) for x, y in itertools.combinations(M, 2)]+[(f'zero, {q}', m, A[j], v[k], v[k], 0*v[k]) for (m, j), v in K.items() for k, q in enumerate(('same','transferred'))]
        d = pd.DataFrame([(n, r, q, m, a, int(np.isfinite(x).sum()), np.nanmean(p1), np.nanmean(p2), rb(x[np.isfinite(x)]), stats.wilcoxon(x[np.isfinite(x)]).pvalue) for q, m, a, x, p1, p2 in L], columns=['Set','Ref','Question','Model','Test','sites','A','B','rb','p']); d['fam'] = d.Question.str.split(',').str[0]; d['p_holm'] = d.groupby('fam').p.transform(lambda x: holm(x)); T.append(d)
T = pd.concat(T); T.to_csv(F/'v6_tests.csv', index=False); print(T[(T.Question == 'same vs transferred')].round(4).to_string(index=False)); print(T[T.Set.eq('one step') & T.Ref.eq('pers') & ~T.Question.eq('same vs transferred')].round(3).to_string(index=False))
