"""Nine spatial lines, weighted transmission and a drift between adjacent bands."""
from itertools import product
import numpy as np

from boost_wave import I, ETA, Boost, e0, rows, wedge


# For the transfer we order coordinates as t, then its two companions.
pi = np.pi
eps = 1./512.


def tor(x):
    return (np.asarray(x)+pi) % (2*pi)-pi


def near(x):
    return np.abs(tor(x))


def good(q):
    t = q[..., 0]
    return np.logical_and.reduce([
        np.minimum(near(q[..., r]), np.minimum(near(q[..., r]+t),
                                              near(q[..., r]-t))) <= eps
        for r in [1, 2]])


def V(k):
    return abs(np.sin(k/2))+6*(near(k-pi) <= 4*eps)


def transitions(k):
    k = np.atleast_2d(k)
    q = tor(k[:, None, :]/2 + pi*np.array(list(product([0, 1], repeat=3))))
    a = good(q)
    c = (1+np.exp(1j*q[..., 0]))/2
    m = a*abs(c)**2
    v = V(k[:, 0])
    d = V(q[..., 0])
    assert np.all((m*(1+d)).sum(1) <= 1+.9*v+1.e-12)
    assert np.all((m*d).sum(1) <= .9*v+1.e-12)
    for j in (1, 2):
        z = np.sin(q[..., j]/2)**2
        assert np.all((m*z).sum(1) <= .4*np.sin(k[:, j]/2)**2+4*v+1.e-12)
    add = (np.sin(q[..., 1:]/2)**2).sum(-1)
    curr = (np.sin(k[..., 1:]/2)**2).sum(-1)
    assert np.all((m*(1+100*d+add)).sum(1) <= 1+98*v+.4*curr+1.e-10)
    return q, a, c


def bands():
    pos = np.array([.9, 1., 1.9, 2., 2.1, 3.9, 4., 4.1, 5.1, 8.])
    steps = np.r_[-pos[::-1], 0., pos]*eps
    half = np.r_[np.linspace(-pi, pi, 65), steps, pi+steps, pi/2+steps]
    k = np.array(list(product(half, [-1, 0, 1], [-1, 0, 1], steps, steps)))
    total = len(k)
    for r in range(0, total, 8192):
        h, s1, s2, d1, d2 = k[r:r+8192].T
        transitions(tor(np.stack([h, h*s1+d1, h*s2+d2], axis=1)))
    print("Weight checks including repeated and boundary points:", total)


def corner():
    k = np.array([pi, pi, pi])
    q, mask, c = transitions(k)
    assert mask.all()
    assert abs(np.sum(abs(c)**2)-4.) < 1.e-12
    x = c.conj()/4
    assert abs(np.sum(c*x)-1.) < 1.e-12
    assert abs(np.sum(abs(x)**2)-.25) < 1.e-12
    assert np.all(transitions(q[0])[1].sum(1) == 2)
    print("At (pi,pi,pi) eight children have total energy 1/4 at unit parent.")
    k = np.array([[pi, pi, pi], [.08, .08, -.08], [.2, 0., -.2], [0., 0., 0.]])
    a = np.ones(len(k))
    for i in range(8):
        q, mask, c = transitions(k)
        s = a[:, None]*abs(c)**2
        k = q[mask]
        a = s[mask]
        assert (a@(1+V(k[:, 0]))) <= 4+V(np.array([pi, .08, .2, 0])).sum()+1.e-10
    print("Eight adjoint lifts on four inputs. Last sum of squared amplitudes:", f"{sum(a):.7f}")


