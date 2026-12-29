"""Уравнения для быстрого колебания связи и y при постоянном репере e. Частоты k в долях клетки."""
import os, itertools
import numpy as np
from scipy.optimize import minimize
np.seterr(all='ignore')
ETA=np.diag([1.,-1,-1,-1]);PAIRS=list(itertools.combinations(range(4),2));GEN=[]
for a,b in PAIRS:
    m=np.zeros((4,4));m[a,b]=ETA[b,b];m[b,a]=-ETA[a,a];GEN.append(m)
GEN=np.array(GEN)
def base(e):
    """Свёртки без частоты: K связь со связью, J0 и J1 связь с y. Индексы: y, r, t, p."""
    b=np.linalg.inv(e);d=np.linalg.det(e);K=np.zeros((4,6,4,6));J0=np.zeros((4,4,4,6));J1=np.zeros((4,4,4,6)) # y, r, t, p
    br=np.einsum('pab,qbc->pqac',GEN,GEN);br=br-br.transpose(1,0,2,3)
    for r in range(4):
        for t in range(4):
            if r==t: continue
            K[r,:,t,:]=d*np.einsum('a,pqab,bc,c->pq',b[r],br,ETA,b[t])     # c^{rt}([w_r,w_t]), пара учтена с r<->t
            # кручение (w_r e_t - w_t e_r) с (b^r .)(b^t y) по всем упорядоченным: 2*sum_t [(b^r w_r e_t)(b^t y)-(b^t w_r e_t)(b^r y)]
            J0[:,r,t,:]+=d*np.einsum('p,n->np',np.einsum('a,pab,b->p',b[r],GEN,e[:,t]),b[t])
            J0[:,r,t,:]-=d*np.einsum('p,n->np',np.einsum('a,pab,b->p',b[t],GEN,e[:,t]),b[r])
            J1[:,r,t,:]=d*(np.einsum('p,n->np',np.einsum('a,pab,b->p',b[r],GEN,e[:,r]),b[t])-np.einsum('p,n->np',np.einsum('a,pab,b->p',b[t],GEN,e[:,r]),b[r]))
    return b,d,K,J0,J1
def symbol(B,k,cons=True):
    """Строки (24 связи, 4 начала, 1 мерка) на неизвестных (24 связи, 4 начала), ровно как во второй вариации счёта."""
    b,d,K,J0,J1=B;C=np.cos(k/2);Sn=np.sin(k/2);s=np.sin(k);c=np.cos(k)
    A=.5*(K*C[:,None,None,None]*C[None,None,:,None]).reshape(24,24)
    J=(2*np.einsum('r,t,nrtp->nrp',C,c,J0)-np.einsum('r,t,nrtp->nrp',Sn,s,J1)).reshape(4,24)/8
    M=np.block([[A,J.T],[J,np.zeros((4,4))]])
    if cons:
        f=np.array([s[t]*sum(C[r]**2 for r in range(4) if r!=t) for t in range(4)]); M=np.vstack([M,np.r_[np.zeros(24),d*(f@b)/4]])
    return M
def exact(e0):
    """Та же вторая вариация по точным петлям с постоянным репером e0."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B4-06b', 'check.py')
    with open(path, encoding='utf-8') as source:
        src = source.read()
    src=src.replace("return Jet(np.eye(4), G, np.zeros((4, 4, n, n)))","return Jet(E0, G, np.zeros((4, 4, n, n)))")
    a=src.index("def det1(A):"); z=src.index("def add(*v)")
    src=src[:a]+"""def det1(A):
    n=A.g.shape[-1]; V=np.linalg.inv(A.v); d=np.linalg.det(A.v); X=np.einsum('ab,bci->aci',V,A.g); t=np.einsum('aai->i',X); q=np.einsum('abi,baj->ij',X,X); H=np.einsum('ab,baij->ij',V,A.h)
    return Jet(d*np.ones((1,1)),d*t[None,None],d*(H+np.outer(t,t)-q)[None,None])
"""+src[z:]
    ns={'__name__':'exact','E0':e0}; exec(src,ns); return ns['Symbol']()
