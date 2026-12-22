"""เครื่องจำลองบนแท่ง M1 (bid/ask จริง) 1 lot = 1 oz. ชน SL กับ TP ในแท่งเดียวกัน = นับ SL ก่อน"""
import numpy as np
from numba import njit
from collections import namedtuple
P=namedtuple('P','''harry doom h_lot h_cap_eq h_risk h_mart h_tp1min h_lh h_missmax h_rdef h_limit h_day15 h_filters h_tp2 h_be h_trail h_slmin h_slmax
 d_lot d_eq d_nleg d_mult d_tp1 d_tpm d_step d_sl d_atrpre d_atr4 d_rsi4 d_relax d_trend d_newsadd d_wkend d_r5 d_monday
 p_day p_dd p_nodup eq0''')
BASE=dict(harry=0,doom=0,h_lot=1.5,h_cap_eq=0.,h_risk=0.,h_mart=0,h_tp1min=.5,h_lh=1,h_missmax=0,h_rdef=0,h_limit=.5,h_day15=1,h_filters=15,h_tp2=2.5,h_be=1,h_trail=0.,h_slmin=8.,h_slmax=20.,
 d_lot=.4,d_eq=87.,d_nleg=4,d_mult=2.,d_tp1=10.,d_tpm=2.,d_step=4.,d_sl=10.,d_atrpre=0,d_atr4=1,d_rsi4=1,d_relax=1,d_trend=0,d_newsadd=0,d_wkend=0,d_r5=1,d_monday=1,
 p_day=0.,p_dd=0.,p_nodup=0,eq0=360.)
