#!/usr/bin/env python3
"""Две диагонали отдельно. Принятая цена - среднее двух цен: S+ (петли с s=u) и S- (с s=-u).
Обе сохраняют замену h -> -h. Здесь: ядро формы в углах зоны, если требовать нуль каждой.
Запуск: python3 two_stars.py"""
import numpy as np, itertools
from concurrent.futures import ProcessPoolExecutor
from lattice_spectrum import hess,Fast
from joint_kernel import direct
def two(k): return [np.conj(hess(k,signs=s)) for s in ([(1,1),(-1,-1)],[(1,-1),(-1,1)])]   # conj: строки действуют на вариации с фазой exp(+ikx), как в joint_kernel
def job(z): return z,two(np.pi*np.array(z,float))
nul=lambda M:74-np.linalg.matrix_rank(M,tol=1e-9)
if __name__=='__main__':
    F=Fast(); fix=np.eye(74)[18:]
    k=np.array([.3,.1,-.2,.15]); p,m=two(k); print('проверка: (S+ + S-)/2 = принятая',abs((p+m)/2-np.conj(F(k))).max())
    print('угол | нулевых из 74: принятая | S+ | S- | S+ и S- вместе | + чтение §03.27.5 | + половины шага || только e,l: принятая | вместе | +чтение | +половины')
    with ProcessPoolExecutor(4) as ex:
        for z,(p,m) in ex.map(job,itertools.product((0,1),repeat=4)):
            k=np.pi*np.array(z); d,hf=direct(k); J=np.vstack([p,m]); H=np.conj(F(k))
            print(z,nul(H),nul(p),nul(m),nul(J),nul(np.vstack([J,d])),nul(np.vstack([J,d,hf])),'||',nul(np.vstack([H,fix])),nul(np.vstack([J,fix])),nul(np.vstack([J,d,fix])),nul(np.vstack([J,d,hf,fix])),flush=True)
    for k in (np.array([1.3,.4,-.7,.9]),):
        p,m=two(k); print('общий импульс',nul(p),nul(m),nul(np.vstack([p,m])))
