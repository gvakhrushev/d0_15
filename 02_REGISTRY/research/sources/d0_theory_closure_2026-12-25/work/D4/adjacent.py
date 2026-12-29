"""D4. Nine reciprocal words and the mean displacement of the original 48 walks."""
from functools import lru_cache
from fractions import Fraction as F
from itertools import product, permutations, combinations
from math import isqrt
import sympy as sp
import numpy as np
from mass_rows import ORIGIN, ETA, PAIRS, shift, cayley, det_adj
from mass_trap import coordinates

# In code only, signed axes run from +/-1 to +/-4.
outer = [1,2,3]
nine = [(-i,c) for i in outer for c in (-4,4)] + [(1,2),(2,3),(3,1)]
words = [(s*i,t*j) for i,j in permutations(range(1,5),2) for s,t in product((-1,1),repeat=2)]


def inverse(w):
    return -w[1],-w[0]


def graph():
    edges = {(-u,v) for u,v in nine}
    vertices = set(range(1,5)) | set(range(-4,0))
    assert len(nine)==len({min(w,inverse(w)) for w in nine})==9
    for p in vertices:
        reached = {p}
        for _ in range(8):
            for u,v in edges:
                if reached & {u,v}:
                    reached |= {u,v}
        assert reached==vertices
    available=set(nine)|set(map(inverse,nine))
    # Seed. alpha=(4,1), beta=(1,4). Mixed products for the even and
    # odd diagonals have just two missing word/location pairs up to reversal.
    alpha,beta=(4,1),(1,4)
    assert alpha in available and beta not in available
    used={((), w) for w in (alpha,beta,inverse(alpha),inverse(beta))}
    for a,b in (alpha,inverse(alpha)):
        used.add(((a,), (b,-a)))
    missing={(p,min(w,inverse(w))) for p,w in used if w not in available}
    print('graph reached',len(vertices),'seed extra pairs',sorted(missing))
    assert missing=={((),(-4,-1)), ((4,),(1,-4))}


def phase_row(w, ph, prime):
    u,v=w
    def z(j):
        return ph[j-1] if j>0 else pow(ph[-j-1],-1,prime)
    if z(u)*z(v)%prime==1:
        return [0]*4
    row=[0]*4
    for a in (u,v):
        row[abs(a)-1] = (1 if a>0 else -z(a)) * (1 if a==u else z(u)) % prime
    return row


def rank(A,p):
    base={}
    for r in A:
        for i in range(4):
            if not r[i]:
                continue
            if i not in base:
                base[i]=[(x*pow(r[i],-1,p))%p for x in r]
                break
            r=[(x-r[i]*y)%p for x,y in zip(r,base[i])]
    return len(base)


