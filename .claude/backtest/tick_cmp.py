"""เทียบ Doom: M1 กับ tick, รายปี, รอบ 12 เดือน, และรันต่อเนื่อง 2023-26"""
import os
from sweep_doom import *
def m1(k):
    tr,tp,sp={'orig':(0,2.,0.),'orig+.07':(0,2.,.07),'new':(1,6.,0.),'new+.07':(1,6.,.07)}[k]
    M0=D['M']; D['M']=M0.copy(); D['M'][:,4:9]+=sp; T=ev(d_tpm=tp,d_trend=tr); D['M']=M0
    s_=ix.values.astype('datetime64[s]').astype(np.int64); return np.column_stack([s_[T[:,1].astype(int)],s_[T[:,2].astype(int)],T[:,3],T[:,6],T[:,7],T[:,8]])
def money(T,a,b,l0,eq0=87.,ref=87.):
    e=eq0;pk=e;dd=0
    for r in T[(T[:,0]>=a)&(T[:,0]<b)]:
        l=np.floor(min(1,e/ref)*l0*100+1e-6)/100
        if l<.01: break
        lo=e+r[6]*l; dd=max(dd,(pk-lo)/pk)
        if lo<=0: return 0,1.
        e+=r[3]*l; pk=max(pk,e)
    return e/eq0,dd
def ts(x): return np.datetime64(x,'s').astype(np.int64)
def desc(T):
    r=T[:,3]; return f'n={len(r)} win={100*(r>0).mean():.1f}% PF={r[r>0].sum()/-r[r<0].sum():.2f} sum={r.sum():+.0f} fullSL={(T[:,4]==2).sum()} t={r.mean()/r.std()*len(r)**.5:+.2f}'
if __name__=='__main__':
    K=pd.read_pickle(prepB+'/data/tick_doom.pkl') if os.path.exists((prepB:=os.path.dirname(os.path.abspath(__file__)))+'/data/tick_doom.pkl') else {}
    for k,T in K.items():
        A=m1(k); print('##',k,'\n M1  ',desc(A),'\n tick',desc(T)); y=pd.to_datetime(T[:,0],unit='s').year; ya=pd.to_datetime(A[:,0],unit='s').year
        print(pd.DataFrame({'M1':pd.Series(A[:,3]).groupby(ya).sum(),'tick':pd.Series(T[:,3]).groupby(y).sum(),'n_tick':pd.Series(T[:,3]).groupby(y).size()}).round(0).T.to_string())
        for nm,(a,b) in {'2020-22':('2020-01-01','2023-01-01'),'2023-26':('2023-01-01','2026-12-01')}.items(): print(' ',nm,'tick',desc(T[(T[:,0]>=ts(a))&(T[:,0]<ts(b))]))
        for l0 in ((.4,) if k.startswith('orig') else (.04,.08,.4)):
            R=np.array([money(T,ts(d.isoformat()),ts((d+pd.DateOffset(years=1)).isoformat()),l0) for d in pd.date_range('2020-04-01','2025-12-01',freq='MS')])
            c1=money(T,ts('2023-01-01'),ts('2026-12-01'),l0); c2=money(T,ts('2020-01-01'),ts('2026-12-01'),l0)
            print(f'  lot{l0} 12m: med x{np.median(R[:,0]):.2f} profit {100*(R[:,0]>1).mean():.0f} DD>=50 {100*(R[:,1]>=.5).mean():.0f} | cont 23-26 x{c1[0]:.2f} DD {c1[1]*100:.0f} | cont 20-26 x{c2[0]:.2f} DD {c2[1]*100:.0f}')
            r23=np.array([money(T,ts(d.isoformat()),ts((d+pd.DateOffset(years=1)).isoformat()),l0)[0] for d in pd.date_range('2023-01-01','2025-12-01',freq='MS')]); print(f'     12m rounds starting 2023+: med x{np.median(r23):.2f}')
    print('== Duo M1 ต่อเนื่อง 2023-26 ($360)'); k0=int(np.searchsorted(ix.values,np.datetime64('2023-01-01')))
    for n,k in {'orig':dict(doom=1,harry=1,eq0=360.,d_lot=.9,d_eq=360.),'doom orig':dict(doom=1,eq0=87.)}.items():
        r=go(k0,N,**k); print(n,'final',round(r[0],1),'x%.2f'%(r[0]/k.get('eq0')),'DD%',round(100*r[1]))
