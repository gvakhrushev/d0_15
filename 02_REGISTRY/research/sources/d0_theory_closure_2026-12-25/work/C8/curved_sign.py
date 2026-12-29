"""C8. A stationary family with cancellation of the frame rows but a
nonzero angular obstruction. See CURVED_SIGN_RU.md. Uses original loops.
"""
import numpy as np
import sympy as sp
from check import ETA, site_rows, symbol, SKEW, G


I = np.eye(4)
z, d, b, c = -I[1], I[2], I[3], I[0]
Z, D, Y, V = R = np.array([[1., 0., 0., 0.], [.5, 1., .25, .125],
                           [0., .125, 1., 0.], [0., .125, .25, 1.]])
mu = .5


def wedge(u, v):
    return (np.outer(u, v)-np.outer(v, u))@ETA


A, B, C = wedge(d, b), wedge(d, c), wedge(b, c)


def state(t):
    a = np.sqrt(1+(mu*t)**2)
    return a, mu/a**2, mu**2*t/a


def rough(x, i):
    # All higher tents are zero at these vertices.
    return 1.+.125*sum((.5**(k/3))*abs((x*(1 << k)+.5) % 1-.5) for k in range(i))


def phase(n):
    r = np.abs(n)
    val = np.ones(n.shape)
    while np.any(r):
        val *= 1-2*(r % 2)
        r = r//2
    return val


def rotation(angle):
    a = angle[..., None, None]
    return I+np.sin(a)*A+(1-np.cos(a))*(A@A)


def boost(angle):
    a = angle[..., None, None]
    return I+np.sinh(a)*B+(np.cosh(a)-1)*(B@B)


class Data:
    def __init__(self, i, wave=True):
        self.i, self.h, self.wave = i, 2.**(-i), wave

    def e(self, p):
        return (rough(p[..., 0], self.i)[..., None, None]*np.outer(z, Z)
                +np.outer(d, D)+np.outer(b, Y)
                +state(p@Y)[0][..., None, None]*np.outer(c, V))

    def y(self, p, sector):
        return np.zeros_like(p)

    def phi(self, p, sector):
        return np.zeros(p.shape[:-1])

    def link(self, p, r):
        # p is a midpoint, r an axis or a broadcastable row of axes.
        # The sign on an axial edge is immaterial, its link is I.
        s = phase(np.rint(p[..., 0]/self.h).astype(np.int64))
        y = p@Y
        step = self.h*Y[r]/2
        left = rotation(-s*np.arctan(mu*(y-step)))
        right = rotation(s*np.arctan(mu*(y+step)))
        middle = boost(-s*mu*self.h*V[r])
        return np.where((np.asarray(r) == 0)[..., None, None], I, left@middle@right)

    def K(self, p, r, sector):
        if not self.wave:
            return (self.h*state(p@Y)[2]*V[r])[..., None, None]*C
        link = self.link(p, r)
        k = 2*np.linalg.solve(link+I, link-I)
        return (k-ETA@k.swapaxes(-1, -2)@ETA)/2


def values(i, x):
    out = []
    for wave in (False, True):
        data = Data(i, wave)
        e = data.e(x)
        density = np.linalg.det(e)*state(x@Y)[1]**2
        G, K, P, H = site_rows(data, x, data.h, ETA, (0, 15))
        frame = (G*e).sum((1, 2))
        total = frame.copy()
        for r in range(4):
            k = data.K(x+data.h*I[r]/2, r, 0)
            # site_rows returns skew independent components in both triangles.
            # A full contraction counts each twice, hence the multiplier -1.
            total -= (K[:, :, r]*(ETA@k)).sum((0, 2, 3))
        out.append(np.array([np.max(abs(G)), np.max(abs(K))*data.h,
                             np.max(abs(P)), np.max(abs(H)),
                             np.mean(frame/density), np.mean(total/density),
                             np.max(abs(total/density-(4 if wave else 2)))]))
    return np.array(out)


