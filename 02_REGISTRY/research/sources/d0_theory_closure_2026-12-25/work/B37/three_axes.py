"""К B37. Три активные координаты, период 3, один уровень: узлы, где третий порядок выполнен (S' = 0), и обходы их связи."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31', 'B34')]
from source_check import *
from scipy.optimize import least_squares
class Red:
    def __init__(s,E,n,act):
        R=s.R=Per(E,n,act); N=R.G.N; W=[]
        for i,p in enumerate(R.P):
            if p is None: continue
            for v in p.T:
                for ph in (1,1j):
                    c=np.zeros((N,45),complex); c[i,:17]=v*ph; W.append(np.fft.ifftn(c.reshape(R.sh+(45,)),axes=(0,1,2,3)).reshape(-1).real)
        u,sv,_=np.linalg.svd(np.array(W).T,full_matrices=False); s.W=u[:,sv>1e-9*sv[0]]; D=s.D=s.W.shape[1]; s.N=N
        t=1e-3; G=R.G; idx=[(i,j) for i in range(D) for j in range(i,D)]; q=np.zeros((D,D,N*28))
        def quad(V):
            m=len(V); T=Torus(R.sh,m); z=V.reshape(m*N,45); o=0
            for g in (1,-1): r=T.grad(E+g*t*z[:,:16].reshape(-1,4,4),g*t*z[:,16],z[:,17:21]*0,np.zeros((m*N,4,6))); o=o+np.concatenate([r[3],r[4].reshape(-1,24)],1)
            return (o/2/t**2).reshape(m,-1)
        dg=np.concatenate([quad(s.W.T[i:i+64]) for i in range(0,D,64)])
        for i in range(D): q[i,i]=dg[i]
        B=256
        for b in range(0,len(idx),B):
            c=[x for x in idx[b:b+B] if x[0]!=x[1]]
            if not c: continue
            v=quad(np.array([s.W[:,i]+s.W[:,j] for i,j in c]))
            for (i,j),x in zip(c,v): q[i,j]=q[j,i]=(x-dg[i]-dg[j])/2
        # M^+ на строках y, связи
        P=np.zeros((N*28,N*28)); F=np.exp(1j*(R.G.X@np.array(R.ks).T)); inv=R.inv[:,17:,17:]
        C=np.einsum('kab,dk->dab',inv,F).real/N   # свёртка
        mul={tuple(x):i for i,x in enumerate(R.G.X)}; sh=np.array(R.sh)
        ix=np.array([[mul[tuple((x-y)%sh)] for y in R.G.X] for x in R.G.X]); P=C[ix].transpose(0,2,1,3).reshape(N*28,N*28); s.asym=abs(P-P.T).max()/abs(P).max(); s.q=q; s.P=(P+P.T)/2; s.Pq=q@s.P
    def g(s,a): qa=np.tensordot(a,s.q,1); b=a@qa; return -2*qa@(s.P@b), b
    def H(s,a): qa=np.tensordot(a,s.q,1); b=a@qa; z=s.P@b; return -2*s.q@z-4*qa@s.P@qa.T
def circ(R,z28):
    c=np.fft.fftn(z28.reshape(R.sh+(28,)),axes=(0,1,2,3)).reshape(-1,28); m=0
    for i,k in enumerate(R.ks):
        for r in range(4):
            for t in range(r): m+=np.linalg.norm((1-np.exp(1j*k[t]))*c[i,4+6*r:10+6*r]-(1-np.exp(1j*k[r]))*c[i,4+6*t:10+6*t])**2
    return (m/len(R.ks))**.5
def fsolve(A,rng,it=600):
    a=rng.normal(size=A.D); a/=np.linalg.norm(a); g,b=A.g(a); s=1/np.linalg.norm(g); b0=b@b
    f=lambda a:np.r_[A.g(a)[0]*s,A.g(a)[1]@A.g(a)[1]/b0-1]
    def J(a): qa=np.tensordot(a,A.q,1); b=a@qa; return np.vstack([A.H(a)*s,4*qa@b/b0])
    r=least_squares(f,a,J,method='trf',xtol=1e-15,ftol=1e-15,gtol=1e-15,max_nfev=it); m=np.linalg.norm(r.x); return r.x/m,np.linalg.norm(r.fun),m
if __name__=='__main__':
    for seed in (3,6):
        rng=np.random.default_rng(seed); E=np.roll(I4+.2*rng.normal(size=(4,4)),-1,axis=1); A=Red(E,3,3); print('репер',seed,flush=True)
        for k in range(6):
            a,res,m=fsolve(A,np.random.default_rng(100+k)); g,b=A.g(a); z=A.P@b; r=np.random.default_rng(k).normal(size=A.D); r/=np.linalg.norm(r); br=A.g(r)[1]; t=.05; w=(A.W@a).reshape(-1,45); Z=A.R.solve(t*w,30); _,rr=A.R.rows(Z)
            sv=np.linalg.svd(A.H(a),compute_uv=False)
            print('  невязка %.0e размах %.2f |b| %.2e обход/|b| %.1e (случайный %.2f) тау/b^2 %.0e ядро H %d из %d'%(res,m,np.linalg.norm(b),circ(A.R,z)/np.linalg.norm(b),circ(A.R,A.P@br)/np.linalg.norm(br),abs(rr.mean(0)[:16]).max()/t**4/(b@b),(sv<1e-7*sv[0]).sum(),A.D),flush=True)
