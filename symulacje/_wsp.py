import numpy as np, warnings; warnings.filterwarnings('ignore')
from dane import wczytaj_wszystko, L
from sym_pi import u_z_pozycji
d = wczytaj_wszystko(); rows=d['rows']; ts=d['ts']; n=len(ts)
A=np.array([r['a'] for r in rows],float)
Z=A[:,0]/10; BJ=A[:,1]/10; T=A[:,2]/10; TS=A[:,3]/10; R=A[:,4]/10; PK=A[:,6]/10; TR=A[:,7]/10; RH=A[:,8]/10; CI=A[:,9]/10; DY=A[:,10].copy(); DY[DY<=0]=np.nan
K=np.array([r['k'] for r in rows],float); S=np.array([r['s'] for r in rows],float); P=np.array([r['state']&1 for r in rows],float)
U=np.array([u_z_pozycji(k,s) for k,s in zip(K,S)])
hour=np.array([L(t).hour+L(t).minute/60 for t in ts]); day=np.array([L(t).day for t in ts])
ok=np.r_[False,np.diff(ts)<120]
def cc(a,b):
    m=np.isfinite(a)&np.isfinite(b); return np.corrcoef(a[m],b[m])[0,1] if m.sum()>50 else np.nan
def lagcorr(x,y,lags):
    out=[]
    for l in lags:
        if l>=0: a,b=x[:n-l],y[l:]
        else: a,b=x[-l:],y[:n+l]
        out.append(cc(a,b))
    return out
def fut(x,h): return np.array([x[i+h]-x[i] if i+h<n and ts[i+h]-ts[i]<(h+3)*60 else np.nan for i in range(n)])
def ma(x,k):
    o=np.full(n,np.nan)
    for i in range(k-1,n): o[i]=np.nanmean(x[i-k+1:i+1])
    return o
def fmt(lags,cs): return ' '.join(f'{l}:{c:+.2f}' for l,c in zip(lags,cs))
