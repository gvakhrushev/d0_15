"""Д4. На ненулевой массе. Знаки (+---), G=8*pi*T.
Символьная проверка на пробах обеих границ и всех компонент тензора.
"""
from fractions import Fraction as Q
from itertools import product
import sympy as sp


def junction():
    # p=dv/ds, v_t at fixed radius at the interface, radial speed w.
    w, S, q = sp.symbols('w S q', nonzero=True)
    F = 1-w*w
    p = 1/(1-w)
    chart = sp.Matrix([[1, p], [0, 1]])
    ef = sp.Matrix([[F, -1], [-1, 0]])
    dust = sp.Matrix([[1-w*w, w], [w, -1]])
    assert (chart.T*ef*chart-dust).applyfunc(sp.factor).is_zero_matrix
    assert sp.cancel(p*(1-w)) == 1
    assert sp.cancel(p*p*F-2*p) == -1
    # radial geodesic, future advanced time, unit outward normal
    m = S*w*w/2
    accel = -m/S**2
    assert sp.cancel(sp.diff(p, w)*accel + m*p**2/S**2) == 0
    assert sp.cancel(accel + F*m*p*p/S**2-2*m*p*w/S**2) == 0
    assert sp.cancel(F*p-w) == 1
    assert sp.cancel((F-q)*p*p-2*p+1) != 0
    assert sp.cancel((F+q)*p-w-1) != 0
    # q here denotes positive sqrt(2m/s) in the ingoing inner chart.
    chi = sp.Matrix([[1, 1/(1+q)], [0, 1]])
    eg = sp.Matrix([[1-q*q, -1], [-1, 0]])
    pg = sp.Matrix([[1-q*q, -q], [-q, -1]])
    assert (chi.T*eg*chi-pg).applyfunc(sp.cancel).is_zero_matrix
    print("outer metric, both geodesic components, normal, inner PG: exact")
    print("changing the mass breaks the normal and the metric")


def radial_flux():
    t, x, y, z, m, c = sp.symbols('t x y z m c', positive=True)
    xx = [t, x, y, z]
    s = sp.sqrt(x*x+y*y+z*z)
    b = sp.Matrix([1, x/s, y/s, z/s])
    eta = sp.diag(1, -1, -1, -1)
    g = eta-2*m/s*b*b.T
    G = eta+2*m/s*(eta*b)*(eta*b).T
    assert (G*g-sp.eye(4)).applyfunc(sp.cancel).is_zero_matrix
    ga = {}
    # First differentiate in all spatial directions, then restrict to axis.
    for a, i, j in product(range(4), repeat=3):
        q = sum(G[a, k]*(g[k, i].diff(xx[j])+g[k, j].diff(xx[i])
                         - g[i, j].diff(xx[k])) for k in range(4))/2
        ga[a, i, j] = sp.factor(q.subs({y: 0, z: 0}))
    for i in range(4):
        assert sp.cancel(sum(ga[a, i, a] for a in range(4))) == 0

    def average(q):
        space = (q.trace()-q[0, 0])/3
        return sp.diag(q[0, 0], space, space, space).applyfunc(sp.factor)

    fl = sp.Matrix(4, 4, lambda i, j: ga[1, i, j])
    assert (fl*x**2/m-sp.Matrix([[1-2*m/x, -2*m/x, 0, 0],
                                [-2*m/x, -1-2*m/x, 0, 0],
                                [0, 0, 2, 0], [0, 0, 0, 2]])).applyfunc(sp.cancel).is_zero_matrix
    f = average(fl*x*x/m)
    quad = sp.Matrix(4, 4, lambda i, j:
                     -sum(ga[a, j, d]*ga[d, i, a] for a, d in product(range(4), repeat=2)))
    q = average(quad*x*x/m)
    assert (f.diff(x)+q).applyfunc(sp.cancel).is_zero_matrix
    raw = f.subs(x, c*m)
    diag = sp.diag(2, sp.Rational(2, 3), sp.Rational(2, 3), sp.Rational(2, 3))
    assert (raw+diag/c-sp.eye(4)).applyfunc(sp.cancel).is_zero_matrix
    assert (q+m*diag/x**2).applyfunc(sp.cancel).is_zero_matrix
    assert raw[0, 0].subs(c, Q(15, 8)) == -sp.Rational(1, 15)
    assert raw[1, 1].subs(c, Q(15, 8)) == sp.Rational(29, 45)
    print("radial flux 15/8 per 4*pi*m: -1/15, 29/45, 29/45, 29/45")
    print("all 64 Christoffel entries used: flux minus quadratic excess = I_4")




