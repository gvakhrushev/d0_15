"""Independent finite arithmetic for LOCAL_RU.md (the standard library)."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations,product
from math import comb
from probe import clock, pairs

zero=(0,0,0,0)
coords=[(a,r,t) for a in (0,15) for r,t in combinations(range(4),2)]


def add(x,y):
    return tuple(a+b for a,b in zip(x,y))


def move(x,j,s):
    return x[:j]+(x[j]+s,)+x[j+1:]


def forward(k,r,t):
    # Superpose the literal four-start responses to a unit edge.
    out={}
    for z,v in k.items():
        for a,b in product((-1,1),(0,1)):
            x = move(move(z,r,-a),t,b)
            out[x] = out.get(x,0)+a*v
    return {x:v for x,v in out.items() if v}


def solve(target,r,t):
    # Solve on a window only. No assertion of global invertibility.
    k={}
    for x,v in sorted(target.items()):
        xp,xm = move(x,r,1),move(x,r,-1)
        assert xp not in k
        k[xp] = v-k.get(move(xp,t,-1),0)+k.get(xm,0)+k.get(move(xm,t,-1),0)
    out=forward(k,r,t)
    assert all(out.get(x,0)==v for x,v in target.items())
    assert sum(out.values())==0
    return k,out


def triangle():
    stencil=[zero,(1,0,0,0),(0,0,1,1),(-2,1,0,0),(1,0,0,-3)]
    hood={tuple(a-b for a,b in zip(x,y)) for x,y in product(stencil,repeat=2)}
    checks,height = 0,0
    for idx,(_,r,t) in enumerate(coords):
        impulses = forward({zero:1},r,t)
        where = {add(x,h) for x,h in product(impulses,hood)}
        for j,(_,s,u) in enumerate(coords):
            target={x:((idx+1)*5+(j+3)*7+sum(a*b for a,b in zip(x,(3,5,7,11))))%31-15
                    for x in where}
            k,out=solve(target,s,u)
            assert any(target.get(x,0)!=out.get(x,0) for x in out) or sum(target.values())==0
            # Supports and the measured window lie inside a single period.
            period=1+2*max(abs(z) for x in set(k)|set(out)|where for z in x)
            wrap=lambda x: tuple(z%period for z in x)
            wrapped={wrap(x):v for x,v in out.items()}
            assert len(wrapped)==len(out)
            assert all(wrapped.get(wrap(x),0)==val for x,val in target.items())
            height=max(height,max(map(abs,k.values())))
            checks+=len(target)
    print('12 impulses x 12 independently prescribed channels, reconstructed entries',
          checks,'largest integer edge magnitude',height)


def fifth(field,x):
    return sum((-1)**(5-i)*comb(5,i)*field.get(move(x,3,i),0) for i in range(6))


def test_clamp(a,b,local):
    # Piecewise-linear, nonnegative and symmetric. Always zero on the
    # bounded integer differences available from the narrower tests.
    d=abs(a-b)
    w=max(abs(a),abs(b))
    return max(0,min(d,w-1024*d,w-local))


def negative():
    # T(y)=sum of the local correction for two impulses at the same origin.
    first=forward({zero:1},0,1)
    second=forward({zero:1},0,2)
    points={move(x,3,-k) for x in set(first)|set(second) for k in range(6)}

    def total(both,a):
        X=first
        Y={x:a*v for x,v in second.items()} if both else {}
        return sum(test_clamp(fifth(X,x),fifth(Y,x),
                              max(abs(X.get(x,0)),abs(Y.get(x,0)))) for x in points)
    a=1+Q(1,2048)
    assert total(True,1)==0 and total(False,a)==0
    assert total(True,a)==Q(62,2048)
    assert test_clamp(1,1+Q(1,2048),0)>0
    print('two-impulse test: unit frame',total(True,1),
          'shifted frame',total(True,a),'after one correction',total(False,a))
    # A density can be nonlinear even with exactly additive total differences.
    vals=[2,-7,8,1,-1,5,0]
    old=sum(abs(a-b)-abs(b-c) for a,b,c in zip(vals,vals[1:],vals[2:]))
    vals[3] += 13
    new=sum(abs(a-b)-abs(b-c) for a,b,c in zip(vals,vals[1:],vals[2:]))
    assert old==new
    print('nonlinear boundary density: before/after',old,new)


def clock_clamp(n,m,T,loops,cell):
    # Include every incident plaquette, even if the linear response vanishes.
    starts={move(move(zero,t,b),r,a)
            for t in (1,2) for r in range(4) if r!=t
            for b in (0,1) for a in (-1,0,1)}
    points={move(x,3,-k) for x in starts for k in range(6)}

    def total(both,frame):
        @lru_cache(None)
        def read(x):
            raw=[0]*74
            for i in (0,5,10,15,64,65):
                raw[i]=m
            raw[5]=int(m*frame)
            assert raw[5]==m*frame
            for b,t in enumerate((1,2)):
                if (both or b==0) and x==move(zero,t,1):
                    raw[16+24*b+6*t+pairs.index((0,t))]=-1
            return tuple(raw)

        X,Y,local={},{},{}
        normal=0
        for x in starts:
            val=[0]*12
            for word in loops(tuple(2*u for u in x)):
                j=pairs.index(tuple(sorted((word[1],word[3]))))
                for b in (0,1):
                    val[6*b+j]+=cell(word,b,read)
            v=[Q(a,4*m**2*T) for a in val]
            X[x],Y[x]=v[0],v[7]
            local[x]=max(map(abs,v))
            normal+=sum(v)
        correction=sum(test_clamp(fifth(X,x),fifth(Y,x),local.get(x,0))
                       for x in points)
        return normal,correction

    a=1+Q(1,2048)
    ordinary,before=total(True,a)
    change,after=total(False,a)
    _,flat=total(True,1)
    assert flat==after==0
    # Sign of the actual price D is the opposite of the local sum.
    price=(ordinary+before-change-after)/8
    assert abs(before-Q(31,1024)) < Q(10,m)
    assert abs(price-Q(31,8192)) < Q(10,m)
    print('clock n=%d, sum H/b %.12g, h^2 times raw price response %.12g' %
          (n,float(before),float(price)))


if __name__=='__main__':
    triangle()
    negative()
    for n in (16,64,256):
        clock(n,(),experiment=clock_clamp)
