"""C8. Oppositely rotating waves, their true tails and a secondary mixed frequency."""
from fractions import Fraction
from itertools import product

import numpy as np
import sympy as sp

from check import ETA, BASE, PAIRS, SKEW, G, symbol, site_rows, wedge
from birth import Trial

a, b = np.array([[0, 1, -1, 0], [1, -1, -1, 0]])
u, v = np.array([[1, 0, -1, 0], [0, 1, 0, 0]])
c = np.array([1, 0, 1, 0])
normal = np.cross(a[:3], b[:3])
Q = 2*np.pi/3
eps, mu = 1/4, 1/16
T = np.array([1, 1, 1, -1])
I = np.eye(4)
L = np.array([0, 0, 1, 0, 0, 1])
E0, E3 = BASE[:, 0], BASE[:, 3]
gen = (np.outer(E0, E3)-np.outer(E3, E0))@ETA
nu = np.sqrt((E0@ETA@E3)**2-(E0@ETA@E0)*(E3@ETA@E3))
proj = BASE@np.diag([1, 1, 1, 0])@np.linalg.inv(BASE)


def polynomial(j):
    return (54*j**4-72*j**3-36*j**2+24*j+10)/81


def index(m):
    return (1-(-2)**m)//3


def matrix(f, g):
    return (I+eps*(f.real[..., None, None]*np.outer(u, a)
                   +f.imag[..., None, None]*np.outer(v, a)
                   +g.real[..., None, None]*np.outer(u, b)
                   -g.imag[..., None, None]*np.outer(v, b)))


def evaluate(j, n, omit_tail=False):
    """Values at the actual vertices. The final two weights are infinite sums."""
    h = 2.**(-j)
    x, y = n@a, n@b
    f, g = np.zeros(x.shape, complex), np.zeros(x.shape, complex)
    scale = np.zeros(x.shape)
    omega = np.zeros(x.shape)
    prev = np.ones(x.shape)
    for m in range(3, j+1):
        p = 2*np.pi*(index(m)*h)
        ex, ey = np.exp(1j*p*x), np.exp(1j*p*y)
        t, s = m**-2, ((m+1)**-2 if m < j or omit_tail else 0.)
        f += (t-s)*(ex-1)
        g += (t-s)*(ey-1)
        det = np.linalg.det(matrix(f, g))
        scale -= (1.5*eps**2)*(t**2/prev-s**2/det)*(ex*ey).imag
        weight = polynomial(m) if m == j and not omit_tail else m**4
        omega -= mu*(-1)**(m+1)*2.**(-m)*weight*(ex*ey).real
        prev = det
    return f, g, scale, omega


class Record(Trial):
    def __init__(self, j, scale=1., phi=-1/9, boost=True):
        super().__init__(j)
        self.scale, self.coef, self.boost = scale, phi, boost

    def data(self, x):
        n = np.rint(np.ldexp(x, self.j)).astype(np.int64)
        # Passive direction only for K. No field depends on n_3.
        uv, inverse = np.unique(np.stack((n@a, n@b), -1).reshape(-1, 2),
                                axis=0, return_inverse=True)
        w = np.stack([uv[:, 0]+uv[:, 1], uv[:, 0], uv[:, 0]*0, uv[:, 0]*0], -1)
        return tuple(z[inverse].reshape(n.shape[:-1]) for z in evaluate(self.j, w))

    def e(self, x):
        f, g, tau, _ = self.data(x)
        return BASE@matrix(f, g)*np.exp(self.scale*tau[..., None, None]*T)

    def phi(self, x, sector):
        return self.coef*self.scale*self.data(x)[2]

    def K(self, x, r, sector):
        if not self.boost:
            return np.zeros(x.shape[:-1]+(4, 4))
        arg = (r == 3)*self.data(x)[3]*np.ldexp(nu/2, -self.j)
        return (2/nu)*np.tanh(arg)[..., None, None]*gen


