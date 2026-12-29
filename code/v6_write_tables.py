"""Writes every table of the paper from the final result files."""
import numpy as np, pandas as pd
from v6_tables import *
W = RESULTS; N = lambda m: 'Gradient boosting' if m == 'GBM' else m
def f(x, d=3):
    s = f'{x:.{d}f}'; s = s[1:] if float(s) == 0 and s[0] == '-' else s; return s.replace('-', '−')
def tab(h, R): return '| '+' | '.join(h)+' |\n|'+'---|'*len(h)+'\n'+'\n'.join('| '+' | '.join(map(str, r))+' |' for r in R)+'\n'
g = pd.read_csv(F/'v6_gaps.csv').set_index(['Set','Model','Ref']); ci = pd.read_csv(F/'v6_intervals.csv').set_index(['Set','Model','Ref'])
G = lambda n, m, r, c='gap': g.loc[(n, m, r), c]
def CI(n, m, r): return f(G(n, m, r))+(f" [{f(ci.loc[(n, m, r), 'lo'])}, {f(ci.loc[(n, m, r), 'hi'])}]" if (n, m, r) in ci.index else '')
RN = {'pers':'Persistence','cs':'Clear-sky persistence','cb':'Combined reference'}
SN = {'one step':'One step','30 min':'30 min','60 min':'60 min','180 min':'180 min','one step at 30 min':'One step, all archives at 30 min','180 min at 30 min':'180 min, all archives at 30 min','one step profile':'One step, 30 min data, site profile','180 min profile':'180 min, 30 min data, site profile'}

# ---------------- main tables
o = ['# Tables\n']
o += ['**Table 1. Source archives. Scored sites have at least two valid test records and some output in the test period. Periods are those of the scored sites.**\n', tab(['Archive','Location','Köppen zone','Sites available','Sites scored','Published interval','Period','Test period'], [
 ['DKASC','Alice Springs, Australia','BWh','1','1','5 min','Jan 2009 to Sep 2025','Mar 2023 to Sep 2025'],
 ['HKUST','Hong Kong','Cwa','60','37','15 or 60 min (power), 1 min (weather)','Jun 2021 to Dec 2023','Jul to Dec 2023'],
 ['Ausgrid','Sydney region, Australia','Cfa','300','299','30 min','Jul 2010 to Jun 2013','Jan to Jun 2013'],
 ['PVDAQ','United States','BSk, BWh, Cfa, Dfb','8','8','1 min or longer','Aug 2007 to Feb 2023','Different for each system (Table S9)']])]
o += ['**Table 2. Model settings. The values selected for the neural networks were fixed for all later experiments.**\n', tab(['Model','Search space (12 random configurations each)','Selected','Training'], [
 ['MLP','Hidden layers 8; 16-8; 32-16; 64-32; 32-16-8; 64-32-16. Regularization 0, 0.01, 0.05, 0.1','One hidden layer of 8 units, regularization 0','Scaled conjugate gradient, 15% of training data held out for early stopping'],
 ['LSTM','Units 16, 32, 64, 128. Learning rate 0.01, 0.003, 0.001, 0.0003. Epochs 10, 20, 30','128 units, learning rate 0.003, 10 epochs','Adam, batch size 256'],
 ['Transformer','Embedding size 16, 32, 64. Heads 2, 4, 8. Learning rate 0.001, 0.0003, 0.0001. Epochs 15, 30, 45','Embedding size 16, 2 heads, learning rate 0.001, 45 epochs','Adam, batch size 256'],
 ['Gradient boosting','None','Learning rate 0.06, up to 400 iterations','15% of training data held out, stop after 25 iterations without improvement']])]
o += ['**Table 3. Controls on the transfer gap.**\n', tab(['Control','Possible cause','Change made','Models'], [
 ['A','Sampling interval','DKASC, HKUST and PVDAQ averaged to 30 min, as in Ausgrid; also training at one interval and testing at the other at the same sites','All four'],
 ['B','Number of sites','Ausgrid reduced to 37 randomly chosen homes, as in HKUST','Gradient boosting'],
 ['C','Reference forecast','Persistence replaced by clear-sky persistence and by a combined reference','All four'],
 ['D','Any unseen site','Transfer between random halves of one archive, and between single PVDAQ systems','Gradient boosting'],
 ['E','Installation size','Transfer between small and large PVDAQ systems, split at the median capacity of 82 kW','Gradient boosting'],
 ['F','Limited inputs','Measured irradiance at the target step added, in the three archives that have it','Gradient boosting'],
 ['G','Tuning on one archive','Neural networks repeated with untuned settings, and results recalculated without HKUST','All four (untuned settings: neural networks)'],
 ['H','One dominant archive','Results recalculated without each archive in turn','All four'],
 ['I','Opposite seasons','Day of year shifted by half a year for transfers between hemispheres','All four'],
 ['J','Sun position and site geometry','Time inputs replaced by the clear-sky profile of each site','All four']])]
