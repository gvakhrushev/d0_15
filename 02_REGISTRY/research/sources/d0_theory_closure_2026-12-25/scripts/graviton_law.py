import sys; sys.path.insert(0,'.')
import numpy as np
from lattice_spectrum import Fast
F=Fast(); R=np.random.default_rng(2)
for _ in range(5):
    q=R.uniform(-.7,.7,3); w=np.arcsin(np.sqrt((np.sin(q)**2).sum())); e=np.sort(abs(np.linalg.eigvalsh(F(np.array([w,*q]))))); e2=np.sort(abs(np.linalg.eigvalsh(F(np.array([w*1.01,*q])))))
    print('q',np.round(q,3),'нулей на sin^2 w=sum sin^2 q:',int((e<1e-12).sum()),' рядом:',int((e2<1e-12).sum()))
