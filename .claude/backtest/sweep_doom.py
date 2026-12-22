"""Doom: เพิ่มกำไรได้ไหม - เลือกค่าจาก 2020-23 แล้วสอบกับ 2024-26"""

from report import *
Y=ix.year.values; cut=int(np.searchsorted(Y,2024))
Qrel=D['Q'].copy(); Qrel[:,9]=Qrel[:,9]/Qrel[:,2]*2000   # $120 ที่ราคา 2000 = 6% ของราคา
def ev(rel=0,**k):
    DD=dict(D); 
    if rel: DD['Q']=Qrel
    T=run(p=params(**{**DO,**{a:b for a,b in big.items() if a!='ruin'},**k}),k0=0,k1=N,stop_ruin=False,**DD)[3]
    return T
def s(T):
    r=T[:,6]
    if len(r)<2: return (len(r),0,0,0,0,0)
    w=r[r>0].sum(); l=-r[r<0].sum(); return (len(r),100*(r>0).mean(),w/max(l,1e-9),r.sum(),r.mean()/(r.std()/len(r)**.5),r.min())
def show(n,T):
    a=T[T[:,1]<cut]; b=T[T[:,1]>=cut]; f=lambda x:'n=%d win=%.1f%% PF=%.2f sum=%+.0f t=%+.2f worst=%.0f'%s(x)
    print(f'{n:26s} ALL {f(T)} | 20-23 {f(a)} | 24-26 {f(b)}')
if __name__=='__main__':
    print('-- A: TP หลายไม้อย่างเดียว (กฎเดิม)')
    for t in (2,5,10,20,30,45,60): show(f'tpm={t}',ev(d_tpm=t))
    print('-- B: TP หลายไม้ + กรองเทรนด์')
    for t in (2,5,10,20,30,45,60): show(f'trend tpm={t}',ev(d_tpm=t,d_trend=1))
    print('-- C: TP ไม้เดียว + กรองเทรนด์')
    for t in (4,6,10,15,20,30): show(f'trend tp1={t}',ev(d_tp1=t,d_trend=1))
    print('-- D: กฎ 5 วันเป็น 6% ของราคา')
    show('rel',ev(1)); show('rel+trend',ev(1,d_trend=1))
