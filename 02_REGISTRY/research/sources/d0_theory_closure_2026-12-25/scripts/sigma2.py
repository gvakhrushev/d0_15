import sys; sys.path.insert(0,'.')
import numpy as np
from sigma import *
np.set_printoptions(linewidth=170,precision=5)
for spat in ([.6,-.4,.5],[1,1,0],[1,.3,0],[1,1,1]):
    s=np.array(spat)/np.linalg.norm(spat)
    for q in (.2,.1,.05):
        out=[]
        for ow in (1.0,1.1,.9):
            k=q*np.array([ow,*s]); w,v=broken(k); X=Seff(k); d=v[:,9]; m=d.conj()@X[:16,16]
            # полный Schur на Sigma после исключения всех ненулевых мод репера
            nz=v[:,9:]; sch=X[16,16]-X[16,:16]@nz@np.diag(1/w[9:])@nz.conj().T@X[:16,16]
            out.append((ow, w[9]/q**6, abs(m)/q**4, X[16,16].real/q**2, sch.real/q**2))
        print(spat,q,*[' '.join(f'{z:10.4g}' for z in o)+' |' for o in out])