def diagonal():
    """Check the loss of a diagonal boost in two steps of subdivision."""
    import sympy as sp
    from check import G, EYE, PAIRS, symbol, wedge as sk

    t, x = sp.symbols("t x")
    e = EYE
    v0 = e[:, 2]-e[:, 0]
    axes = [v0, e[:, 1], e[:, 3]]
    basis = [sk(axes[i], axes[j]) for i, j in [(0, 1), (0, 2), (1, 2)]]
    phase = (1-t*t)/(1+t*t)
    H = symbol(G, [t, 0, t, 0])
    U = -H[[17+6*j+PAIRS.index((q, 3)) for j, q in product(range(3), repeat=2)], :]
    mat = []
    for i in range(4):
        a = sp.zeros(4) if i else sk(e[:, 3], e[:, 1])
        b = sp.zeros(4) if not i else basis[i-1]
        m = a[:, 1]+b[:, 3]
        z = -2*sp.diag(2, 1+x, 2, 1+x)*m
        w = [sp.zeros(4), a, sp.zeros(4), b]
        col = sp.Matrix([0]+[r[j, k] for r in w for j, k in PAIRS])
        col = col.col_join(z.subs(x, phase)/(1+phase))
        assert not any((H[:17, :]*col).applyfunc(sp.cancel))
        # Each expression is even in t.
        us = ((1+phase)*U*col).applyfunc(sp.cancel)
        vals = us.applyfunc(lambda y: sp.cancel(y.subs(t**2, (1-x)/(1+x))))
        assert not any((vals.subs(x, phase)-us).applyfunc(sp.cancel))
        mat.append(vals)
    s = e[:3, 0]+e[:3, 2]
    for j in range(3):
        mat.append(sp.Matrix(list(s[j]*sp.eye(3)-e[:3, j]*s.T)))
    block = sp.Matrix.hstack(*mat)
    poly = 6*x**2-11*x+55
    assert sp.factor(block[:6, 1:].det()-32*(1+x)**2*poly) == 0
    col = -(block[:6, 1:].inv()*block[:6, 0]).applyfunc(sp.cancel)
    assert not any((block[:, 0]+block[:, 1:]*col).applyfunc(sp.cancel))
    d = col[:3, :]
    assert (d*poly+(x+1)*sp.Matrix([5*(x-2), 15*(x-2), sp.Rational(95, 2)])).applyfunc(sp.cancel).is_zero_matrix
    h = sp.sqrt(2)/2
    r = sp.Matrix.hstack(*(d.subs(x, u).col_join(sp.ones(1, 1)) for u in [0, h, -h]))
    minor = sp.simplify(r[[0, 2, 3], :].det())
    assert minor == -3420*sp.sqrt(2)/72677
    print("Forced passive response at cos=0:", list(d.subs(x, 0)))
    print("Two-level minor including storage:", minor)