def phases():
    # All residues are literal field elements. Generic nonzero pivots
    # here do not substitute for the proof over the complex torus.
    for order in (3,4,5,7,8,9):
        p = next(q for q in range(17,300) if sp.isprime(q) and (q-1)%order==0)
        root=pow(int(sp.primitive_root(p)),(p-1)//order,p)
        vals=[pow(root,j,p) for j in range(order)]
        assert len(set(vals))==order
        checked=bad=0
        losses=set()
        for ph in product(vals,repeat=4):
            if ph==(1,)*4:continue
            A=[phase_row(w,ph,p) for w in nine]
            if p-1 in ph:
                bad+=int(rank(A,p)<4)
                continue
            assert rank(A,p)==4
            checked+=1
            if order==3:
                for i in range(9):
                    if rank(A[:i]+A[i+1:],p)<4:
                        losses.add(i)
        if order==3:assert len(losses)==9
        print('order',order,'checked',checked,'rank losses with pi',bad,'deleted rows',len(losses))
    # Eight rows would need a balanced split between the two signs of
    # each unordered pair, and every unordered pair must occur.
    signs=list(product((-1,1),repeat=4))
    rows=list(combinations(range(4),2))
    walsh=sp.Matrix([[u[i]*u[j] for i,j in rows] for u in signs])
    assert walsh.T*walsh==16*sp.eye(6) and walsh.T*sp.ones(16,1)==sp.zeros(6,1)
    print('minimum for direct phase recovery > 8: six orthogonal sign characters')


def center_symbol():
    z = sp.symbols('z0:4',nonzero=True)
    x = sp.Matrix(sp.symbols('x0:4'))
    def phase(i):
        return z[i-1] if i>0 else 1/z[-i-1]
    # Differentiate both affine edges with no angular variation.
    raw=0
    for u,v in words:
        for a,t in ((u,1),(v,phase(u))):
            raw+=t*(1+phase(a))*(1 if a>0 else -1)*x[abs(a)-1]/2
    C=[(2+q+1/q)/4 for q in z]
    s=[(q-1/q)/(2*sp.I) for q in z]
    w=[(sum(C)-a)/3 for a in C]
    assert sp.expand(raw-12*sp.I*sum(a*b*c for a,b,c in zip(w,s,x)))==0
    print('48 ordered words, four free phases: center symbol exact')


def mass_center(n):
    M=n**6
    node,ang=coordinates(n)
    @lru_cache(None)
    def L(x):
        e,u,_ = node(x,0)
        return (u*e)
    @lru_cache(None)
    def edge(x,i):
        s,r = (1 if i>0 else -1),abs(i)-1
        y=shift(x,r,s)
        K=np.zeros((4,4),dtype=object)
        for (a,b),v in zip(PAIRS,ang(x if s==1 else y,0,r)):
            K[a,b],K[b,a]=s*v,-s*v*ETA[a]*ETA[b]
        R,d=cayley(K,M)
        return y,R,d
    @lru_cache(None)
    def center(x):
        den,adj=det_adj(L(x))
        ans=[F(0)]*4
        for i,j in words:
            y,R,d=edge(x,i)
            z,S,l=edge(y,j)
            a,b=abs(i)-1,abs(j)-1
            v=((1 if i>0 else -1)*l*(d*L(x)[:,a]+R@L(y)[:,a])
                +(1 if j>0 else -1)*R@(l*L(y)[:,b]+S@L(z)[:,b]))
            for t,num in enumerate(adj@v):
                ans[t]+=F(num,24*den*d*l)
        return ans
    m=center(ORIGIN)
    d=[-8*v for v in m]
    for a,b in product(range(4),(1,-1)):
        d=[p+q for p,q in zip(d,center(shift(ORIGIN,a,b)))]
    ratio=max(map(abs,d))*n*isqrt(n)
    assert ratio<1 and n*max(map(abs,m))>F(1,32)
    if n==1024:
        assert max(map(abs,m))*n*isqrt(n)>1
    print('trapped',n,'center/h %.6g'%float(n*max(map(abs,m))),
          'difference/h^1.5 %.6g'%float(ratio))


def wrong_branch(n,H):
    # D8/BRANCH, p=sum(k) mod 3. The second example c1=1/(1+x1),
    # c2=c3=1, H=1 gives X1=log(1+x1) and u=3 X1/2.
    @lru_cache(None)
    def node(x):
        a=F(1)+F(sum(x[1:]) if H else x[1],n)
        return (a**-2,a,a,a) if H else (a**-2, F(1), a, a)
    def step(x,i):
        s=1 if i>0 else -1
        r=abs(i)-1
        y=shift(x,r,s)
        q=(sum(x)-(s<0))%3
        rot=[1 if r or j in (0,q+1) else -1 for j in range(4)]
        return y,[p*b/a for p,b,a in zip(rot,node(y),node(x))]
    def center(x):
        t=[F(0)]*4
        for i,j in words:
            y,B=step(x,i)
            z,D=step(y,j)
            a,b=abs(i)-1,abs(j)-1
            t[a]+=(1 if i>0 else -1)*(1+B[a])/24
            t[b]+=(1 if j>0 else -1)*B[b]*(1+D[b])/24
        return t
    m=center(ORIGIN)
    d=[-8*v for v in m]
    for a,b in product(range(4),(1,-1)):
        d=[p+q for p,q in zip(d,center(shift(ORIGIN,a,b)))]
    if H:
        assert F(13,10)<n*max(map(abs,d))<F(14,10)
    else:
        assert not any(m+d)
    worst=0
    for i,j in nine:
        def path(x,y):
            p,u=step(ORIGIN,x)
            _,v=step(p,y)
            return [a*b for a,b in zip(u,v)]
        worst=max(worst,max(abs(a+b-2) for a,b in zip(path(i,j),path(-j,-i))))
    assert worst>3
    print('wrong branch H variable',H,'max center change/h %.6g'%float(n*max(map(abs,d))),
          'max nine %.6g'%float(worst))


if __name__=='__main__':
    graph()
    phases()
    center_symbol()
    for n in (64,256,1024):
        mass_center(n)
    wrong_branch(256,True)
    wrong_branch(256,False)
    print('D4 adjacent checks OK')
