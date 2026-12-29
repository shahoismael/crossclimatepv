"""DKASC import. Array 14 (Kyocera, 5.4 kW, fixed, one meter), 5 min readings averaged to 15 min. Missing readings stay missing.
Readings below -5% or above 150% of rated capacity are set to missing. The installation year 2008 is not used."""
from paths import DATA
import numpy as np, pandas as pd
SRC, OUT = DATA/'1_DKASC_AliceSprings_AU'/'90-Site_DKA-M3_A-Phase.csv', DATA/'protocol'/'dataset1_DKASC_15min_labeled.csv'; W = {'Global_Horizontal_Radiation':'Irradiance_Wm2','Weather_Temperature_Celsius':'Temp_C','Weather_Relative_Humidity':'Humidity_pct','Wind_Speed':'Wind_ms'}
r = pd.read_csv(SRC, usecols=['timestamp','Active_Power',*W]).rename(columns={**W,'Active_Power':'Power_kW'}); r.index = pd.to_datetime(r.pop('timestamp'), format='mixed')
r = r.apply(pd.to_numeric, errors='coerce').sort_index(); r = r[r.index >= '2009-01-01']; bad = (r.Power_kW < -.05*5.4) | (r.Power_kW > 1.5*5.4); r.loc[bad,'Power_kW'] = np.nan
r.loc[(r.Irradiance_Wm2 < 0) | (r.Irradiance_Wm2 > 1500),'Irradiance_Wm2'] = np.nan
g = r.resample('15min').mean(); a, b = g.index[0], g.index[-1]; x = g.Power_kW.to_numpy(); c = np.percentile(x[x > 0], 99.5)
g['Site_ID'] = 'ID_DKASC_14'; g['Climate_Zone'] = 'BWh_desert'; g['Split'] = np.where(g.index <= a+.7*(b-a), 'train', np.where(g.index <= a+.85*(b-a), 'val', 'test'))
near = pd.Series(x >= .99*c).astype(int).rolling(3, min_periods=1).sum().to_numpy() >= 3; prev = np.r_[np.nan, x[:-1]]
with np.errstate(all='ignore'): g['IsRareEvent'] = (near | ((x > 0) & (prev > 0) & ((x-prev)/x < -.5))).astype(int)
g.rename_axis('Timestamp').reset_index()[['Timestamp','Power_kW','Irradiance_Wm2','Temp_C','Humidity_pct','Wind_ms','Site_ID','Climate_Zone','Split','IsRareEvent']].to_csv(OUT, index=False, date_format='%Y-%m-%d %H:%M:%S')
print('rows', len(g), a, b, 'removed', int(bad.sum()), 'c_i', c); print(g.groupby('Split').agg(n=('Power_kW','size'), valid=('Power_kW','count'), irr=('Irradiance_Wm2','count')))