def mixed():
    """Use the C2 columns before eliminating the free components of the direction."""
    import sympy as sp
    from check import EYE, PAIRS, symbol, wedge as sk
    eye = EYE
    g = sp.Matrix(4, 4, lambda i, j: sp.Symbol("g%d%d" % tuple(sorted([i, j]))))
    u, v, w, lam = g[:, 3]
    U = u-w
    B = g[1, 1]
    L = g[0, 1]-g[1, 2]
    R = g[0, 0]-2*g[0, 2]+g[2, 2]
    t, x = sp.symbols("t x")
    symbols = sp.symbols("a:f")
    a, b, c, d0, e, f = symbols
    basis = [(eye[:, 2]-eye[:, 0]), eye[:, 1], eye[:, 3]]
    S = [sk(basis[i], basis[j]) for i, j in [(0, 1), (0, 2), (1, 2)]]
    J = [sum((z*m for z, m in zip(coeffs, S)), sp.zeros(4))
         for coeffs in [(a, b, c), (d0, e, f)]]
    W = [sp.zeros(4), J[0], sp.zeros(4), J[1]]
    m = W[1][:, 1]+W[3][:, 3]
    z = -2*sp.diag(1+t*t, 1, 1+t*t, 1)*m
    H = symbol(g, [t, 0, t, 0])
    Z = sp.Matrix([0]+[r[j, k] for r in W for j, k in PAIRS]).col_join(z)
    assert not any((H[:17, :]*Z).applyfunc(sp.cancel))
    ids = [17+6*j+PAIRS.index((q, 3)) for j, q in product(range(3), repeat=2)]
    M = (-H[ids, :]*Z/2).applyfunc(sp.cancel)
    F = M.applyfunc(lambda y: sp.cancel(y.subs(t**2, (1-x)/(1+x))))
    assert not any((M-F.subs(x, (1-t*t)/(1+t*t))).applyfunc(sp.cancel))
    A = sp.Matrix([F[1], F[3]-F[5], F[4]-F[0]+F[2]])
    hh = sp.Matrix([F[2], F[3], -F[0]])

    def zero(y):
        assert not any(y.applyfunc(sp.cancel)), y

    zero(A-sp.Matrix([
        v*(a-e)+lam*b-B*d0,
        R*d0-U*(x-2)*f,
        -U*((3*x-1)*a+(x-3)*e)/(1+x)-lam*c+2*L*d0+v*f]))
    zero(sp.Matrix([hh[1]-(R+g[0, 2]-g[2, 2])*d0+u*(x-2)*f]))
    p = sp.Symbol("p")
    zero(hh.subs({d0: 0, e: p-a, f: 0})-sp.Matrix([
        w*a+((u+w)*x-u-3*w)*p/(1+x), 0, -u*a-((u+w)*x-3*u-w)*p/(1+x)]))

    # Single boost, including a possibly singular determinant at one node.
    poly = R*v**2*(1+x)+2*L*U*v*(1+x)*(x-2)+B*U**2*(x-2)*(x-3)
    xi = sp.Matrix([U*v*(1+x)*(x-2), -B*U*(1+x)*(x-2), R*v*(1+x), -poly/lam])
    r = sp.sqrt(2)/2
    single = dict(zip(symbols, [0, 0, -xi[3], *xi[:3]]))
    zero(A.subs(single))
    T = sp.Matrix.hstack(*(xi.subs(x, s) for s in (0, r, -r)))
    assert sp.cancel(T[[0, 2, 3], :].det()-6*sp.sqrt(2)*B*U**3*v**2*R/lam) == 0
    print("Single polarization without dividing by an individual determinant: exact.")

    joint = dict(zip(symbols, [-lam, 2*v, 2*U, 0, lam, 0]))
    H0 = lam*sp.Matrix([-w, 0, u])
    zero(hh.subs(joint)-H0)
    s = sp.Matrix([1, 0, 1])
    free = sp.Matrix(list(s.dot(H0)*sp.eye(3)-H0*s.T))
    zero(F.subs(joint)+free)
    Z1 = sp.Matrix.hstack(*[(W[j]*g)[:3, 3] for j in range(3)])-(W[3]*g)[:3, :3]
    def tf(D):
        return D-sp.trace(D)*sp.eye(3)/3
    zero(tf(Z1.subs(joint)+H0*s.T))
    assert ((1+1/r)+(1-1/r))/2 == 1
    assert sp.simplify(r*((1+1/r)-(1-1/r))/2) == 1
    print("Free direction and mixed rotation: all nine angular projections at symbolic g.")

    views = []
    for t, sign in product(range(3), (1, -1)):
        j, k = [q for q in range(3) if q != t]
        vec = g[k, 3]*eye[:3, j]-g[j, 3]*eye[:3, k]
        row = (eye[:3, j]+sign*eye[:3, k]).T
        views.append(sp.Matrix(list(tf(vec*row))))
    V = sp.Matrix.hstack(*views)
    offdiag = [1, 2, 3, 5, 6, 7]
    det = sp.factor(V[offdiag, :].det(method="domain-ge"))
    assert sp.cancel(det**2-64*(u*v*w)**4) == 0
    print("Minor on six independent off-diagonal entries:", det)


