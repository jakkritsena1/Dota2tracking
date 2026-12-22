"""Harry ชุดแนะนำ: ตัด LH/HL + กรอบ20วัน, เข้าตลาดทันที"""
from harry_step import *
F=dict(h_filters=6,h_limit=0.)
if __name__=='__main__':
    print(yr(evh(**F))); M0=D['M'].copy()
    a0=[int(np.searchsorted(ix.values,np.datetime64(t))) for t in pd.date_range('2020-04-01','2025-12-01',freq='MS')]
    a1=[min(N,int(np.searchsorted(ix.values,(ix[a]+pd.DateOffset(years=1)).to_datetime64()))) for a in a0]
    for sp in (.07,.15,.3):
        D['M']=M0.copy(); D['M'][:,4:9]+=sp; T=evh(**F); show(f'+sp{sp}',T)
        if sp==.07:
            r=T[:,6];cs=r.cumsum(); print('maxDD R',(np.maximum.accumulate(cs)-cs).max().round(1),'streak',max(len(x) for x in ''.join('L' if y<0 else 'W' for y in r).split('W')))
            for n,k in {'orig1.5':{},'orig1%':dict(h_risk=.01),'F.5%':{**F,'h_risk':.005},'F1%':{**F,'h_risk':.01},'F2%':{**F,'h_risk':.02},'F1.5lot':F}.items():
                R=np.array([go(a,b,**{**HO,'eq0':360.,**k})[:2] for a,b in zip(a0,a1)]); f=R[:,0]/360
                print(f'{n:8s} med x{np.median(f):.2f} p10 x{np.quantile(f,.1):.2f} p90 x{np.quantile(f,.9):.2f} profit {100*(f>1).mean():.0f}% medDD {100*np.median(R[:,1]):.0f}% maxDD {100*R[:,1].max():.0f}%')
