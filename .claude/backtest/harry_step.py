"""Harry: ขยับทีละค่า หน่วย R"""
from sweep_doom import *
def evh(**k): return go(**{**HO,**big,**k})[3]
o,h,l,c,ao,ah,al,ac,sp_=D['M'].T
def naive(t):
    """เขียนใหม่แยกจาก engine: หา P/L จากไม้ที่เข้าแล้ว (กฎเดิม)"""
    k=int(t[1]);d=int(t[3]);SLd=t[8]; i=D['last'][k]
    for i0 in (i,i-1,i-2):
        a=q.iloc[i0]; p20=q.iloc[i0-20:i0]
        if (d>0 and a.l<p20.l.min()<a.c) or (d<0 and a.h>p20.h.max()>a.c):
            k0=int(np.where(D['sig'][max(0,k-40):k+1]==i0)[0][0])+max(0,k-40); e0=ao[k0] if d>0 else o[k0]
            raw=(e0-(a.l-.5)) if d>0 else ((a.h+.5)-e0); dist=max(raw,8); S=e0-d*dist; lim=e0-d*.5*dist; ent=None
            for j in range(k0,k+1):
                if D['tmin'][j]>=D['tmin'][k0]+15: ent=ao[j] if d>0 else o[j]; break
                if (al[j]<=lim if d>0 else h[j]>=lim): ent=min(ao[j],lim) if d>0 else max(o[j],lim); break
            if ent is not None and j==k and abs(abs(ent-S)-SLd)<1e-6: break
    else: return None
    R=max(abs(ent-S),.3); L=D['last'][k]; sw=(q.fh if d>0 else q.fl).values[max(0,L-200):L-1]; sw=sw[~np.isnan(sw)]
    sw=[v for v in sw if (v-ent)*d>=.5*R-1e-9 and (v-ent)*d<2.5*R]; T1=(min(sw) if d>0 else max(sw)) if sw else ent+d*2.5*R; T2=ent+d*2.5*R
    g=0;half=.5;left=2;j=k
    while True:
        lo,hi,op,cl=(l[j],h[j],o[j],c[j]) if d>0 else (ah[j],al[j],ao[j],ac[j])
        if (S-lo)*d>=0:
            x=S if j==k else (min(op,S) if d>0 else max(op,S)); return j,g+(x-ent)*d*half*left
        if j>k or (cl-T1)*d>=0:
            if left==2 and (hi-T1)*d>=0:
                g+=(T1-ent)*d*half; left=1
                if (hi-T2)*d>=0: return j,g+(T2-ent)*d*half
                if (T1-ent)*d>.6: S=ent+.6*d
                if (S-cl)*d>=0: return j,g+(cl-ent)*d*half
            elif left==1 and (hi-T2)*d>=0: return j,g+(T2-ent)*d*half
        j+=1
if __name__=='__main__':
    T=evh(); bad=0
    for t in T:
        r=naive(t)
        if r is None or r[0]!=int(t[2]) or abs(r[1]-t[4])>1e-5: bad+=1
    print('Harry P/L independent',len(T),'mismatch',bad)
    A={'base':{}}
    for v in (.75,1.,1.5,2.,99.): A[f'tp1>={v}']=dict(h_tp1min=v)
    for v in (2.,3.,4.,5.,7.,10.): A[f'tp2={v}']=dict(h_tp2=v)
    A['noBE']=dict(h_be=0)
    for v in (1.,2.,3.): A[f'tp2=20 trail{v}']=dict(h_tp2=20.,h_trail=v)
    for v in (0.,.25,.75): A[f'limit={v}']=dict(h_limit=v)
    for v in (5.,10.,12.,15.): A[f'slmin={v}']=dict(h_slmin=v)
    for v in (30.,50.): A[f'slmax={v}']=dict(h_slmax=v)
    for n,b in (('LH',1),('candle',2),('short',4),('range20',8)): A['drop '+n]=dict(h_filters=15-b)
    A['only short']=dict(h_filters=4);A['only range20']=dict(h_filters=8);A['none']=dict(h_filters=0)
    for n,k in A.items(): show(n,evh(**k))
    print(HO)
