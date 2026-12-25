#!/usr/bin/env python3
"""Ядро всех показаний вместе на 81 типе импульса: каждая компонента k равна 0, pi или общему числу.
Калибровка рамки даёт 6. Запуск: python3 zone_scan.py"""
import numpy as np, itertools
from concurrent.futures import ProcessPoolExecutor
from two_stars import two
from joint_kernel import direct
from closure_kernel import closure
g=(.83,1.27,-.61,1.93)
def job(t):
    k=np.array([(0,np.pi,g[i])[v] for i,v in enumerate(t)]); p,m=two(k); d,hf=direct(k)
    f=lambda *X:74-np.linalg.matrix_rank(np.vstack(X),tol=1e-9)
    return t,f((p+m)/2),f(p,m),f(p,m,closure(k),hf,d)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(job,itertools.product(range(3),repeat=4)))
    s=lambda t:''.join('0πk'[v] for v in t)
    from collections import Counter
    print('принятая цена:',Counter(r[1] for r in R)); print('две диагонали:',Counter(r[2] for r in R)); print('все показания:',Counter(r[3] for r in R))
    print('не 6 в последнем столбце:',[(s(r[0]),r[3]) for r in R if r[3]!=6])
    print('две диагонали видят хуже общего (>6), примеры:',[(s(r[0]),r[2]) for r in R if r[2]>10][:40])
