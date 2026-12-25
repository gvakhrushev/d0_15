import sys; sys.path.insert(0,'.')
import numpy as np
from lattice_spectrum import *
F=Fast()
a0=[16]+list(range(18,22))+list(range(26,50)); a1=[17]+list(range(22,26))+list(range(50,74))
A=np.zeros((74,29)); S=np.zeros((74,45)); S[:16,:16]=np.eye(16)
for i,(p,q) in enumerate(zip(a0,a1)):
    A[p,i]=A[q,i]=2**-.5; A[q,i]*=-1; S[p,16+i]=S[q,16+i]=2**-.5
def ev(P,k):
    w=np.linalg.eigvalsh(P.T@F(k)@P); return w[np.argsort(abs(w))]
def roots(P,nz,q,lo,hi,m=400):
    f=lambda o:int((ev(P,np.array([o,*q]))[nz:]<0).sum()); g=np.linspace(lo,hi,m); c=[f(o) for o in g]; out=[]
    def rec(a,b,ca,cb):
        if ca==cb: return
        if b-a<1e-11: out.append(((a+b)/2,cb-ca)); return
        x=(a+b)/2; cx=f(x); rec(a,x,ca,cx); rec(x,b,cx,cb)
    for i in range(m-1): rec(g[i],g[i+1],c[i],c[i+1])
    return out
k=np.array([.3,.1,-.2,.15]); print('нули: антисим.',(abs(ev(A,k))<1e-12).sum(),' симм.',(abs(ev(S,k))<1e-12).sum())
print('связь секторов',abs(A.T@F(k)@S).max())
for dirn in ([1,1,0],[1,1,1],[3,2,1],[1,.3,0]):
    d=np.array(dirn)/np.linalg.norm(dirn); s4=(d**4).sum()
    for Q in (.4,.1):
        ra=roots(A,0,Q*d,.6*Q+1e-5,1.2*Q); rs=roots(S,9,Q*d,.6*Q+1e-5,1.2*Q)
        f=lambda r:[(round((o/Q-1)/Q**2/(1-s4),4),m) for o,m in r]
        print(dirn,Q,'антисим. (D):',f(ra),' симм.:',f(rs),flush=True)
# показания спектра в углах зоны
print('сектор D: Schur на Phi_D против формул')
for k in ([.3,.1,-.2,.15],[1.1,.7,-.5,.4]):
    k=np.array(k); H=A.T@F(k)@A; s=(H[0,0]-H[0,1:]@np.linalg.solve(H[1:,1:],H[1:,0])).real
    g=np.array([1,-1,-1,-1]); print(k,s, -3*(g*np.sin(k)**2).sum(), 'отношение',s/(g*np.sin(k)**2).sum())
