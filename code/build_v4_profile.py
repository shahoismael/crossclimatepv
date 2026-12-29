import numpy as np, pandas as pd
def profile_table(s, step):
    """Clear-sky profile of a site: 90th percentile of training power by time of day and 10-day period (three-period window)."""
    t = pd.DatetimeIndex(s['t']); sl = ((t.hour*60 + t.minute)//step).to_numpy(); b = np.minimum((t.dayofyear - 1)//10, 35).to_numpy(); tr = s['split'] == 0
    q = pd.DataFrame({'sl': sl[tr], 'b': b[tr], 'p': s['p'][tr]}).dropna(); C = np.full((36, 1440//step), np.nan)
    g = pd.concat([q.assign(b=(q.b + k) % 36) for k in (-1, 0, 1)]).groupby(['b', 'sl']).p.quantile(.9)
    C[g.index.get_level_values(0), g.index.get_level_values(1)] = g.values
    return C