def c2(metric):
    # Use the original C2 blocks. Only W and z are kept as columns.
    # The angle appears through sin(k_0), cos(k_0) and tan(k_0/2).
    r = sp.symbols("r")
    L = symbol(metric, [r]+[sp.S.Zero]*3)[:, 1:]
    assert not L.atoms(sp.Float)
    K = list(range(1, 4))
    tangent = [17+6*j+i for j in K for i in (3, 4, 5)]
    L0 = (L[:17, :]*(1+r*r)/(2*r)).applyfunc(sp.cancel)
    T = L[tangent, :].applyfunc(sp.cancel)
    Yt = L[42:45, :].applyfunc(sp.cancel)
    assert not L0.free_symbols
    # The cos(k_0) terms act on the shifted signed moments, which also
    # satisfy the same e and Phi constraints.
    assert L0.col_join(T-T.subs(r, 1)).col_join(Yt-Yt.subs(r, 1)).rank() == 13
    M = L0.col_join(T.subs(r, 1))
    n = sp.eye(4)[:, 0]
    for j in range(6):
        w = SKEW[j]
        u = w*n
        W = [w]+[u*sp.eye(4)[i, :]-sp.eye(4)[:, i]*u.T for i in K]
        x = sp.Matrix([b[a, k] for b in W for a in range(4)
                       for k in range(a+1, 4)]+list(-4*u))
        assert not any((M*x)) and not any((T*x).applyfunc(sp.cancel))
        assert Yt*x == -3*(metric*u)[1:, :]
    assert L0.rank() == 13 and M.rank() == 22 and M.col_join(Yt.subs(r, 1)).rank() == 25
    # The null option has zero scalar contraction and is detected by the other probes.
    u1 = sp.eye(4)[:, 1]
    v = sp.eye(4)[:, 3]
    t = sp.symbols("tau")
    u = u1+t*v
    tau = sp.solve((u.T*metric*u)[0], t)[0]
    u = u.subs(t, tau)
    assert sp.simplify((u.T*metric*u)[0]) == 0
    assert sp.simplify((v.T*metric*u)[0]) != 0
    assert not any(u[:1, :])
    print("C2 e and Phi, plus tangent K, plus tangent y: ranks 13, 22, 25 of 28.")


def algebra():
    base = sp.Matrix(R).applyfunc(sp.Rational)
    assert base.det() == sp.Rational(245, 256)
    metric = base.T*sp.diag(-1, -1, -1, 1)*base
    assert metric[3, 3] > 0 and metric.inv()[0, 0] == -1
    assert base[2, 1]*base[3, 2]-base[3, 1]*base[2, 2] != 0
    assert base[2, 1]*base[3, 1] != 0
    c2(metric)
    assert np.array_equal(A@C-C@A, -B)
    assert np.array_equal(A@B-B@A, C)
    assert np.array_equal(c@ETA@c, 1)
    y, t = sp.symbols("y t", real=True)
    a = sp.sqrt(1+y*y*t*t)
    f = t/a**2
    assert sp.simplify(a.diff(y, 2)-a*f*f) == 0
    assert sp.simplify(a*f.diff(y)+2*a.diff(y)*f) == 0
    print("Lie brackets, the two curvature coefficients and orientation checked.")


def storage():
    n = np.arange(-128, 129)
    assert np.array_equal(phase(n), phase(2*n))
    for values in (phase(n), phase(n[::2]), phase(n[1::2])):
        sums = np.r_[0., np.cumsum(values)]
        assert max(sums)-min(sums) <= 4
    rng = np.random.default_rng(1671)
    err = 0.
    for i in (4, 6, 10, 14):
        v = rng.integers(-2**(i-1), 2**(i-1), (40, 4))
        x = v*2.**(-i)
        p, q = Data(i), Data(i+1)
        assert np.array_equal(p.e(x), q.e(x))
        for j in range(4):
            def link(f, a, r=j):
                k = f.K(a+I[r]*f.h/2, r, 0)
                return np.linalg.solve(I-k/2, I+k/2)
            err = max(err, np.max(abs(link(p, x)-link(q, x)@link(q, x+I[j]*q.h))))
            for k in range(j+1, 4):
                if not j:
                    continue
                u = link(p, x)@link(p, x+I[j]*p.h, k)
                v = link(p, x, k)@link(p, x+I[k]*p.h)
                err = max(err, np.max(abs(u-v)))
    assert err < 5.e-14
    print("Stored vertices, both halves of all four links and flat transverse loops checked.")


def original():
    print("48 oriented loops, both meters. hK is the derivative with respect to omega.")
    print(" i wave       e      hK        Phi       y     frame/D    total/D")
    for i in (4, 6, 8, 10, 12):
        x = np.zeros((48, 4))
        x[:, 0] = np.tile(np.arange(-8, 8), 3)*2.**(-i)
        x[:, 1:3] = np.repeat([[.125, .25], [-.25, .125], [.25, -.125]], 16, axis=0)
        test = values(i, x)
        for active, data in enumerate(test):
            e, k, phi, y, raw, total, err = data
            h = 2.**(-i)
            assert np.isfinite(data).all()
            assert phi < 2.e-10 and y < .03*h
            assert err < 1.2*h
            if active:
                assert e < .5*h and k > .2 and abs(raw) < 1.e-7
            else:
                assert k < .1*h*h and e > .2 and abs(raw-2) < .5*h
            print(f"{i:2}  {active}   {e:.6f} {k:.6f}  {phi:.6f} {y:.6f}  "
                  f"{raw:9.6f}  {total:.6f}".replace("-0.000000", " 0.000000"))


if __name__ == "__main__":
    algebra()
    c2(G)
    storage()
    original()
