"""Independent D3 controls: thresholds, a curvature jump, the common gain, basis extensions."""
from fractions import Fraction as F
from itertools import permutations, product, combinations
from math import gcd


def common(m):
    # Adjacent chambers of the threshold integral vs direct additive reconstruction.
    count = 0
    for table in range(1<<(1<<m)):
        v = [(table>>s)&1 for s in range(1<<m)]
        d = [v[1<<i]-v[0] for i in range(m)]
        good = all(v[s]==v[0]+sum(d[i] for i in range(m) if s&(1<<i)) for s in range(1<<m))
        def coeff(p):
            S = 0
            w = [0]*m
            for i in p:
                w[i] = v[S|(1<<i)]-v[S]
                S |= 1<<i
            return tuple(w)
        affine = all(coeff(p)==tuple(d) for p in permutations(range(m)))
        assert good==affine
        count += good
    assert count == 2+2*m
    return count


def sine(k):
    return 4*k/(4+k*k)


def cosine(k):
    return (4-k*k)/(4+k*k)


def diff_sine(k1,k0):
    return sine(k1)*cosine(k0)-cosine(k1)*sine(k0)


def jump(h):
    # Only one edge is changed in the entire column.
    a = 4*h*h
    def price(dk):
        def k(i,j):
            return dk if (i,j)==(0,0) else a*abs(i)
        def cell(i,j):
            return -sum(diff_sine(k(x+1,y), k(x,y))
                        for x in (i-1,i) for y in (j-1,j))/8
        return sum(cell(i,j)**2 for i in (-1,0,1) for j in (0,1))
    d = h**6
    x = price(F(0))
    assert isinstance(x,F)
    pos,neg = [(price(v)-x)/(v*h*h) for v in (d,-d)]
    deriv = -(sine(a)+diff_sine(2*a,a))*cosine(a)/(4*h*h)
    assert pos < -1 and neg < -1 and deriv < -1
    return tuple(float(z) for z in (deriv,pos,neg))


def schedule():
    total=0
    for n in range(1,9):
        # All subsets of a common prefix. Outside this prefix output is late.
        rows = list(product((0,1),repeat=n))
        for a,b in product(range(n+1),repeat=2):
            for g in range(n+1):
                cut=n-g
                X={u[:cut] for u in rows if sum(u)==a}
                Y={u[:cut] for u in rows if sum(u)==b}
                assert bool(X&Y)==(abs(a-b)<=g)
                total+=1
    for n in (16,64,256):
        M=n**6
        T=n**12*int(n**0.5)
        N=(n//16)**4
        seats=192*3*(16*T)**3*N
        gain=F(32*(2*T)**4,n**8)
        assert F(16*seats,1)/gain==F(73728*N*n**8,T)==F(9,8*int(n**0.5))
        assert F(16*seats,1)/gain==F(16*seats,1)/(32*(2*T)**4*F(1,n**2*M))
    return total


def basis():
    E=[tuple(int(i==j) for j in range(4)) for i in range(4)]
    def add(*v):
        return tuple(map(sum,zip(*v)))
    def index(u,v):
        return gcd(*(u[i]*v[j]-u[j]*v[i] for i,j in combinations(range(4),2)))
    a,b,c,d=E
    assert index(a,add(a,b,b))==2
    for t in E:
        if t==b:
            u,v=b,a
        else:
            u,v=a,b
        tails=[add(u,v),add(u,v,u),add(u,v,c),add(u,v,d),add(u,v,v,c)]
        assert all(index(t,x)==1 for x in tails)
    return "bad index 2, corrected indices all 1"


def main():
    print("Boolean tables without a kink",*[common(m) for m in range(1,5)])
    for j in (2,3,4,5,6):
        print("h = 2^(-%s), ratio to fixed tolerance (derivative,+,-)"%j,
              "%.9f %.9f %.9f"%jump(F(1,2**j)))
    print("matching tests",schedule())
    print("basis completion",basis())
    for n in (16,64,256):
        h = F(1,n)
        a = lambda k: 1+(k*h)**2
        new = h*(a(0)+a(2))
        old = h*(a(0)/2+a(1)+a(2)/2)
        assert new-old==h**3
        print("n",n,"change of the retained translation in units of h^3",(new-old)/h**3)
    print("D3 direct checks OK")


if __name__=="__main__":
    main()
