"""Doom ราย tick (Exness) เทียบกับผลแท่ง M1: python3 tick_doom.py fetch | sim"""
import sys,os,subprocess,zipfile,numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from numba import njit
D_=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
L=[(y,m) for y in range(2020,2027) for m in range(1,13) if (y,m)<=(2026,11)]
def one(ym):
    y,m=ym; out=f'{D_}/tk_{y}_{m:02d}.npy'
    if os.path.exists(out): return 'cached'
    n=f'Exness_XAUUSD_{y}_{m:02d}'; z=f'{D_}/{n}.zip'
    r=subprocess.run(['curl','-sf','--retry','4','--retry-delay','5','-o',z,f'https://ticks.ex2archive.com/ticks/XAUUSD/{y}/{m:02d}/{n}.zip'])
    if r.returncode: return f'{ym} FAIL'
    P=[]
    with zipfile.ZipFile(z) as f, f.open(f.namelist()[0]) as h:
        for c in pd.read_csv(h,usecols=['Timestamp','Bid','Ask'],chunksize=2_000_000):
            t=pd.to_datetime(c.Timestamp.str.slice(0,19),format='%Y-%m-%d %H:%M:%S').values.astype('datetime64[s]').astype(np.int64)
            P.append(np.column_stack([t.astype(float),c.Bid.values,c.Ask.values]))
    os.remove(z); a=np.concatenate(P); a=a[np.argsort(a[:,0],kind='stable')]; np.save(out,a); return f'{ym} {len(a)}'
@njit(cache=True)
def sim(X,ct,Q,nw,S,E,Z,T,nt,trend,tpm,add):
    # S: 0 sigptr 1 nlegs 2 dir 3 rsi0 4 atr0 5 t0 6 lastopen 7 coolL 8 coolS 9 mae
    p=int(S[0]); n=int(S[1])
    for k in range(len(X)):
        t=X[k,0]; b=X[k,1]; a=X[k,2]+add; new=-1
        while p<len(ct) and ct[p]<=t: new=p; p+=1
        if new>=500 and t-ct[new]<900 and n==0:
            dow=(int(t//86400)+3)%7
            if dow!=0 and not nw[new] and not Q[new,3]>120:
                lo,hi=20.,80.
                if t-S[6]>864000: lo,hi=25.,75.
                d=0
                if Q[new,0]<lo: d=1
                elif Q[new,0]>hi: d=-1
                if d and trend and Q[new,1]==-d and Q[new,2]==-d: d=0
                if d and t-S[7 if d==1 else 8]<43200: d=0
                if d: n=1; E[0]=a if d==1 else -b; Z[0]=1.; S[2]=d; S[3]=Q[new,0]; S[4]=Q[new,4]; S[5]=t; S[6]=t; S[9]=0
        if n==0: continue
        d=S[2]; en=a if d==1 else -b; ex=b if d==1 else -a; why=0
        while n<4 and en<=E[n-1]-4:
            if n==3:
                if S[4]<3: why=3; break
                if (S[3]-Q[p-1,0])*d>5: why=4; break
            E[n]=en; Z[n]=Z[n-1]*2; n+=1
        w=0.;s=0.
        for j in range(n): w+=Z[j]; s+=Z[j]*(ex-E[j])
        if s<S[9]: S[9]=s
        if why==0:
            if n==4 and ex<=E[3]-10: why=2
            elif (n==1 and ex>=E[0]+10) or (n>1 and s>=tpm): why=1
        if why:
            T[nt]=np.array([S[5],t,d,s,why,n,S[9]]); nt+=1
            if s<0: S[7 if d==1 else 8]=t
            n=0
    S[0]=p; S[1]=n
    return nt
V={'orig':(0,2.,0.),'orig+.07':(0,2.,.07),'new':(1,6.,0.),'new+.07':(1,6.,.07)}
def runv(k):
    m,q,*_=pd.read_pickle(D_+'/prep.pkl'); cti=q.index+pd.Timedelta('15min'); ct=cti.values.astype('datetime64[s]').astype(np.int64).astype(float)
    et=cti.tz_localize('UTC').tz_convert('America/New_York'); mi=et.hour*60+et.minute; nw=np.asarray((et.weekday==4)&(et.day<=7)&(mi>=480)&(mi<570))
    Q=q[['rsi','h4','h1','r5','atrh1']].astype(float).values
    S=np.zeros(10);S[6]=ct[0];S[7]=S[8]=-1e18;E=np.zeros(4);Z=np.zeros(4);T=np.zeros((5000,7));nt=0
    for y,mm in L: nt=sim(np.load(f'{D_}/tk_{y}_{mm:02d}.npy'),ct,Q,nw,S,E,Z,T,nt,*V[k])
    return k,T[:nt]
if __name__=='__main__':
    if sys.argv[1]=='fetch':
        with ProcessPoolExecutor(3) as e:
            for r in e.map(one,L): print(r,flush=True)
    else:
        with ProcessPoolExecutor(2) as e: pd.to_pickle(dict(e.map(runv,V)),D_+'/tick_doom.pkl')
