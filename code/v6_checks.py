"""Two checks: negative forecasts set to zero, and Ausgrid homes with a test week without output left out."""
import sys,glob,importlib,numpy as np
from pathlib import Path
from scipy.io import loadmat
sys.argv=['x']; from paths import DATA
import v6_tables as v
D=DATA; Z={}
def agg(t,yp):
    if t not in Z: z=np.load(D/'v6'/'stats'/f'rows_{t}.npz'); Z[t]={k:z[k] for k in z.files}
    z=Z[t]; S=len(z['names']); e=(z['y']-yp)**2; out=[]
    for m in (z['site']>=0,(z['site']>=0)&z['day'],(z['site']>=0)&z['day']&z['var']): out.append(np.bincount(z['site'][m]*53+z['week'][m],e[m],minlength=S*53).reshape(S,53).astype('f4'))
    return np.stack(out)
sets=['one step','180 min']; want={t for s in sets for t in v.SET[s]}
base={(s,m):[v.pool(v.cube(m,v.SET[s],'pers',k)) for k in (0,1)] for s in sets for m in v.M}
n=0;neg={};raw=[]
def put(m,tr,te,s,yp):
    global n
    yp=yp.astype(float); k=(m,tr,te,int(s))
    if k in v.P: raw.append(np.abs(agg(te,yp)-v.P[k]).max()); v.P[k]=agg(te,np.maximum(yp,0)); n+=1; neg.setdefault(m,[]).append(np.mean(yp<0))
for f in sorted(glob.glob(str(D/'v4/pred/*__*.mat')))+sorted(glob.glob(str(D/'v6/pred/*__*.mat'))):
    a,te=Path(f).stem.split('__'); q,m,s=a.rsplit('_',2); q=q.replace('saved_','c15_')
    if '/v4/' in f and ('DKASC' in te or 'DKASC' in q or 'LOCO' in q): continue
    if q in want and te in want: put(m,q,te,s,loadmat(f)['yp'].ravel())
for f in sorted((D/'v6/pred_gbm').glob('*.npz')):
    q,_,s=f.stem.rsplit('_',2)
    if q in want:
        z=np.load(f); [put('GBM',q,te,s,z[te]) for te in z.files if te in want]
print('replaced',n,'of',sum(1 for k in v.P if k[1] in want and k[2] in want),{m:round(100*np.mean(x),1) for m,x in neg.items()},'% negative')
for s in sets:
    for m in v.M:
        for k,l in ((0,'all'),(1,'day')): print(s,m,l,'same/transf/gap before',np.round(base[s,m][k],4),'after',np.round(v.pool(v.cube(m,v.SET[s],'pers',k)),4))
v=importlib.reload(v)
for s in sets:
    t=v.SET[s][2]; z=np.load(D/'v6/stats'/f'rows_{t}.npz'); ok=(z['site']>=0)&z['day']; S=len(z['names']); print(z.files)
    i=z['site'][ok]*53+z['week'][ok]; c=np.bincount(i,minlength=S*53).reshape(S,53); mx=np.zeros(S*53); np.maximum.at(mx,i,z['y'][ok]); mx=mx.reshape(S,53)
    for thr in (1e-9,.01):
        bad=((c>=10)&(mx<=thr)).any(1); print(s,'Ausgrid homes with a week without output, thr',thr,bad.sum())
        for m in v.M:
            C=v.cube(m,v.SET[s],'pers'); print('  ',m,round(v.pool(C)[2],4),'->',round(v.pool({k:(np.where(bad,np.nan,x) if k[1]==2 else x) for k,x in C.items()})[2],4))
