# рябь, невидимая старым местам: Pv = 0. Формы rho (m=00) и p (след по пространству)
from lev import *
m0=np.diag([1.,0,0,0]); m1=np.diag([0,1.,1,1]); F=Fr(np.eye(4),[m0,m1])
def inj(k0):
    k0=np.array(k0,float); Pm=[];Q=[[],[]]; G=[]
    for n in NN:
        k=k0/2+np.pi*n; N=F.ker(k); D=np.zeros((41,45)); D[:17,:17]=np.eye(17)
        for r in range(4): D[17+6*r:23+6*r,21+6*r:27+6*r]=2*(-1.)**n[r]*np.cos(k[r]/2)*np.eye(6)
        Pm.append(D@N); [Q[i].append(N.conj().T@F.E(k,i)@N) for i in (0,1)]
    P=np.hstack(Pm); s,vh=np.linalg.svd(P)[1:]; r=(s>1e-7).sum(); Z=vh[r:].conj().T; out=[]
    for i in (0,1):
        E=np.zeros((P.shape[1],)*2,complex); o=0
        for x in Q[i]: E[o:o+len(x),o:o+len(x)]=x; o+=len(x)
        E=Z.conj().T@E@Z; out.append((E+E.conj().T)/2)
    return out
if __name__=='__main__':
    ang=np.linspace(0,2*np.pi,25)[:-1]; W=np.full(24,9.); 
    for k0 in ((1,1,0,0),(2,2,0,0),(2.6,2.6,0,0),(2,2,1.5,0),(1,1,1.5,0),(2,2,1.5,1.5),(3,3,.5,.5),(2*np.pi/3,)*2+(0,0),(4,4,1,0)):
        a,b=inj(k0); lo=[np.linalg.eigvalsh(np.cos(t)*a+np.sin(t)*b)[0] for t in ang]; W=np.minimum(W,lo); print(k0,'rho',[round(x,4) for x in np.linalg.eigvalsh(a) if abs(x)>1e-6],'p',[round(x,4) for x in np.linalg.eigvalsh(b) if abs(x)>1e-6],'max_phi min %.4f'%max(lo),flush=True)
    print('по всем: ',np.round(W,4),'направление без минуса есть:',W.max()>-1e-6)
