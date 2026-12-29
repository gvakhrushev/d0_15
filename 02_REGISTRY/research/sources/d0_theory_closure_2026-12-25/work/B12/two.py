# двухмасштабное соотношение на K_3: физические амплитуды на 4 половинах (n0=n1, n2=n3) плюс чистые волны
from chain import *
def split(k0,L=3):
    """базис K_L: (физические, чистые); физические нормированы на |связь сверх рамки| = 1"""
    q=kset(k0,L,B); k0=np.array(k0,float); G=np.vstack([2j*np.sin(x/2)*np.eye(6) for x in k0]); u,s,_=np.linalg.svd(G,full_matrices=False); u=u[:,s>1e-9]; O=q[17:]; O=O-u@(u.conj().T@O); _,s,vh=np.linalg.svd(O); r=(s>1e-6).sum(); V=vh.conj().T; return q@V[:,:r]/s[:r],q@V[:,r:]
def Ef(k,X):
    N=F.ker(np.array(k,float)); V=N@np.linalg.lstsq(N[IX],X,rcond=1e-9)[0]; return V.conj().T@F.E(np.array(k,float),0)@V
def rel(k0,L=3,info=True):
    k0=np.array(k0,float); ph,g=split(k0,L); cols=[];lab=[];Es=[]
    for n in B:
        k=k0/2+np.pi*n; p1,g1=split(k,L); D=Pd(k,n)[:,None]
        cols+= [D*p1,D*g1]; Es.append((tuple(n),p1.shape[1],Ef(k,p1)))
        lab+=[1]*p1.shape[1]+[0]*g1.shape[1]
    A=np.hstack(cols+[-ph,-g]); lab=np.array(lab+[2]*ph.shape[1]+[0]*g.shape[1])
    s,vh=np.linalg.svd(A)[1:]; r=(s>1e-6).sum(); Z=vh[r:].conj().T; X=Z[lab>0]  # физические части решений
    u,s,_=np.linalg.svd(X,full_matrices=False); X=u[:,s>1e-6]; n1=(lab==1).sum()
    m=np.zeros((n1,n1),complex); o=0
    for _,d_,e in Es: m[o:o+d_,o:o+d_]=e; o+=d_
    E1=X[:n1].conj().T@m@X[:n1]; E0=X[n1:].conj().T@Ef(k0,ph)@X[n1:]
    return X,n1,E1,E0,[(e[0],e[1]) for e in Es]
if __name__=='__main__':
    np.set_printoptions(precision=4,suppress=True,linewidth=170)
    for k0 in ((2,2,1.5,1.5),(1,1,.7,.7),(2.8,2.8,2,2),(2,2,0,0),(1,1,0,0)):
        X,n1,E1,E0,l=rel(k0); print(k0,'решений',X.shape[1],'физ. на половинах',[x for x in l if x[1]]); 
        s,vh=np.linalg.svd(X[n1:])[1:]; r=(s>1e-6).sum(); print('  из них невидимых',X.shape[1]-r); W=X@vh.conj().T
        print('  E1 на базисе (видимые, невидимые)\n',np.round(vh@E1@vh.conj().T,4),'\n  E0\n',np.round(vh@E0@vh.conj().T,4),flush=True)
