#!/usr/bin/env python3
"""Точные решения репозитория на двух диагоналях: вакуумная волна f=4xy (Книга 09, §09.11, 148 нулей),
её испорченный вариант f=4xy+d x^2 и волна с двумя полями Phi_a=alpha_a u (§09.10). Целочисленный счёт, T=n^12 sqrt n.
Запуск: python3 exact_waves.py ПУТЬ_К_d0_closure_checks.py n..."""
import sys
import numpy as np
from mpmath import mpf, mp
import staggered as stg, skew
skew.W.update(plus=lambda r,t,s,u:s*u, minus=lambda r,t,s,u:-s*u)
def wave(H,al,x0=(mpf(1)/4,mpf(-1)/8)):
    def f(kind,p,n):
        x,y=[c+mpf(z)/n for c,z in zip(x0,p[2:])]; u=mpf(p[0])/n
        F=H[0]*x*x/2+H[1]*x*y+H[2]*y*y/2; gx,gy=H[0]*x+H[1]*y,H[1]*x+H[2]*y
        e=np.eye(4,dtype=object)*mpf(1); e[0,0],e[1,0],e[0,1]=F+mpf('.5'),F-mpf('.5'),mpf(1)
        aux,om=stg.zero()
        for i,g in ((2,gx),(3,gy)):
            om[0][0,i],om[0][i,0]=g,g; om[0][1,i],om[0][i,1]=g,-g
        for a in (0,1): aux[a,0]=aux[a,1]=4*al[a]
        return e,[mp.exp(a*u) for a in al],aux,om
    return f
if __name__=='__main__':
    a=(mpf(1)/5,-mpf(1)/7); c=3*(a[0]**2+a[1]**2)/2; Z=(0,0)
    for n in map(int,sys.argv[2:]):
        print(f'n={n} допуск {9/8/n**.5:.3f}')
        for nm,H,al in (('вакуум f=4xy',(0,4,0),Z),('испорчен, +x^2',(2,4,0),Z),('два поля, верный источник',(c,2,c),a),('два поля, источник снят',(0,2,0),a)):
            o=[]
            for k in ('eq','plus','minus'):
                m=skew.load(k,1); m['data']=wave(H,al); v=np.array(m['stencil'](nm,n)[0],float); o.append(f'{abs(v).max():.3g}')
            print(f'  {nm:28s} принятая {o[0]:9s} S+ {o[1]:9s} S- {o[2]}',flush=True)
