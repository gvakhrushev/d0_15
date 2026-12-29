"""D4. Joint Taylor expansion in time and areal radius in the transition shell.
Enclose the arithmetic of the *truncated polynomials*. The spacetime limit uses
the differentiability proof in MASS_RU.md, not a numerical error assumption.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import isqrt, factorial
import numpy as np
from mass_data import mass
from mass_rows import PAIRS, all_tests

ONE = 1 << 384
DEG = 9
R = F(7,8)


class Interval:
    __slots__ = ('lo','hi')

    def __init__(self, lo, hi):
        assert lo <= hi
        self.lo, self.hi = lo, hi

    def __add__(self, v):
        if isinstance(v, Jet):
            return NotImplemented
        v = num(v)
        return Interval(self.lo+v.lo,self.hi+v.hi)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.hi,-self.lo)

    def __sub__(self, v):
        return self+(-v)

    def __rsub__(self, v):
        return v+(-self)

    def __mul__(self, v):
        if isinstance(v, Jet):
            return NotImplemented
        v = num(v)
        a,b,c,d = self.lo,self.hi,v.lo,v.hi
        p = (a*c,a*d,b*c,b*d)
        return Interval(min(p)//ONE,-((-max(p))//ONE))

    __rmul__ = __mul__

    def inv(self):
        assert self.lo*self.hi>0
        return Interval((ONE*ONE)//self.hi,-((-ONE*ONE)//self.lo))

    def sqrt(self):
        return Interval(isqrt(ONE*self.lo),isqrt(ONE*self.hi)+1)

    def round(self, scale):
        a,b = [(x*scale+ONE//2)//ONE for x in (self.lo,self.hi)]
        assert a == b, (a,b)
        return a


@lru_cache(None)
def rational(v):
    return Interval(v.numerator*ONE//v.denominator, -((-v.numerator*ONE)//v.denominator))


def num(v):
    if isinstance(v,Interval):
        return v
    return rational(F(v))


class Jet:
    def __init__(self, arg):
        self.a = arg if isinstance(arg,dict) else {(0,0):num(arg)}

    def __add__(self, other):
        a = dict(self.a)
        for key, v in jet(other).a.items():
            a[key] = a.get(key,0)+v
        return Jet(a)

    __radd__ = __add__

    def __mul__(self, other):
        b, c = jet(other).a, {}
        for (i,j), x in self.a.items():
            for (u,v), y in b.items():
                if i+j+u+v <= DEG:
                    k = i+u,j+v
                    c[k] = c.get(k,0)+x*y
        return Jet(c)

    __rmul__ = __mul__

    def __neg__(self):
        return Jet({k:-v for k,v in self.a.items()})

    def __sub__(self, v):
        return self+(-v)

    def __rsub__(self, v):
        return v+(-self)

    def __pow__(self, n):
        assert n >= 0
        b, result = self, Jet(1)
        while n:
            if n%2:
                result = result*b
            n //= 2
            if n:
                b = b*b
        return result

    def integrate(self, axis):
        return Jet({(i+1-axis,j+axis):v*F(1,1+(i,j)[axis])
                    for (i,j),v in self.a.items() if i+j < DEG})

    def dr(self):
        return Jet({(i,j-1):v*j for (i,j),v in self.a.items() if j})

    def series(self, coeff):
        # Positive degree part only. Constant contributes via coeff[0].
        u = Jet({k:v for k,v in self.a.items() if k!=(0,0)})
        p = Jet(0)
        for c in reversed(coeff):
            p = c+p*u
        return p

    def inv(self):
        c = self.a[(0,0)].inv()
        return (self*c).series([(-1)**i for i in range(DEG+1)])*c

    def exp_zero(self):
        assert (0,0) not in self.a
        return self.series([F(1,factorial(i)) for i in range(DEG+1)])

    def root(self):
        c = self.a[(0,0)]
        cf = [F(1)]
        for j in range(1,DEG+1):
            cf.append(cf[-1]*(F(3,2)-j)/j)
        return (self*c.inv()).series(cf)*c.sqrt()

    def at(self, t, x):
        vt, vx = [num(1)],[num(1)]
        for i in range(DEG):
            vt.append(vt[-1]*t)
            vx.append(vx[-1]*x)
        return sum((v*vt[i]*vx[j] for (i,j),v in self.a.items()),num(0))

    def zero_to(self, n):
        for (i,j),v in self.a.items():
            if i+j <= n:
                assert v.lo<=0<=v.hi and v.hi-v.lo < (ONE >> 170), (i,j)


def jet(v):
    return v if isinstance(v,Jet) else Jet(v)


def dot(x,y):
    return sum(a*b for a,b in zip(x,y))


@lru_cache(None)
def initial():
    r = Jet({(0,0):num(R),(0,1):num(1)})
    ri = r.inv()
    pi = [(1-(2*r-1)**14)**k*F(1,2) for k in (14,15)]
    m = mass(R)+(F(3,4)*r*r*dot(pi,pi)).integrate(1)
    A0 = 1-2*m*ri
    a = num(1-2*mass(R)/R)
    # P = sqrt(a)*p, S = sqrt(a)*s, a=A(0,R).
    P0 = [f*A0.root().inv()*a.sqrt() for f in pi]
    A, P, S = A0,P0,[Jet(0),Jet(0)]
    for step in range(DEG+1):
        B = ((A.inv()-1)*ri).integrate(1).exp_zero()
        A_t = -3*r*A*B*dot(P,S)*a.inv()
        if step == DEG:
            break
        A, P, S = (A0+A_t.integrate(0),
                   [f+((B*g).dr()+2*ri*B*g).integrate(0) for f,g in zip(P0,S)],
                   [(B*f).dr().integrate(0) for f in P])
    (A.dr()-(1-A)*ri+F(3,2)*r*A*(dot(P,P)+dot(S,S))*a.inv()).zero_to(DEG-1)
    (B.dr()-B*(A.inv()-1)*ri).zero_to(DEG-1)
    Phi = [(B*f).integrate(0)*a.sqrt().inv() for f in P]
    for z,v in zip(Phi,S):
        (z.dr()*a.sqrt()-v).zero_to(DEG-1)
    Aroot, inva = A.root(), a.sqrt().inv()
    L = Aroot.inv()
    return (L,B*L,[v.exp_zero() for v in Phi],
            [Aroot*f*inva for f in P], [Aroot*f*inva for f in S],
            B.dr()-B*A.dr()*A.inv()*F(1,2), -A_t*A.inv()*B.inv()*F(1,2),
            (Aroot-1)*ri,[B*f*inva for f in S])


def letters(n):
    M = n**6
    L, lapse, ell, p, s, grav0, grav1, spin, dl = initial()

    @lru_cache(None)
    def coordinates(node, d=-1):
        x = [num(F(2*u+int(i==d),2*n)) for i,u in enumerate(node)]
        z = x[1:]
        z[0] = z[0]+R
        r = dot(z,z).sqrt()
        return [v*r.inv() for v in z], (x[0],r-R)

    @lru_cache(None)
    def vertex(x,a):
        v, point = coordinates(x)
        radial, N = L.at(*point), lapse.at(*point)
        e = np.zeros((4,4),dtype=object)
        e[0,0] = N.round(M)
        for i,j in product(range(3), repeat=2):
            e[1+i,1+j] = (int(i==j)+(radial-1)*v[i]*v[j]).round(M)
        w, z = p[a].at(*point),s[a].at(*point)
        y = np.array([t.round(4*M) for t in (w,*[-z*u for u in v])],dtype=object)
        return e, ell[a].at(*point).round(M), y

    @lru_cache(None)
    def angular(x,a,d):
        v, point = coordinates(x,d)
        if d == 0:
            c = grav0.at(*point)+dl[a].at(*point)
            boost = [c*u for u in v]
            spin_factor = num(0)
        else:
            c = p[a].at(*point)
            b = grav1.at(*point)+c*(L.at(*point)-1)
            boost = [c*int(j==d)+b*v[d-1]*u for j,u in enumerate(v,1)]
            spin_factor = spin.at(*point)+s[a].at(*point)
        result = []
        for i,j in PAIRS:
            value = (boost[j-1] if i==0 else
                     spin_factor*(int(d==i)*v[j-1]-int(d==j)*v[i-1]))
            result.append(value.round(M//n))
        return result

    return vertex, angular


if __name__ == '__main__':
    initial()
    print('shell: radial constraints and scalar integrability to degree', DEG-1, 'OK')
    for steps in (64,256,1024,4096,16384,65536):
        threshold,worst,failures,values = all_tests(steps,'shell',letters(steps))
        print('shell', steps, 'threshold', threshold, 'max e ell K y',
              *['%.6g'%float(x) for x in worst.values()],
              'rejected', len(failures), 'of', len(values), flush=True)
        assert all(kind=='K' for kind,i,s in failures)
        assert (not failures) if steps>=16384 else failures
    print('D4 mass transition layer OK')
