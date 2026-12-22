"""ความทนทานของ Doom กรองเทรนด์ + TP $4: สเปรดกว้างขึ้น และขนาดล็อต"""
from step_tp import *
print('=====STRESS')
M0=D['M'].copy()
for add in (0,.07,.15,.3):
    M=M0.copy(); M[:,4:9]+=add; D['M']=M
    for tr,t in ((0,2.),(1,2.),(1,3.),(1,4.),(1,5.),(1,6.)): show(f'+spread {add} tr{tr} tp{t:.0f}',ev(d_tpm=t,d_trend=tr))
D['M']=M0
for lot in (.04,.08,.12,.2,.4): print('lot',lot,'fullSL%',round(194*lot/87*100),'TP2 no trend:',money(d_lot=lot),'| TP4 trend:',money(d_lot=lot,d_tpm=4.,d_trend=1))
print(yr(ev(d_tpm=4.,d_trend=1)))
