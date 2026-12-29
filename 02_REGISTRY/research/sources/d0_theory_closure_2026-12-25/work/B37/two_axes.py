"""К B37. Две активные координаты: один уровень (период 5) и два соседних уровня с хранением (5 и 10). Обходы связи у найденных узоров."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from two_level import *
def circ(l,z):
    c=l.R.f(z.reshape(-1,45)); m=0; X=l.R.G.X
    for i,k in enumerate(l.R.ks):
        for r in range(4):
            for t in range(r): v=(1-np.exp(1j*k[t]))*c[i,21+6*r:27+6*r]-(1-np.exp(1j*k[r]))*c[i,21+6*t:27+6*t]; m+=np.linalg.norm(v)**2
    return (m/l.N)**.5
def tau(l,w,t):   # полная средняя строка e на решённой записи
    R=l.R; w=w.reshape(-1,45); z=R.solve(t*w,30); _,r=R.rows(z); return abs(r.mean(0)[:16]).max()/t**4
def struct(l,w,E,act):
    c=l.R.f(w.reshape(-1,45)); inp=0; tot=0; hist={}
    P=E[:,:act]@np.linalg.pinv(E[:,:act]); P=E@np.diag([1.]*act+[0.]*(4-act))@np.linalg.inv(E)
    for i in range(l.N):
        e=c[i,:16].reshape(4,4); a=np.linalg.norm(P@e)**2; b=np.linalg.norm(e-P@e)**2; inp+=a; tot+=b; k=tuple(int(x) for x in l.R.G.X[i][:act]); 
        if a+b>1e-4*l.N: hist[k]=(round(a/l.N,3),round(b/l.N,3))
    return inp/l.N,tot/l.N,sorted(hist.items(),key=lambda x:-sum(x[1]))[:10], np.linalg.norm(c[:,16])**2/l.N
if __name__=='__main__':
    rng=np.random.default_rng(3); E=np.roll(I4+.2*rng.normal(size=(4,4)),-1,axis=1)
    for n,act,two,K in ((5,2,False,5),(5,2,True,4)):
        P=Pair(E,n,act,two); print('n',n,'act',act,'два' if two else 'один',flush=True)
        for k in range(K):
            a,res,m=solve(P,np.random.default_rng(100+k),400); w=P.B@a; o,J,b=P.parts(w); r=P.B@np.random.default_rng(100+k).normal(size=a.size); r/=np.linalg.norm(r); br=P.parts(r,False)[2]
            sv=np.linalg.svd(np.vstack([j/np.linalg.norm(j) for j in J if np.linalg.norm(j)>1e-9]),compute_uv=False); A=P.f; z=-A.inv@b[0]; print(' невязка %.0e |b|/случ '%res,' '.join('%.2e'%(np.linalg.norm(x)/max(np.linalg.norm(y),1e-20)) for x,y in zip(b,br)),'обход %.1e |z| %.1e'%(circ(A,z),np.linalg.norm(z)),'размерность решений',int((sv<1e-7).sum())+P.B.shape[1]-len(sv),'из',P.B.shape[1],'тау/b^2 %.0e (случ. %.0e)'%(tau(A,w,.1)/(b[0]@b[0]),tau(A,r,.1)/(br[0]@br[0])))
            i,q,h,f=struct(A,w,E,act); print('    доля в плоскости %.3f вне %.3f Phi %.3f'%(i,q,f),h[:6],flush=True)
