import numpy as np,pandas as pd,glob
from report import *
import prep
o,h,l,c,ao,ah,al,ac,s=D['M'].T; rsi=q.rsi.values
# 1) Doom เขียนใหม่แบบตรงไปตรงมา ไม่ใช้ mirror
def naive(k,d,newrule=False):
    legs=[ao[k] if d>0 else o[k]]; Z=[1.]; N_=3 if newrule else 4; mult=1 if newrule else 2; tpm=6 if newrule else 2
    r0=rsi[D['sig'][k]]; a0=q.atrh1.values[D['sig'][k]]; j=k
    while True:
        add=False
        if newrule and ix[j].weekday()==4 and (ix[j].hour,ix[j].minute)>=(20,25):
            x=o[j] if d>0 else ao[j]; return j,sum(z*(x-e)*d for z,e in zip(Z,legs)),5
        while len(legs)<N_:
            nxt=legs[-1]-4*d; hit=(al[j]<=nxt) if d>0 else (h[j]>=nxt)
            if not hit or (newrule and D['news'][j]): break
            fill=(min(ao[j],nxt) if d>0 else max(o[j],nxt))
            if len(legs)==3 and not newrule:
                x=fill-s[j]*d
                if a0<3: return j,sum(z*(x-e)*d for z,e in zip(Z,legs)),3
                rr=rsi[D['last'][j]]
                if (r0-rr if d>0 else rr-r0)>5: return j,sum(z*(x-e)*d for z,e in zip(Z,legs)),4
            legs.append(fill); Z.append(Z[-1]*mult); add=True
        pnl=lambda x:sum(z*(x-e)*d for z,e in zip(Z,legs))
        if len(legs)==N_:
            S=legs[-1]-10*d
            if (l[j]<=S if d>0 else ah[j]>=S):
                x=S if add else (min(o[j],S) if d>0 else max(ao[j],S)); return j,pnl(x),2
        goal=10. if len(legs)==1 else tpm
        if add:
            if pnl(c[j] if d>0 else ac[j])>=goal-1e-9: return j,goal,1
        elif j>k and pnl(h[j] if d>0 else al[j])>=goal-1e-9: return j,max(goal,pnl(o[j] if d>0 else ao[j])),1
        j+=1
        if j>=N: return j,None,0
for nm,k,nr in (('orig',DO,0),('new',DN,1)):
    T=go(**k,**big)[3]; bad=0
    for t in T:
        j,p_,w=naive(int(t[1]),int(t[3]),nr)
        if j!=int(t[2]) or abs(p_-t[6])>1e-6 or w!=t[7]: bad+=1
    print('Doom independent',nm,'trades',len(T),'mismatch',bad)
# 2) Trend bot อิสระ: ตรวจทุกไม้
T,_=trend(D['M'],D['Q'],D['sig'],D['day'],0,0,0,0,.1,0,N); bad=0
for t in T[::5]:
    k=int(t[1]); d=int(t[3]); A=3*q.atr.values[D['sig'][k]]; e=ao[k] if d>0 else o[k]; S=e-d*max(A,8); b=e; j=k
    while True:
        if (l[j]<=S if d>0 else ah[j]>=S):
            x=S if j==k else (min(o[j],S) if d>0 else max(ao[j],S)); break
        b=max(b,h[j]) if d>0 else min(b,al[j]); S=max(S,b-A) if d>0 else min(S,b+A); j+=1
    if j!=int(t[2]) or abs((x-e)*d*.1-t[4])>1e-6: bad+=1
print('Trend independent checked',len(T[::5]),'mismatch',bad)
# 3) Harry: ตรวจเงื่อนไขและช่วงผลลัพธ์อิสระ
T=go(**HO,**big)[3]; bad=0
def nh(k_e,d,R,entry_dist):pass
for t in T:
    k=int(t[1]);d=int(t[3]); i0=D['last'][k]; ok=False
    for i in (i0,i0-1,i0-2):
        a=q.iloc[i]; pr=q.iloc[i-20:i]
        if d>0 and a.l<pr.l.min()<a.c and a.h4==1 and a.h1==1 and not a.lh: ok=True
        if d<0 and a.h>pr.h.max()>a.c and a.h4==-1 and a.h1==-1 and not a.hl: ok=True
    if not ok: bad+=1
