"""เงินจริงที่สเปรดบัญชีเซนต์ (+$0.07)"""
from step_tp import *
print('=====PICK')
D['M']=D['M'].copy(); D['M'][:,4:9]+=.07
for lot in (.04,.08,.4):
    for tr,t in ((0,2.),(1,2.),(1,4.),(1,6.)): print(lot,'trend',tr,'tp',t,money(d_lot=lot,d_tpm=t,d_trend=tr))
T=ev(d_tpm=6.,d_trend=1); print(yr(T),'fullSL',(T[:,7]==2).sum(),'sum/194',T[:,6].sum()/194)