R = [[SN[n], N(m), f(G(n,m,'pers','same')), f(G(n,m,'pers','transf')), CI(n,m,'pers'), f(G(n,m,'cs','same')), f(G(n,m,'cs','transf')), CI(n,m,'cs'), f(G(n,m,'cb','same')), f(G(n,m,'cb','transf'))] for n in ('one step','180 min') for m in M]
o += ['**Table 4. Pooled skill scores in the training archive and in the other archives, relative to three references. Brackets give 95% intervals from resampling sites, weeks and seeds.**\n', tab(['Horizon','Model','Persistence: training archive','Persistence: other archives','Persistence: gap','Clear-sky: training archive','Clear-sky: other archives','Clear-sky: gap','Combined: training archive','Combined: other archives'], R)]
E = pd.read_csv(F/'v6_errors.csv')
o += ['**Table 5. Normalized RMSE of daylight records in percent of site capacity. Model values are means of the four models. One percent of capacity is 10 kW per MW.**\n', tab(['Horizon','Test archive','Persistence','Clear-sky persistence','Combined reference','Trained on same archive','Trained on another archive'], [[SN[r['Set']], r['Test'], *[f(r[k], 1) for k in ('pers','cs','cb','own','other')]] for _, r in E[E.records == 'daylight'].iterrows()])]
R = []
for h, a, p in (('One step','one step','one step profile'), ('180 min','180 min','180 min profile')):
    b = a+' at 30 min'; base = [G(a,m,'pers') for m in M]
    for lab, v in (('Native intervals', base), ('Native intervals, seasons aligned (I)', [G(a,m,'pers','gap_season') for m in M]), ('All archives at 30 min (A)', [G(b,m,'pers') for m in M]), ('30 min, seasons aligned (A and I)', [G(b,m,'pers','gap_season') for m in M]), ('30 min, site profile (A and J)', [G(p,m,'pers') for m in M])):
        R.append([h, lab]+[f(x) if v is base else f'{f(x)} ({f(100*(1-x/y), 0)}%)' for x, y in zip(v, base)])
o += ['**Table 6. Pooled transfer gap relative to persistence under the main controls. Values in parentheses are reductions relative to the gap at native intervals.**\n', tab(['Horizon','Condition']+[N(m) for m in M], R)]
(W/'tables.md').write_text('\n'.join(o), encoding='utf-8')

