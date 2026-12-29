"""C8. An angle on two oblique directions sharing the zeroth spatial step."""
from itertools import product

import numpy as np
import sympy as sp

from angle import A, B, AMP, E as original, U, coefficient, rot, third, wave
from check import ETA, site_rows

E = original.copy()
E[3, :2] = 0.
a = np.array([-1, 1, 0, 0])
b = np.array([-1, 0, 1, 0])
I = np.eye(4)
Q = 2*np.pi/3
mu = 1/16


def rough(t, j):
    n = np.rint(t*2**j).astype(np.int64)
    return sum(np.sin(2*np.pi*(n % 2**(j-m))/2**(j-m))/(1+m)**2
               for m in range(j-1))/64


def angle(x, y, j):
    return rough(x, j)+rough(y, j)+AMP*wave(x, A, j)*wave(y, B, j)


def diagonal(j, angular=angle):
    n = 2**j
    x, y = np.indices((n, n))/n
    values = angular(x, y, j)
    ref = values-np.roll(values, 1, axis=1)
    if j == 3:
        return ref
    old = diagonal(j-1, angular)
    # One old negative step in both arguments. The second half starts at (-1,-1).
    r = (old-ref[::2, ::2]-np.roll(ref[1::2, 1::2], (1, 1), axis=(0, 1)))/2
    out = ref.copy()
    out[::2, ::2] += r
    out[1::2, 1::2] += np.roll(r, (-1, -1), axis=(0, 1))
    return out


class Grid:
    def __init__(self, j):
        self.j, self.h, self.n = j, 2.**-j, 2**j
        self.ref = diagonal(j)
        x, y = np.indices((self.n, self.n))/self.n
        chi = angle(x, y, j)
        self.Y = chi-np.roll(chi, -1, axis=1)
        self.R = rot(chi)@E[:, 0]

    def ix(self, p):
        return tuple(np.rint((p@d)*self.n).astype(int) % self.n for d in (a, b))

    def e(self, p):
        return (np.outer(E[:, 2], I[0])+np.outer(E[:, 3], I[3])
                +self.R[self.ix(p)][..., None]*a+np.outer(E[:, 1], b))

    def K(self, p, r, sector):
        beg = p-self.h*I[r]/2
        ix = self.ix(beg)
        t = ((r == 0)*self.ref[ix]+(r == 2)*self.Y[ix]
             +(r == 3)*mu*self.h*np.cos(Q*(np.rint(self.n*beg[..., 0]) % 3)))
        return (2*np.tan(t/2))[..., None, None]*U

    def phi(self, p, sector):
        return np.zeros(p.shape[:-1])

    def y(self, p, sector):
        return np.zeros_like(p)


EPS = 1/20
TARGET = 2/5


def lengths(x, y, j):
    return 1+EPS*wave(x, A, j), 1+EPS*wave(y, B, j)


def adjusted(x, y, j):
    t, w = lengths(x, y, j)
    return np.arccos(TARGET/(t*w))


class Volume(Grid):
    def __init__(self, j):
        self.j, self.h, self.n = j, 2.**-j, 2**j
        self.ref = diagonal(j, adjusted)
        x, y = np.indices((self.n, self.n))/self.n
        chi = adjusted(x, y, j)
        f, g = lengths(x, y, j)
        self.Y = chi-np.roll(chi, -1, axis=1)
        self.R = -f[..., None]*(rot(chi)@I[1])
        self.S = g[..., None]*I[2]
        self.shear = rough(np.arange(self.n)/self.n, j)

    def e(self, p):
        z = self.shear[np.rint(p[..., 0]*self.n).astype(int) % self.n]
        w = E[:, 2]+z[..., None]*E[:, 3]
        ix = self.ix(p)
        return (w[..., None]*I[0]+np.outer(E[:, 3], I[3])
                +self.R[ix][..., None]*a+self.S[ix][..., None]*b)