def params(**k): d=dict(BASE); assert set(k)<=set(d),k; d.update(k); return P(**{a:float(v) for a,v in d.items()})
@njit(cache=True)
def run(M,Q,sig,last,news,day,wd,mins,tmin,p,k0,k1,stop_ruin):
    # M: 0 bo 1 bh 2 bl 3 bc 4 ao 5 ah 6 al 7 ac 8 spread
    # Q: 0 h 1 l 2 c 3 atr 4 rsi 5 short 6 h4 7 h1 8 atrh1 9 r5 10 r20 11 lo20 12 hi20 13 lh 14 hl 15 lh1 16 hl1 17 ham 18 star 19 fh 20 fl
    bal=p.eq0; peak=bal; mdd=0.; T=np.zeros((60000,10)); nt=0; E=np.full(k1-k0,np.nan)
    # harry slots: state0 none 1 pending 2 open(2 halves) 3 runner
    st=np.zeros(2,np.int64); H=np.zeros((2,12)); mart=0; hday=0; dstart=bal; dl=0.; halt=False
    dn=0; dd=1; de=np.zeros(8); dz=np.zeros(8); drsi=0.; datr=0.; dk=0; dlot=0.; lastopen=tmin[k0]; cool=np.full(3,-1e18); cd=-1; ruin=-1; mind=0.
    for k in range(k0,k1):
        if day[k]!=cd: cd=day[k]; hday=0; dstart=bal; dl=0.
        i=sig[k]; sp=M[k,4]-M[k,0]
        stopday=p.p_day>0 and bal-dstart<=-p.p_day*dstart
        if p.p_dd>0 and bal<=peak*(1-p.p_dd): halt=True
        if i>=500 and not halt and not stopday:
            c=Q[i,2]
            # ---- Harry signal
            if p.harry and hday<2 and sp<=.60 and not(p.h_day15 and dl<=-.15*dstart):
                for d in (1,-1):
                    if Q[i,6]!=d or Q[i,7]!=d: continue
                    if d==1: s=Q[i,1]<Q[i,11] and c>Q[i,11]
                    else: s=Q[i,0]>Q[i,12] and c<Q[i,12]
                    if not s: continue
                    if p.h_filters:
                        fm=int(p.h_filters)   # 1=LH/HL 2=แท่งเทียน 4=แท่งสั้น 8=กรอบ20วัน
                        if fm&1 and p.h_lh==1 and (Q[i,13] if d==1 else Q[i,14]): continue
                        if fm&1 and p.h_lh==2 and (Q[i,15] if d==1 else Q[i,16]): continue
                        if fm&2 and (Q[i,18] if d==1 else Q[i,17]): continue
                        if (fm&4 and Q[i,5]<.7) or (fm&8 and Q[i,10]<.06): continue
                    if p.p_nodup and dn>0 and dd==d: continue
                    e=M[k,4] if d==1 else -M[k,0]
                    sl=(Q[i,1] if d==1 else -Q[i,0])-.5; dist=max(e-sl,p.h_slmin); 
                    if dist>p.h_slmax: continue
                    for j in range(2):
                        if st[j]==0:
                            st[j]=1; H[j,0]=d; H[j,1]=e-p.h_limit*dist; H[j,2]=e-dist; H[j,3]=dist; H[j,4]=tmin[k]+15; H[j,5]=e; hday+=1; break
            # ---- Doom entry
            if p.doom and dn==0 and not news[k] and not(p.d_monday and wd[k]==0) and not(p.d_r5 and Q[i,9]>120) and not(p.d_atrpre and Q[i,8]<3) and not(p.d_wkend and wd[k]==4 and mins[k]>=1200):
                lo,hi=20.,80.
                if p.d_relax and tmin[k]-lastopen>14400: lo,hi=25.,75.
                d=0
                if Q[i,4]<lo: d=1
                elif Q[i,4]>hi: d=-1
                if d!=0 and p.d_trend and Q[i,6]==-d and Q[i,7]==-d: d=0
                if d!=0 and tmin[k]-cool[d+1]<720: d=0
                if d!=0 and p.p_nodup:
                    for j in range(2):
                        if st[j]>0 and H[j,0]==d: d=0; break
                if d!=0:
                    lot=np.floor(min(1.,bal/p.d_eq)*p.d_lot*100+1e-6)/100
                    if lot>=.01:
                        dn=1; dd=d; de[0]=M[k,4] if d==1 else -M[k,0]; dz[0]=lot; dlot=lot; drsi=Q[i,4]; datr=Q[i,8]; dk=k; lastopen=tmin[k]; mind=0.
        fl=0.
        # ---- manage Harry
        for j in range(2):
            if st[j]==0: continue
            d=H[j,0]; f=M[k,1] if d==1 else -M[k,6]; x=M[k,2] if d==1 else -M[k,5]; xo=M[k,0] if d==1 else -M[k,4]; xc=M[k,3] if d==1 else -M[k,7]
            newfill=False
            if st[j]==1:
                eo=M[k,4] if d==1 else -M[k,0]; el=M[k,6] if d==1 else -M[k,1]; ent=0.;ok=False
                if tmin[k]>=H[j,4]:
                    ent=eo; ok=True
                    if p.h_missmax and (ent-H[j,2]>p.h_slmax or ent-H[j,5]>.5*H[j,3]): st[j]=0; continue
                    if ent-H[j,2]<=0: st[j]=0; continue
                elif el<=H[j,1]: ent=min(eo,H[j,1]); ok=True
                if not ok: continue
                R=ent-H[j,2] if p.h_rdef==0 else H[j,3]
                if R<=0.3: R=.3
                if p.h_risk>0: lot=np.floor(bal*p.h_risk/(ent-H[j,2])*100/2)/100*2; lot=min(lot,1.5) if p.h_cap_eq else lot
                else: lot=p.h_lot*(1.5**mart if p.h_mart else 1.)
                if lot<.02: st[j]=0; continue
                # TP1 = swing ใกล้สุดที่ >= tp1min R (M15, 200 แท่ง) ถ้าไม่มี/ไกลกว่า 2.5R ใช้ 2.5R
                best=ent+p.h_tp2*R; L=last[k]
                for z in range(max(0,L-200),L-1):
                    v=Q[z,19] if d==1 else -Q[z,20]
                    if v==v and v>=ent+p.h_tp1min*R and v<best: best=v
                H[j,6]=ent;H[j,7]=R;H[j,8]=lot;H[j,9]=best;H[j,10]=ent+p.h_tp2*R;H[j,11]=0.; H[j,4]=k; H[j,5]=ent-H[j,2]
                st[j]=2; newfill=True
            ent=H[j,6]; half=H[j,8]/2; done=False
            if x<=H[j,2]:
                px=H[j,2] if newfill else min(xo,H[j,2]); H[j,11]+=(px-ent)*half*(2 if st[j]==2 else 1); done=True
            elif not newfill or xc>=H[j,9]:
                if st[j]==2 and f>=H[j,9]:
                    H[j,11]+=(H[j,9]-ent)*half
                    if f>=H[j,10]: H[j,11]+=(H[j,10]-ent)*half; done=True
                    else:
                        st[j]=3
                        if p.h_be and H[j,9]>ent+.6: H[j,2]=ent+.6
                        if xc<=H[j,2]: H[j,11]+=(min(xc,H[j,2])-ent)*half; done=True
                elif st[j]==3 and f>=H[j,10]: H[j,11]+=(H[j,10]-ent)*half; done=True
            if not done and st[j]==3 and p.h_trail>0: H[j,2]=max(H[j,2],f-p.h_trail*H[j,5])
            if done:
                g=H[j,11]; bal+=g; dl+=min(0,g); mart=0 if g>0 else min(mart+1,3)
                T[nt]=np.array([1,H[j,4],k,d,g,H[j,8],g/(H[j,8]*H[j,5]),st[j],H[j,5],bal]); nt+=1; st[j]=0
            else: fl+=H[j,11]+(x-ent)*half*(2 if st[j]==2 else 1)
        # ---- manage Doom (long-space)
        if dn>0:
            d=dd; f=M[k,1] if d==1 else -M[k,6]; x=M[k,2] if d==1 else -M[k,5]; xo=M[k,0] if d==1 else -M[k,4]; xc=M[k,3] if d==1 else -M[k,7]
            eo=M[k,4] if d==1 else -M[k,0]; el=M[k,6] if d==1 else -M[k,1]
            added=False; out=0.; why=0; nl=int(p.d_nleg)
            if p.d_wkend and wd[k]==4 and mins[k]>=1225: why=5; out=xo
            while why==0 and dn<nl and el<=de[dn-1]-p.d_step:
                if p.d_newsadd and news[k]: break
                lev=min(eo,de[dn-1]-p.d_step) if not (p.d_newsadd) else min(eo,de[dn-1]-p.d_step)
                if dn==nl-1:
                    r=Q[last[k],4]; weak=(drsi-r)*d>5
                    if p.d_atr4 and datr<3: why=3; out=lev-M[k,8]; break
                    if p.d_rsi4 and weak: why=4; out=lev-M[k,8]; break
                de[dn]=lev; dz[dn]=np.round(dlot*p.d_mult**dn,2); dn+=1; added=True
            w=0.;a=0.
            for z in range(dn): w+=dz[z]; a+=dz[z]*de[z]
            a/=w
            if why==0:
                tp=de[0]+p.d_tp1 if dn==1 else a+p.d_tpm*dlot/w
                if dn==nl and x<=de[nl-1]-p.d_sl: why=2; out=de[nl-1]-p.d_sl if added else min(xo,de[nl-1]-p.d_sl)
                elif added:
                    if xc>=tp: why=1; out=tp
                elif f>=tp and k>dk: why=1; out=max(xo,tp)
            if why:
                g=(out-a)*w; bal+=g
                if g<0: cool[d+1]=tmin[k]
                T[nt]=np.array([2,dk,k,d,g,dlot,g/dlot,why,dn,bal]); nt+=1; dn=0
            else: fl+=(x-a)*w
        eq=bal+fl; E[k-k0]=eq; peak=max(peak,bal); pk=peak
        q=(pk-eq)/pk
        if q>mdd: mdd=q
        if stop_ruin and (eq<=0 or bal<=0): ruin=k; bal=max(0.,min(eq,bal)); E[k-k0:]=0; mdd=1.; break
        if nt>59990: break
    return bal,mdd,ruin,T[:nt],E,halt