def actual(record, nodes):
    j = record.j
    h = 2.**(-j)
    x = nodes*h
    E = record.e(x)
    D = np.linalg.det(E)
    assert np.min(D) > .7
    ge, gk, gp, gy = site_rows(record, x, h, ETA, (0, 15))
    tests = np.stack([ETA@E@np.array(B, float)@np.swapaxes(E, -1, -2)@ETA for B in SKEW])
    H = np.einsum('sxrab,kxab->sxrk', gk*h*h, tests)/D[None,:,None,None]
    z = 4*h*np.einsum('ska,kab->skb', gy, E)/D[None,:,None]
    assert np.max(abs(H[0]-H[1])) == np.max(abs(z[0]-z[1])) == 0
    assert np.max(abs(gp*h*h)) < 1.e-12
    _, _, tau, _ = record.data(x)
    delta = (.5*np.exp(-2*tau))[:, None, None]*(proj@E)
    dw = (ge*delta).sum((-1, -2))
    return dw, H[0], z[0]


def local(j, nodes):
    h = 2.**(-j)
    f, g, _, omega = evaluate(j, nodes)
    F = matrix(f, g)
    cur = np.cross(F[:, 1, :3], F[:, 2, :3])
    P = np.zeros(len(nodes))
    dw = np.zeros(len(nodes))
    for i, d in product(range(3), (-1, 1)):
        f1, g1, _, new = evaluate(j, nodes+d*I[i])
        P += d*normal[i]*(f1*g1).imag/2
        dw += d*cur[:, i]*np.sinh(h*nu*(new-omega))/(2*nu*h*h)
    return np.linalg.det(BASE)*dw, eps**2*P/np.linalg.det(F)


d = np.array([1, 0, -1, 0])
W1 = np.outer(d, I[1])-np.outer(I[1], d)
W3 = -np.outer(d, I[3])+np.outer(I[3], d)
rot = BASE@np.stack([0*W1, W1, 0*W1, W3])@BASE.T@ETA
square = np.trace(rot@rot, axis1=-1, axis2=-2)/2
bracket = (rot[1]@rot[3]-rot[3]@rot[1])@ETA


def cayley_value(angle, k):
    size = np.sqrt(abs(k))
    arg = angle*size/2
    return np.where(k == 0, angle, 2*np.where(k < 0, np.tan(arg), np.tanh(arg))/size)


class Coupled(Record):
    """Both generators use the very same frequency as the scale."""
    def K(self, x, r, sector):
        h = 2.**(-self.j)
        t = np.rint((x@(a+b))/h)
        angle = mu*h*np.cos((2*np.pi*index(self.j)*h)*t)
        return cayley_value(angle, square[r])[..., None, None]*rot[r]


def torus(j):
    x, y = np.indices((1 << j, 1 << j))
    return np.stack((x+y, x, x*0, x*0), -1).reshape(-1, 4)


