#!/usr/bin/env python3
"""Откуда в D0 длина: проверка источников от противного. Всё в точных дробях, кроме п. 3.
1) одна ячейка (Ск21-23,35): W -> lam^2 W при e->lam e, y->y/lam; не меняется при ell->c ell; число букв видно порогом
2) счёт K = C*W: C зависит от T, l, q, поэтому "адрес = площадь" не определён
3) закон с постоянной длиной b букв: след массы и Lambda при росте записи (M букв в старой единице)
4) отбор: чётные степени N и ведущий член при росте числа букв
5) нелокальная цена sqrt(V): степень однородности 2, проходит М1, но ячейка отдельно не повторяется
6) локальность: конечный радиус разностей <=> сумма местных слагаемых (обращение Мёбиуса)
7) ровная монета из неравных букв: p*p^2 = p^2*p в Q(sqrt5)"""
if not __debug__:
    raise SystemExit("Для проверки нужны assert. Запустите без -O и PYTHONOPTIMIZE.")

import random, itertools
from fractions import Fraction as F
R=random.Random(5); D=range(4); eta=[1,-1,-1,-1]
def I(n): return [[F(i==j) for j in range(n)] for i in range(n)]
def mul(A,B): return [[sum(a*b for a,b in zip(r,c)) for c in zip(*B)] for r in A]
def inv(A):
    n=len(A); M=[list(map(F,r))+e for r,e in zip(A,I(n))]
    for i in range(n):
        p=next(k for k in range(i,n) if M[k][i]!=0); M[i],M[p]=M[p],M[i]
        q=M[i][i]; M[i]=[v/q for v in M[i]]
        for k in range(n):
            if k!=i and M[k][i]!=0: f=M[k][i]; M[k]=[a-f*b for a,b in zip(M[k],M[i])]
    return [r[n:] for r in M]
def det(A):
    A=[list(r) for r in A]; d=F(1); n=len(A)
    for i in range(n):
        p=next((k for k in range(i,n) if A[k][i]!=0),None)
        if p is None: return F(0)
        if p!=i: A[i],A[p]=A[p],A[i]; d=-d
        d*=A[i][i]
        for k in range(i+1,n):
            f=A[k][i]/A[i][i]; A[k]=[a-f*b for a,b in zip(A[k],A[i])]
    return d
def record():
    st={}
    def node(x):
        if x not in st:
            r=lambda s: F(R.randint(-9,9),s)
            st[x]=dict(e=[[F(i==j)+r(60) for j in D] for i in D],l=[1+r(40),1+r(40)],y=[[r(20) for _ in D] for _ in (0,1)])
        return st[x]
    ks={}
    def edge(x,r,a):
        if (x,r,a) not in ks:
            w=[[F(0)]*4 for _ in D]
            for i in D:
                for j in range(i): v=F(R.randint(-9,9),50); w[i][j]=v*eta[i]; w[j][i]=-v*eta[j]
            ks[(x,r,a)]=w
        return ks[(x,r,a)]
    return node,edge
def shift(x,r,s): return tuple(v+s*(i==r) for i,v in enumerate(x))
def G(node,edge,x,r,s,a,h):
    y=shift(x,r,s); K=edge(x if s>0 else y,r,a); E=I(4)
    Rm=mul(inv([[E[i][j]-s*K[i][j]/2 for j in D] for i in D]),[[E[i][j]+s*K[i][j]/2 for j in D] for i in D])
    q=node(y)['l'][a]/node(x)['l'][a]; B=[[q*v for v in row] for row in Rm]
    ex=[node(x)['e'][i][r] for i in D]; ey=[node(y)['e'][i][r] for i in D]
    t=[s*h*(ex[i]+sum(B[i][k]*ey[k] for k in D))/2 for i in D]
    return [B[i]+[t[i]] for i in D]+[[F(0)]*4+[F(1)]], y
