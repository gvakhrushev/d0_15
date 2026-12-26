# наименьший суммарный квадрат разностей на L следующих записях; половины n0=n1, n2=n3 (остальные не продолжаются)
import sys; from chain import *; from multiprocessing import Pool
SEL=B[(B[:,2]==B[:,3])]
def wt(k): x=np.ones(41); x[:17]=np.sqrt(max((4*np.sin(k/2)**2).sum(),1e-12)); return x
def cost(k0,L):
    k0=np.array(k0,float); N=F.ker(k0)[IX]; q,s,_=np.linalg.svd(N,full_matrices=False); q=q[:,s>1e-7]; W=wt(k0)[:,None]
    own=lambda b:(W*b).conj().T@(W*b)
    if L==0: return q,own(q)
    A=[]
    for n in SEL:
        k1=k0/2+np.pi*n; b,Q=cost(k1,L-1)
        if b.shape[1]==0: continue
        w,v=np.linalg.eigh((Q+Q.conj().T)/2); A.append(Pd(k1,n)[:,None]*b@v/np.sqrt(np.maximum(w,1e-14)))
    A=np.hstack(A); w,u=np.linalg.eigh(A@A.conj().T); g=w>1e-11*max(1,w[-1]); u,w=u[:,g],w[g]
    R=q-u@(u.conj().T@q); ww,x=np.linalg.eigh(R.conj().T@R); b=q@x[:,ww<1e-10]; c=(u.conj().T@b)/np.sqrt(w)[:,None]; return b,c.conj().T@c+own(b)
def one(a): return cost(*a)
def bound(k0,L,pool):
    global cost
    k0=np.array(k0,float); old=cost
    if L>=3:
        kk=[(k0/2+np.pi*n)/2+np.pi*m for n in SEL for m in SEL]; res={k.tobytes():r for k,r in zip(kk,pool.map(one,[(k,L-2) for k in kk],chunksize=1))}
        def c(k,l):
            k=np.array(k,float); return res[k.tobytes()] if l==L-2 and k.tobytes() in res else old(k,l)
        cost=c
    b,Q=cost(k0,L); cost=old
    N=F.ker(k0); V=N@np.linalg.lstsq(N[IX],b,rcond=1e-9)[0]; E=V.conj().T@F.E(k0,0)@V; w,v=np.linalg.eigh(Q); T=v/np.sqrt(np.maximum(w,1e-14)); e=np.linalg.eigvalsh(T.conj().T@(E+E.conj().T)@T/2); return b.shape[1],e[0],e[-1]
if __name__=='__main__':
    print('частота | L | размер | энергия на входе при СУММЕ квадратов разностей по L+1 записям, равной 1: наименьшая, наибольшая')
    with Pool(6) as p:
        for k in ((2,2,0,0),(1.8,1.8,0,0),(2.6,2.6,0,0),(1,1,0,0),(2*np.pi/3,)*2+(0,0),(2,2,1.5,1.5),(2,2,np.pi,np.pi)):
            for L in (1,2,3,4,5): print(np.round(k,3),L,'%d %.3e %.3e'%bound(k,L,p),flush=True)
