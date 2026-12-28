"""D3. Old y verdicts for signed input increments on old paths."""
from fractions import Fraction as F
from itertools import product
from math import isqrt
import sympy as sp

R=range(4)
I=sp.eye(4)
P=tuple(range(1,5))+tuple(range(-4,0))
pairs=[(i,j) for i,j in product(P,P) if abs(i)!=abs(j)]
words=[()]+[(i,) for i in P]+pairs
unit=[I[:,j] for j in R]
def disp(w):
    return sum(((1 if i>0 else -1)*unit[abs(i)-1] for i in w),sp.zeros(4,1))


def moments():
    cols=[]
    pos={}
    for w,k in product(words,R):
        p,u=disp(w),unit[k]
        S=p*u.T+u*p.T
        col=[*u]+[S[i,i]/2 for i in R]+[S[i,j] for i in R for j in range(i+1,4)]
        pos[w,k]=len(cols)
        cols.append(col)
    H=sp.Matrix(cols).T
    assert H.shape==(14,228) and H.rank()==14
    # Independent relations with unit pivots. In the last six relations,
    # eliminate one orientation on the positive axes.
    pivots=set()
    def check(v):
        first=pos[v[0][0],v[0][1]]
        assert first not in pivots and v[0][2]==1
        assert not (pivots & {pos[w,k] for w,k,_ in v[1:]})
        pivots.add(first)
        a=sum((s*H[:,pos[w,k]] for w,k,s in v),sp.zeros(14,1))
        assert a.is_zero_matrix
    for (i,j),k in product(pairs,R):
        check([((i,j),k,1),((i,),k,-1),((j,),k,-1),((),k,1)])
    for i,k in product(range(1,5),R):
        check([((-i,),k,1),((i,),k,1),((),k,-2)])
    for i in R:
        for j in range(i+1,4):
            check([((i+1,),j,1),((),j,-1),((j+1,),i,-1),((),i,1)])
    assert len(pivots)==214
    keep=[i for i in range(H.cols) if i not in pivots]
    assert abs(H[:,keep].det())==1
    for (u,v),k in product(pairs,R):
        assert H[:,pos[(u,v),k]]+H[:,pos[(-v,-u),k]]==2*H[:,pos[(),k]]
    print('14 independent readings / 228 inputs; 192+16+6 integral relations; remaining minor unit')
    print('96 distinct opposite-word trials per meter kill all moments')


def radial():
    x=sp.Matrix(sp.symbols('x0:4'))
    d=sp.Matrix(sp.symbols('d0:4'))
    v=sp.Matrix(sp.symbols('v0:4'))
    h=sp.Symbol('h')
    def E(y):
        return (1+y.dot(y))*I+2*y*y.T
    S=(d*v.T+v*d.T)/2
    y=(E(x+h*d)-E(x))*v
    ans=2*h*(S.trace()*I+2*S)*x+h*h*(d.dot(d)*I+2*d*d.T)*v
    assert (y-ans).applyfunc(sp.expand).is_zero_matrix
    for i in R:
        B=6*unit[i]*unit[i].T-I
        A=B.trace()*I+2*B
        assert all((A*unit[j]).is_zero_matrix==(j!=i) for j in R)
    print('flat cubic exact through degree two; each reference site needed for the full quotient')


def nearest(x):
    y=F(x)
    return (2*y.numerator+y.denominator)//(2*y.denominator)


def walk_numerator(r,t,a,c,o):
    # Units of u/(2 n). Traverse both endpoints, including untouched corners.
    position = [0]*4
    edges = [(r,a),(t,c),(r,-a),(t,-c)]
    if o<0:
        edges=[(i,-d) for i,d in reversed(edges)]
    factor=0
    def offset(col):
        if sum(map(abs,position))!=1:
            return 0
        if col==1:
            return position[0]
        if col==3:
            return position[2]
        return 0
    for i,d in edges:
        factor+=d*offset(i)
        position[i]+=d
        factor+=d*offset(i)
    assert position==[0]*4
    return factor


def walks():
    for r,t in ((0,1),(0,2),(0,3),(1,2),(1,3),(2,3)):
        for a,c,o in product((-1,1),repeat=3):
            got=walk_numerator(r,t,a,c,o)
            assert got==(o*a*c if (r,t) in ((0,1),(2,3)) else 0)
    print("48 paths from the four actual neighbours, one changed endpoint, 1/(8h)")


def joint(n,x,k=5):
    # Use one isolated receiving star. Both changes r->t are disjoint
    # in the plane labels; their signed contributions add at the center.
    M,T=n**6,n**12*isqrt(n)
    assert isqrt(n)**2==n and not n%16
    q=[nearest(F(t)*M/2**k) for t in x]
    assert max(map(abs,q))<=M//8
    verdict=[]
    cap=16*192*3*(16*T)**3*(n//16)**4
    for l,b in product(R,(-1,1)):
        change=0
        for (r,t),a,c,o in product(((0,1),(2,3)),(1,-1),(1,-1),(1,-1)):
            # The center is I. Its cofactor is I. Before the change
            # all off-diagonal readings in these positions vanish.
            factor=walk_numerator(r,t,a,c,o)
            def add(i,j):
                return nearest(F(b*factor*q[i]*int(l==j)*T,2*n*M*M))
            change+=a*c*o*(add(r,t)-add(t,r))
        dk=16*T**3*change
        slope=F(b*n*n*M*change,32*T)
        expected=x[l^1]*F((1 if l%2 else -1)*n,8*2**k)
        assert abs(slope-expected)<=F(n,4*M)+F(n*n*M,T)
        assert (abs(dk)<=cap)==(abs(slope)<=F(9,8*isqrt(n)))
        verdict.append(abs(dk)<=cap)
    return all(verdict),verdict.count(False)


def verify_bit():
    # Include negative signs, asymmetrical ties, and two opposite words
    # on the angularly wrong smooth D8 data.
    for n in (64,256,1024,4096):
        for i in R:
            for s in (1,-1):
                c=F(288,n*isqrt(n))
                assert joint(n,list(unit[i]*(c-s*F(2,n**3))),5)[0]==(s==1)
                tie=[0]*4
                tie[i]=F(s*32*isqrt(n),n**6)
                u=nearest(tie[i]*n**6/32)
                assert F(u*n**12*isqrt(n),2*n**13)==F(s,2)
                assert joint(n,tie)[0]
                between=F(s*216,n*isqrt(n))
                assert joint(n,list(unit[i]*between))[0]
                assert n*abs(between)/128>F(9,8*isqrt(n))
        # On the flat cubic at x=0 the pair with d=(1,1,0,0)
        # has exact sum S=2*(|d|^2 I + 2 dd^t)/n^2.
        d=disp((1,2))
        g=(2*d.dot(d)*I+4*d*d.T)*unit[0]/n**2
        assert joint(n,list(g))==(True,0)
        # Phase zero in the static D8 branch, direction 0 then 1.
        # Temporal signs at p=0 and p=-2 fix axes 1 and 2, respectively.
        # Axis 3 changes sign in both, ratios (1+1/n) and (1-1/n).
        q=-F(n+1,n)-F(n-1,n)-2
        assert q==-4 and joint(n,[0,0,0,q])==(False,2)
        # Aliasing example after a reversible shear has M-I=O(h^2).
        assert joint(n,[F(2,n*n),0,F(-1,n*n),0])==(True,0)
        print('n',n,'both sides of 4 thresholds; cubic yes, D8 no, sign-changing O(h^2) yes')


if __name__=='__main__':
    moments()
    radial()
    walks()
    verify_bit()
    print('D3 pulses OK')
