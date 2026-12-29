"""Exact checks of the level-averaged proof, including the mixed entries."""

from itertools import product
from fractions import Fraction as Fr

import sympy as sp


def zero(value):
    entries = list(value) if isinstance(value, sp.MatrixBase) else [value]
    for entry in entries:
        assert sp.cancel(entry) == 0, entry


def symmetric(n, name):
    return sp.Matrix(n, n, lambda i, j: sp.Symbol(f"{name}{min(i,j)}{max(i,j)}"))


def wedge(x, y):
    return x*y.T-y*x.T


def q2(mats, probe):
    # (17) with z=0. Rows and columns ordered i,l,r,3.
    return sp.expand(sum((mats[i]*probe*mats[j] - mats[j]*probe*mats[i])[i, j]
                         for i, j in product(range(4), repeat=2))/2)


def rows(mats, normal):
    return sp.Matrix(4, 4, lambda i, a:
                     normal[i]*sum(mats[j][a, j] for j in range(4))
                     + sum(normal[j]*mats[i][j, a] for j in range(4)))


def one_gap():
    i, l, r, n = (sp.eye(4)[:, k] for k in range(4))
    D = symmetric(4, "d")
    v, t, xi = sp.symbols("v t xi")
    L = sp.Matrix(4, 4, lambda j, a: sp.Symbol(f"x{j}{a}") if a > j else 0)
    L = L-L.T
    W = [sp.zeros(4), L, xi*wedge(r, i)+t*wedge(i, n),
         v*wedge(i, r)+xi*wedge(i, n)]
    zero(rows(W, l))
    zero(q2(W, D) - (xi**2+v*t)*D[0, 0])
    # (7) also with arbitrary normal and arbitrary common skew increment.
    normal = sp.Matrix([*sp.symbols("s0:3"), 0])
    A = [sp.Matrix(4, 4, lambda j, a: sp.Symbol(f"w{k}{j}{a}") if j < a else 0)
         for k in range(4)]
    A = [M-M.T for M in A]
    pert = [normal[k]*L for k in range(4)]
    zero(rows(pert, normal))
    zero(q2(pert, D))
    # The linear coefficient of a common longitudinal change is (19).
    diff = q2([a+b for a, b in zip(A, pert)], D)-q2(A, D)
    zero(diff - sum((L*D)[j, a]*rows(A, normal)[j, a]
                    for j, a in product(range(4), repeat=2)))
    print("longitudinal change equals contraction with (19), all 10 entries")

    B = symmetric(3, "b")
    B[0, 0] = 0
    beta = sp.Matrix(sp.symbols("b0:3"))
    metric = beta*beta.T-B
    xi0 = -v*B[0, 2]/beta[0]
    t0 = v*B[2, 2]+2*xi0*beta[2]
    W = [M.subs({xi: xi0, t: t0}) for M in W]
    U = W[2][:3, :]*beta.col_join(sp.ones(1, 1))
    T = W[3][:3, :3]*B+W[3][:3, 3]*beta.T
    zero(U-T[:, 2])
    zero(T[:, 0])
    zero(-T[0, 0]+T[2, 2]-beta[0]*xi0)
    gap = metric[2, 2]-metric[0, 2]**2/metric[0, 0]
    zero(q2(W, D)+gap*v**2*D[0, 0])
    # If the lost Leg is not restored, even the single coefficient changes.
    altered = W.copy()
    altered[2] += wedge(i, n)
    zero(q2(altered, D)-q2(W, D)-v*D[0, 0])
    print("one lost row restored, null coefficient and deletion control")


def double_corner():
    D = symmetric(4, "d")
    a, b, rho = sp.symbols("a b rho")
    i, n = sp.eye(4)[:, 0], sp.eye(4)[:, 3]
    v = sp.Matrix([0, *sp.symbols("v1:3"), 0])
    w = sp.Matrix([0, *sp.symbols("w1:3"), 0])
    mats = [wedge(i, w)+wedge(2*b*w+(a-b**2)*v, n),
            sp.zeros(4), sp.zeros(4), wedge(i, v)+wedge(w, n)]
    half = q2(mats, D)
    Y = w-b*v
    zero(half-Y.dot(D*Y)+a*v.dot(D*v))
    zero(half.subs({v[1]: 0, v[2]: 0})-w.dot(D*w))
    zero(half.subs({w[j]: (b-rho)*v[j] for j in (1, 2)})
         +(a-rho**2)*v.dot(D*v))
    print("double corner, arbitrary symmetric probe and both branches")


def flux():
    # A right-handed spatial change of frame need not be orthogonal.
    # I=Se_i, R=S v, g_33=V^2. Expected q=t I-rho R.
    D = symmetric(4, "d")
    eta = sp.diag(-1, -1, -1, 1)
    for S, V, v in [
        (sp.Matrix([[2, 1, 1], [1, 3, -2], [2, 1, 3]]), 2, sp.Matrix([0, 1, 1])),
        (sp.Matrix([[1, 3, -1], [2, -1, 0], [3, 0, -2]]), 3, sp.Matrix([0, 1, -2])),
        (sp.Matrix([[2, 1, -1], [0, 1, -2], [1, -1, 2]]), 1, sp.Matrix([0, 0, -1]))
    ]:
        if S.det() < 0:
            S[0, :] *= -1
        assert S.det() > 0
        I, R = S[:, 0], S*v
        for sign in (-1, 1):
            t = sign*sp.sqrt(R.dot(R))/V
            rho = I.dot(R)/(V**2*t)
            delta = I.dot(I)/V**2-rho**2
            p, q = I.cross(R)/V, t*I-rho*R
            zero(p.dot(p)-q.dot(q))
            zero(p.dot(p)-delta*V**2*t**2)
            zero(p.cross(q)-V*delta*t*R)
            spatial = p*p.T+q*q.T-p.dot(p)*sp.eye(3)
            H = spatial.row_join(p.cross(q))
            H = H.col_join(p.cross(q).T.row_join(sp.Matrix([[-p.dot(p)]])))
            null = R.col_join(sp.Matrix([-V*t]))
            zero(H+delta*null*null.T)
            zero(sp.trace(eta*H))
            zero(sp.trace(H*eta*D*eta)+delta*(eta*null).dot(D*(eta*null)))
    print("polarization, flux sign and trace for both signs of t, three frames")


def normalization():
    for n in (1, 4, 13, 64):
        for energy in ([5+3**r for r in range(n+1)],
                       [((r*r+4*r+5) % 7)**2 for r in range(n+1)]):
            mass = n+sum(energy[1:])
            children = Fr(sum(energy[:-1]), mass)
            parents = Fr(sum(energy[1:]), mass)
            assert children-parents == Fr(energy[0]-energy[n], mass)
            assert children <= parents+Fr(energy[0], n)
            assert 1-parents == Fr(n, mass)
    for center in range(3):
        for k in product(range(4), repeat=3):
            if k[center] != 2 or k.count(2) < 2:
                continue
            for eps in product(range(2), repeat=3):
                # k in units pi/2. q in units pi/4.
                q = [a+4*s for a, s in zip(k, eps)]
                assert sum(a in (2, 6) for a in q) >= 2 and q.count(4) <= 1
    print("telescoping with unbounded coarse edge and eight children off bad set")


if __name__ == "__main__":
    one_gap()
    double_corner()
    flux()
    normalization()
