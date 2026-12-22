"""ดาวน์โหลด tick Exness XAUUSD รายเดือน -> แท่ง M1 (bid OHLC + spread) เวลา UTC"""
import sys,os,subprocess,zipfile,pandas as pd,numpy as np
from concurrent.futures import ProcessPoolExecutor
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
def one(ym):
    y,m=ym; out=f'{D}/m1_{y}_{m:02d}.pkl'
    if os.path.exists(out): return f'{y}-{m} cached'
    n=f'Exness_XAUUSD_{y}_{m:02d}'; z=f'{D}/{n}.zip'
    r=subprocess.run(['curl','-sf','--retry','4','--retry-delay','5','-o',z,f'https://ticks.ex2archive.com/ticks/XAUUSD/{y}/{m:02d}/{n}.zip'])
    if r.returncode: return f'{y}-{m} FAIL {r.returncode}'
    parts=[]
    with zipfile.ZipFile(z) as f, f.open(f.namelist()[0]) as h:
        for c in pd.read_csv(h,usecols=['Timestamp','Bid','Ask'],chunksize=3_000_000):
            t=pd.to_datetime(c.Timestamp.str.slice(0,16),format='%Y-%m-%d %H:%M')
            c=c.assign(t=t,s=c.Ask-c.Bid)
            parts.append(c.groupby('t').agg(o=('Bid','first'),h=('Bid','max'),l=('Bid','min'),c=('Bid','last'),ah=('Ask','max'),al=('Ask','min'),s=('s','median'),so=('s','first'),n=('Bid','size')))
    os.remove(z)
    x=pd.concat(parts)
    x=x.groupby(level=0).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),ah=('ah','max'),al=('al','min'),s=('s','median'),so=('so','first'),n=('n','sum'))
    x.to_pickle(out); return f'{y}-{m} {len(x)} bars med spread {x.s.median():.3f} px {x.c.iloc[-1]:.2f}'
if __name__=='__main__':
    L=[(y,m) for y in range(2020,2027) for m in range(1,13) if (y,m)<=(2026,11)]
    with ProcessPoolExecutor(4) as e:
        for r in e.map(one,L): print(r,flush=True)
