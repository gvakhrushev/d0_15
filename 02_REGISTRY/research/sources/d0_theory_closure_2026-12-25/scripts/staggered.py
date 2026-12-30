#!/usr/bin/env python3
"""Ложные конечные решения принятой цены (Ск35). Счёт ведёт целочисленный код репозитория,
меняются только входные поля и, по желанию, T = n^12 -> n^12 sqrt n (принятая ширина).
A) период 2: e(x), l_a(x) - произвольные функции чётностей координат, y=K=0;
B) e^1 = dx^1 + (-1)^{|x|} A(x) dt, y=K=0, l=1: на обеих подрешётках g_00=1-A^2.
   Невязка строк связи пропорциональна смешанной второй разности A. Для A = сумма f_i(x_i) она равна нулю;
C) то же с A = 0.3 - 0.4 (x1^2+x2^2+x3^2) (центр x=(0.1,-0.2,0)): "потенциал" -A^2/2 без источника.
Запуск: python3 staggered.py ПУТЬ_К_d0_closure_checks.py A|B|C n..."""
if not __debug__:
    raise SystemExit("Для проверки нужны assert. Запустите без -O и PYTHONOPTIMIZE.")

import sys, random, importlib.util
import numpy as np
from mpmath import mp, mpf
mp.dps=90; D=range(4)
src=open(sys.argv[1],encoding='utf-8').read()
def load(accepted):
    s=src.replace("M,T=n**6,n**12","M,T=n**6,n**12*(int(n**.5+.5) if ACC else 1)")
    assert s!=src; m={'__name__':'chk','ACC':accepted}; exec(compile(s,'chk','exec'),m); return m
def zero(): return np.zeros((2,4),dtype=object),np.zeros((4,4,4),dtype=object)
def famA(seed,amp):
    R=random.Random(seed); T={}
    for p in range(16):
        e=np.array([[mpf(int(i==j))+mpf(R.randint(-100,100))/100*amp for j in D] for i in D],dtype=object)
        T[p]=(e,[mp.exp(mpf(R.randint(-100,100))/100*amp) for _ in range(2)])
    def f(kind,p,n):
        if any(z!=int(z) for z in p): return (np.eye(4)*mpf(1),[mpf(1)]*2)+zero()
        e,l=T[sum((int(z)%2)<<i for i,z in enumerate(p))]; return (e.copy(),list(l))+zero()
    return f
def famB(A,sh):
    def f(kind,p,n):
        e=np.array([[mpf(int(i==j)) for j in D] for i in D],dtype=object)
        if all(z==int(z) for z in p): e[1,0]=A([mpf(z)/n for z in p])*(-1)**(int(sum(p))+sh)
        return (e,[mpf(1)]*2)+zero()
    return f
if __name__=='__main__':
    what=sys.argv[2]; ns=[int(z) for z in sys.argv[3:]]
    for acc in (0,1):
        m=load(acc)
        for n in ns:
            tol=9/8 if not acc else 9/8/n**.5
            if what=='A':
                for amp in ('0.05',):
                    r=[]
                    for seed in (1,2):
                        m['data']=famA(seed,mpf(amp)); v,*_=m['stencil']('A',n); r.append(abs(v).max())
                    print(f'A) T=n^12{"*sqrt n" if acc else ""} n={n}, разброс узлов до {amp}: max|148| = {r[0]:.3g}, {r[1]:.3g}; допуск {tol:.4g}',flush=True)
            else:
                r2=lambda x:(x[1]-mpf('.1'))**2+(x[2]+mpf('.2'))**2+x[3]**2
                pot=(lambda x: mpf('0.3')*mp.exp(-r2(x))) if what=='B' else (lambda x: mpf('0.3')-mpf('0.4')*r2(x))
                r=[]
                for sh in (0,1):
                    m['data']=famB(pot,sh); v,*_=m['stencil']('B',n); r.append((abs(v[:26]).max(),abs(v[26:]).max()))
                print(f'{what}) T=n^12{"*sqrt n" if acc else ""} n={n}: узлы {r[0][0]:.3g}/{r[1][0]:.3g}, рёбра {r[0][1]:.3g}/{r[1][1]:.3g}; допуск {tol:.4g}',flush=True)
