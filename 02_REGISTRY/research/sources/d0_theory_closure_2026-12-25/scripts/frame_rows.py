#!/usr/bin/env python3
"""Строки репера и дрожание связи (docs/03, теорема 4).

Неизвестные при постоянной метрике g = e^T eta e: w_r = cos(k_r/2) omega_r с двумя верхними индексами в столбцах репера
(24 числа) и Y = e^-1 y (4 числа). 28 внутренних строк линейны по g, 17 строк репера и мерки от g не зависят.
1) формулы против второй вариации точных петель; 2) метрики, где внутренние строки пропускают волну, а строки репера нет;
3) у плоской метрики остаётся частота с cos k = 1/7; 4) тождества из доказательства; 5) отдельные частоты: связь только там, где k_r = 0;
6) семейства частот p + theta*l: поиск метрики, для которой пропускается всё семейство."""
import itertools, sys
import numpy as np, sympy as sp
from scipy.optimize import minimize, least_squares
from finite_loops import g as ETA, I, GEN, cay
P=list(itertools.combinations(range(4),2)); W=np.zeros((4,4,4,28)); YV=np.eye(28)[24:]
for r in range(4):
    for a,(p,q) in enumerate(P): W[r,p,q,6*r+a]=1; W[r,q,p,6*r+a]=-1
def inner(g,k):
    s,c,T=np.sin(k),np.cos(k),np.tan(k/2); v=np.einsum('rpmA,mt->rptA',W,g)
    X=np.einsum('rrmA,tmtB->AB',v,W)-np.einsum('trmA,rmtB->AB',v,W); Q=np.zeros((28,28))
    for r,t in itertools.permutations(range(4),2):
        Q+=2*c[t]*(np.outer(v[r,r,t],YV[t])-np.outer(v[r,t,t],YV[r]))-T[r]*s[t]*(np.outer(v[r,r,r],YV[t])-np.outer(v[r,t,r],YV[r]))
    return .5*(X+X.T)+(Q+Q.T)/4
def outer(k):
    """строки по delta e = e.eps (eps^m_n) и по мерке, множитель i det e опущен"""
    s=np.sin(k); C=np.cos(k/2)**2; R=np.einsum('r,tptA->prA',s,W)-np.einsum('t,rptA->prA',s,W); tr=np.einsum('nnA->A',R); sg=s@YV
    return np.array([2*R[n,m]+C[n]*(s[m]*YV[n]-(m==n)*sg)-(m==n)*tr for n in range(4) for m in range(4)]+[-(s*(C.sum()-C))@YV])
def full(g,k): return np.vstack([inner(g,k),outer(k)/max(abs(np.sin(k)).max(),1e-9)])
sv=lambda M:np.linalg.svd(M,compute_uv=False)[-1]
def loop(e0,E,PH,Yb,Om,Yf,k):
    """плотность (Ск35) в месте 0 при h = 1: репер e0+E exp(-ikx), мерка PH exp(-ikx), начала Yb exp(-ikx)+Yf exp(ikx), связь Om exp(ikx)"""
    u4=np.eye(4); b=np.linalg.inv(e0+E); D=np.linalg.det(e0+E); L=0
    th=lambda x:np.exp(PH*(np.exp(-1j*k@x)-1))*(e0+E*np.exp(-1j*k@x)); y=Yb+Yf
    for r,t in itertools.permutations(range(4),2):
        for s,u in itertools.product((1,-1),repeat=2):
            i,j=s*u4[r],u*u4[t]; K=lambda q,sg,m: cay(sg*Om[q]*np.exp(1j*k@m)); z=i+j
            A=K(r,s,i/2); B=A@K(t,u,i+j/2); Ap=K(t,u,j/2); Bp=Ap@K(r,s,j+i/2)
            D1=.5*s*(th(0*i)[:,r]+A@th(i)[:,r])+.5*u*(A@th(i)[:,t]+B@th(z)[:,t]); D2=.5*u*(th(0*i)[:,t]+Ap@th(j)[:,t])+.5*s*(Ap@th(j)[:,r]+Bp@th(z)[:,r])
            Q=B@np.linalg.inv(Bp); X=b@((Q-I)@ETA+np.outer(D1-Q@D2,y))@b.T; L+=s*u*D*(X[r,t]-X[t,r])/32
    return L
