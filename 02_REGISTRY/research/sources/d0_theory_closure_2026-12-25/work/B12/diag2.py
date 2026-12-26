# одна световая диагональ: соотношение между записью и следующей, энергия E0 и 4 E1 (в разностях, делённых на шаг)
import chain; from chain import *; from skew import frame
np.set_printoptions(precision=4,suppress=True,linewidth=160)
def split(k0,L=1):
    q=kset(k0,L,FULL); k0=np.array(k0,float); G=np.vstack([2j*np.sin(x/2)*np.eye(6) for x in k0]); u,s,_=np.linalg.svd(G,full_matrices=False); u=u[:,s>1e-9]; O=q[17:]; O=O-u@(u.conj().T@O); _,s,vh=np.linalg.svd(O); r=(s>1e-6).sum(); V=vh.conj().T; return q@V[:,:r],q@V[:,r:]
def Ef(k,X):
    N=chain.F.ker(np.array(k,float)); V=N@np.linalg.lstsq(N[IX],X,rcond=1e-9)[0]; return V.conj().T@chain.F.E(np.array(k,float),0)@V
def step(k0,L=1):
    k0=np.array(k0,float); ph,g=split(k0,L); cols=[];lab=[];Es=[];ks=[]
    for n in FULL:
        k=k0/2+np.pi*n; p1,g1=split(k,L); D=Pd(k,n)[:,None]; cols+=[D*p1,D*g1]; lab+=[1]*p1.shape[1]+[0]*g1.shape[1]
        if p1.shape[1]: Es.append(Ef(k,p1)); ks.append(tuple(n))
    A=np.hstack(cols+[-ph,-g]); lab=np.array(lab+[2]*ph.shape[1]+[0]*g.shape[1]); s,vh=np.linalg.svd(A)[1:]; r=(s>1e-6).sum(); X=vh[r:].conj().T[lab>0]; u,s,_=np.linalg.svd(X,full_matrices=False); X=u[:,s>1e-6]; n1=(lab==1).sum()
    m=np.zeros((n1,n1),complex); o=0
    for e in Es: m[o:o+len(e),o:o+len(e)]=e; o+=len(e)
    E1=X[:n1].conj().T@m@X[:n1]; E0=X[n1:].conj().T@Ef(k0,ph)@X[n1:]; inv=X.shape[1]-(np.linalg.svd(X[n1:],compute_uv=0)>1e-7).sum(); return ks,X.shape[1],inv,E1,E0
if __name__=='__main__':
    rng=np.random.default_rng(3); l=np.array((1,1,1,1.)); 
    for tr in range(2):
        e=frame(rng,l); chain.F=Fr(e,[np.linalg.inv(e)@np.diag([1.,0,0,0])@e]); kset.__defaults__[0].clear()
        for t in (.3,1.,1.6,2.,2*np.pi/3,2.6,3.,4.,5.5):
            ks,n,inv,E1,E0=step(t*l); D=4*E1-E0; D=(D+D.conj().T)/2; import scipy.linalg as sl
            print(round(t,2),'половин',len(ks),'решений',n,'невидимых',inv,'E0',np.linalg.eigvalsh(E0),'4E1',np.linalg.eigvalsh(4*E1),'4E1-E0',np.linalg.eigvalsh(D),flush=True)
