"""Truth and three reference forecasts for every test set, with daylight and variable-period masks.
Combined reference: clear-sky ratio forecast as a weighted mean of its last value and its training mean (weight = lag correlation, training data only)."""
from paths import DATA, PROTOCOL, RESULTS
import pickle, h5py, numpy as np, pandas as pd
from pathlib import Path
from scipy.io import loadmat
from build_v4_profile import profile_table
H = Path(__file__).resolve().parent; D = DATA; A = ['DKASC','HKUST','Ausgrid','PVDAQ']; O = D/'v6'/'stats'
src = (H/'build_v4_sets.py').read_text(); exec(src[src.index('def agg'):src.index('def profile')])
def param(s, C, st, k):
    t = pd.DatetimeIndex(s['t']); sl = ((t.hour*60+t.minute)//st).to_numpy(); b = np.minimum((t.dayofyear-1)//10, 35).to_numpy(); q = C[b, sl]; p = s['p'].astype(float); m = (s['split'] == 0) & np.isfinite(p) & (q > .03)
    if m.sum() < 500: return np.nan, np.nan
    r = np.where(m, np.clip(p/np.where(q > .03, q, 1), 0, 4), np.nan); x, y = r[:-k], r[k:]; v = np.isfinite(x) & np.isfinite(y); return (np.clip(np.corrcoef(x[v], y[v])[0, 1], 0, 1) if v.sum() > 100 else 0.), np.nanmean(r)
if __name__ == '__main__':
    for a in A:
        S = pickle.load(open(D/'series'/f'{a}.pkl', 'rb')); nat = 30 if a == 'Ausgrid' else 15; M = S if nat == 30 else [agg(s) for s in S]
        TB = {}
        for st, U in ((nat, S), (30, M)):
            if st not in TB: T = [profile_table(s, st) for s in U]; TB[st] = (U, {s['site']: c for s, c in zip(U, T)}, np.nanmean(np.stack(T), 0))
        J = [('c15', nat, 1), ('h60', nat, 60//nat), ('h180', nat, 180//nat)] + ([('p1', 30, 1), ('p180', 30, 6)] if nat == 30 else [('m30', 30, 1), ('h30', 15, 2), ('g180', 30, 6), ('p1', 30, 1), ('p180', 30, 6)])
        for nm, st, k in J:
            n = f'{nm}_{a}'; U, C, mean = TB[st]; f6, f4 = D/'v6'/'sets'/f'{n}_rows.npz', D/'v4'/'sets'/f'{n}_rows.npz'; z = np.load(f6 if f6.exists() else f4); names = [str(x) for x in z['names']]; site = z['site']; y = z['y'].astype(float); pe = z['pers'].astype(float)
            if 't' in z.files: t = pd.DatetimeIndex(z['t'].astype('datetime64[s]')); sl = ((t.hour*60+t.minute)//st).to_numpy(); doy = t.dayofyear.to_numpy()
            else:
                X = np.array(h5py.File(D/'transfer_cache'/f'transfer_cache_{a}.mat', 'r')['test']['Xmlp']); X = X if X.shape[1] == 8 and X.shape[0] != 8 else X.T
                h = (np.arctan2(X[:, 4], X[:, 5])*24/2/np.pi) % 24; doy = np.round((np.arctan2(X[:, 6], X[:, 7])*365.25/2/np.pi) % 365.25).astype(int); doy[doy < 1] = 365; sl = np.round(h*60/st).astype(int) % (1440//st)
            if nm == 'c15' and a != 'DKASC': L = X[:, :4]
            else: m = D/'v6'/'sets'/f'{n}.mat'; L = loadmat(m if m.exists() else D/'v4'/'sets'/f'{n}.mat', variable_names=['teXm'])['teXm'][:, :4]
            N = 1440//st; b1 = np.minimum((doy-1)//10, 35); s0 = (sl-k) % N; b0 = np.minimum((np.where(sl-k < 0, np.where(doy > 1, doy-1, 365), doy)-1)//10, 35)
            q0 = np.full(len(y), np.nan); q1 = q0.copy(); al = q0.copy(); mu = q0.copy(); by = {s['site']: s for s in U}
            for j, x in enumerate(names):
                r = site == j
                if not r.any() or x not in C: continue
                q0[r], q1[r] = C[x][b0[r], s0[r]], C[x][b1[r], sl[r]]; al[r], mu[r] = param(by[x], C[x], st, k)
            ok = np.isfinite(q0) & np.isfinite(q1) & (q0 > .03); ratio = np.clip(pe/np.maximum(np.where(ok, q0, 1), 1e-6), 0, 4); cs = np.where(ok, np.clip(pe*np.clip(q1/np.maximum(np.where(ok, q0, 1), 1e-6), 0, 4), 0, 1.3), pe)
            dev = np.abs(cs-z['cs'])[site >= 0].max(); cb = np.where(np.isfinite(al) & np.isfinite(q1), np.clip(np.where(ok, al*ratio+(1-al)*mu, mu)*q1, 0, 1.3), cs)
            qf = np.where(np.isfinite(q1), q1, mean[b1, sl]); np.savez_compressed(O/f'rows_{n}.npz', y=y, pers=pe, cs=cs, cb=cb, site=site, names=np.array(names), day=qf > .03, var=np.abs(np.diff(L, axis=1)).max(1) >= .2, week=(doy-1)//7)
            print(n, len(y), 'clear-sky check', round(float(dev), 5), 'daylight %', round(100*(qf[site >= 0] > .03).mean(), 1), flush=True)