def tensor_dust():
    # Christoffels and Ricci without first reducing to the homogeneous ansatz
    # in comoving coordinates. Differentiate in physical Cartesian X.
    t, x, y, z = sp.symbols("t x y z", real=True)
    xx = [t, x, y, z]
    H = sp.Function("H")(t)
    u = sp.Matrix([1, 0, 0, 0])
    zeta = sp.Matrix([[-H*x, 1, 0, 0], [-H*y, 0, 1, 0], [-H*z, 0, 0, 1]])
    g = u*u.T-zeta.T*zeta
    v = sp.Matrix([1, H*x, H*y, H*z])
    G = v*v.T-sp.diag(0, 1, 1, 1)
    assert (G*g-sp.eye(4)).applyfunc(sp.expand).is_zero_matrix
    ga = {}
    for a, i, j in product(range(4), repeat=3):
        ga[a, i, j] = sp.expand(sum(G[a, k]*(
            g[k, i].diff(xx[j])+g[k, j].diff(xx[i])-g[i, j].diff(xx[k]))
            for k in range(4))/2)
    R = sp.Matrix(4, 4, lambda i, j: sum(
        ga[a, i, j].diff(xx[a])-ga[a, i, a].diff(xx[j])+sum(
            ga[a, a, d]*ga[d, i, j]-ga[a, j, d]*ga[d, i, a]
            for d in range(4)) for a in range(4)))
    rr = R.subs(H.diff(t), -3*H*H/2).applyfunc(sp.expand)
    assert (rr-3*H*H*(u*u.T+zeta.T*zeta)/2).applyfunc(sp.expand).is_zero_matrix
    E = rr-g*sp.trace(G*rr)/2
    assert (E-3*H*H*u*u.T).applyfunc(sp.expand).is_zero_matrix
    assert sp.cancel((R.subs(H.diff(t), 0)-rr)[1, 1]) != 0
    print("Cartesian moving chart: all 16 Einstein slots, constant H rejected")


def homogeneous():
    a, l, L = sp.symbols("a lambda L", positive=True)
    r = a*L
    H = -sp.sqrt(2*l/a**3)
    Hdot = sp.simplify(a*H*sp.diff(H, a))
    assert Hdot == -3*l/a**3
    assert sp.cancel(-3*(Hdot+H*H)-3*l/a**3) == 0
    assert sp.cancel(Hdot+3*H*H-3*l/a**3) == 0
    assert sp.cancel(H*H*r**3/2-l*L**3) == 0
    assert sp.cancel(r*(Hdot+H*H)+l*L**3/r**2) == 0
    assert sp.cancel((1-2*l*L**3/r).subs(a, 2*l*L**2)) == 0
    r0, r1 = Q(15, 8), Q(59, 32)
    assert Q(33, 4) / Q(9, 2) < r1 < r0 < 2
    assert Q(33, 4) < r1*Q(9, 2)
    for bit, lo, hi in [(0, 478480759, 478527037), (1, 530172586, 530223864)]:
        l0, l1 = Q(lo, 10**8), Q(hi, 10**8)
        assert Q(9, 2) < l0 < l1 < Q(25, 4)
        assert Q(1, 8) < 2*l0/64 < 2*l1/64 < 1
        assert Q(1, 8) / (2*l0/64) < 1
        print("bit", bit, "ADM in", str(l0/512), str(l1/512), "outer horizon crossed before a=1/8")


def packing():
    # Fraction pi*9/128 > 27/128, p=3/8 of side. Up to exact bounds.
    rem = (1-Q(27, 128))**60
    assert rem < Q(1, 10**6)
    # Maximum cell size and collar/ADM-normalization errors.
    for j in (10, 15, 20, 25):
        r = Q(1, 1 << j)
        assert 2 * Q(25, 4)*r*r < Q(1, 8)
        assert r*r*Q(25, 4)*2**(j//2) < Q(1, 8)
    print("60 full generations: remaining volume fraction < 1/1000000")


if __name__ == "__main__":
    junction()
    radial_flux()
    homogeneous()
    tensor_dust()
    packing()
