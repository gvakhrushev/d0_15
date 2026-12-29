#!/usr/bin/env python3
"""Две диагонали S+ (s=u) и S- (s=-u) как два отдельных вопроса. Целочисленный счёт репозитория, T=n^12 sqrt n.
Печатает наибольший из 148 откликов для принятой цены, S+ и S- на решениях и ложных записях.
Запуск: python3 two_stars_int.py ПУТЬ_К_d0_closure_checks.py n..."""
import sys
import numpy as np
from mpmath import mpf
import staggered as stg, skew
r2=lambda x:(x[1]-mpf('.1'))**2+(x[2]+mpf('.2'))**2+x[3]**2
skew.W.update(plus=lambda r,t,s,u:s*u, minus=lambda r,t,s,u:-s*u)   # N=1: веса 1+su и 1-su, то есть 2 и 0
if __name__=='__main__':
    for n in map(int,sys.argv[2:]):
        tol=9/8/n**.5; M={k:skew.load(k,1) for k in ('eq','plus','minus')}
        for m in M.values(): m['__base']=m['data']
        base=M['eq']['data']
        hid=lambda kind,p,n:(stg.famB(lambda x:mpf('0.3')-mpf('0.4')*r2(x)+mpf('.2')*x[0],0))(kind,p,n)
        for nm,kind,fn in (('решение line','line',base),('решение transverse','transverse',base),('решение circle','circle',base),('решение extra (ветвь C)','extra',base),
             ('ложная A','A',skew.famA(1,mpf('.05'),0)),('A только по пространству','A',skew.famA(1,mpf('.05'),1)),('A, разброс 0.001','A',skew.famA(2,mpf('.001'),0)),
             ('ложная C','C',stg.famB(lambda x:mpf('0.3')-mpf('0.4')*r2(x),0)),('C с наклоном по времени','C',hid),('C, A=0.01','C',stg.famB(lambda x:mpf('.01'),0))):
            o=[]
            for k,m in M.items():
                m['data']=fn if fn is not base else m['__base'] if '__base' in m else m['data']
                try: v=np.array(m['stencil'](kind,n)[0],float); o.append(f'{abs(v).max():.3g}{"" if abs(v).max()<=tol else " !"}')
                except Exception as e: o.append(repr(e)[:40])
            print(f'n={n} допуск {tol:.3f} {nm:28s} принятая {o[0]:10s} S+ {o[1]:10s} S- {o[2]}',flush=True)
