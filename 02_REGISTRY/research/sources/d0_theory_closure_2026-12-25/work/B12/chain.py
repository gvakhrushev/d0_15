# пространства K_L волн, продолжаемых L уровней, при ограниченном наборе половин; энергия на них
from lev import *
from functools import lru_cache
m0=np.diag([1.,0,0,0]); F=Fr(np.eye(4),[m0])
def svd(A,full=False):
    try: return np.linalg.svd(A,full_matrices=full)
    except np.linalg.LinAlgError: return np.linalg.svd(A*(1+1e-13)+0,full_matrices=full) if False else via(A)
def via(A):
    q,r=np.linalg.qr(A.conj().T); u,s,w=np.linalg.svd(r.conj().T,full_matrices=False); return u,s,w@q.conj().T
def Pd(k,n):
    D=np.ones(41); 
    for r in range(4): D[17+6*r:23+6*r]=2*(-1.)**n[r]*np.cos(k[r]/2)
    return D
def kset(k0,L,sel,cache={}):
    key=(tuple(np.round(np.mod(np.array(k0)+1e-9,2*np.pi),7)),L,id(sel))
    if key in cache: return cache[key]
    k0=np.array(k0,float); N=F.ker(k0)[IX]; q,s,_=np.linalg.svd(N,full_matrices=False); q=q[:,s>1e-7]
    if L>0:
        A=np.hstack([Pd(k0/2+np.pi*n,n)[:,None]*kset(k0/2+np.pi*n,L-1,sel) for n in sel]); u,s,_=svd(A); u=u[:,s>1e-7]
        R=q-u@(u.conj().T@q); x=np.linalg.svd(R); z=np.r_[x[1],np.zeros(q.shape[1]-len(x[1]))]; q=q@x[2].conj().T[:,z<1e-6]
    cache[key]=q; return q
def en(k0,q):
    k0=np.array(k0,float); N=F.ker(k0); C=np.linalg.lstsq(N[IX],q,rcond=1e-9)[0]; V=N@C; return [round(float(x),4) for x in np.linalg.eigvalsh(V.conj().T@F.E(k0,0)@V) if abs(x)>1e-6]
A=NN[(NN[:,0]==NN[:,1])&(NN[:,2]==0)&(NN[:,3]==0)]; B=NN[NN[:,0]==NN[:,1]]; C=NN[(NN[:,2]==0)&(NN[:,3]==0)]; FULL=NN
if __name__=='__main__':
    for k0 in ((2,2,0,0),(.6,.6,0,0),(2,2,1.5,0),(1,1,2.5,0),(2,2,1.5,1.5)):
        for nm,sel,Ls in (('вдоль',A,(1,2,3,4)),('вдоль, любые n0 n1',C,(1,2)),('n0=n1',B,(1,2,3)),('все',FULL,(1,2))):
            for L in Ls: q=kset(k0,L,sel); print(k0,nm,L,q.shape[1],en(k0,q),flush=True)
