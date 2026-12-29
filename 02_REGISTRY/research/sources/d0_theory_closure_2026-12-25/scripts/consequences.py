#!/usr/bin/env python3
"""1) перебор first_reading_iff на малых множествах: в условии нет действия;
2) та же решётка с добавленным счётом объёма: де Ситтер проходит, плоская запись нет;
3) составной сдвиг (Ск21) меряет длину в l_a^2 g;  4) PPN;  5) лишняя ветвь C != 0 в космологии.
Запуск: python3 consequences.py ПУТЬ_К_d0_closure_checks.py"""
import sys, itertools, importlib.util
import numpy as np
from mpmath import mp, mpf
mp.dps=70; D=range(4)
def first_reading():
    bad=0; tot=0
    for m in (1,2,3,4):
        X=range(m); perms=list(itertools.permutations(X))
        for A in itertools.chain.from_iterable(itertools.combinations(X,k) for k in range(m+1)):
            for B in itertools.chain.from_iterable(itertools.combinations(X,k) for k in range(m+1)):
                for z in range(m+1):
                    Z=set(range(m-z,m)); tot+=1
                    # существуют p,q: образы A и B совпадают вне Z (для каждой пары полярностей чтение тогда возможно)
                    imA={frozenset(p[a] for a in A) for p in perms}; imB={frozenset(p[b] for b in B) for p in perms}
                    ok=any(not((u^v)-Z) for u in imA for v in imB)
                    bad+= ok!=(abs(len(A)-len(B))<=z)
    print(f'1) возможность раннего ответа <=> ||A|-|B||<=|Z|: {tot} случаев, расхождений {bad}')
def volume(path):
    spec=importlib.util.spec_from_file_location('chk',path); C=importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
    lam=3   # G = lam g, H^2=1
    def ds(kind,p,n):
        t=mpf(p[0])/n; f=mp.exp(t); w=np.zeros((4,4,4),dtype=object)
        for i in (1,2,3): w[i,0,i]=w[i,i,0]=f
        return np.diag(np.array([mpf(1),f,f,f],dtype=object)),[mpf(1)]*2,np.zeros((2,4),dtype=object),w
    def fl(kind,p,n):
        return np.diag(np.array([mpf(1)]*4,dtype=object)),[mpf(1)]*2,np.zeros((2,4),dtype=object),np.zeros((4,4,4),dtype=object)
    for name,fn in (('де Ситтер',ds),('плоская',fl)):
        for n in (16,64):
            C.data=fn; v,*_=C.stencil(name,n)
            E=np.array(fn(0,(0,0,0,0),n)[0],dtype=float); cof=np.linalg.det(E)*np.linalg.inv(E).T
            add=np.zeros(74); add[:16]=lam*cof.ravel()
            print(f'2) {name:10s} n={n}: max|отклик| W: {abs(v).max():.4g};  W+3*объём: {abs(v+add[:,None]).max():.4g};  допуск {9/8/n**.5:.4g}',flush=True)
def ruler():
    # произведение шагов (Ск21) вдоль оси 0 при l(t)=exp(c t), e=I, K=0
    for n in (10,100,1000):
        G=np.eye(5); c=.7
        for i in range(n):
            r=np.exp(c/n); S=np.eye(5); S[:4,:4]*=r; S[0,4]=(1+r)/(2*n); G=G@S
        print(f'3) n={n}: составной сдвиг {G[0,4]:.8f}; int l ds / l(x) = {(np.exp(c)-1)/c:.8f}; int ds = 1')
def ppn():
    from fractions import Fraction as Fr
    print('4) N мерок, вещество видит g~=prod l_a^(2 c_a) g: alpha^2=(N/3) sum c_a^2, 2w+3=1/alpha^2, gamma=(1-alpha^2)/(1+alpha^2)')
    for N,c in ((2,(1,0)),(2,(Fr(1,2),Fr(1,2))),(1,(1,)),(3,(Fr(1,3),)*3)):
        a=Fr(N,3)*sum(Fr(x)**2 for x in c); print('   N',N,'c',tuple(map(str,c)),'alpha^2',a,'omega',(1/a-3)/2,'gamma',(1-a)/(1+a))
    lim=2.5e-5/2; print('   Кассини |gamma-1|<~2.5e-5 =>  sum c^2 <',lim*3/2,' |c|<',(lim*1.5)**.5)
def cosmo():
    from scipy.integrate import solve_ivp
    from scipy.optimize import brentq
    # 3H^2 = rho_m + (3/4)(S'^2+D'^2) + C e^{2S}; переменные по N=ln a: x^2=(1/4)(dS/dN)^2, y^2=V/(3H^2)
    # phi=sqrt(3/2) S, V~exp(lam phi), lam^2=8/3
    l=(8/3)**.5
    def rhs(N,z):
        x,y=z; wm=1-x*x-y*y; q=1.5*(2*x*x+wm)
        return [-3*x-l*(1.5**.5)*y*y+x*q, l*(1.5**.5)*x*y+y*q]
    def run(y0):
        return solve_ivp(rhs,(-12,0),[0,y0],rtol=1e-10,atol=1e-14).y[:,-1]
    def Om(ly): x,y=run(np.exp(ly)); return x*x+y*y-.7
    L=np.linspace(-20,-14,61); v=[Om(q) for q in L]; i=next(i for i in range(60) if v[i]*v[i+1]<0)
    x,y=run(np.exp(brentq(Om,L[i],L[i+1])));  w=(x*x-y*y)/(x*x+y*y); qdec=.5*(1+3*(x*x-y*y))
    print(f'5) lam^2=8/3>2: аттрактор a~t^(3/4), w=-1/9. Если C e^(2S) объявить тёмной энергией (Omega=0.7, старт из покоя): w0={w:.3f}, q0={qdec:.3f}')
    s=solve_ivp(rhs,(-12,12),[0,np.exp(brentq(Om,L[i],L[i+1]))],rtol=1e-10,atol=1e-14,dense_output=True)
    N=np.linspace(-3,6,9001); xx,yy=s.sol(N); q=.5*(1+3*(xx**2-yy**2)); acc=N[q<0]
    print('   ускорение (q<0) только при ln a в',(round(acc.min(),2),round(acc.max(),2)) if len(acc) else 'нет','; w(ln a=6)=',round(((xx**2-yy**2)/(xx**2+yy**2))[-1],4))
if __name__=='__main__':
    first_reading(); ruler(); ppn(); cosmo(); volume(sys.argv[1])