# ---------------- supporting tables
s = ['# Supporting tables\n']; T = pd.read_csv(F/'v6_tests.csv'); pv = lambda p: '<0.001' if p < .001 else f'{p:.3f}'; t = T[(T.Set == 'one step') & (T.Ref == 'pers')]
s += ['**Table S1. Wilcoxon signed-rank tests of same-archive against transferred skill scores one step ahead, relative to persistence. p values are corrected with the Holm-Bonferroni method.**\n', tab(['Model','Test archive','Sites','Same archive','Transferred','Rank-biserial correlation','Corrected p'], [[N(r.Model), r.Test, r.sites, f(r.A), f(r.B), f(r.rb, 2), pv(r.p_holm)] for r in t[t.fam == 'same vs transferred'].itertuples()])]
s += ['**Table S2. Tests of differences between models after transfer, one step ahead. A positive difference favors the first model.**\n', tab(['Models','Test archive','Sites','Difference in skill score','Rank-biserial correlation','Corrected p'], [[r.Model.replace('GBM','Gradient boosting'), r.Test, r.sites, f(r.A-r.B), f(r.rb, 2), pv(r.p_holm)] for r in t[t.fam == 'between models'].itertuples()])]
s += ['**Table S3. Tests of whether one-step skill scores relative to persistence differ from zero.**\n', tab(['Model','Training data','Test archive','Sites','Mean skill score','Rank-biserial correlation','Corrected p'], [[N(r.Model), 'Same archive' if 'same' in r.Question else 'Other archives', r.Test, r.sites, f(r.A), f(r.rb, 2), pv(r.p_holm)] for r in t[t.fam == 'zero'].itertuples()])]
s += ['**Table S4. Pooled skill scores and gaps for all models, horizons and references. Brackets give 95% intervals where they were calculated. The last two columns give the number of transfers with positive skill and the number of seeds.**\n', tab(['Condition','Reference','Model','Training archive','Other archives','Gap','Gap, equal archive weight','Gap, daylight records','Positive transfers of 12','Seeds'], [[SN[n], RN[r], N(m), f(G(n,m,r,'same')), f(G(n,m,r,'transf')), CI(n,m,r), f(G(n,m,r,'gap_equal')), f(G(n,m,r,'gap_day')), int(G(n,m,r,'positive')), int(G(n,m,r,'seeds'))] for n in SN for r in REFS for m in M])]
R = []; L = pd.read_csv(F/'v6_loco.csv')
for q0, q1, q2, S in (('c15','Native','native',SET['one step']), ('m30','30 min','30 min',SET['one step at 30 min'])):
    for r in ('pers','cs'):
        for m in M:
            v = [[np.nanmean(skill(m, f'{q0}_LOCO_{A[j]}', te, s0, r)) for s0 in (42, 7, 123)] for j, te in enumerate(S)]; l = L[(L.q == q2) & (L.Model == m) & (L.Ref == r)].iloc[0]
            R.append([q1, RN[r], N(m)]+[f'{f(np.mean(x))} ± {f(np.std(x, ddof=1))}' for x in v]+[f(l.loco), f(l.recovered, 0)+'%'])
s += ['**Table S5. Skill scores one step ahead when each model is trained on three archives and tested on the fourth (mean ± standard deviation over three seeds). The last column is the share of the transfer gap that is recovered.**\n', tab(['Interval','Reference','Model']+A+['Pooled','Gap recovered'], R)]
I = pd.read_csv(F/'v6_interval_test.csv'); mi = {'c15':'15 min','m30':'30 min'}; R = []
for m in M:
    for a in mi:
        for b in mi:
            z = I[(I.Model == m) & (I.train == a) & (I.test == b)].set_index('Archive').pers.loc[['DKASC','HKUST','PVDAQ']]; R.append([N(m), mi[a], mi[b], *map(f, z), f(z.mean())])
s += ['**Table S6. Skill scores one step ahead, relative to persistence, for each combination of training and test interval at the same sites.**\n', tab(['Model','Training interval','Test interval','DKASC','HKUST','PVDAQ','Mean'], R)]
H = pd.read_csv(F/'v6_archive_removal.csv'); H = H[H.Ref == 'pers'].set_index(['Set','Removed','Model']).gap; U = pd.read_csv(F/'v6_untuned.csv').set_index('Model').gap
s += ['**Table S7. Transfer gap relative to persistence after removing one archive (Control H) and with untuned network settings (Control G).**\n', tab(['Condition','Archives']+[N(m) for m in M], [[SN[n], 'All archives' if z == 'none' else f'Without {z}']+[f(H[n, z, m]) for m in M] for n in ('one step','one step at 30 min','180 min') for z in ['none']+A]+[['One step, untuned settings','All archives']+[f(U[m]) if m in U.index else 'not applicable' for m in M]])]
C = {k: pd.read_csv(F/f'v6_controls_{k}.csv') for k in ('c15','m30')}
def cg(x, k):
    z = [x[x.same == b].groupby('seed')[k].mean().mean() for b in (True, False)]; return z[0], z[1], z[0]-z[1]
