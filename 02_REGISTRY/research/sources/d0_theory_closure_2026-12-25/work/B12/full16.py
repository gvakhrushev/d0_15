# те же два вывода со всеми 16 половинами
import sys; from chain2 import phys; import two; from two import *; import two2
from grow import halves
def rel16(a,b):
    k0=np.array((a,a,b,b),float); sp=lambda k: two_split(k); cols=[];lab=[];ks=[];sc=[]
    for n in FULL:
        k=k0/2+np.pi*n; p1,g1=sp(k); D=Pd(k,n)[:,None]
        if p1.shape[1]: ks.append(k); y=two2.ynorm(k,p1)[0]; p1=p1/y/np.cos(k[0]/2)**2
        cols+=[D*p1,D*g1]; lab+=[1]*p1.shape[1]+[0]*g1.shape[1]
    ph,g=sp(k0); ph=ph/two2.ynorm(k0,ph)[0]/np.cos(a/2)**2; A=np.hstack(cols+[-ph,-g]); lab=np.array(lab+[2]+[0]*g.shape[1]); s,vh=np.linalg.svd(A)[1:]; r=(s>1e-6).sum(); X=vh[r:].conj().T[lab>0]; u,s,_=np.linalg.svd(X,full_matrices=False); return ks,u[:,s>1e-6]
def two_split(k0):
    q=kset(k0,1,FULL); k0=np.array(k0,float); G=np.vstack([2j*np.sin(x/2)*np.eye(6) for x in k0]); u,s,_=np.linalg.svd(G,full_matrices=False); u=u[:,s>1e-9]; O=q[17:]; O=O-u@(u.conj().T@O); _,s,vh=np.linalg.svd(O); r=(s>1e-6).sum(); V=vh.conj().T; return q@V[:,:r],q@V[:,r:]
if __name__=='__main__':
    for a,b in ((2,1.5),(1,.7),(2.8,.4),(.3,1.9)):
        ks,U=rel16(a,b); k,p,i=halves(np.array([a]),np.array([b]),np.array([1.])); T=np.c_[np.r_[p[:,0],1],np.r_[i[:,0],0]]; T=np.linalg.qr(T)[0]
        print((a,b),'физических половин',len(ks),'решений',U.shape[1],'расхождение с формулами %.1e'%np.linalg.norm(U-T@(T.conj().T@U)) if len(U)==5 else U.shape,flush=True)
    for a in (2.,1.,2.6,2*np.pi/3): 
        k=(a,a,np.pi,0); r=[]
        for L in (1,2,3): q=kset(k,L,FULL); r.append(phys(k,q))
        print('(a,a,pi,0), a=%.3f: посторонних волн при L=1,2,3:'%a,r,flush=True)