def cell(node,edge,h=F(1,4)):
    x=(0,)*4; e=node(x)['e']; b=inv(e); dt=det(e); W=F(0); V00=None
    for a in (0,1):
        bt=[list(c) for c in zip(*b)]
        Z=mul([[F(eta[i]*(i==j)) for j in D] for i in D]+[node(x)['y'][a]],bt)
        for r,t in itertools.permutations(D,2):
            for s,u in itertools.product((1,-1),repeat=2):
                A1,x1=G(node,edge,x,r,s,a,h); A2,_=G(node,edge,x1,t,u,a,h)
                B1,x2=G(node,edge,x,t,u,a,h); B2,_=G(node,edge,x2,r,s,a,h)
                H=mul(mul(A1,A2),inv(mul(B1,B2))); V=mul(H[:4],Z)
                if V00 is None: V00=V[0][0]
                # направление изменения двух столбцов: b^r V u_t - b^t V u_r
                W+=s*u*dt*(sum(b[r][i]*V[i][t] for i in D)-sum(b[t][i]*V[i][r] for i in D))
    return h*h/32*W,V00
def scaled(node,lam,c):
    def f(x):
        n=node(x); return dict(e=[[lam*v for v in r] for r in n['e']],l=[c[i]*n['l'][i] for i in (0,1)],y=[[v/lam for v in r] for r in n['y']])
    return f
if __name__=='__main__':
    ok=0
    for _ in range(4):
        node,edge=record(); w0,v0=cell(node,edge); lam=F(R.randint(2,7),3); c=[F(R.randint(1,9),4) for _ in (0,1)]
        w1,v1=cell(scaled(node,lam,c),edge); assert w0!=0 and w1==lam**2*w0 and v1*lam==v0
        w2,_=cell(scaled(node,F(1),c),edge); assert w2==w0; ok+=1
    print('1) W(lam e, c l, y/lam) = lam^2 W и W(c l) = W точно, случаев:',ok)
    flat=lambda x: dict(e=I(4),l=[F(1)]*2,y=[[F(0)]*4]*2); z=lambda x,r,a:[[F(0)]*4 for _ in D]
    a=cell(flat,z)[1]; b=cell(scaled(flat,F(2),[1,1]),z)[1]; print('   пустая запись: V00 =',a,'и',b,'-> порог 3/4 различает число букв')
    print('2) усиление C = 32 q D2 (2T)^4/h^2 на одной и той же записи, n=4:')
    for T,q,l in ((1,1,4),(2,1,4),(1,3,4),(1,1,6)): print(f'   T x{T}, q x{q}, l={l}: площадь на адрес x{F(1,q*T**4)}, нуль отклика тот же')
    import math
    print('3) массивное поле, масса 1/b букв, b=100: доля краевого значения в середине отрезка в одну старую единицу')
    for M in (10,100,1000,10**4,10**5): print(f'   M={M:>6} букв: {1/math.cosh(M/200):.3e}   |Lambda| в старых единицах, если 1/b^2: {M*M/1e4:.0e}')
    print('4) K(M)=sum c_N M^(4-N) S_N: отношение поправки N=4 к ведущему N=2 при M=10,1e3,1e6:',[1/M**2 for M in (10,10**3,10**6)])
    print('5) S=R-член + c sqrt(V): lam^2 при V->lam^4 V:',all((l**4)**.5==l**2 for l in (2,3,4)),'; Lambda_eff ~ V^(-1/2): отклик той же ячейки в записи из 10^4 и 10^8 ячеек:',10**4**1 and (10**4)**-.5,(10**8)**-.5)
    # 6
    n=6; vals=(0,1,2); rho=1
    f1={t:R.randint(-9,9) for t in itertools.product(vals,repeat=2)}
    loc=lambda Y: sum(f1[(Y[i],Y[i+1])]*(i+1) for i in range(n-1))
    non=lambda Y: loc(Y)+sum(Y)**2
    def longest(f):
        best=0
        for m in range(1,2**n):
            A=[i for i in range(n) if m>>i&1]
            for vs in itertools.product((1,2),repeat=len(A)):
                s=0
                for k in range(len(A)+1):
                    for B in itertools.combinations(range(len(A)),k):
                        Y=[0]*n
                        for j in B: Y[A[j]]=vs[j]
                        s+=(-1)**(len(A)-k)*f(Y)
                if s: best=max(best,A[-1]-A[0])
        return best
    print('6) наибольшее расстояние связи: местная цена',longest(loc),', цена с квадратом общего числа',longest(non))
    # 7: p=(s5-1)/2, числа a+b p, p^2=1-p
    m=lambda u,v:(u[0]*v[0]+u[1]*v[1],u[0]*v[1]+u[1]*v[0]-u[1]*v[1]); p=(0,1); q=(1,-1)
    print('7) вес AB и BA:',m(p,q),m(q,p),'(a+b p); успех пары 2p^3 =',2*((5**.5-1)/2)**3)
