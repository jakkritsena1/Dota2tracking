"""รวม M1 + คำนวณอินดิเคเตอร์ โดยใช้เฉพาะแท่งที่ปิดแล้ว (ไม่มองอนาคต)"""
import glob,numpy as np,pandas as pd,os
B=os.path.dirname(os.path.abspath(__file__))
def rma(x,n): return x.ewm(alpha=1/n,adjust=False,min_periods=n).mean()
def atr(d,n=14):
    pc=d.c.shift(); tr=pd.concat([d.h-d.l,(d.h-pc).abs(),(d.l-pc).abs()],axis=1).max(axis=1); return rma(tr,n),tr
def rs(m,f): return m.resample(f).agg({'o':'first','h':'max','l':'min','c':'last','n':'sum'}).dropna()
def frac(d,n=2):
    h=d.h; l=d.l; H=np.ones(len(d),bool); L=H.copy()
    for k in range(1,n+1):
        H&=((h>h.shift(k))&(h>h.shift(-k))).values; L&=((l<l.shift(k))&(l<l.shift(-k))).values
    return H,L
def lasttwo(d,n=2):
    """ค่า ณ ตอนแท่งปิด: swing ล่าสุดเป็น Lower High? / Higher Low?  (ยืนยันแล้ว n แท่ง)"""
    H,L=frac(d,n); lh=np.zeros(len(d),bool); hl=lh.copy(); a=b=c=e=np.nan
    h=d.h.values; l=d.l.values
    for i in range(len(d)):
        j=i-n
        if j>=0:
            if H[j]: a,b=b,h[j]
            if L[j]: c,e=e,l[j]
        lh[i]=b<a; hl[i]=e>c
    return lh,hl
def build():
    m=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(B+'/data/m1_*.pkl'))]); m=m[~m.index.duplicated()].sort_index()
    q=rs(m,'15min'); h1=rs(m,'1h'); h4=rs(m,'4h'); d1=rs(m,'1D'); cnt=m.o.resample('1D').count().reindex(d1.index); d1=d1[cnt>300]
    ct=q.index+pd.Timedelta('15min')
    def asof(s,dur): 
        s=s.copy(); s.index=s.index+pd.Timedelta(dur); return s.reindex(ct,method='ffill').values
    q['atr'],tr=atr(q); ch=q.c.diff(); q['rsi']=100-100/(1+rma(ch.clip(lower=0),14)/rma(-ch.clip(upper=0),14))
    q['short']=(q.atr/tr.rolling(480).mean())
    e50=h4.c.ewm(span=50,adjust=False,min_periods=50).mean(); e200=h4.c.ewm(span=200,adjust=False,min_periods=200).mean()
    q['h4']=asof(np.sign(e50-e200),'4h'); q['h1']=asof(np.sign(h1.c-h1.c.ewm(span=50,adjust=False,min_periods=50).mean()),'1h')
    q['atrh1']=asof(atr(h1)[0],'1h')
    q['r5']=asof(d1.h.rolling(5).max()-d1.l.rolling(5).min(),'1D'); q['m5']=asof((d1.c-d1.c.shift(5)).abs(),'1D')
    q['r20']=asof((d1.h.rolling(20).max()-d1.l.rolling(20).min())/d1.c,'1D')
    q['lo20']=q.l.shift().rolling(20).min(); q['hi20']=q.h.shift().rolling(20).max()
    q['lh'],q['hl']=lasttwo(q)
    a,b=lasttwo(h1); q['lh1']=asof(pd.Series(a,h1.index).astype(float),'1h'); q['hl1']=asof(pd.Series(b,h1.index).astype(float),'1h')
    body=(q.c-q.o).abs(); up=q.h-q[['o','c']].max(axis=1); dn=q[['o','c']].min(axis=1)-q.l; R=q.h-q.l
    q['ham']=((dn>=2*body)&(up<=dn/3)&(R>0)).astype(float).rolling(3).max(); q['star']=((up>=2*body)&(dn<=up/3)&(R>0)).astype(float).rolling(3).max()
    H,L=frac(q); q['fh']=np.where(H,q.h,np.nan); q['fl']=np.where(L,q.l,np.nan)
    # map: M1 แรกหลังแท่ง M15 ปิด
    k=np.searchsorted(m.index.values,ct.values); sig=np.full(len(m),-1); 
    ok=k<len(m); idx=np.where(ok)[0]; g=(m.index.values[k[idx]]-ct.values[idx])<np.timedelta64(15,'m'); sig[k[idx[g]]]=idx[g]
    last=np.searchsorted(ct.values,m.index.values,side='right')-1
    # NFP: ศุกร์แรกของเดือน 8:30 นิวยอร์ก, บล็อก -30..+60 นาที
    et=m.index.tz_localize('UTC').tz_convert('America/New_York'); mins=et.hour*60+et.minute
    news=(et.weekday==4)&(et.day<=7)&(mins>=480)&(mins<570)
    return m,q,sig,last,np.asarray(news)
if __name__=='__main__':
    r=build(); pd.to_pickle(r,B+'/data/prep.pkl'); m,q,*_=r
    print(len(m),m.index[0],m.index[-1],len(q)); print(q.groupby(q.index.year)[['c','atr','atrh1','r5','r20']].median().round(3))
    print(m.groupby(m.index.year).s.describe(percentiles=[.5,.95]).round(3)); print('r5>120',(q.r5>120).groupby(q.index.year).mean().round(2).to_dict()); print('atrh1<3',(q.atrh1<3).groupby(q.index.year).mean().round(2).to_dict())