def alias_test():
    # The four components have different transmission factors.
    rng = np.random.default_rng(1878)
    m = 18
    signs = np.indices((m, m, m))
    cut = (slice(None, None, 2),)*3
    y = rng.normal(size=(m, m, m, 4))
    p = rng.normal(size=(m//2, m//2, m//2, 4))
    q = rng.normal(size=(4, 4))
    coarse = np.stack([((y+np.roll(y, -1, j))/2)[cut+(j,)] for j in range(3)]
                      +[y[cut+(3,)]], axis=-1)
    fine = np.repeat(np.repeat(np.repeat(p, 2, 0), 2, 1), 2, 2)
    lhs = np.mean(p*(coarse@q.T))-np.mean(fine*(y@q.T))
    rhs = 0.
    for b in list(product([0, 1], repeat=3))[1:]:
        s = (-1)**sum(v*signs[j] for j, v in enumerate(b))
        right = (y*(1-np.array([*b, 0])))@q.T
        rhs += np.mean(fine*right*s[..., None])
    assert abs(lhs-rhs) < 2.e-14
    for j in range(3):
        assert abs(2*np.mean((np.roll(fine, -1, j)-fine)**2)
                   - np.mean((np.roll(p, -1, j)-p)**2)) < 2.e-14
    print("Seven sign coefficients and squared norm of the lifted differences: verified.")


def generation(j):
    return (4**j+3**j-1)//3**j


def wave(n, i):
    # A dyadic site n / 2^i always uses the two frequencies at its birth.
    r = np.abs(n)
    q = np.maximum(1, r & -r)
    birth = np.where(r == 0, 0, np.maximum(0, i-np.rint(np.log2(q)).astype(np.int64)))
    return envelope(n, i, birth)


def envelope(n, i, born):
    u = np.zeros_like(n, dtype=float)
    x = n*2.**(-i)
    for j in range(6, 100):
        l, r = generation(j), generation(j+1)
        if l > i:
            break
        ok = (l <= born) & (born < r)
        angle = (born[ok]-l)*(pi/2)/(r-l)
        u[ok] = np.sqrt(2.)*(np.cos(angle)*np.sin(2*pi*2**((2*l)//3)*x[ok])
                              +np.sin(angle)*np.sin(2*pi*2**((2*r)//3)*x[ok]))
    return u


def drift():
    print("  i     sqnorm     high tail   error to envelope")
    for i in [10, 12, 14, 16, 18, 20]:
        n = np.arange(1 << i)
        s = wave(n, i)
        target = envelope(n, i, np.full_like(n, i))
        assert np.array_equal(s, wave(2*n, i+1))
        k = 2*pi*np.fft.fftfreq(len(n))
        hat = np.fft.fft(s)/len(n)
        tail = np.linalg.norm(hat[abs(k) >= pi-.0005])
        print(f"{i:3}    {np.mean(s*s):8.5f}    {tail:10.6f}      {np.mean((s-target)**2)**.5:10.6f}")


def leading_leak():
    print("  i   i times amplitude at the upper folded harmonic")
    # Recent terms of the geometric age sum, with the earlier generations omitted.
    for j in [10, 14, 18, 22, 26, 30]:
        l, r = generation(j), generation(j+1)
        i = (l+r)//2
        angle = (pi/2)/(r-l)
        a = (i-l)*angle
        # At pi plus the higher frequency the two parity classes have opposite signs.
        x = -np.sin(a)/2+sum(2.**(-1-k)*np.sin(a-k*angle)
                               for k in range(1, min(i-l+1, 81)))
        if j >= 14:
            assert abs(i*x) > 1.
        print(f"{i:5}       {i*x:10.6f}")


# Nontrivial dependence across edge 1, both sectors equal.
v = e0[:, 3]/np.sqrt(e0[:, 3]@ETA@e0[:, 3])
P = wedge(v, e0[:, 1])
target = 2*np.outer(ETA@v, v)-I


class Across(Boost):
    def __init__(self, i, amp=1):
        super().__init__(i, 0, amp)

    def u(self, p):
        return self.amp*wave(np.rint((p[..., 0]+p[..., 2])/self.h).astype(np.int64), self.i)

    def K(self, p, r, sector):
        return (self.h*(r == 1)*self.u(p))[..., None, None]*P

    def y(self, p, sector):
        return (-2*self.u(p))[..., None]*v


def physical():
    print(" i       link/h^3     even part      angle       y")
    for i in [10, 12, 14]:
        x = np.zeros((49, 4))
        x[:, 0] = np.arange(-24, 25)*2.**(-i)
        F, F2 = Across(i), Across(i+1)
        assert np.array_equal(F.e(x), F2.e(x))
        assert np.array_equal(F.y(x, 0), F2.y(x, 0))
        err = 0.
        for t in range(4):
            def link(T, p):
                K = T.K(p+T.h*I[t]/2, t, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            diff = link(F, x)-link(F2, x)@link(F2, x+F2.h*I[t])
            err = max(err, abs(diff).max()/F.h**3)
        r = rows(F, x)
        even = (r[3]+rows(Across(i, -1), x)[3])/2
        dev = abs(even-(F.u(x)**2)[:, None, None]*target).max()
        ang, y = abs(r[4]).max(), abs(r[6]).max()
        print(f"{i:2}    {err:11.7f}    {dev:12.9f}    {ang:9.6f}   {y:9.6f}")
        assert err < 2. and dev < 20*F.h and min(ang, y) > .02


if __name__ == "__main__":
    bands()
    corner()
    drift()
    leading_leak()
    physical()
    diagonal()
    mixed()
    alias_test()
