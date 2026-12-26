# реперы со световой осью l = (1,1,0,0), в остальном случайные: лишние решения и знак энергии гравитационной волны при любой длине
from lev import *
np.set_printoptions(precision=4,suppress=True,linewidth=160)
def frame(rng,l):
    while 1:
        e=np.eye(4)+.25*rng.normal(size=(4,4)); b=np.linalg.inv(e); v=l@b                       # ковектор l в репере
        v2=v.copy(); v2[0]=np.sign(v[0] or 1)*np.sqrt((v[1:]**2).sum()); R=np.eye(4); 
        # меняем нулевую строку e так, чтобы l стал световым: l = v2 e
        i=np.argmax(abs(l)); w=v2@e-l; 
        if abs(v2[0])<.2: continue
        e[0]-=w/v2[0]
        if np.linalg.det(e)>.2: return e
if __name__=='__main__':
    rng=np.random.default_rng(1)
    for l in ((1,1,0,0),(1,1,1,0),(1,-1,1,1),(0,1,1,0)):
        l=np.array(l,float)
        for tr in range(2):
            e=frame(rng,l); gi=np.linalg.inv(e.T@ETA@e); m=np.linalg.inv(e)@np.diag([1.,0,0,0])@e; F=Fr(e,[m]); r=[]
            for t in np.linspace(.1,3.05,12):
                N=F.ker(t*l); w=np.linalg.eigvalsh(N.conj().T@F.E(t*l,0)@N); r.append((N.shape[1],round(w[0]/abs(w).max(),6),round(abs(w).max(),4)))
            bad=0; cnt=0
            for q in (3,5):
                for n in itertools.product(range(q),repeat=4):
                    if not any(n): continue
                    k=2*np.pi*np.array(n)/q; d_=F.ker(k).shape[1]; kk=np.mod(k+np.pi,2*np.pi)-np.pi; nz=abs(kk[abs(kk)>1e-9]); line=np.ptp(nz)<1e-9
                    on=np.linalg.norm(np.outer(kk,l)-np.outer(l,kk))<1e-9; cnt+=1; bad+= d_!=(12 if on else 10 if line else 9)
            print(l,'g^-1(l,l)=%.0e'%(l@gi@l),'размер ядра',{x[0] for x in r},'наименьшая/наибольшая энергия',min(x[1] for x in r),'неожиданных точек порядка 3,5:',bad,'из',cnt,flush=True)
