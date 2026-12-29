#!/usr/bin/env python3
"""Квадратичная форма конечной цены (Ск21-23,35) около плоской записи e=I, l=1, y=K=0
в импульсном представлении, до порогового округления. Шаг сетки h=1.
H_ij(k) = D^2 W_0 [e_i exp(ikx), e_j exp(-ikx)], W_0 = вклад петель с началом 0.
Кольцо C[eps,eta]/(eps^2,eta^2) хранится пакетом по 74 x 74 направлениям."""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import numpy as np, itertools
D=range(4); s_=np.array([1.,-1,-1,-1]); eta=np.diag(s_); PAIRS=list(itertools.combinations(D,2)); n=74
class R:
    """a0 + eps a1[i] + eta a2[j] + eps eta a12[i,j]; матричный множитель последним."""
    def __init__(s,a0,a1,a2,a12): s.a0,s.a1,s.a2,s.a12=a0,a1,a2,a12
    def __add__(s,o): return R(s.a0+o.a0,s.a1+o.a1,s.a2+o.a2,s.a12+o.a12)
    def __mul__(s,c): return R(s.a0*c,s.a1*c,s.a2*c,s.a12*c)
    __rmul__=__mul__
    def __matmul__(s,o):
        x1=np.einsum('iab,jbc->ijac',s.a1,o.a2,optimize=True); x2=np.einsum('jab,ibc->ijac',s.a2,o.a1,optimize=True)
        return R(s.a0@o.a0,s.a0@o.a1+s.a1@o.a0,s.a0@o.a2+s.a2@o.a0,s.a0@o.a12+s.a12@o.a0+x1+x2)
    def T(s): t=lambda a:np.swapaxes(a,-1,-2); return R(t(s.a0),t(s.a1),t(s.a2),t(s.a12))
    def part(s,I,J): return R(*[a[...,I,:][...,:,J] for a in (s.a0,s.a1,s.a2,s.a12)])
def lin(M0,B,ph):
    """M0 + eps B[i] e^{i ph} + eta B[j] e^{-i ph}"""
    c=np.exp(1j*ph); return R(M0.astype(complex),B*c,B*np.conj(c),np.zeros((n,n)+M0.shape,complex))
def basis():
    Be=np.zeros((n,4,4));Bl=np.zeros((2,n,1,1));By=np.zeros((2,n,4,1));BK=np.zeros((2,4,n,4,4))
    for i in D:
        for j in D: Be[4*i+j,i,j]=1
    for a in range(2):
        Bl[a,16+a,0,0]=1
        for i in D: By[a,18+4*a+i,i,0]=1
        for r in D:
            for m,(i,j) in enumerate(PAIRS):
                q=26+24*a+6*r+m; BK[a,r,q,i,j]=1; BK[a,r,q,j,i]=-s_[i]*s_[j]
    return Be,Bl,By,BK
Be,Bl,By,BK=basis(); I4=np.eye(4)
def const(M): return R(M.astype(complex),np.zeros((n,)+M.shape,complex),np.zeros((n,)+M.shape,complex),np.zeros((n,n)+M.shape,complex))
def inv1(X):
    """(I+X)^-1 для X без нулевого члена"""
    return const(np.eye(X.a0.shape[0]))+X*(-1)+X@X
def scal(p,M):   # скаляр 1x1 на матрицу
    f=lambda a:a[...,0,0]
    return R(f(p.a0)*M.a0, f(p.a0)*M.a1+f(p.a1)[:,None,None]*M.a0, f(p.a0)*M.a2+f(p.a2)[:,None,None]*M.a0,
      f(p.a0)*M.a12+f(p.a12)[:,:,None,None]*M.a0+f(p.a1)[:,None,None,None]*M.a2[None]+f(p.a2)[None,:,None,None]*M.a1[:,None])
def stack(TL,TR,bottom):
    def c(a,b,z):
        sh=a.shape[:-2]; o=np.zeros(sh+(5,5),complex); o[...,:4,:4]=a; o[...,:4,4:]=b
        if z: o[...,4,4]=1
        return o
    return R(c(TL.a0,TR.a0,1),c(TL.a1,TR.a1,0),c(TL.a2,TR.a2,0),c(TL.a12,TR.a12,0))
