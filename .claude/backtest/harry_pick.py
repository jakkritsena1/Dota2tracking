"""Harry ตัดเหลือตัวกรองแท่งสั้นตัวเดียว แล้วขยับต่อทีละค่า + สเปรด + เงินจริง"""
import sys
from harry_step import *
S4=dict(h_filters=4)
def part1():
    A={'S':{}, 'S+candle':dict(h_filters=6),'S+LH':dict(h_filters=5)}
    for v in (0.,.25,.75): A[f'S limit{v}']=dict(h_limit=v)
    for v in (.75,1.,1.5,99.): A[f'S tp1>={v}']=dict(h_tp1min=v)
    for v in (1.5,2.,3.,4.): A[f'S tp2={v}']=dict(h_tp2=v)
    A['S noBE']=dict(h_be=0)
    A['S lim0 tp1>=1']=dict(h_limit=0.,h_tp1min=1.); A['S lim0 tp2=3']=dict(h_limit=0.,h_tp2=3.);A['S lim0 candle']=dict(h_limit=0.,h_filters=6)
    for n,k in A.items(): show(n,evh(**{**S4,**k}))
def part2():
    Q0=D['Q'].copy()
    for th in (.5,.6,.7,.8,.9,1.,1.1):
        D['Q']=Q0.copy(); D['Q'][:,5]*=.7/th
        for lm in (.5,0.): show(f'short<{th} lim{lm}',evh(**S4,h_limit=lm))
    D['Q']=Q0; M0=D['M'].copy()
    for a in (.07,.15,.3):
        D['M']=M0.copy(); D['M'][:,4:9]+=a
        for n,k in {'orig':{},'S':S4,'S lim0':{**S4,'h_limit':0.}}.items(): show(f'+sp{a} {n}',evh(**k))
def part3():
    st_=[int(np.searchsorted(ix.values,np.datetime64(t))) for t in pd.date_range('2020-04-01','2025-12-01',freq='MS')]
    en=[min(N,int(np.searchsorted(ix.values,(ix[a]+pd.DateOffset(years=1)).to_datetime64()))) for a in st_]
    for n,k in {'S':S4,'S lim0':{**S4,'h_limit':0.}}.items():
        T=evh(**k); print(n); print(yr(T)); mth=pd.Series(T[:,6]).groupby(ix[T[:,1].astype(int)].to_period('M')).sum(); print('monthly t',round(mth.mean()/mth.std()*len(mth)**.5,2),'months+',round((mth>0).mean(),2)); print('long',st(T[T[:,3]>0]),'\nshort',st(T[T[:,3]<0])); r=T[:,6]; cs=r.cumsum(); print('maxDD R',(np.maximum.accumulate(cs)-cs).max().round(1),'losing streak',max(len(x) for x in ''.join('L' if y<0 else 'W' for y in r).split('W')),'worst5',np.sort(r)[:5].round(1))
    D['M']=D['M'].copy(); D['M'][:,4:9]+=.07
    for n,k in {'orig 1.5lot':{},'orig 1%':dict(h_risk=.01),'S 1.5lot':S4,'S .5%':{**S4,'h_risk':.005},'S 1%':{**S4,'h_risk':.01},'S 2%':{**S4,'h_risk':.02},'S lim0 1%':{**S4,'h_limit':0.,'h_risk':.01},'S lim0 2%':{**S4,'h_limit':0.,'h_risk':.02}}.items():
        r=np.array([go(a,b,**{**HO,'eq0':360.,**k})[:2] for a,b in zip(st_,en)]); f=r[:,0]/360
        print(f'{n:12s} med x{np.median(f):.2f} p10 x{np.quantile(f,.1):.2f} p90 x{np.quantile(f,.9):.2f} profit {100*(f>1).mean():.0f}% medDD {100*np.median(r[:,1]):.0f}% maxDD {100*r[:,1].max():.0f}% DD>=50 {100*(r[:,1]>=.5).mean():.0f}%')
if __name__=='__main__': [part1,part2,part3][int(sys.argv[1])-1]()