@njit(cache=True)
def trend(M,Q,sig,day,p_new,p_gate,p_filt,p_guard,lot,k0,k1):
    """บอทตามเทรนด์: p_gate=เติมเมื่อไม้ก่อน SL>=ทุน, p_filt=กรองออกข้าง, p_guard=สเปรด+แพ้3ไม้หยุดวัน, p_new=trail>=8"""
    n=0; O=np.zeros((5,7)); T=np.zeros((60000,8)); nt=0; li=-99; dl=0; cd=-1; cum=0.;peak=0.;mdd=0.
    for k in range(k0,k1):
        if day[k]!=cd: cd=day[k]; dl=0
        i=sig[k]
        if i>=500 and n<5 and i-li>=4 and not(p_guard and (dl>=3 or M[k,4]-M[k,0]>.6)) and not(p_filt and (Q[i,5]<.7 or Q[i,10]<.06)):
            for d in (1,-1):
                if Q[i,6]!=d or Q[i,7]!=d: continue
                if not (Q[i,2]>Q[i,12] if d==1 else Q[i,2]<Q[i,11]): continue
                g=True
                if p_gate:
                    for z in range(n):
                        if O[z,1]<O[z,0] or O[z,3]!=d: g=False
                if not g: continue
                e=M[k,4] if d==1 else -M[k,0]; tr=3*Q[i,3]; s=max(tr,8.)
                O[n]=np.array([e,e-s,e,d,k,s if p_new else tr,s]); n+=1; li=i
        z=0; fl=0.
        while z<n:
            d=O[z,3]; f=M[k,1] if d==1 else -M[k,6]; x=M[k,2] if d==1 else -M[k,5]; xo=M[k,0] if d==1 else -M[k,4]
            if x<=O[z,1]:
                px=min(xo,O[z,1]) if k>O[z,4] else O[z,1]; g=(px-O[z,0])*lot; cum+=g; dl+=g<0
                T[nt]=np.array([3,O[z,4],k,d,g,lot,(px-O[z,0])/O[z,6],O[z,6]]); nt+=1
                for y in range(z,n-1): O[y]=O[y+1]
                n-=1; continue
            O[z,2]=max(O[z,2],f); ns=O[z,2]-O[z,5]
            if ns>O[z,1]: O[z,1]=ns
            fl+=(x-O[z,0])*lot; z+=1
        peak=max(peak,cum); mdd=max(mdd,peak-cum-fl)
    return T[:nt],mdd
def load():
    import pandas as pd,os
    m,q,sig,last,news=pd.read_pickle(os.path.dirname(os.path.abspath(__file__))+'/data/prep.pkl')
    M=np.column_stack([m.o,m.h,m.l,m.c,m.o+m.so,m.ah,m.al,m.c+m.s,m.s]).astype(float)
    Q=np.column_stack([q[c].astype(float) for c in 'h l c atr rsi short h4 h1 atrh1 r5 r20 lo20 hi20 lh hl lh1 hl1 ham star fh fl'.split()])
    ix=m.index; t=(ix.values.astype('datetime64[m]')).astype(np.int64)
    return m,q,dict(M=M,Q=Q,sig=sig.astype(np.int64),last=last.astype(np.int64),news=news,day=t//1440,wd=ix.weekday.values.astype(np.int64),mins=(t%1440),tmin=t)
