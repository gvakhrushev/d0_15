"""D4. Both finite changes of every letter at an interior node.
Uses object arrays of Python integers. Angles on edges start at the node.
An ordered loop with start x carries su (adj(e)_r V_t - adj(e)_t V_r).
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import gcd, isqrt
import numpy as np
from mass_data import mass, rounded, sqrt_round

D = range(4)
PAIRS = list(combinations(D, 2))
ORIGIN = (0,)*4
ETA = (1,-1,-1,-1)
UNIT = np.eye(4, dtype=object)


def det_adj(x):
    # Newton identities. Returns the determinant and adjugate of a 4x4 matrix.
    b = UNIT
    for i in (1, 2, 3, 4):
        v = x@b
        c, rem = divmod(sum(v.diagonal()), i)
        assert rem == 0
        if i == 4:
            return c, b
        b = c*UNIT-v


def reduce_pair(a, d):
    assert d > 0
    g = gcd(d, *a.flat)
    return a//g, d//g


def cayley(k, M):
    d, b = det_adj((2*M)*UNIT-k)
    return reduce_pair(b@((2*M)*UNIT+k), d)


def shift(x, r, s):
    z = list(x)
    z[r] += s
    return tuple(z)


def loops():
    # Each unoriented face touching the tested node contributes 8 loops.
    for i, j in PAIRS:
        for a, b in product((1,-1), repeat=2):
            v = [ORIGIN, shift(ORIGIN,i,a), None, shift(ORIGIN,j,b)]
            v[2] = shift(v[1],j,b)
            for start, order in product(range(4),(1,-1)):
                path = []
                for u in range(4):
                    x, y = [v[(start+order*w)%4] for w in (u,u+1)]
                    r, = [r for r in D if y[r]!=x[r]]
                    path.append((x,r,y[r]-x[r]))
                yield tuple(path)


LOOPS = tuple(loops())
assert len(set(LOOPS)) == len(LOOPS) == 192


def incident(path, r):
    return any(j==r and x==(ORIGIN if t==1 else shift(ORIGIN,j,1))
               for x,j,t in path)


class Quad:
    """a + b sqrt(z), rational coefficients, z positive."""
    def __init__(self, z, a=0, b=0):
        self.z, self.a, self.b = z, F(a), F(b)

    def peer(self, v):
        if isinstance(v, Quad):
            assert v.z == self.z
            return v
        return Quad(self.z, v)

    def __mul__(self, other):
        v = self.peer(other)
        return Quad(self.z, self.a*v.a+self.z*self.b*v.b, self.a*v.b+self.b*v.a)

    __rmul__ = __mul__

    def __add__(self, other):
        v = self.peer(other)
        return Quad(self.z, self.a+v.a, self.b+v.b)

    __radd__ = __add__

    def __sub__(self, other):
        return self + (-1)*self.peer(other)

    def inv(self):
        d = self.a**2-self.z*self.b**2
        return Quad(self.z, self.a/d, -self.b/d)

    def round(self):
        # floor(a + 1/2 + b sqrt(z)), even at a tie.
        u = self.a+F(1,2)
        v = (self.b*u.denominator)**2*self.z
        root = isqrt(v.numerator//v.denominator)
        if self.b < 0:
            root = -root-int(root*root!=v)
        return (u.numerator+root)//u.denominator


MASS = mass(F(1))


def pair_value(i, j, r, boost, dlog):
    if i == 0:
        return boost[j-1]
    return int(r==i)*dlog[j-1]-int(r==j)*dlog[i-1]


@lru_cache(None)
def letter_data(n, mode):
    """Local charts of one solution and two genuine negative controls."""
    M = n**6
    exterior = mode == 'outside'
    xbase = F(2) if exterior else F(1,4)

    def point(x, edge=None):
        q = [F(t,n) for t in x]
        if edge is not None:
            q[edge] += F(1,2*n)
        q[1] += xbase
        return q[0]/2, q[1:], sum(t*t for t in q[1:])

    def outside(x, edge=None):
        _, z, d = point(x, edge)
        u = Quad(d,0,MASS/(2*d))
        g = 1+u
        return z, d, u, g, g.inv()

    def node(x, meter):
        if exterior:
            _, _, u, g, inv = outside(x)
            N, f = (M*(1+(-1)*u)*inv).round(), (M*g*g).round()
            ell, y = M, 0
        else:
            u, z, d = point(x)
            a2 = (1-u*u)/(1+u*u)
            N = sqrt_round(M*M*a2/(1+u*u)**2)
            f = sqrt_round(M*M*a2/(1+d/16)**2)
            ell = sqrt_round(M*M*(1+u)/(1-u))
            y = sqrt_round(4*M*M/a2**3)
            if mode == 'empty':
                ell, y = M, 0
            if mode == 'drop_y' and meter == 1:
                y = 0
        e = np.diag(np.array([N,f,f,f],dtype=object))
        return e, ell, np.array([y,0,0,0],dtype=object)

    def angular(x, meter, r):
        if exterior:
            z, d, u, g, inv = outside(x,r)
            boost = [2*u*t*int(r==0)*inv*inv*inv*inv*(1/d) for t in z]
            dlog = [(-2)*u*t*inv*(1/d) for t in z]
            return [(pair_value(i,j,r,boost,dlog)*(M//n)).round() for i,j in PAIRS]
        u, z, d = point(x,r)
        L = 1+d/16
        lapse_ratio = (1+u*u)/L
        extra = 0 if mode == 'empty' else 1/(2*(1-u*u))
        speed = lapse_ratio*(-u/(1-u**4)+extra)
        boost = [speed*int(j==r) for j in (1,2,3)]
        dlog = [-t/(8*L) for t in z]
        return [rounded(pair_value(i,j,r,boost,dlog)*(M//n)) for i,j in PAIRS]
    return lru_cache(None)(node), lru_cache(None)(angular)


def all_tests(n, mode, data=None):
    M = n**6
    T = n**12*isqrt(n)
    nD = (n//16)**4
    assert isqrt(n)**2 == n and n%16 == 0
    cut = F(73728*nD*n**8,T)
    assert cut == F(9,8*isqrt(n))
    node, angular = data or letter_data(n, mode)
    empty = ('_',0,0)

    @lru_cache(None)
    def vertex(x, a, edit):
        if x != ORIGIN and edit != empty:
            return vertex(x,a,empty)
        e, u, y = node(x, a)
        e,y = e.copy(),y.copy()
        kind, index, s = edit
        if kind == 'e':
            e.flat[index] += s
        elif kind == 'l' and a==index:
            u += s
        elif kind == 'y' and a==index//4:
            y[index%4] += s
        assert 0 < u < 8*M and max(abs(e).flat)<8*M and max(abs(y))<8*M
        d, adj = det_adj(e)
        assert d > 0
        z = np.vstack((np.diag([i*M for i in ETA]).astype(object),y)) @ adj.T
        return e,u,adj,reduce_pair(z,d)

    @lru_cache(None)
    def edge(x,r,s,a,edit):
        base = x if s==1 else shift(x,r,-1)
        y = shift(x,r,s)
        kind, index, sign = edit
        vary = kind=='K' and index//6==4*a+r and base==ORIGIN
        if edit != empty and not vary and not (kind in ('e','l') and ORIGIN in (x,y)):
            return edge(x,r,s,a,empty)
        angles = list(angular(base,a,r))
        if vary:
            angles[index%6] += sign
        assert max(map(abs,angles)) < 8*M
        k = np.zeros((4,4),dtype=object)
        for (i,j), value in zip(PAIRS,angles):
            k[i,j], k[j,i] = s*value, -s*value*ETA[i]*ETA[j]
        R,d = cayley(k,M)
        ex,lx = vertex(x,a,edit)[:2]
        ey,ly = vertex(y,a,edit)[:2]
        g = np.zeros((5,5),dtype=object)
        g[:4,:4] = 2*n*M*ly*R
        g[:4,4] = s*(d*lx*ex[:,r]+ly*(R@ey[:,r]))
        g[4,4] = 2*n*M*lx*d
        assert type(g[4,4]) is int
        return reduce_pair(g,g[4,4])

    @lru_cache(None)
    def loop(path,a,edit):
        x,r,s = path[0]
        _,t,u = path[1]
        _,_,adj,(z,d) = vertex(x,a,edit)
        for v in reversed(path):
            g,den = edge(*v,a,edit)
            z,d = g@z,d*den
        assert max(abs(z[:4]).flat)<8*d
        v = (2*T*z[:4]+d)//(2*d)
        score = s*u*(adj[r]@v[:,t] - adj[t]@v[:,r])
        assert type(score) is int
        return score

    families = {'e':16,'l':2,'K':48,'y':8}
    values = {}
    for kind, count in families.items():
        for index in range(count):
            meters = (0,1) if kind=='e' else (index//{'K':24, 'l':1, 'y':4}[kind],)
            paths = LOOPS
            if kind=='y':
                paths = tuple(p for p in paths if p[0][0]==ORIGIN)
                assert len(paths)==48
            if kind=='K':
                paths = tuple(p for p in paths if incident(p,(index//6)%4))
                assert len(paths)==48
            for s in (1,-1):
                edit = (kind,index,s)
                difference = sum(loop(w,a,edit)-loop(w,a,empty) for w in paths for a in meters)
                # Full signed count, before rescaling, up to the common qD2.
                dk = difference*16*T**3//(M**3)
                assert dk%16==0
                G = 192*3*(16*T)**3*nD
                slope = F(s*n*n*difference,32*M*M*T)
                assert (abs(slope)<=cut) == (abs(dk)<=16*G)
                values[edit] = slope
    assert len(values)==148
    worst = {kind:max(abs(x) for k,x in values.items() if k[0]==kind)
             for kind in families}
    fail = [k for k,x in values.items() if abs(x)>cut]
    # Make it cheap to check many levels without keeping previous caches.
    loop.cache_clear()
    edge.cache_clear()
    vertex.cache_clear()
    return cut, worst, fail, values


def report(n, mode, data=None):
    cut,worst,fail,values = all_tests(n, mode, data)
    print(mode, n, 'threshold', cut, 'max e ell K y',
          *['%.6g'%float(x) for x in worst.values()],
          'rejected', len(fail), 'of', len(values), flush=True)
    if mode in ('empty','drop_y'):
        assert fail
        if mode == 'empty':
            assert all(('e',0,s) in fail for s in (-1,1))
    else:
        assert not fail
    return worst


if __name__ == '__main__':
    for mode in ('inside','outside','empty','drop_y'):
        for n in (64,256,1024):
            report(n,mode)
    print('D4 signed mass checks OK')
