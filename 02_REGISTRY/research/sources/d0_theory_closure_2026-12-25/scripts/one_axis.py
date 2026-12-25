#!/usr/bin/env python3
"""Что две диагонали ещё пропускают: репер и мерки зависят от чётности ОДНОЙ координаты.
Затем - место прихода двух доставок D_w-D_wbar и сравнение половин шага на той же записи.
Запуск: python3 one_axis.py ПУТЬ_К_d0_closure_checks.py n"""
import sys, itertools
import numpy as np
from mpmath import mpf
import staggered as stg, skew, two_stars_int
n=int(sys.argv[2]); f0=stg.famA(3,mpf('.05'))
for ax in range(4):
    fn=lambda kind,p,n: f0(kind,tuple(p[i] if i==ax else (0 if p[i]==int(p[i]) else p[i]) for i in range(4)),n)
    o=[]
    for k in ('eq','plus','minus'):
        m=skew.load(k,1); m['data']=fn; o.append(float(abs(np.array(m['stencil']('A',n)[0],float)).max()))
    E=lambda p:(np.array(fn('A',p,n)[0],float),float(fn('A',p,n)[1][0]))
    u=np.eye(4,dtype=int); st=lambda x,r,s:s*(E(tuple(x))[0][:,r]+E(tuple(x+s*u[r]))[1]/E(tuple(x))[1]*E(tuple(x+s*u[r]))[0][:,r])/2
    rl=lambda x,y:E(tuple(y))[1]/E(tuple(x))[1]
    x=np.zeros(4,int); c=max(abs(st(x,r,1)+rl(x,x+u[r])*st(x+u[r],t,1)-st(x,t,1)-rl(x,x+u[t])*st(x+u[t],r,1)).max() for r,t in itertools.combinations(range(4),2))
    hf=max(abs(E(tuple(x))[0][:,r]-rl(x,x+u[r])*E(tuple(x+u[r]))[0][:,r]).max() for r in range(4))
    print(f'n={n} ось {ax}: принятая {o[0]:.3g}, S+ {o[1]:.3g}, S- {o[2]:.3g} | расхождение мест прихода {c:.3g} шага, половин {hf:.3g} (на гладкой записи O(1/n))',flush=True)
