"""Doom: ขยับ TP หลายไม้ทีละ $1 (ต่อ 1 lot ของไม้แรก)"""
from sweep_doom import *
starts=[int(np.searchsorted(ix.values,np.datetime64(t))) for t in pd.date_range('2020-04-01','2025-12-01',freq='MS')]
ends=[min(N,int(np.searchsorted(ix.values,(ix[a]+pd.DateOffset(years=1)).to_datetime64()))) for a in starts]
def money(**k):
    r=np.array([go(a,b,**{**DO,'eq0':87.,**k})[:2] for a,b in zip(starts,ends)]); f=r[:,0]/87
    return f'med x{np.median(f):.2f} profit {100*(f>1).mean():.0f}% DD>=50 {100*(r[:,1]>=.5).mean():.0f}% medDD {100*np.median(r[:,1]):.0f}%'
for tr in (0,1):
    for t in (2,3,4,5,6,7,8,10,12,15):
        T=ev(d_tpm=float(t),d_trend=tr); m=T[T[:,8]>1]; w=m[m[:,7]==1,6]
        show(f'trend={tr} tp={t}',T); print('     full SL',int((T[:,7]==2).sum()),'| lot0.40',money(d_tpm=float(t),d_trend=tr),'| lot0.04',money(d_tpm=float(t),d_trend=tr,d_lot=.04))
