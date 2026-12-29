import sys,itertools,numpy as np; sys.path.insert(0,'../B9'); sys.dont_write_bytecode=True
from jitter import exact,ETA
NN=np.array(list(itertools.product((0,1),repeat=4))); IX=np.r_[0:17,21:45]; d=1e-4
class Fr:
    def __init__(s,e,ms): s.H=exact(e); s.P=[(exact(e@(np.eye(4)+d*m)),exact(e@(np.eye(4)-d*m))) for m in ms]
    def ker(s,k,tol=1e-8): sv,vh=np.linalg.svd(s.H(k))[1:]; n=(sv<tol).sum(); return vh[-n:].conj().T
    def E(s,k,i): a,b=s.P[i]; q=(a(k)-b(k))/2/d; return (q+q.conj().T)/2
def step(F,k0,i,rel=None):
    """v1 на 16 половинах, P v1 в ядре k0: возвращает базис, формы E1, E0, D = 4E1 - E0"""
    k0=np.array(k0,float); H0=F.H(k0); N0=F.ker(k0); B=[];Pm=[];Q=[]
    for n in NN:
        k=k0/2+np.pi*n; N=F.ker(k); D=np.zeros((41,45)); D[:17,:17]=np.eye(17)
        for r in range(4): D[17+6*r:23+6*r,21+6*r:27+6*r]=2*(-1.)**n[r]*np.cos(k[r]/2)*np.eye(6)
        Pm.append(D@N); Q.append(N.conj().T@F.E(k,i)@N)
    P=np.hstack(Pm); m=P.shape[1]; q,s,_=np.linalg.svd(N0[IX],full_matrices=False); q=q[:,s>1e-7]
    R=P-q@(q.conj().T@P); s,vh=np.linalg.svd(R)[1:]; r=(s>1e-7).sum(); Z=vh[r:].conj().T
    E1=np.zeros((m,m),complex); o=0
    for x in Q: E1[o:o+len(x),o:o+len(x)]=x; o+=len(x)
    C=np.linalg.lstsq(N0[IX],P@Z,rcond=1e-9)[0]; V=N0@C; E0=V.conj().T@F.E(k0,i)@V; E1=Z.conj().T@E1@Z
    return Z,E1,E0
if __name__=='__main__':
    m=np.zeros((4,4)); m[0,0]=1; F=Fr(np.eye(4),[m])
    nz=lambda A: np.round(np.linalg.eigvalsh(A),4)
    for k0 in ((.5,.5,0,0),(1,1,0,0),(1.8,1.8,0,0),(2.,2,0,0),(2.6,2.6,0,0),(2,2,1.5,0),(1,1,1.5,0),(2,2,1.5,1.5),(2,2,.4,.4),(2.,2,.7,2.9),(1.,2.,.5,.3)):
        Z,E1,E0=step(F,k0,0); f=lambda A:[x for x in nz(A) if abs(x)>1e-4]; e=np.linalg.eigvalsh(F.ker(np.array(k0,float)).conj().T@F.E(np.array(k0,float),0)@F.ker(np.array(k0,float)))
        print(k0,Z.shape[1],'E(k0)',[round(x,4) for x in e if abs(x)>1e-6],'\n   4E1',f(4*E1),'\n   D',f(4*E1-E0),flush=True)
