"""Сколько формул того же вида, что поправка к alpha в Книге 02 §02.13, попадают в CODATA 2022 случайно."""
import math,itertools
P=(1+5**.5)/2; p=1/P; th=2.4; A=137.035999177; s=2.1e-8; top=359/P**2-P**-5
menu={'1':1,'p':p,'p2':p*p,'p3':p**3,'d0':p**3/2,'lnφ':math.log(P),'√5':5**.5,'1/√5':5**-.5,'sinθ':math.sin(th),'cosθ':math.cos(th),'θ':th,'1/θ':1/th,'π0':1.2*P*P,'1/π0':1/(1.2*P*P),'2/5':.4,'1/3':1/3,'2/3':2/3,'1/2':.5,'1/9':1/9,'1/11':1/11,'1/13':1/13,'√10/40':10**.5/40,'φ':P,'2':2,'3':3}
val=lambda k,x:top+P**-k*(1+x)
print('книга: ',val(17,math.log(P)*math.sin(th)),'сигм',(val(17,math.log(P)*math.sin(th))-A)/s)
names=list(menu)
for m in (2,3):
    tot=hit=0; H=[]
    for c in itertools.combinations_with_replacement(names,m):
        q=math.prod(menu[i] for i in c)
        for sg in (1,-1):
            for k in range(14,21):
                tot+=1; v=val(k,sg*q)
                if abs(v-A)<=1.24*s: hit+=1; H.append(('+' if sg>0 else '-')+'·'.join(c)+f' k={k}')
    print(f'произведения из {m} множителей: формул {tot}, не хуже книги {hit}',H[:12])
# вид 1: E/φ^a ± φ^-b, целое E до 2000
h=[(E,a,b,sg) for a in range(0,9) for b in range(1,13) for sg in (1,-1) for E in [round((A-sg*P**-b)*P**a)] if abs(E/P**a+sg*P**-b-A)<=abs(top-A)]
print('E/φ^a ± φ^-b не хуже 359/φ²−φ^-5:',len(h),h)
import numpy as np
R=np.random.default_rng(0);
for m in (2,3):
    v=np.sort([val(k,sg*math.prod(menu[i] for i in c)) for c in itertools.combinations_with_replacement(names,m) for sg in (1,-1) for k in range(14,21)])
    t=R.uniform(top+1.5e-4,top+8e-4,20000); c=np.searchsorted(v,t+1.24*s)-np.searchsorted(v,t-1.24*s); print(m,'множ.: среднее число случайных попаданий',c.mean().round(3),'доля целей хотя бы с одним',(c>0).mean().round(3))
for nm,x,sg in (('протон, МэВ',38*math.sqrt(3960*2/3+1/72+1/1710720+2/3+p**3/2-306)*0.51099895069,(938.27208943,2.9e-7)),('мюон/электрон',209-5**.5,(206.7682827,4.6e-6))):
    print(nm,x,'минус опыт',x-sg[0],'отн.',(x-sg[0])/sg[0],'в погрешностях',(x-sg[0])/sg[1])
