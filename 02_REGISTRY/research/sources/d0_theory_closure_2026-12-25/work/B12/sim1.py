# одиночная волна вдоль световой диагонали: u0 - u1 = u/(2 cos x), энергия сумма (7 - 4/C)u^2/8 на каждом уровне равна нулю
import numpy as np
from scipy.optimize import brentq
def run(a,u,L,zero=True):
    out=[]
    for l in range(L):
        x=a/2; cx=np.cos(x); k=np.stack([x,x+np.pi]); al=u/(2*cx); p=np.stack([al/2,-al/2]); i=np.ones((2,1)); C=np.cos(k/2)**2; e=(7-4/C)/8; w=1/C**2
        A,B,G=(w*i*i).sum(0),(w*p*i).sum(0),(w*p*p).sum(0); Ae,Be,Ge=(e*i*i).sum(0),(e*p*i).sum(0),(e*p*p).sum(0); t=lambda s:-(B+s*Be)/(A+s*Ae); en=lambda s:(Ge+2*Be*t(s)+Ae*t(s)**2).sum()
        hi=(A/-Ae).min(); s=0.
        if zero:
            g=np.concatenate([hi-np.geomspace(1e-12,1,300)*hi,-np.geomspace(1e-6,1e8,300)*hi]); v=np.array([en(z) for z in g]); j=[m for m in range(len(g)-1) if v[m]*v[m+1]<0]
            if not j: out.append('max E %.3g'%v.max()); return out,a,u
            c=[brentq(en,g[m+1],g[m]) for m in j]; s=min(c,key=lambda z:(G+2*B*t(z)+A*t(z)**2).sum())
        q=p+i*t(s); a,u=k.ravel(),q.ravel(); C=np.cos(a/2)**2; out.append('%.3g'%(u*u/C**2).sum()+('' if zero else '/%.2g'%((7-4/C)/8*u*u).sum()))
    return out,a,u
if __name__=='__main__':
    for a0 in (.3,1.,1.4274,2.,2.6,3.0): C=np.cos(a0/2)**2; print(a0,'Y^2=1 на входе; E=0:',run(np.array([a0]),np.array([C]),14)[0],'\n   без условия:',run(np.array([a0]),np.array([C]),14,False)[0])