def two_rows(grid, p):
    raw, joint = [], []
    for x in np.array_split(p, (len(p)+127)//128):
        ge, gk, _, _ = site_rows(grid, x, grid.h, ETA, (0, 15))
        k = np.stack([grid.K(x+grid.h*I[i]/2, i, 0) for i in range(4)], axis=1)
        probe = ge[:, :, 0]@E[:, 2]
        raw.extend(probe)
        joint.extend(probe-.5*np.einsum('cmrij,mrij->m', gk, ETA@k))
    return np.array(raw), np.array(joint)


def volume_test():
    print("Fixed determinant 2/5, third rough argument: all sites of the joint period.")
    for j in (3, 4):
        grid = Volume(j)
        n = grid.n
        p = grid.h*np.array(list(product(range(3*n), range(n), range(n), [0])))
        assert np.max(abs(np.linalg.det(grid.e(p))-TARGET)) < 3.e-15
        raw, joint = two_rows(grid, p)
        t = grid.Y
        theta = np.roll(t, -1, axis=0)-t
        v = np.roll(np.sin(t), -1, axis=0)-np.sin(t)
        assert abs(np.mean(raw)-np.mean(np.sin(theta))*n*n) < 2.e-12
        assert abs(np.mean(joint)-np.mean(np.sin(theta)-np.cos(theta)*v)*n*n) < 2.e-12
        print(j, f"column mean {raw.mean():.10e}, joint {joint.mean():.10e}, origin {raw[0]:.5f}")
    print("Mixed norm/h^(2/3), column cubic mean, joint mean, weighted cubic prediction.")
    for j in (4, 6, 8, 10):
        n = 2**j
        x = np.arange(n)/n
        f, g = lengths(x[:, None], x[None, :], j)
        t = adjusted(x[:, None], x[None, :], j)
        der = -EPS**2/(np.tan(t)*f*g*np.sin(t)**2)
        edge = t-np.roll(t, -1, axis=1)
        mixed = edge-np.roll(edge, -1, axis=0)
        v = np.roll(np.sin(edge), -1, axis=0)-np.sin(edge)
        cub = n**2*np.mean(mixed**3)/6
        both = n**2*np.mean(-np.sin(mixed)-np.cos(mixed)*v)
        pred = np.mean(der**3)*third(A, 60)*third(B, 60)/6
        norm = np.mean(mixed**4)**.25*n**(2/3)
        assert norm > .008 and pred < 0 and cub < 0 and abs(2*cub+both) < abs(cub)*.01
        print(j, f"{norm:.8f} {cub:.10e} {both:.10e} {pred:.10e}")


def stored(cls=Grid):
    def edge(obj, p, j):
        k = obj.K(p+obj.h*I[j]/2, j, 0)
        return np.linalg.solve(I-k/2, I+k/2)

    rng = np.random.default_rng(1351)
    for j in range(3, 9):
        grid, sub = cls(j), cls(j+1)
        p = grid.h*rng.integers(-1000, 1000, size=(400, 4))
        assert np.max(abs(grid.e(p)-sub.e(p))) < 2.e-14
        for i in range(4):
            two = edge(sub, p, i)@edge(sub, p+sub.h*I[i], i)
            assert np.max(abs(edge(grid, p, i)-two)) < 2.e-14
    print(cls.__name__, "Stored frames and all four edge products: grids 3 to 9, 400 sites per pair.")


def prediction(grid, p):
    x, y = p@a, p@b
    value = np.zeros_like(x)
    for s, t in product((-1, 1), repeat=2):
        f = wave(x+s*grid.h, A, grid.j)-wave(x, A, grid.j)
        r = wave(y+t*grid.h, B, grid.j)-wave(y, B, grid.j)
        value += s*t*np.sin(AMP*f*r)
    return -coefficient(E)*value/(8*grid.h**2)


def actual():
    assert abs(coefficient(E)-2) < 2.e-15
    M = np.outer(E[:, 2], I[3])
    assert np.array_equal(M@E, np.outer(E[:, 2], I[2]))
    assert np.array_equal((M@U@ETA+U@ETA@M.T-np.trace(M)*U@ETA)@ETA, -U)
    print("Column 0 at fixed K, both meters: cubic, mean, value at 0. Joint C6 mean.")
    for j in range(3, 7):
        grid = Grid(j)
        # Translate both arguments over one period. Take all phases of K3.
        p = grid.h*np.array(list(product(range(3), range(grid.n), range(grid.n), [0])))
        raw, joint = two_rows(grid, p)
        pred = prediction(grid, p)
        assert np.max(abs(raw-pred)) < 5.e-11
        t = grid.Y
        theta = np.roll(t, -1, axis=0)-t
        v = np.roll(np.sin(t), -1, axis=0)-np.sin(t)
        both = coefficient(E)*np.mean(np.sin(theta)-np.cos(theta)*v)/(2*grid.h**2)
        assert abs(both-np.mean(joint)) < 5.e-11
        cubic = coefficient(E)*AMP**3*third(A, j)*third(B, j)/12
        assert abs(raw.mean()-cubic) < .01*cubic
        assert abs(both+2*cubic) < .01*cubic
        print(j, f"{cubic:.10e} {raw.mean():.10e} {raw[0]:.6f} {both:.10e}")
    print(f"Cubic coefficient at 60 terms: {coefficient(E)*AMP**3*third(A, 60)*third(B, 60)/12:.10e}")


def limits():
    print("j, mixed fourth-power root / h^(2/3), weighted square of K3/h.")
    for j in (3, 6, 9, 12, 15):
        x = np.arange(2**j)*2.**-j
        a0 = AMP
        for sigma in (A, B):
            f = wave(x, sigma, j)
            diff = (np.roll(f, -1)-f)*2**(sigma*j)
            assert abs(np.mean(diff**3)-third(sigma, j)) < 5.e-11
            a0 *= np.mean(diff**4)**.25
        w = np.cos(Q*np.arange(3))
        sq = np.mean((2**(j+1)*np.tan(mu*w*2**(-j-1)))**2)
        print(j, f"{a0:.8f} {sq:.9f}")
        assert a0 > .01
    assert abs(sq-mu**2/2) < 1.e-13


def polynomial_check():
    # (P3) on k=(-p-q,p,q), including its polarisation at the first line.
    a0 = sp.Matrix([-1, 1, 0])
    b0 = sp.Matrix([-1, 0, 1])
    x, y = sp.symbols("x y")
    r = [-(x+y)/(1-x*y), x, y]
    s = sp.Matrix([2*t/(1+t*t) for t in r])
    d = [(1-t*t)/(1+t*t) for t in r]
    R = sp.eye(3)
    Z = sp.Matrix.hstack(*[R[:, j].cross(s) for j in range(3)])
    L = -Z.T*(a0*b0.T+b0*a0.T)*Z
    assert sp.cancel(L[0, 0]-2*s[1]*s[2]) == 0
    for i in (1, 2):
        assert sp.cancel(L[i, i]*(1+d[i])-L[0, 0]*(d[0]+d[3-i])) == 0
    assert sp.cancel((L[0, 2]/L[0, 0]).cancel().subs(y, 0)-(1+d[1])/2) == 0
    # Mixed defect in the stored reference, and the three-step transfer of N.
    u, v = sp.symbols("u v")
    f = lambda x, y: 1-1/y
    assert sp.cancel(f(u, v)*(1+1/(u*v))-f(u**2, v**2)
                     +(u-1)*(v-1)/(u*v*v)) == 0
    r = sp.Symbol('correction')
    angle0, angle2 = 1-1/v+r, 1-v
    mixed = (u-1)*(v-1)
    assert sp.cancel((1-u)*angle0+mixed/v+(u-1)*r) == 0
    assert sp.cancel((1-v)*angle0+(1/(u*v)-1)*angle2-mixed/(u*v)+(v-1)*r) == 0
    assert sp.cancel((u-1)*angle2+mixed) == 0
    x, y, eps, target = sp.symbols('x y eps target', positive=True)
    prod = (1+eps*x)*(1+eps*y)
    chi = sp.acos(target/prod)
    assert sp.simplify(chi.diff(x, y)+eps**2*sp.cos(chi)/(prod*sp.sin(chi)**3)) == 0
    print("Exact mixed derivative of the volume constraint and all angles in (1384).")
    z = [1/(u*v), u, v]
    assert sp.cancel(sum(t**2-t**-2 for t in z)
                     -sp.prod(1+t for t in z)*sum(t-1/t for t in z)) == 0
    print("Exact identities: diagonal and off-diagonal tests, two edge halves and N.")


def pure_line(sign):
    from check import symbol
    x, y, x1, l, m, n, o, p, q, G = sp.symbols("x y x1 l m n o P Q G")
    g = sp.Matrix([[x, y, l, n], [y, x1, m, o], [l, m, p, q], [n, o, q, G]])
    u, v, c, r, w, a0, a1, a2, a3 = sp.symbols("u v c r w A0 A1 A2 A3")
    # Normal derivative of the real symbol at (p,0). Do not set q to zero
    # before cancelling the difference of the Y coordinate.
    h = sp.Symbol("h")
    t = sign*sp.sqrt(3)
    H = symbol(g, [-(t+h)/(1-t*h), t, h, 0])
    D = sp.Matrix([a0, a1, a2, a3])*sp.Matrix([[-1, 1, 0, 0]])
    F = (H[:16, 1:].T*sp.Matrix(list(D))).diff(h).subs(h, 0)/2
    W2 = [0, u, v, u, v, c]
    W3 = [0, r, -w/8-u, r, -w/8-u, w]
    X = sp.Matrix([sp.Symbol('p')]+[0]*12+W2+W3+[w, w, -2*w, 2*c])
    T = (H.subs(h, 0)*X)[17:45, :]+F
    K = T[:18, :]/2
    assert sp.expand(K[0]+a2-3*w*(x-x1)/8) == sp.expand(K[12]-a2/2) == 0
    S = x+y
    E0 = {x1: x, a2: 0}
    for i, target in {
        14: r*S-5*w*n/2, 16: r*S-5*w*o/2,
        2: -r*l+n*u+(7*n-3*o)*w/8, 4: -r*m+o*u+(7*o-3*n)*w/8
    }.items():
        assert sp.expand(K[i].subs(E0)-target) == 0
    E1 = {**E0, n: 0, o: 0, r: 0}
    for i, target in {
        1: a1-l*(u-3*w/4)-3*w*m/8, 3: -a0-m*(u-3*w/4)-3*w*l/8,
        13: -a1/2-3*w*l/2+(u+3*w/8)*S, 15: a0/2-3*w*m/2+(u+3*w/8)*S
    }.items():
        assert sp.expand(K[i].subs(E1)-target) == 0
    E2 = {**E1, m: -8*S-l, u: -15*w/8, a1: a0+18*w*S}
    assert sp.expand((T[24]+T[25]).subs(E2)-3*S*w/8) == 0
    print(f"Pure line {sign:+}, exact rows including sum of the two readouts: 3 S w/8.")


if __name__ == "__main__":
    polynomial_check()
    pure_line(1)
    pure_line(-1)
    stored()
    stored(Volume)
    limits()
    actual()
    volume_test()
