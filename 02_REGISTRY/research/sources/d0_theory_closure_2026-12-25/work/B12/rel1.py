# вид одного соотношения вдоль световой диагонали: одиночная волна (Y) и две поперечные
from oned import *
rng=np.random.default_rng(3); l=np.array((1,1,1,1.)); e=frame(rng,l); chain.F=Fr(e,[rng.normal(size=(4,4))]); kset.__defaults__[0].clear()
def basis(t):
    ph,g=split(t*l); Y=Yn(t*l,ph); return ph,g,Y
def rel(t):
    k0=t*l; ph,g,Y0=basis(t); cols=[];lab=[];Ys=[]
    for n in FULL:
        k=k0/2+np.pi*n
        p1,g1=split(k); D=Pd(k,n)[:,None]; cols+=[D*p1,D*g1]; lab+=[1]*p1.shape[1]+[0]*g1.shape[1]
        if p1.shape[1]: Ys.append(Yn(k,p1)*np.cos(k[0]/2)**2)
    A=np.hstack(cols+[-ph,-g]); lab=np.array(lab+[2]*3+[0]*g.shape[1]); s,vh=np.linalg.svd(A)[1:]; r=(s>1e-6).sum(); X=vh[r:].conj().T[lab>0]; u,s,_=np.linalg.svd(X,full_matrices=False); X=u[:,s>1e-6]
    return Ys[0]@X[:3],Ys[1]@X[3:6],Y0*np.cos(t/2)**2@X[6:]
for t in (.6,1.3,2.,2.7):
    a,b,c=rel(t); R=np.abs(a-b-c/(2*np.cos(t/2))).max(); R2=np.abs(a+b-c/(2*np.cos(t/2))).max(); print(t,'u0-u1=u/(2cos x): невязка %.1e, со знаком плюс %.1e'%(R,R2), 'ранг Y по решениям',np.linalg.matrix_rank(np.vstack([a,b,c]),1e-8))
