"""C8. Three moving spatial axes, two noncommuting rotations and one actual row."""
from itertools import product

import numpy as np

from angle import A, B, modulation, third, wave
from check import ETA, site_rows


S = np.diag([-1., 1., 1.])
C = 3/5
D0 = 1-C*C
EPS = 1/32
A1 = np.array([0., 1., 0.])
A2 = np.array([0., C, np.sqrt(D0)])


def params(p, j):
    l = modulation(p[..., 0], j)
    return 1/7+EPS*l*wave(p[..., 1], A, j), -1/8+EPS*wave(p[..., 2], B, j)


def area(p, q):
    return np.sqrt(D0-p*p-q*q+2*C*p*q)


def direction(p, q):
    return np.stack([area(p, q)/np.sqrt(D0), p, (q-C*p)/np.sqrt(D0)], -1)


def theta(p, q):
    return np.arccos((C-p*q)/np.sqrt((1-p*p)*(1-q*q)))


def skew(x):
    return np.cross(x[..., None, :], np.eye(3)).swapaxes(-2, -1)


def rotation(axis, u, v):
    # Map u to v, preserving the given unit axis.
    x = u-(u@axis)[..., None]*axis
    y = v-(v@axis)[..., None]*axis
    c = np.sum(x*y, -1)/np.sum(x*x, -1)
    s = (np.cross(x, y)@axis)/np.sum(x*x, -1)
    J = skew(axis)
    return np.eye(3)+s[..., None, None]*J+(1-c[..., None, None])*(J@J)

class Model:
    def __init__(self, j, moving=True):
        self.j, self.h = j, 2.**(-j)
        self.frame = np.eye(4)
        if moving:
            self.frame[:2, :2] = np.array([[5/4, 3/4], [3/4, 5/4]])
        self.inv = np.linalg.inv(self.frame)
        self.pre = j <= 4
        if self.pre:
            n = 2**j
            mesh = self.h*np.moveaxis(np.indices((n, n, n, 1)), 0, -1)[..., 0, :]
            self.tab = self.raw_e(mesh)
            self.conn = np.stack([self.raw_k(mesh, i) for i in range(4)], -3)

    def index(self, x):
        code = np.rint(x[..., :3]/self.h).astype(int) % 2**self.j
        return tuple(np.moveaxis(code, -1, 0))

    def raw_e(self, x):
        z = np.broadcast_to(np.eye(4), x.shape+(4,)).copy()
        z[..., 0, :] = [1/8, -1/10, 1/16, 1.]
        z[..., 1:, 0] = direction(*params(x, self.j))@S
        z[..., 1:, 1] = S@A1
        z[..., 1:, 2] = S@A2
        z[..., 1:, 3] = 0
        return self.frame@z

    def e(self, x):
        return self.tab[self.index(x)] if self.pre else self.raw_e(x)

    def P(self, x, i):
        if i not in (1, 2):
            return np.broadcast_to(np.eye(3), x.shape[:-1]+(3, 3))
        y = x+self.h*np.eye(4)[i]
        return rotation(A2 if i == 1 else A1,
                        direction(*params(y, self.j)), direction(*params(x, self.j)))

    def raw_k(self, x, i):
        M = self.P(x, i)
        K = np.zeros(x.shape+(4,))
        K[..., 1:, 1:] = 2*S@(M-np.eye(3))@np.linalg.inv(M+np.eye(3))@S
        return self.frame@K@self.inv

    def K(self, p, r, a):
        x = p-self.h*np.eye(4)[r]/2
        if self.pre:
            return self.conn[self.index(x)+(r,)]
        return np.stack([self.raw_k(x[:, i], int(v)) for i, v in enumerate(r)], 1)

    def phi(self, p, a):
        return np.zeros(p.shape[:-1])

    def y(self, p, a):
        return np.zeros_like(p)


def formula(x, j, linear=False):
    c = 2.
    def z(y):
        return theta(*params(y, j))
    d = np.zeros(len(x))
    for s, t in product((-1, 1), repeat=2):
        b, e = 2.**(-j)*np.diag([0, s, t, 0])[1:3]
        h = z(x+b+e)-z(x+b)-z(x+e)+z(x)
        d += s*t*(h if linear else np.sin(h))
    return c*d*4**j/8


def check_transport():
    for j in range(3, 10):
        f, g = Model(j, False), Model(j+1, False)
        x = f.h*np.array([(*p, 0) for p in product(range(4), repeat=3)])
        assert np.max(abs(f.e(x)-g.e(x))) < 1e-14
        for i in range(3):
            assert abs(f.P(x, i)-g.P(x, i)@g.P(x+g.h*np.eye(4)[i], i)).max() < 3e-14
        y, z = f.h*np.eye(4)[1:3]
        p, q = f.P(x, 1), f.P(x, 2)
        assert abs(p@q-q@p).max() > 1e-6
        loop = p@f.P(x+y, 2)@np.linalg.inv(q@f.P(x+z, 1))
        ang = lambda v: theta(*params(v, j))
        d = ang(x+y+z)-ang(x+y)-ang(x+z)+ang(x)
        J = skew(direction(*params(x, j)))
        expected = np.eye(3)+np.sin(d)[..., None, None]*J+(1-np.cos(d))[..., None, None]*(J@J)
        assert abs(loop-expected).max() < 2e-14
    print("7 refinements, 64 sites each: stored, noncommuting, exact angle tested")


