import sys; sys.path.insert(0,'.')
import numpy as np
from sigma import *
for sp in ([1,0,0],[1,1,0],[.6,-.4,.5]):
    s=np.array(sp)/np.linalg.norm(sp)
    for q in (.2,.1):
        k=q*np.array([1,*s]); H=S.T@F(k)@S
        # минимальная невязка строк при Sigma=1 и ограниченных остальных полях
        a=H[:,[j for j in range(45) if j!=16]]; b=-H[:,16]
        for cap in (1e1,1e6):
            # Тихонов с подбором
            lo,hi=1e-14,1e3
            U,sv,Vh=np.linalg.svd(a,full_matrices=False); c=U.conj().T@b
            f=lambda mu:np.linalg.norm(sv*c/(sv**2+mu))
            if f(lo**2)>cap:
                for _ in range(200):
                    m=(lo*hi)**.5
                    if f(m*m)>cap: lo=m
                    else: hi=m
                mu=hi**2
            else: mu=lo**2
            x=Vh.conj().T@(sv*c/(sv**2+mu)); print(sp,q,'граница полей',cap,'мин. невязка/q^4 =',f'{np.linalg.norm(a@x-b)/q**4:.4g}', '|поля|',f'{np.linalg.norm(x):.3g}')
