#!/usr/bin/env python3
"""Кандидат на исправление. Принятая цена суммирует петли четырёх знаков (s,u) с равным весом.
Берём веса 1+eps, 1, 1, 1-eps для (+,+),(+,-),(-,+),(-,-), eps=n^(-1/2)
(при n=4^j это целые кратности 2^j+1, 2^j, 2^j, 2^j-1). Предельная плотность та же.
Проверяется: точные и ложные записи против допуска 9/(8 sqrt n), и ядро формы в углах зоны.
Запуск: python3 repaired_star.py ПУТЬ_К_d0_closure_checks.py n | corners"""
if not __debug__:
    raise SystemExit("Для проверки нужны assert. Запустите без -O и PYTHONOPTIMIZE.")

import sys, itertools, importlib.util
import numpy as np
from mpmath import mp, mpf
sys.path.insert(0,'.')
def loader(signs):
    import staggered as stg
    s=stg.src
    for a,b in (("product((-1,1),repeat=2))):" if False else "product(range(2),permutations(D,2),product((-1,1),repeat=2))",f"product(range(2),permutations(D,2),{signs!r})"),
                ("need(len(loops)==384 and all(by_input),'incomplete support')",f"need(len(loops)=={96*len(signs)} and all(by_input),'incomplete support')"),
                ("denom=32*M*M*T",f"denom={8*len(signs)}*M*M*T")):
        assert a in s,a; s=s.replace(a,b)
    m={'__name__':'chk'}; exec(compile(s,'chk','exec'),m); return m,stg
def fields(n):
    allm,stg=loader(((-1,-1),(-1,1),(1,-1),(1,1))); pm,_=loader(((1,1),)); mm,_=loader(((-1,-1),))
    base=allm['data']; eps=n**-.5; tol=9/8/n**.5
    r2=lambda x:(x[1]-mpf('.1'))**2+(x[2]+mpf('.2'))**2+x[3]**2
    ex=np.zeros((74,1)); ex[[0,5,10,15],0]=-15/16; ex[16:18,0]=-15/8
    L=[('решение: прямая','line',base,0),('решение: два поперечных градиента','transverse',base,0),
       ('ложная ветвь a=t^(3/4)','extra',base,0),
       ('ложная A (период 2)','A',stg.famA(1,mpf('0.05')),0),('ложная C (потенциал)','C',stg.famB(lambda x: mpf('0.3')-mpf('0.4')*r2(x),0),0)]
    for name,kind,fn,_ in L:
        out=[]
        for m in (allm,pm,mm):
            m['data']=fn; out.append(m['stencil'](kind,n)[0])
        new=out[0]+eps/4*(out[1]-out[2])
        print(f'n={n} {name:36s} принятая цена {abs(out[0]).max():9.3g} {"проходит" if abs(out[0]).max()<=tol else "ловится"} | исправленная {abs(new).max():9.3g} {"проходит" if abs(new).max()<=tol else "ловится"} | допуск {tol:.3g}',flush=True)
def job(z):
    from lattice_spectrum import hess
    k=np.pi*np.array(z,float); return z,hess(k,signs=[(1,1)]),hess(k,signs=[(-1,-1)])
def corners():
    from concurrent.futures import ProcessPoolExecutor
    from lattice_spectrum import Fast
    F=Fast(); eps=.25
    with ProcessPoolExecutor(4) as ex:
        for z,p,m in ex.map(job,itertools.product((0,1),repeat=4)):
            H=F(np.pi*np.array(z)); f=lambda X:int((np.abs(np.linalg.eigvalsh(X))<1e-10).sum())
            print('угол',z,'нулей: принятая',f(H),' исправленная',f(H+eps/4*(p-m)),flush=True)
if __name__=='__main__':
    corners() if sys.argv[2]=='corners' else fields(int(sys.argv[2]))