def hess(k,planes=None,signs=None):
    k=np.asarray(k,float); H=np.zeros((n,n),complex)
    u=np.eye(4)
    x0=np.zeros(4); e0=lin(I4,Be,0.); Xe=lin(np.zeros((4,4)),Be,0.); b=inv1(Xe)
    # det(I+X)=1+tr X + ((trX)^2-tr X^2)/2
    trX=lambda M:R(*[np.trace(a,axis1=-2,axis2=-1)[...,None,None] for a in (M.a0,M.a1,M.a2,M.a12)])
    t1=trX(Xe); t2=trX(Xe@Xe); one=const(np.eye(1)); det=one+t1+(t1@t1+t2*(-1))*0.5
    adj=scal(det,b)
    for a in range(2):
        y0=lin(np.zeros((4,1)),By[a],0.)
        bT=b.T(); top=const(eta)@bT; low=y0.T()@bT
        Z=R(*[np.concatenate([p,q],axis=-2) for p,q in zip((top.a0,top.a1,top.a2,top.a12),(low.a0,low.a1,low.a2,low.a12))])
        def step(p,r,s):
            q=p+s*u[r]; lo=p if s>0 else q
            K=lin(np.zeros((4,4)),BK[a,r],k@(lo+u[r]/2))
            Rm=const(I4)+K*s+(K@K)*0.5           # Кэли до 2-го порядка
            d=lin(np.zeros((1,1)),Bl[a],k@q)+lin(np.zeros((1,1)),Bl[a],k@p)*(-1)   # Phi(q)-Phi(p)
            B=scal(one+d+(d@d)*0.5,Rm)
            ep=lin(I4,Be,k@p).part(slice(None),[r]); eq=lin(I4,Be,k@q).part(slice(None),[r])
            return stack(B,(ep+B@eq)*(s/2),1)
        for r,t in itertools.permutations(D,2):
            if planes is not None and tuple(sorted((r,t))) not in planes: continue
            for s,v in (signs or itertools.product((-1,1),repeat=2)):
                p0=x0;p1=p0+s*u[r];p2=p1+v*u[t];p3=p2-s*u[r]
                G=step(p0,r,s)@step(p1,t,v)@step(p2,r,-s)@step(p3,t,-v)
                V=(G@Z).part([0,1,2,3],slice(None))
                m=adj@V
                H+=s*v*(m.a12[...,r,t]-m.a12[...,t,r])/(32 if signs is None else 8*len(signs))
    return H

def _job(a):
    (r,t),i,j=a; k=np.zeros(4); k[r]=4*np.pi*i/5; k[t]=4*np.pi*j/5
    return a,hess(k,[(r,t)])
def table(path=os.path.join(os.path.dirname(os.path.abspath(__file__)),'.build','H_table.npz')):
    """Точные коэффициенты H(k)=sum_d H_d exp(i k.d), d из {0,+-1/2,+-1} в каждой плоскости."""
    from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
    from tempfile import TemporaryDirectory

    if os.path.exists(path):
        with np.load(path, allow_pickle=False) as z:
            return z['d'], z['c']
    jobs=[(p,i,j) for p in PAIRS for i in range(5) for j in range(5)]; S={}
    # disp3 and other callers construct Fast() at import time. A spawned
    # interpreter would import that same caller and recursively start a pool.
    pool = ProcessPoolExecutor if __name__ == "__main__" else ThreadPoolExecutor
    with pool(4) as ex:
        for a,H in ex.map(_job,jobs): S[a]=H
    ds=[];cs=[]
    for p in PAIRS:
        for u in range(-2,3):
            for v in range(-2,3):
                c=sum(S[p,i,j]*np.exp(-2j*np.pi*(i*u+j*v)/5) for i in range(5) for j in range(5))/25
                if abs(c).max()<1e-14: continue
                d=np.zeros(4); d[p[0]]=u/2; d[p[1]]=v/2; ds.append(d); cs.append(c)
    ds=np.array(ds);cs=np.array(cs)
    directory = os.path.dirname(path) or "."
    os.makedirs(directory, exist_ok=True)
    # Readers may start concurrently. Make only the complete archive visible.
    with TemporaryDirectory(dir=directory) as staging:
        tmp = os.path.join(staging, "H_table.npz")
        np.savez_compressed(tmp, d=ds, c=cs)
        os.replace(tmp, path)
    return ds,cs
class Fast:
    def __init__(s): s.d,s.c=table()
    def __call__(s,k): return np.tensordot(np.exp(1j*(s.d@np.asarray(k))),s.c,1)
if __name__=='__main__':
    F=Fast(); k=np.array([.3,.1,-.2,.15]); H=hess(k); G=F(k)
    print('таблица против прямого счёта',abs(H-G).max(),' эрмитовость',abs(G-G.conj().T).max(),' число сдвигов',len(F.d))
