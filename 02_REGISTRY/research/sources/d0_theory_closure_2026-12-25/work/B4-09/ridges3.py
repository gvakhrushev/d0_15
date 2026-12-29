"""К RIGID_RU.md, раздел 8. Ядро линейных строк при K = y = 0 на волнах репера, до четырёх активных координат. Запуск: ridges3.py
Последний столбец: сколько волн a * sin k удовлетворяют sum a_r s_r = sum a_r s_r C_r = 0 (или любые, если все активные C_r равны); ожидается совпадение с ядром, кроме частот с pi."""
import sys
import numpy as np
from ridges import rows
g=np.random.default_rng(5); E0=np.eye(4)+.2*g.normal(size=(4,4)); iE=np.linalg.inv(E0); x=np.zeros((1,4)); np.set_printoptions(precision=2,suppress=True,linewidth=160)
def M(k):
    k=np.array(k); out=[]
    for a in range(4):
        for m in range(4):
            c=0
            for ph,u in ((0,1),(-np.pi/2,1j)):
                def f(p,t):
                    E=np.broadcast_to(E0,p.shape+(4,)).copy(); E[...,:,m]+=t*np.cos(p@k+ph)[...,None]*E0[:,a]; return E
                c=c+u*(rows(lambda p:f(p,1e-4),x)-rows(lambda p:f(p,-1e-4),x))/2e-4
            out.append(c)
    return np.array(out).T
q=2*np.pi
ok=True
for name,k in (('общая 3',(1.,.4,-1.7,0)),('общая 3б',(.8,2.2,.5,0)),('k0=k1',(1.,1.,-1.7,0)),('k0=-k1',(1.,-1.,.6,0)),('k0=k1=k2',(1.,1.,1.,0)),('k0=k1=-k2',(1.,1.,-1.,0)),('k0=pi',(np.pi,.4,-1.7,0)),('две',(1.,.4,0,0)),('две равные',(1.,1.,0,0)),('одна',(1.,0,0,0)),('общая 4',(1.,.4,-1.7,.9)),('все равны 4',(1.,1.,1.,1.)),('2+2',(1.,1.,.5,.5))):
    m=M(k); s=np.linalg.svd(m,compute_uv=False); n=(s<1e-7).sum(); U,_,V=np.linalg.svd(m); N=V[16-n:].conj().T if n else np.zeros((16,0))
    sn=np.sin(np.array(k)); W=np.stack([np.outer(np.eye(4)[a],sn).reshape(-1) for a in range(4)],1).astype(complex)/np.linalg.norm(sn)   # чистые имена sin
    names=4-np.linalg.matrix_rank(np.c_[N,W],tol=1e-6)+n if n else 0
    print('%-12s ядро %d, из них вида a*sin k: %d, наименьшие ненулевые'%(name,n,names),s[max(0,16-n-3):16-n])
    C=np.cos(np.array(k)); act=abs(sn)>1e-9; P=np.array([sn,sn*C]) if np.ptp(C[act])>1e-9 else np.zeros((2,4)); want=4-np.linalg.matrix_rank(P,tol=1e-9); print('     по формуле',want); ok&='pi' in name or want==n==names
    if want<4 and 'pi' not in name:
        A=np.linalg.svd(P)[2][want-4 if want-4 else 0:][-want:]; L=np.stack([np.outer(a,sn).reshape(-1) for a in A],1); d=abs(m@L).max(); print('     строки на решениях формулы %.0e'%d); ok&=d<1e-7
print('все ожидания выполнены:',bool(ok)); sys.exit(not ok)