def full_test(j, varying=True, *, family=Coupled, axis=1, phase=a+b, commutator=bracket):
    h = 2.**(-j)
    n = torus(j)
    record = family(j)
    fields = record.e(h*n) if varying else np.broadcast_to(BASE, (len(n), 4, 4))
    phi = record.phi(h*n, 0)

    def pos(x):
        ix = np.rint(np.ldexp(x, j)).astype(np.int64)
        return ((ix@a) % (1 << j))*(1 << j) + (ix@b) % (1 << j)
    record.e = lambda x: fields[pos(x)]
    record.phi = lambda x, sector: phi[pos(x)]
    out = []
    for nodes in np.array_split(n, (len(n)+63)//64):
        x = nodes*h
        E = record.e(x)
        inv = np.linalg.inv(E)
        ge, gk, _, _ = site_rows(record, x, h, ETA, (0, 15))
        de = (ge*E).sum((-1, -2))
        dk = np.zeros(len(x))
        for i in (axis, 3):
            Ki = record.K(x+I[i]*h/2, i, 0)
            dk -= (gk[:, :, i]*(ETA@Ki)).sum((0, 2, 3))
        corr = (inv@commutator@inv.transpose(0, 2, 1))[:, axis, 3]
        mask = np.cos((2*np.pi*index(j)*h)*(nodes@phase))
        pred = -2*np.linalg.det(E)*corr*(mu*mask)**2
        out.append(np.array([de, dk, pred]))
    return np.concatenate(out, axis=1).mean(axis=1)


def certificates():
    r = sp.sqrt(3)
    A, B, C = sp.Matrix(a), sp.Matrix(b), sp.Matrix(c)
    assert A[:3, :].cross(B[:3, :]) == sp.Matrix([-2, -1, -1])
    assert sp.Matrix(u[:3]).cross(sp.Matrix(v[:3])) == C[:3, :]
    j, y = sp.symbols('j y')
    p = 1/(1-y)
    for i in range(4):
        p = sp.cancel(j*p+y*p.diff(y))
    assert sp.cancel(p.subs(y, -sp.S(1)/2)-polynomial(j)) == 0
    assert np.allclose(gen@gen@gen, nu**2*gen)
    for idx in (1, 3):
        assert np.allclose(rot[idx]@rot[idx]@rot[idx], square[idx]*rot[idx])

    H = symbol(G, [r, 0, r, 0])[:17, 1:].T
    column = sp.Matrix([*sp.diag(1, 1, 1, -1), -sp.S(1)/9])
    assert H*column == sp.Matrix([0]*18+list(-2*r*sp.Matrix(L))+[0]*4)
    assert (H*(column+sp.eye(17)[:, -1]/9))[-4:, :] != sp.zeros(4, 1)
    print("45-row C2: d=1, p=-1/9, residual only in K3, components 03,23 = -2 sqrt(3)")

    for j in range(3, 44):
        N = 1 << j
        assert all((index(j)-index(m)) % N == 0 for m in range(j, j+50))
        assert len({(i*index(m)) % N for m in range(3, j+1) for i in (-1, 1)}) == 2*(j-2)
    # Use units of one turn. The signs of the exponential and its conjugate
    # are independent at the two arguments. Their map has an integral left inverse.
    for s in range(36):
        for sign in (-1, 1):
            lifts = []
            for i, l, m in product((-1, 1), (-1, 1), range(s+1, s+51)):
                x, y = Fraction(i, 3 << m), Fraction(l, 3)
                if x*2**s % 1 == Fraction(1, 12) and y*2**s % 1 == Fraction(sign, 3) % 1:
                    lifts.append((i, l, m))
            assert lifts == [(1, sign*(-1)**s, s+2)]
    print("36 depths x 50 offsets: exactly one lift for each sign, both wave orders")

    for sign in (-1, 1):
        q = sp.pi/6
        w = 2*sp.pi*sign/3
        for first, second in [(A, B), (B, A)]:
            k = q*first+w*second
            s = k.applyfunc(sp.sin)
            val = sp.Matrix(normal).dot(s[:3, :])
            assert val == (sign*(sp.Rational(3, 2)-r) if first == A else -sp.Rational(3, 2))
            assert all((a0/sp.pi).is_integer is False for a0 in k[:3])
            l = C-s*s.dot(C)/s.dot(s)
            m = sp.Matrix([*s[:3, :].cross(l[:3, :]), 0])
            P = [-m[i]*wedge(l, m)/m.dot(m) for i in range(3)]+[wedge(l, sp.eye(4)[:, 3])]
            D = sp.Matrix([w[i, j] for w in P for i, j in PAIRS]+[0]*4)
            H0 = symbol(G, [sp.simplify(sp.tan(t/2)) for t in k])[:17, 1:]
            assert (H0*D).applyfunc(sp.simplify).is_zero_matrix
            assert sp.simplify(D[18:24, :].dot(sp.Matrix(L))-l.dot(l)) == 0
            if first == A and sign == 1:
                assert sp.simplify(l.dot(l)) == r/4+sp.Rational(3, 2)
        # Columns of the map (sin p,cos p,1) -> s in the first order,
        # and the map (sin p,cos p) -> s in reversed order.
        M = sp.Matrix([[0, 0, sp.sin(w)], [sp.cos(w), -sp.sin(w), 0],
                       [-sp.cos(w), -sp.sin(w), 0]])
        N = sp.Matrix([[1, 0], [-sp.cos(w), sp.sin(w)], [-sp.cos(w), -sp.sin(w)]])
        assert M.rank() == 3 and N.rank() == 2
        assert B[:3, :].T*N == sp.zeros(1, 2)
        assert N[1, :]+N[2, :] == N[0, :]
        assert 4*sp.sin(q/4) > sp.sin(q)
    print("Probe: 17 exact zeros, primary pairing 3/2+sqrt(3)/4, spans 3 and 2")


def storage():
    rng = np.random.default_rng(973)
    for j in (3, 6, 10, 14):
        n = rng.integers(0, 1 << j, (9, 4))
        h = 2.**(-j)
        x = n*h
        raw = evaluate(j, n, True)
        assert np.max(abs(raw[0]-evaluate(j, n)[0])) > 1.e-4
        for cls in (Record, Coupled):
            old, fine = cls(j), cls(j+1)
            assert np.max(abs(old.e(x)-fine.e(x))) < 4.e-13
            assert np.max(abs(old.phi(x, 0)-fine.phi(x, 0))) < 4.e-13

            def R(K):
                return np.linalg.inv(I-K/2)@(I+K/2)
            for i in range(4):
                unit = I[i]*h/4
                parent = R(old.K(x+2*unit, i, 0))
                split = R(fine.K(x+unit, i, 0))@R(fine.K(x+3*unit, i, 0))
                assert np.max(abs(parent-split)) < 2.e-14
    print("Old frames, scales and exact products on 4 levels. Dropping the tails fails.")


def passive_mean(j):
    # Divide by det(BASE)*mu*eps**2. Keep the true alias of every term.
    m = np.arange(3, j+1, dtype=float)
    t = m**-2
    w = t-(m+1)**-2
    w[-1] = t[-1]
    sigma = (-1.)**(m+1)
    p = Q*(2.**(-j)+sigma*2.**(m-j))
    f = m**4
    f[-1] = polynomial(j)
    return .5*np.sum(sigma*2.**(j-m)*f*w*w*4*np.sin(p)*np.sin(p/2)**2)


def passive():
    for j in (4, 6, 9):
        nodes = torus(j)
        target, p = local(j, nodes)
        corr = np.linalg.det(BASE)*eps**2*mu*passive_mean(j)
        assert np.max(abs(p)) > 1.e-6
        x = nodes*(2.**(-j))
        omega = evaluate(j, nodes)[3]
        f, g = evaluate(j, nodes)[:2]
        grid_mean = np.linalg.det(BASE)*(omega*p*np.linalg.det(matrix(f, g))).mean()*(1 << j)
        assert abs(grid_mean-corr) < 7.e-14
        assert abs(target.mean()-corr) < 3.e-6
        sample = np.random.default_rng(j).choice(len(x), 9, replace=False)
        observed, _, _ = actual(Record(j), nodes[sample])
        _, K, Y = actual(Record(j, scale=0, boost=False), nodes[sample])
        assert np.max(abs(observed-target[sample])) < 5.e-10
        assert np.max(abs(K[:, 3]-p[sample, None]*L)) < 3.e-13
        assert max(np.max(abs(K[:, :3])), np.max(abs(Y))) < 3.e-13
    print("One-generator control, partial e test: linear means by two independent sums agree")
    for j in (9, 32, 256, 1000):
        print(f"j={j:4} normalized mean {passive_mean(j):.7f}")
    assert abs(passive_mean(1000)-np.sin(Q)) < .0012


def combined():
    print("All 48 orientations and both sectors, exact torus sums over the two phase variables")
    print(" j      e term        K term        full C6      quadratic")
    for j in range(3, 7):
        frame, connection, pred = full_test(j)
        assert pred > .006 and abs(frame+connection-pred) < 2.e-8
        assert frame < 0 and connection > 0
        print(f"{j:2d} {frame:13.9f} {connection:13.9f} {frame+connection:13.9f} {pred:13.9f}")
    # No frequency mixing due to the variable frame in this control.
    frame, connection, pred = full_test(4, False)
    assert abs(pred+mu**2*(d@BASE.T@ETA@BASE@d)) < 1.e-14
    assert abs(frame+connection-pred) < 3.e-9


def late():
    nodes = np.random.default_rng(76).integers(-10, 10, (11, 4))
    print("Finitely many fixed indices near the origin. Unboosted step rows multiplied by j^4")
    print(" j        bare K         tuned K         tuned y        no Phi y")
    for j in (32, 64, 128):
        _, K0, y0 = actual(Record(j, 0, boost=False), nodes)
        _, K1, y1 = actual(Record(j, boost=False), nodes)
        _, _, y2 = actual(Record(j, phi=0, boost=False), nodes)
        vals = np.array([np.max(abs(Z))*j**4 for Z in [K0, K1, y1, y2]])
        assert np.max(abs(y0)) < 1.e-12
        assert vals[0] > .15 and vals[3] > .018
        assert vals[1] < 1.7/j and vals[2] < .31/j
        print(f"{j:3d} "+' '.join(f"{z:14.7f}" for z in vals))


if __name__ == "__main__":
    certificates()
    storage()
    combined()
    late()
    passive()