ir = pd.read_csv(F/'v6_irradiance.csv'); ir = ir[ir.Model == 'GBM'].rename(columns={'Seed':'seed'}); ir['same'] = ir.Source == ir.Target
R = [[a, b, *map(f, cg(C[k][C[k].cond == c], 'pers'))] for k, a in (('c15','Native'), ('m30','30 min')) for c, b in (('base','Baseline'), ('base, 37 homes scored','Baseline for B, 37 Ausgrid homes scored'), ('B sites','B. Trained on 37 Ausgrid homes'), ('capacity','Capacity check'), ('D halves','D. Halves of the same archive'), ('single systems','D. Single PVDAQ systems'), ('E size','E. Small and large PVDAQ systems'))]
R += [['Native', b, *map(f, cg(ir[ir.Features == c], 'Skill'))] for c, b in (('common_cc','F. Three archives, without irradiance'), ('common+irr_cc','F. Three archives, with irradiance'))]
s += ['**Table S8. Further controls with gradient boosting one step ahead, relative to persistence. The capacity check uses only training data to calculate $c_i$. The baselines differ slightly from Table 4 because their training examples were drawn separately and three seeds were used, not five.**\n', tab(['Interval','Condition','Same archive or group','Transferred','Gap'], R)]
s += ['**Table S9. PVDAQ systems.**\n', tab(['System','Location','Köppen zone','Rated capacity (kW)','Period','Test period','Valid test records'], [
 ['4','Golden, Colorado','BSk','1.0','Aug 2007 to Feb 2023','Nov 2020 to Feb 2023','61,135'], ['1283','Golden, Colorado','BSk','408.2','Jan 2012 to Nov 2020','Jul 2019 to Nov 2020','30,068'],
 ['34','Las Vegas, Nevada','BWh','146.6','Aug 2010 to Jul 2020','Jan 2019 to Jul 2020','48,432'], ['1367','Henderson, Nevada','BWh','277.2','May 2013 to May 2020','Apr to May 2020','1,193'],
 ['1199','Baltimore County, Maryland','Cfa','52.9','May 2010 to Jan 2020','Aug 2018 to Jan 2020','25,197'], ['4901','Gaithersburg, Maryland','Cfa','242.5','Jul 2014 to Mar 2018','Aug 2017 to Mar 2018','18,510'],
 ['1239','Presque Isle, Maine','Dfb','20.2','Sep 2011 to Mar 2020','Dec 2018 to Mar 2020','24,401'], ['1422','Vermont','Dfb','6.0','Nov 2014 to Jan 2018','Aug 2017 to Jan 2018','14,392']])]
s += ['**Table S10. Normalized RMSE in percent of site capacity by training archive (means of the four models).**\n', tab(['Horizon','Records','Test archive','Persistence','Clear-sky persistence','Combined reference']+[f'Trained on {a}' for a in A], [[SN[r['Set']], 'All' if r['records'] == 'all' else 'Daylight', r['Test'], *[f(r[k], 1) for k in ('pers','cs','cb')], *[f(r[f'from {a}'], 1) for a in A]] for _, r in E.iterrows()])]
Z = pd.read_csv(F/'v6_zones.csv').groupby(['Set','Trained','Zone']).extra.mean()
s += ['**Table S11. Increase in RMSE at PVDAQ systems, in percent of the RMSE of models trained on PVDAQ, by Köppen zone (two systems per zone, 30 min data, means of the four models).**\n', tab(['Horizon','Trained on','BSk','BWh','Cfa','Dfb'], [[h, b, *[f(Z[a, b, z], 0)+'%' for z in ('BSk','BWh','Cfa','Dfb')]] for a, h in (('one step at 30 min','One step'), ('180 min at 30 min','180 min')) for b in A[:3]])]
b = pd.read_csv(F/'v6_bias.csv', index_col=0); V = pd.read_csv(F/'v6_variable.csv')
s += ['**Table S12. Mean bias of daylight forecasts 180 min ahead, in percent of site capacity (means of the four models). Positive values are forecasts that are too high.**\n', tab(['Trained on']+[f'Tested on {a}' for a in A], [[r]+[f(b.loc[r, a], 1) for a in A] for r in A])]
s += ['**Table S13. Ratio of the nRMSE in variable daylight periods to the nRMSE of all daylight records (medians over sites with at least 20 variable records; model values also over models and seeds). The last column is the share of daylight records in variable periods.**\n', tab(['Horizon','Test archive','Sites','Persistence','Clear-sky persistence','Trained on same archive','Trained on another archive','Variable records'], [['One step' if r.Set == 'one step' else r.Set, r.Test, r.sites, *(f(x, 2) for x in (r.pers, r.cs, r.own, r.other)), f(r.share, 0)+'%'] for r in V.itertuples()])]
(W/'supporting_tables.md').write_text('\n'.join(s), encoding='utf-8'); print(len(o)//2, 'main', len(s)//2, 'supporting')