print('Harry signals re-checked',len(T),'bad',bad,'max/day',pd.Series(ix[T[:,1].astype(int)].date).value_counts().max(),'SL dist range',T[:,8].min().round(2),T[:,8].max().round(2))
# 4) lookahead: ตัดข้อมูลแล้วคำนวณใหม่ ต้องเท่าเดิม
real=pd.read_pickle
cut=[f for f in sorted(glob.glob(prep.B+'/data/m1_*.pkl')) if f<prep.B+'/data/m1_2023_07'][:]
g=glob.glob; prep.glob.glob=lambda p:cut; m2,q2,*_=prep.build(); prep.glob.glob=g
cols=[x for x in q2.columns if x not in('fh','fl')]; a=q2[cols].astype(float).iloc[:-1]; b=q.loc[a.index,cols].astype(float)
print('lookahead diff max',np.nanmax(np.abs(a.values-b.values)),'nan mismatch',(a.isna()!=b.isna()).sum().sum())
print('== alt interpretations')
print('Doom $10=money @0.40 (price 25)',st(go(**DO,**big,d_tp1=25.)[3])); print('Doom $10=money @0.90 (11.1)',st(go(**DO,**big,d_tp1=11.11)[3]))
print('Doom flat3+trend',st(go(**{**DO,**dict(d_nleg=3,d_mult=1.,d_tpm=6.,d_rsi4=0,d_atr4=0,d_trend=1)},**big)[3]))
def cl(T,col): 
    x=pd.Series(T[:,col]).groupby(ix[T[:,1].astype(int)].to_period('M')).sum(); return x.mean()/(x.std()/len(x)**.5)
for n,a in dict(orig=(0,0,0,0),trail8=(1,0,0,0),trail8_filt=(1,0,1,0),new=(1,1,1,1)).items():
    T,dd=trend(D['M'],D['Q'],D['sig'],D['day'],*a,.1,0,N); y=ix[T[:,1].astype(int)].year; print(n,'monthly-clustered t(R)',round(cl(T,6),2),'t excluding 2025-26',round(cl(T[y<2025],6),2),'$',T[:,4].sum().round(1),'dd',round(dd,1),'pre25 R',T[y<2025,6].sum().round(1), 'PF',round(T[T[:,4]>0,4].sum()/-T[T[:,4]<0,4].sum(),2))
starts=[int(np.searchsorted(ix.values,np.datetime64(t))) for t in pd.date_range('2020-04-01','2025-12-01',freq='MS')]
print('== Duo variants 12m')
base=dict(**{**DN,**HN},eq0=360.,d_lot=.85,d_eq=360.,h_risk=.02,p_day=.10,p_dd=.25,p_nodup=1)
OA=dict(doom=1,harry=1,eq0=360.,d_lot=.9,d_eq=360.)
G=dict(d_nleg=3,d_mult=1.,d_tpm=6.,d_rsi4=0,d_atr4=0,d_trend=1)
for n,k in {'orig':OA,'new':base,'new nohalt':{**base,'p_dd':0.},'new halt40':{**base,'p_dd':.4},'new halt40 half risk':{**base,'p_dd':.4,'d_lot':.42,'h_risk':.01},'orig rules, risk cut only':{**OA,'d_lot':.18,'h_risk':.02},'orig+trend filter, risk cut':{**OA,'d_lot':.18,'h_risk':.02,'d_trend':1}}.items():
    R=np.array([(lambda r:(r[0]/360,r[1],r[5]))(go(s_,min(N,int(np.searchsorted(ix.values,(ix[s_]+pd.DateOffset(years=1)).to_datetime64()))),**k)) for s_ in starts],float)
    print(f'{n:28s} med x{np.median(R[:,0]):.2f} p10 x{np.quantile(R[:,0],.1):.2f} p90 x{np.quantile(R[:,0],.9):.2f} medDD {100*np.median(R[:,1]):.0f}% maxDD {100*R[:,1].max():.0f}% DD>=50 {100*(R[:,1]>=.5).mean():.0f}% profit {100*(R[:,0]>1).mean():.0f}% halted {100*R[:,2].mean():.0f}%')
print('== full period from 2020-04 single run');
for n,k in {'doom_orig':dict(**DO,eq0=87.),'doom_new':dict(**DN,eq0=87.,d_lot=.2),'duo_orig':OA}.items():
    r=go(starts[0],N,**k); T=r[3]; print(n,'final',round(r[0],2),'maxDD',round(r[1]*100),'first full SL',next((str(ix[int(t[2])]) for t in T if t[0]==2 and t[7]==2),None),'n',len(T))