def full_test():
    for j in [3, 4, 7, 10]:
        q = Model(j)
        xyz = list(product(range(2**j), repeat=3)) if q.pre else [
            (0, 0, 0), (1, 2, -1), (3, -11, 0), (5, 7, 4)]
        x = q.h*np.array([(*p, 0) for p in xyz])
        rows = []
        for i in range(0, len(x), 80):
            ge = site_rows(q, x[i:i+80], q.h, ETA, (0, 15))[0]
            rows.append(ge[..., 0])
        actual = (np.concatenate(rows)*q.e(x)[..., 0]).sum(-1)
        expected = formula(x, j)
        assert np.allclose(actual, expected, rtol=1e-8, atol=2e-9)
        if q.pre:
            assert abs(formula(x, j, True).mean()) < 1e-11
            assert actual.mean() < 0
            print(f"j={j} both sectors at {len(x)} sites: mean {actual.mean():.8e}")
        else:
            print(f"j={j} sampled, first entry {actual[0]:.7f}")



def integrated_mean():
    # One full period, using the equal averages of the four orientations.
    # The mean of the linear term is exactly zero by cyclic telescoping.
    for j in (5, 6, 7, 8):
        n = 2**j
        t = np.arange(n)/n
        f, q = wave(t, A, j)[:, None], -1/8+EPS*wave(t, B, j)[None, :]
        cubic, integral = 0., 0.
        for scale in modulation(t, j):
            p = 1/7+EPS*scale*f
            d = area(p, q)
            assert np.min(d*d) > 1/3
            z = theta(p, q)
            v = np.roll(z, -1, axis=0)-z
            m = np.roll(v, -1, axis=1)-v
            assert abs(m).max() < .1
            # sin(m)-m through order 9, remainder <= |m|^11/11!
            cubic += np.mean(m**3*(-1/6+m*m*(1/120+m*m*(-1/5040+m*m/362880))))
            integral += np.mean((D0/d**3)**3)*scale**3
        avg = cubic*n
        estimate = -EPS**6*third(A, 60)*third(B, 60)*integral/(6*n)
        assert -3e-7 < avg < -3e-9 and -3e-7 < estimate < -3e-9
        print(f"j={j}, periodic mean {avg:.7e}, quadrature for limit {estimate:.7e}")


def pairwise():
    # Test without a privileged plane. The Gram entries are from three independent
    # two-coordinate tables, and the frames themselves are changed at every site.
    rng = np.random.default_rng(760)
    n = 4
    q = np.indices((n,)*3)
    gram = np.zeros((n, n, n, 3, 3))
    for i in range(3):
        gram[..., i, i] = 1+.05*rng.normal(size=n)[q[i]]
        for j in range(i):
            gram[..., i, j] = gram[..., j, i] = .09*rng.normal(size=(n, n))[q[i], q[j]]
    R = skew(.15*rng.normal(size=(n, n, n, 3)))
    A0 = np.linalg.cholesky(gram).swapaxes(-1, -2)
    A = np.linalg.solve(np.eye(3)-R, np.eye(3)+R)@A0
    orient = lambda X, i: np.stack([X[..., (i+1) % 3], X[..., (i+2) % 3],
                                     np.cross(X[..., (i+1) % 3], X[..., (i+2) % 3])], -1)

    def steps(X, step):
        def edge(F, i):
            return F@np.linalg.inv(np.roll(F, -step, i))
        return [edge(orient(X, i), i) for i in range(3)]

    P, P2 = steps(A, 1), steps(A, 2)
    T = lambda M: M.swapaxes(-1, -2)
    for i in range(3):
        assert abs(T(P[i])@P[i]-np.eye(3)).max() < 2e-14
        assert abs(P2[i]-P[i]@np.roll(P[i], -1, i)).max() < 2e-14
        for j in range(i):
            R = P[i]@np.roll(P[j], -1, i)@T(P[j]@np.roll(P[i], -1, j))
            v = A[..., 3-i-j]
            assert abs(R-np.eye(3)).max() > .1
            assert abs((R@v[..., None])[..., 0]-v).max() < 2e-14
    norm = np.max(abs(gram-np.roll(gram, -1, 2)), axis=(0, 1, 2))
    assert norm[0, 1] == 0 and norm[0, 2] > 0
    print("all three planes: transverse transport, products and loop axes verified")


def scalar_test():
    import sympy as sp
    from check import G
    from mixer import eliminated
    # A_i = E_i - r_i E_3/lambda, and the actual probe is -A_i, E_3.
    e = sp.eye(4)
    q = sp.Matrix([*sp.symbols("v0:3"), 0])
    w = q[:3, :]
    for g in (G, sp.diag(-1, -2, -3, 4)):
        M = eliminated(g, q)
        g33 = g[3, 3]
        t = g[:3, 3]/g33
        P = (g[:3, :3]-g33*t*t.T).inv()
        sigma = (w.T*P*w)[0]
        J = sigma*P-P*w*w.T*P
        time = sp.Matrix.hstack(*[(e[:, 3]*e[:, i].T).reshape(16, 1)
                                  for i in range(3)])
        column = (e[:, 3]*e[:, 3].T).reshape(16, 1)
        free = column+time*t
        test = free-(e-sp.diag(0, 0, 0, 1)).reshape(16, 1)
        V = sp.Matrix.hstack(time, test)
        T = V.T*M[:16, :16]*sp.Matrix.hstack(time, free)
        expected = sp.Matrix.vstack(sp.Matrix.hstack(g33*J, sp.zeros(3, 1)),
                                    sp.Matrix.hstack(-g33*t.T*J, sp.Matrix([[4*sigma]])))
        assert (T-expected).applyfunc(sp.expand).is_zero_matrix
        assert (V.T*M[:16, 16]).is_zero_matrix
    print("constant-frame elimination: mixed probe exact, scalar coefficient 4")


if __name__ == "__main__":
    pairwise()
    scalar_test()
    check_transport()
    full_test()
    integrated_mean()