def part1(rng):
    worst=0
    for n in range(3):
        e=I+.3*rng.normal(size=(4,4)); k=rng.uniform(-2.5,2.5,4); g=e.T@ETA@e; d=np.linalg.det(e); v=rng.normal(size=28); w=np.einsum('rpqA,A->rpq',W,v); C=np.cos(k/2)
        Om=np.array([e@w[r]@e.T@ETA/C[r] for r in range(4)]); Yf=e@v[24:]; Z=np.zeros((4,4)); z4=np.zeros(4); q=1e-4
        def mix(E,PH): f=lambda a,c: loop(e,a*E,a*PH,z4,c*Om,c*Yf,k); return (f(q,q)-f(q,-q)-f(-q,q)+f(-q,-q))/4/q/q
        got=[mix(e@np.outer(I[m],I[n]),0) for n in range(4) for m in range(4)]+[mix(Z,1.)]; want=outer(k)@v
        f=np.vdot(want,got)/np.vdot(want,want); worst=max(worst,abs(np.array(got)-f*want).max()/abs(f)); ratio=f/d
    print('1) строки репера и мерки: расхождение с петлями %.0e, общий множитель / det e = %.4fi'%(worst,ratio.imag))
def metric(x,sig,c=1.):
    U,S,V=np.linalg.svd(I+x.reshape(4,4)); A=U@np.diag(np.exp(c*np.tanh(np.log(S+1e-300))))@V; return A.T@np.diag(sig)@A
def part23(rng):
    print('2) метрика | частота, где внутренние строки равны нулю | наименьшее число: внутренние строки, все строки')
    for n in range(3):
        g=metric(.5*rng.normal(size=16),[1,-1,-1,-1])
        r=min((minimize(lambda x:sv(inner(g,2.6*np.tanh(x))),rng.normal(size=4),method='Nelder-Mead',options=dict(maxiter=900,xatol=1e-11,fatol=1e-13)) for _ in range(4)),key=lambda r:r.fun); k=2.6*np.tanh(r.x); print('  ',n+1,k.round(3),'%.0e  %.3f'%(r.fun,sv(full(g,k))))
    low=min(minimize(lambda x:sv(full(g,2.6*np.tanh(x))),rng.normal(size=4),method='Nelder-Mead',options=dict(maxiter=300)).fun for _ in range(25)); print('   метрика 3, поиск наименьшего числа всех строк по k, 25 стартов: %.3f'%low)
    x=np.arccos(1/7); print('3) плоская метрика, k = (0, x, 0, x), cos x = 1/7:','%.0e'%sv(full(ETA,np.array([0,x,0,x]))))
def part4():
    b=sp.symbols('b0:3'); A,B,C=sp.symbols('A B C')
    M=sp.Matrix([[b[2]/2,-b[2]/2,-(b[1]-b[0])],[b[1]/2,-(b[2]-b[0]),-b[1]/2],[b[2]-b[1],-b[0]/2,b[0]/2]])
    print('4) определитель системы для трёх разных beta:',sp.factor(M.det()))
def part5(rng):
    out=[]
    for A in ((0,),(1,),(0,1),(1,2)):
        for q in (3,5,7):
            m=np.array([0 if r in A else rng.integers(1,q) for r in range(4)]); k=2*np.pi*m/q; k=(k+np.pi)%(2*np.pi)-np.pi; col=[6*r+a for r in A for a in range(6)]+list(range(24,28))
            out.append(min(minimize(lambda x:sv(full(metric(x,[1,-1,-1,-1]),k)[:,col]),.7*rng.normal(size=16),method='BFGS',options=dict(maxiter=40)).fun for _ in range(2)))
    print('5) 12 частот нечётного порядка, метрика подбирается: наименьшее число %.3f'%min(out))
def part6(rng,sets=30):
    ls=[l for l in itertools.product(range(4),repeat=4) if any(l) and np.gcd.reduce(l)==1 and l==tuple(sorted(l))]; ps=[0,0,2*np.pi/3,2*np.pi/5,4*np.pi/5]; out=[]
    while len(out)<sets:
        l=np.array(ls[rng.integers(len(ls))]); p=np.array([ps[rng.integers(5)] for _ in l]); ks=[p+t*l for t in np.linspace(.13,6.2,14)]; ks=[k for k in ks if abs(np.cos(k/2)).min()>.1][:8]
        if len(ks)<7: continue
        r=least_squares(lambda x:np.array([sv(full(metric(x,[1,-1,-1,-1]),k)) for k in ks]),.7*rng.normal(size=16),max_nfev=8); out.append(np.sqrt(2*r.cost/len(ks)))
    print('6) %d семейств частот, метрика подбирается: наименьшее среднее число %.4f (поиск, не доказательство)'%(sets,min(out)))
if __name__=='__main__':
    rng=np.random.default_rng(4); part1(rng); part23(rng); part4(); part5(rng); part6(rng)
