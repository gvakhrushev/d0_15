"""C8. A retained oblique record, two exceptional modes, and transfer on signs."""
from itertools import product
from math import pi

import numpy as np
import sympy as sp

from check import ETA, PAIRS, site_rows, symbol, wedge

EPS = 1 / 64
NU = 1 / 48
MU = 1 / 32
BASIS = np.eye(4)[:, [1, 2, 3, 0]]
BASIS[:, 0] *= -1
B0, B1, B2, U = BASIS.T
GEN = (np.outer(B0, B2) - np.outer(B2, B0)) @ ETA
OFFSET = np.array([1/7, -1/4, 1/5])


def trig(j, integers):
    """The shifted tail does not disappear at the old sites."""
    n = 1 << j
    x, y, z = np.moveaxis(integers[..., :3], -1, 0)
    s, c, u, p = [np.zeros_like(x, dtype=float) for _ in range(4)]
    # d_m = 2^floor(m/8). The full terms vanish for floor(m/8) >= j
    # at every grid point because cos is used with its constant removed.
    for m in range(8*j):
        d = 1 << (m//8)
        f = 1 << m
        a = f**(-.25)
        if m < j:
            angle = (2*pi/n) * (((x+y)*f) % n)
            c += a*(np.cos(angle)-1)
            s += a*np.sin(angle)
        phase = (2*pi/n)*(((x+z)*(f % n)+x*d) % n)
        w = a*(np.cos(phase)-1)
        p += (1+d/f)*w
        u += w
    return c, s, u, p


class Record:
    def __init__(self, j):
        self.j = j
        self.n = 1 << j

    def read(self, x):
        return trig(self.j, np.rint(x*self.n).astype(np.int64))

    def e(self, x):
        c, _, u, p = self.read(x)
        f = EPS*c
        a = (np.sqrt(1-4*f*(1+f))-1)/2
        E = np.broadcast_to(BASIS, x.shape+(4,)).copy()
        E[..., :, :2] += (a[..., None]*B0+f[..., None]*B1)[..., None]
        E[..., 0, :3] += OFFSET
        E[..., 0, 0] += NU*p
        E[..., 0, 2] += NU*u
        return E

    def K(self, x, i, sector):
        _, s, u, _ = self.read(x)
        factor = 2*np.tan((MU/(2*self.n))*s*u)*(i == 3)
        return factor[..., None, None]*GEN

    def y(self, x, sector):
        return np.zeros_like(x)

    def phi(self, x, sector):
        return np.zeros(x.shape[:-1])


def central(q, j):
    h = 2.**(-j)
    return np.stack([(q(i, 1)-q(i, -1))/(2*h) for i in range(3)], -1)


def passive_variation(j):
    n = 1 << j
    # The integrand depends on x0,x1,x2. Tests of the actual nonlinear
    # rows and exact storage at randomly selected old sites.
    old = np.random.default_rng(852+j).integers(0, n, (8, 4))
    coarse, fine = Record(j), Record(j+1)
    x = old/n
    E = coarse.e(x)
    assert np.max(np.abs(fine.e(x)-E)) < 1.e-12
    assert np.min(np.linalg.det(E)) > .75
    assert np.max(np.abs((E[:, 1:, 0]*E[:, 1:, 1]).sum(-1))) < 1.e-14

    def rotation(M):
        return np.linalg.inv(np.eye(4)-M/2) @ (np.eye(4)+M/2)

    for i in range(4):
        shift = np.eye(4)[i]/(4*n)
        old_rot = rotation(coarse.K(x+2*shift, i, 0))
        split = rotation(fine.K(x+shift, i, 0)) @ rotation(fine.K(x+3*shift, i, 0))
        assert np.max(np.abs(old_rot-split)) < 2.e-14
    ge, _, gp, _ = site_rows(coarse, x, 1/n, ETA, (0, 15))
    assert np.max(abs(gp)) < 5.e-9
    # Rescale only the time components of e, keep K, Phi, y fixed.
    measured = (ge[:, 0, :]*E[:, 0, :]).sum(-1)
    s0, s1 = np.eye(4, dtype=np.int64)[:2]
    f, s, u, p = trig(j, old)
    def theta(i, step):
        _, sv, uv, _ = trig(j, old+step*np.eye(4, dtype=np.int64)[i])
        return MU*sv*uv
    th = MU*s*u
    der = central(lambda i, step: n*np.sin((theta(i, step)-th)/n), j)
    # dual of F^1 wedge r in 012 orientation
    f1 = s1[:3]+EPS*f[:, None]*(s0+s1)[:3]
    target = -(np.cross(f1, E[:, 0, :3])*der).sum(-1)
    assert np.max(abs(measured-target)) < 3.e-8
    assert np.max(abs(measured)) > 1.e-5
    return np.max(abs(measured))


def constants(j):
    l = np.arange(2, j+1, dtype=float)
    a = (2**(l/2)*np.sin(2*pi*2**(-l))).sum()/2
    r = np.arange(1, j+1, dtype=float)
    b = (2**(r/2)*np.sin(pi*2**(-r))**2).sum()
    return a, b


def sample(j):
    n = 1 << j
    x = np.arange(n)
    h = 1/n
    c, s, _, _ = trig(j, np.stack([x, 0*x, 0*x, 0*x], -1))
    a = -np.mean(s*(np.roll(c, -1)-c))/np.sqrt(h)
    assert abs(a-constants(j)[0]) < 1.e-11
    if j <= 9:
        # Complete sums over x0, x2. x1 has already been summed via t.
        x, z = np.indices((n, n))
        _, _, u, p = trig(j, np.stack((x, x*0, z, x*0), -1))
        curl = (np.roll(u, -1, 0)-np.roll(u, 1, 0)
                - np.roll(p, -1, 1)+np.roll(p, 1, 1))/(2*h)
        assert np.isfinite(curl).all()
        increment = np.roll(u, -1, axis=0)-u
        b = -np.mean(u*increment)/np.sqrt(h)
        assert abs(b-np.mean(increment**2)/(2*np.sqrt(h))) < 1.e-11
        return a, b
    raise ValueError(j)


def full_mean(j):
    # Here the full three-dimensional torus is retained, including the tail.
    n = 1 << j
    x, y, z = np.indices((n, n, n))
    c, s, u, p = trig(j, np.stack([x, y, z, 0*x], -1))
    f = EPS*c
    th = MU*s*u
    r = OFFSET+NU*np.stack([p, 0*p, u], -1)
    f1 = np.stack([f, 1+f, 0*f], -1)
    deriv = central(lambda i, step: n*np.sin((np.roll(th, -step, axis=i)-th)/n), j)
    plain = central(lambda i, step: np.roll(th, -step, axis=i), j)
    T = -np.mean(np.sum(np.cross(f1, r)*deriv, axis=-1))
    linear = -np.mean(np.sum(np.cross(f1, r)*plain, axis=-1))
    curl = (np.roll(u, -1, 0)-np.roll(u, 1, 0)
            - np.roll(p, -1, 2)+np.roll(p, 1, 2))*n/2
    comm = np.zeros_like(c)
    for step in (-1, 1):
        comm += step*(np.roll(c, -step, 0)-c)*(np.roll(u, -step, 0)-u)*n/2
    a, b = sample(j)
    mixed = MU*EPS*NU*np.mean(s*u*comm)
    assert abs(mixed-MU*EPS*NU*a*b) < 5.e-13
    assert abs(linear-mixed-NU*np.mean(th*(1+f)*curl)) < 5.e-13
    assert abs(T-linear) < 5.e-4/n
    return T, mixed


def skew(J, V, m):
    return J.row_join(V-J*m).col_join((J*m-V).T.row_join(sp.zeros(1, 1)))


def on_diagonal(t, g, w, b, j):
    """Construct the exceptional polarization and the ordinary one together."""
    G, m = g[3, 3], g[:3, 3]/g[3, 3]
    A = G*m*m.T-g[:3, :3]
    a = A[0, 0]
    t = sp.sympify(t)
    u, s = 2*t*t/(1+t*t), 2*t/(1+t*t)
    c = 1-u/2
    st = sp.Matrix([s, s, 0])
    L = sp.diag(u, u, 0)*m
    D = m[0]-m[1]
    delta = u*w*D
    z = sp.Matrix([w, -w, 4*b])
    rho = sp.Matrix([t*w/2, -t*w/2, 0])
    v = sp.diag(*list(m))*rho
    x = (sp.Rational(3, 2)+c)*delta/(3+G*u**2*D**2/(2*a))
    center = -sp.diag(c, c, 1)*z/4
    V = center+G*A.inv()*(x*L+v.dot(m)*st)/4
    av = 2*center-V
    alpha = -(2*x+delta)/8
    J = sp.Matrix([[0, 0, -j], [0, 0, j], [j, -j, 0]])
    W = []
    for i in range(3):
        e = sp.eye(3)[:, i]
        Ji = m[i]*J+wedge(av, e)
        if i != 2:
            Ji += u*w*wedge(sp.eye(3)[:, 0], sp.eye(3)[:, 1])/4
        Vi = m[i]*V-J*A*e/G-alpha*e-z*L[i]/2-v*st[i]/2
        W.append(skew(Ji, Vi, m))
    W.append(skew(J, V, m))
    return sp.Matrix([0]+[M[l, k] for M in W for l, k in PAIRS]
                     +list(z)+[x-m.dot(z)])


def two_roots():
    for t, G, sign, ratio in [
            (sp.sqrt(3)/2, sp.Rational(1, 3), 1, sp.Rational(1, 14)),
            (sp.sqrt(3), sp.Rational(1, 9), -1, sp.Rational(1, 4))]:
        m = sp.Matrix([1, sign, 1, 1])
        g = sp.diag(-1, -1, -2, 0)+G*m*m.T
        v = on_diagonal(t, g, 1, 0, 0)
        H = symbol(g, [t, t, 0, 0])
        rows = (H*v).applyfunc(sp.simplify)
        free = (35, 36, 38)
        assert all(rows[i] == 0 for i in range(45) if i not in free)
        assert v[1] == ratio and v[25] == 1
        assert rows[35] == (sp.Rational(24, 7) if sign > 0 else 0)
        assert rows[36] == rows[38] == 0
        R = H[[i for i in range(45) if i not in free], :]
        assert R.rank() == 27
        vals = R.nullspace()
        assert all(sp.simplify(k[1]-ratio*k[25]) == 0 for k in vals)
        print("cos", (1-t*t)/(1+t*t), "rank", R.rank(),
              "B01", -rows[35]/2, "W0_01/z0", v[1]/v[25])


def root_equation():
    # Independent symbolic residual in the 45 input rows along m0=-m1.
    t, G = sp.symbols("t G", positive=True)
    m = sp.Matrix([1, -1, 1, 1])
    g = sp.diag(-1, -1, -2, 0)+G*m*m.T
    v = on_diagonal(t, g, 1, 0, 0)
    rows = (symbol(g, [t, t, 0, 0])*v).applyfunc(sp.factor)
    assert all(x == 0 for i, x in enumerate(rows) if i not in (41, 42))
    d = (1-t*t)/(1+t*t)
    q = 4*G*(1-d)**2
    residual = (1-7*d)*(1+d)-q/2-(4+d)**2*q/(6+q)
    assert sp.factor(rows[41]+rows[42]) == 0
    assert sp.factor(8*(rows[41]-rows[42])-residual) == 0
    expr = (1-3*d)/8-(4+d)*q/(8*(6+q))
    assert sp.factor(v[1]-expr) == 0
    print("all 45 rows: residual and observable identity with free G,t exact")

def signs():
    c, d, t, u, M, N, P, L, Y = sp.symbols('c d t u M N P L Y')
    R, S = 2*c*t*P, 2*d*u*P
    B = 2*(M*(1-c*c)*S-N*(1-d*d)*R)/3
    rb, r0, r1 = B, M*S-B, N*R+B
    for a, b in product((-1, 1), repeat=2):
        amp = (Y+(a*c+b*d)*P+a*b*L)/4
        r, s = a*t*amp, b*u*amp
        z = (M*(1-a*c)*s-N*(1-b*d)*r)/3
        rb -= 2*z
        r0 -= 2*a*c*(M*s-z)
        r1 -= 2*b*d*(N*r+z)
    assert sp.expand(2*rb+r0-r1-B - 2*(P-Y)*(N*c*t-M*d*u)/3) == 0
    assert sp.expand((2*rb+r0-r1).subs(Y, P)-B) == 0
    print("four branches: 2*rb+r0-r1 = b after the diagonal rotation rows")


def main():
    two_roots()
    root_equation()
    signs()
    for j in (3, 4, 5, 6, 8, 10):
        passive_variation(j)
    print("48 orientations, two sectors, raw frame probe and stored products at 6 levels")
    for j in (3, 4, 5, 6):
        value, mixed = full_mean(j)
        print("j=%d full mean %.12f commutator %.12f" % (j, value, mixed))
    a, b = constants(100)
    print("A %.10f B %.10f limiting mean %.12f" % (a, b, a*b*EPS*NU*MU))


if __name__ == "__main__":
    main()
