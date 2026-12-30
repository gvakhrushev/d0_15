#!/usr/bin/env python3
"""Какой перекос весов четырёх ориентаций совместим с теорией и что он ловит.
Веса целые: N + w, N=1/eps. old: w=(s+u)/2; time: w=знак шага по времени, только в плоскостях с осью 0; su: w=s*u.
Точный целочисленный счёт репозитория, ширина T=n^12 sqrt n.
Запуск: python3 skew.py ПУТЬ_К_d0_closure_checks.py n sqrt|n"""
if not __debug__:
    raise SystemExit("Для проверки нужны assert. Запустите без -O и PYTHONOPTIMIZE.")

import sys, random
import numpy as np
from mpmath import mpf, mp
import staggered as stg
W={'eq':lambda r,t,s,u:0,'old':lambda r,t,s,u:mpf(s+u)/2,'time':lambda r,t,s,u:s if r==0 else (u if t==0 else 0),'su':lambda r,t,s,u:s*u}
def load(mode,N):
    s=stg.src
    for a,b in (("M,T=n**6,n**12","M,T=n**6,n**12*int(n**.5+.5)"),("loops.append((a,r,t,s*u,x,steps))","loops.append((a,r,t,s*u*WT(r,t,s,u),x,steps))"),
                ("denom=32*M*M*T","denom=32*NN*M*M*T"),("if kind=='extra' and n in (64,128):","if False:")):
        assert a in s,a; s=s.replace(a,b)
    m={'__name__':'chk','NN':N,'WT':lambda r,t,s,u:int(N+W[mode](r,t,s,u))}; exec(compile(s,'chk','exec'),m); return m
def famA(seed,amp,space):
    f=stg.famA(seed,amp)
    if not space: return f
    return lambda kind,p,n: f(kind,(0,)+tuple(p[1:]) if p[0]==int(p[0]) else p,n)
if __name__=='__main__':
    n=int(sys.argv[2]); N=n if sys.argv[3]=='n' else int(n**.5+.5); tol=9/8/n**.5
    r2=lambda x:(x[1]-mpf('.1'))**2+(x[2]+mpf('.2'))**2+x[3]**2
    print(f'n={n}, eps=1/{N}, допуск {tol:.4f}')
    for mode in ('eq','old','time','su'):
        m=load(mode,N); base=m['data']; out=[]
        for nm,k,fn in (('решение line','line',base),('решение transverse','transverse',base),('решение radiation','radiation',base),('A','A',famA(1,mpf('.05'),0)),
                        ('A только по пространству','A',famA(1,mpf('.05'),1)),('C','C',stg.famB(lambda x:mpf('0.3')-mpf('0.4')*r2(x),0))):
            m['data']=fn
            v=np.array(m['stencil'](k,n)[0],float)
            if 'line' in nm or 'trans' in nm or 'rad' in nm: pass
            out.append(f'{nm} {abs(v).max():.3g}{"" if abs(v).max()<=tol else " !"}')
        print(f'  {mode:5s}',' | '.join(out),flush=True)
