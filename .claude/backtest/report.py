import numpy as np,pandas as pd
from engine import *
m,q,D=load(); ix=m.index; N=len(m)
def go(k0=0,k1=N,ruin=True,**k): return run(p=params(**k),k0=k0,k1=k1,stop_ruin=ruin,**D)
def st(T,col=6):
    r=T[:,col]; 
    if len(r)==0: return 'n=0'
    w=r[r>0].sum(); l=-r[r<0].sum(); se=r.std()/len(r)**.5
    return f'n={len(r):4d} win={100*(r>0).mean():5.1f}% avg={r.mean():+.3f} t={r.mean()/se:+.2f} PF={w/l if l else 9.99:.2f} sum={r.sum():+.1f} worst={r.min():.1f}'
def yr(T,col=6): return pd.Series(T[:,col]).groupby(ix[T[:,1].astype(int)].year).agg(['size','sum']).round(1).T.to_string()
DO=dict(doom=1); DN=dict(doom=1,d_nleg=3,d_mult=1.,d_tpm=6.,d_atrpre=1,d_atr4=0,d_rsi4=0,d_relax=0,d_trend=1,d_newsadd=1,d_wkend=1)
HO=dict(harry=1); HN=dict(harry=1,h_tp1min=1.,h_lh=2,h_missmax=1)
big=dict(eq0=1e7,d_eq=1.,d_lot=1.,h_lot=1.,h_day15=0,ruin=False)
if __name__=='__main__':
    print('== DOOM edge per 1.0 first lot');
    for n,k in [('orig',DO),('new',DN)]:
        T=go(**k,**big)[3]; print(n,st(T)); print(yr(T)); print(' reasons',{int(w):(int((T[:,7]==w).sum()),round(T[T[:,7]==w,6].mean(),1)) for w in np.unique(T[:,7])},'legs',np.bincount(T[:,8].astype(int)))
    print('== DOOM one change at a time from orig')
    for n,k in dict(grid3flat=dict(d_nleg=3,d_mult=1.,d_tpm=6.,d_rsi4=0,d_atr4=0),atrpre=dict(d_atrpre=1),trend=dict(d_trend=1),norelax=dict(d_relax=0),newsadd=dict(d_newsadd=1),wkend=dict(d_wkend=1),no_r5=dict(d_r5=0),no_rsi4=dict(d_rsi4=0)).items(): print(f'{n:10s}',st(go(**{**DO,**k},**big)[3]))
    print('== HARRY edge in R')
    for n,k in [('orig',HO),('new',HN)]:
        for rd in (0,1):
            T=go(**{**k,'h_rdef':rd},**big)[3]; print(n,'Rdef',rd,st(T)); 
            if rd==0: print(yr(T))
    print('== HARRY one change')
    for n,k in dict(tp1_1R=dict(h_tp1min=1.),lh_h1=dict(h_lh=2),lh_off=dict(h_lh=0),miss=dict(h_missmax=1),nolimit=dict(h_limit=0.),nofilters=dict(h_filters=0)).items(): print(f'{n:10s}',st(go(**{**HO,**k},**big)[3]))
    print('== TREND')
    for n,a in dict(orig=(0,0,0,0),trail8=(1,0,0,0),gate=(0,1,0,0),filt=(0,0,1,0),guard=(0,0,0,1),new=(1,1,1,1)).items():
        T,dd=trend(D['M'],D['Q'],D['sig'],D['day'],*a,.1,0,N); print(f'{n:7s}',st(T),f'$={T[:,4].sum():.1f} maxDD$={dd:.1f}'); 
        if n in('orig','new'): print(yr(T,4))
    print('== REAL MONEY: start every month, run 12 months')
    starts=[int(np.searchsorted(ix.values,np.datetime64(t))) for t in pd.date_range('2020-04-01','2025-12-01',freq='MS')]
    acc=dict(doom_orig=dict(**DO,eq0=87.,d_lot=.4,d_eq=87.),doom_new=dict(**DN,eq0=87.,d_lot=.2,d_eq=87.),
     duo_orig=dict(doom=1,harry=1,eq0=360.,d_lot=.9,d_eq=360.),
     duo_new=dict(**{**DN,**HN},eq0=360.,d_lot=.85,d_eq=360.,h_risk=.02,p_day=.10,p_dd=.25,p_nodup=1),
     harry_orig=dict(**HO,eq0=360.),harry_new=dict(**HN,eq0=360.,h_risk=.02))
    for n,k in acc.items():
        R=[]
        for s in starts:
            e=int(np.searchsorted(ix.values,(ix[s]+pd.DateOffset(years=1)).to_datetime64())); b,dd,ru,T,E,ha=go(s,min(e,N),**k); R.append((b/k['eq0'],dd,ha))
        R=np.array(R,float); print(f'{n:10s} n={len(R)} median final x{np.median(R[:,0]):.2f} p10 x{np.quantile(R[:,0],.1):.2f} p90 x{np.quantile(R[:,0],.9):.2f} | loss>=50%DD: {100*(R[:,1]>=.5).mean():.0f}% | DD>=80%: {100*(R[:,1]>=.8).mean():.0f}% | profitable {100*(R[:,0]>1).mean():.0f}% | medDD {100*np.median(R[:,1]):.0f}% | halted {100*R[:,2].mean():.0f}%')
