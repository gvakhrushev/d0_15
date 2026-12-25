"""Остаток в углах зоны: это поворот рамки, который геометрию не меняет? Калибровочный вектор
de(x)=theta e^{ikx}, dK_r(x+r/2)=theta(x)-theta(x+r), обе мерки, y поворачивается (в нуле не меняется)."""
import numpy as np, itertools
from lattice_spectrum import Be,Bl,By,BK,PAIRS,s_,Fast
from joint_kernel import direct
from closure_kernel import closure
from two_stars import two
I=np.eye(4)
def gauge(k):
    G=[]
    for m,(i,j) in enumerate(PAIRS):
        th=np.zeros((4,4)); th[i,j]=1; th[j,i]=-s_[i]*s_[j]; v=np.zeros(74,complex); v[:16]=th.reshape(-1)
        for a in range(2):
            for r in range(4): v[26+24*a+6*r+m]=(1-np.exp(1j*k[r]))*np.exp(-1j*k[r]/2)
        G.append(v)
    return np.array(G).T
rank=lambda M:np.linalg.matrix_rank(M,tol=1e-9)
F=Fast()
for z in [(.4,.13,-.22,.3)]+[tuple(np.array(z)) for z in itertools.product((0,1),repeat=4) if any(z)]:
    k=np.pi*np.array(z,float); p,m=two(k); d,hf=direct(k); c=closure(k); G=gauge(k)
    J=np.vstack([p,m,c,hf,d]);
    print(z,'|цена|',*[f'{abs(X@G).max():.1e}' for X in (np.conj(F(k)),p,m)],'|прочее|',*[f'{abs(X@G).max():.1e}' for X in (c,hf,d)],'ядро',74-rank(J),'ядро+калибровка',rank(np.hstack([np.linalg.svd(J)[2].conj().T[:,rank(J):],G])))
