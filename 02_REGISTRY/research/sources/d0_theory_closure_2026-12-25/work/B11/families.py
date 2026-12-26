"""Поиск метрики, у которой все 45 строк пропускают семейство p + t*l с k_0 = 0 или k_3 = 0. Запуск: python3 -B families.py 300 (секунд), нужны numpy, scipy."""
import os, sys, itertools, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check as c
from scipy.optimize import minimize
def fam(p,l,rng,starts,outer=True,ts=np.linspace(.2,6.1,9)):
    ks=[(p+t*l+np.pi)%(2*np.pi)-np.pi for t in ts]; ks=[k for k in ks if abs(np.cos(k/2)).min()>.12]; T=[c.tensor(k) for k in ks]; best=9
    def f(x):
        L=x.reshape(4,4); g=L.T@c.ETA@L; v=0; D=np.zeros((4,4))
        for G,O in T:
            M=np.einsum('ab,abij->ij',g,G); M=np.vstack([M,O]) if outer else M
            u,s,w=np.linalg.svd(M,full_matrices=False); v+=s[-1]**2; D+=2*s[-1]*np.einsum('i,abij,j->ab',u[:28,-1],G,w[-1])
        w,q=np.linalg.eigh(L.T@L); z=np.minimum(w-.05,0)+np.maximum(w-20,0)
        return v/len(T)+(z**2).sum(),(c.ETA@L@(D+D.T)/len(T)+4*L@(q*z)@q.T).ravel()
    for _ in range(starts):
        r=minimize(f,(np.eye(4)+.7*rng.normal(size=(4,4))).ravel(),jac=True,method='BFGS',options=dict(maxiter=150)); best=min(best,r.fun)
    return np.sqrt(best)
rng=np.random.default_rng(1); out=[]
ls=[l for l in itertools.product(range(-2,3),repeat=3) if any(l) and np.gcd.reduce(l)==1 and next(a for a in l if a)>0]
ps=[p for q in (3,5,7) for p in itertools.product(range(q),repeat=3) if any(p) for p in [2*np.pi*np.array(p)/q]]
t0=time.time()
while time.time()-t0<float(sys.argv[1]):
    r=rng.choice([0,3]); l=np.insert(np.array(ls[rng.integers(len(ls))],float),r,0); p=np.insert(ps[rng.integers(len(ps))],r,0)
    out.append((fam(p,l,rng,2),fam(p,l,rng,1,False),r,l.astype(int).tolist(),(p/2/np.pi).round(3).tolist()))
out.sort(key=lambda x:x[0]); print('семейств', len(out), '| наименьшее по всем строкам: %.1e' % out[0][0], '| только по внутренним: %.1e' % min(o[1] for o in out))
