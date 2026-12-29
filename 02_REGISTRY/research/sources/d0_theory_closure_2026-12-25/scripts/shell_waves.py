"""Ядро всех показаний на волновой поверхности: k=(q,q,0,0) (волна вдоль оси) и общее направление.
Если размерность больше 6 при любом q, равномерной нижней границы по зоне нет."""
import numpy as np
from lattice_spectrum import hess
from two_stars import two
from joint_kernel import direct
from closure_kernel import closure
from gauge_check import gauge
def info(k):
    p,m=two(k); d,hf=direct(k); J=np.vstack([p,m,closure(k),d])       # половины шага имеют допуск O(h), в нуль их не требуем
    s=np.linalg.svd(J,compute_uv=False); s2=np.linalg.svd(np.vstack([p,m]),compute_uv=False)
    return (s<1e-9).sum(),(s2<1e-9).sum(),[f'{x:.1e}' for x in s[-12:]]
for q in (.2,.7,1.3,2.4): print('ось',q,*info(np.array([q,q,0,0.])))
for q in (.05,.2,.6):
    kk=q*np.array([.5,.7,.51]); w=np.arcsin(np.sqrt((np.sin(kk)**2).sum())); print('общее',q,*info(np.array([w,*kk])))
