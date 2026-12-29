"""Ausgrid import. Uses the gross generation channel (GG)."""
from paths import DATA
import numpy as np, pandas as pd
SRC, OUT = DATA/'3_Ausgrid_Sydney_AU', DATA/'protocol'
parts = []
for f, fmt in (('2010-2011','%d-%b-%y'),('2011-2012','%d/%m/%Y'),('2012-2013','%d/%m/%Y')):
    r = pd.read_csv(f'{SRC}/Solar home {f}.csv', skiprows=1, low_memory=False)
    r = r[r['Consumption Category'].str.strip() == 'GG']; h = [c for c in r.columns if c.count(':') == 1 and c[0].isdigit()]
    assert len(h) == 48, len(h)
    try: d = pd.to_datetime(r.date, format=fmt)
    except ValueError: d = pd.to_datetime(r.date, dayfirst=True, format='mixed')
    t = np.repeat(d.values, 48) + np.tile(np.arange(48)*30, len(r)).astype('timedelta64[m]')
    parts.append(pd.DataFrame({'Timestamp': t, 'Power_kW': r[h].to_numpy(float).ravel()/0.5, 'Site_ID': np.repeat(r.Customer.astype(str).values, 48)}))
    print(f, len(r), r.Customer.nunique(), d.min(), d.max())
T = pd.concat(parts, ignore_index=True); T['Site_ID'] = 'ID_' + T.Site_ID
dup = T.duplicated(['Site_ID','Timestamp']).sum(); print('duplicates', dup)
T = T.drop_duplicates(['Site_ID','Timestamp']).sort_values(['Site_ID','Timestamp'], ignore_index=True)
a, b = T.Timestamp.min(), T.Timestamp.max(); T['Split'] = 'train'
T.loc[T.Timestamp > a + .70*(b-a), 'Split'] = 'val'; T.loc[T.Timestamp > a + .85*(b-a), 'Split'] = 'test'
rare = np.zeros(len(T), int); info = {}
for s, i in T.groupby('Site_ID').indices.items():
    x = T.Power_kW.to_numpy()[i]; c = np.percentile(x[x > 0], 99.5, method='hazen'); info[s] = (c, (x <= 0).mean())
    near = pd.Series(x >= .99*c).astype(int).rolling(3, min_periods=1).sum().to_numpy() >= 3
    prev = np.r_[np.nan, x[:-1]]
    with np.errstate(all='ignore'): drop = (x > 0) & (prev > 0) & ((x-prev)/x < -.5)
    rare[i] = near | drop
T['IsRareEvent'] = rare; q = pd.DataFrame(info, index=['cap','zero']).T; print(q.describe().round(3)); print(len(T), T.Site_ID.nunique(), T.Split.value_counts().to_dict())
print(T.groupby(T.Timestamp.dt.hour).Power_kW.mean().round(3).to_dict())
T.to_csv(f'{OUT}/dataset3_Ausgrid_raw_harmonized_labeled.csv', index=False)
