#!/usr/bin/env python3
"""D0, Ск21–23, Ск35, Ск42. Exact rational checks of a local example.
Python 3.10+ and SymPy. Run python3 d0_stationarity_test.py
No floating point in any check. The independent sector is repeated twice.
This tests the field-dependent expression in the proposed price identity,
not the construction or the physical availability of the entire clock.
"""
from functools import lru_cache
from itertools import permutations, product
from math import prod
import sympy as sp

Q, I, diag = sp.Rational, sp.eye(4), sp.diag
eta = diag(1, -1, -1, -1)
l = sp.Matrix([1, 0, 0, 1])
L = eta * l
kappa = Q(3, 16)
axes = range(4)
signs = (-1, 1)
unit = I[:, 0] * I[:, 0].T


def check(ok, label):
    if not ok:
        raise ArithmeticError(str(label))


def generator(v):
    return L * v.T - eta * v * l.T


def continuum():
    t, x, y, z, k = sp.symbols("t x y z k", real=True)
    coords = (t, x, y, z)
    F = k * x**2 / 2
    E = I + F * L * l.T
    g = (E.T * eta * E).applyfunc(sp.expand)
    inv = g.inv()
    B = generator(sp.Matrix([0, k*x, 0, 0]))
    check(E.det() == 1 and g == eta + 2 * F * l * l.T, "metric")
    check(B.T*eta + eta*B == sp.zeros(4) and B**3 == sp.zeros(4), "algebra")
    for a, b in permutations(axes, 2):
        torsion = (E[:, b].diff(coords[a]) - E[:, a].diff(coords[b])
                   + l[a]*B*E[:, b] - l[b]*B*E[:, a])
        check(torsion.applyfunc(sp.expand) == sp.zeros(4, 1), "torsion")

    @lru_cache(None)
    def gamma(i, a, b):
        return sp.expand(sum(inv[i, d] * (g[d, b].diff(coords[a])
                                          + g[d, a].diff(coords[b])
                                          - g[a, b].diff(coords[d])) / 2
                             for d in axes))

    def ricci(a, b):
        return sp.expand(sum(
            gamma(i, a, b).diff(coords[i]) - gamma(i, a, i).diff(coords[b])
            + sum(gamma(i, i, j)*gamma(j, a, b) - gamma(i, b, j)*gamma(j, a, i)
                  for j in axes) for i in axes))

    Ric = sp.Matrix(4, 4, ricci)
    check(Ric == k*l*l.T and sp.expand((inv*Ric).trace()) == 0, "Ricci")
    print("Continuum: zero torsion, Ricci = k*l*l.T, scalar curvature = 0")


def shift(p, r, s):
    v = list(p)
    v[r] += s
    return tuple(v)


def rounded(x, den):
    return sp.floor(den*x + Q(1, 2)) / sp.Integer(den)


def profile(coords, compact):
    # Return F and its two transverse derivatives. At the support boundary
    # the cutoff has 7 matching derivatives. In the inner cube it is 1.
    t, x, y, z = coords

    def cutoff(a):
        if not compact or abs(a) <= Q(1, 2):
            return sp.S.One, sp.S.Zero
        if abs(a) >= 1:
            return sp.S.Zero, sp.S.Zero
        w = 2*abs(a) - 1
        den = w**8 + (1-w)**8
        return ((1-w)**8/den, -16*sp.sign(a)*w**7*(1-w)**7/den**2)
    c, d = zip(*(cutoff(a) for a in coords))
    F = kappa*x*x/2
    return (F*prod(c), kappa*x*prod(c) + F*d[1]*c[0]*c[2]*c[3],
            F*d[2]*c[0]*c[1]*c[3])


def lattice(n, compact=False):
    h, M, T = Q(1, n), n**6, n**12

    @lru_cache(None)
    def edge(p, r):
        mid = [h*i for i in p]
        mid[r] += h/2
        _, dx, dy = profile(mid, compact)
        v = sp.Matrix([0, rounded(h*l[r]*dx, M//2), rounded(h*l[r]*dy, M//2), 0])
        K = generator(v)
        check(K.T*eta + eta*K == sp.zeros(4), "edge algebra")
        return (I - K/2).inv() * (I + K/2)

    def transfer(p, r, s):
        return edge(p, r) if s == 1 else edge(shift(p, r, -1), r).inv()

    @lru_cache(None)
    def loops(p):
        result = []
        for (r, t), (s, u) in product(permutations(axes, 2), product(signs, repeat=2)):
            # Only the linear block survives because both y_a are zero.
            first = transfer(p, r, s) * transfer(shift(p, r, s), t, u)
            other = transfer(p, t, u) * transfer(shift(p, t, u), r, s)
            result.append((r, t, s*u, first*other.inv()))
        check(len(result) == 48, "loop count")
        return result

    def density(p, step=0):
        F = rounded(profile([h*i for i in p], compact)[0], M)
        E = I + F*L*l.T + Q(step, M)*unit
        det, b = E.det(), E.inv()
        check(det > 0, "orientation")
        # No formula for w, the adjugate contraction or the slope is
        # inserted here. Round each V entry before applying the two signs.
        total = 0
        for r, t, su, H in loops(p):
            V = H*eta*b.T
            check(max(abs(z) for z in V) < 8, "window")
            Vhat = V.applyfunc(lambda z: rounded(z, T))
            if step == 0:
                check(V == Vhat, "exact centre")
            A = b*Vhat
            total += su*det*(A[r, t] - A[t, r])
        # Return W_x/h^4, including both identical calibration sectors.
        return 2*total/(32*h*h)
    return density


def finite():
    print("n   grid index j    W_x/h^4     symmetric price slope     (V(-)-V(+))/b_n")
    count = 0
    for n in (32, 64, 128, 256):
        M = n**6
        density = lattice(n)
        for j in (0, 1, -n//4, n//2-1):
            p = (0, j, 0, 0)
            F = kappa*Q(j, n)**2/2
            mid = density(p)
            check(mid == 0, ("central price", n, j))
            lo, hi = (density(p, s) for s in signs)
            for s, w in zip(signs, (lo, hi)):
                delta = Q(s, M)
                check(-w/delta == kappa*(1 + delta*(1-F)/2), ("secant", n, j, s))
            sym = (lo-hi)*M/2
            gain = Q(16, 3)*M*(lo-hi)
            check(sym == kappa and gain == 2, ("gain", n, j))
            print(f"{n:3} {j:12} {str(mid):10} {str(sym):24} {gain}")
            count += 1
    print(f"Checked {count} centres, both signs, 48 ordered loops x 2 sectors each.")

    # Additional checks in a compact extension. The contributions paired
    # across t <-> z cancel, even when they are individually nonzero.
    for n in (32, 64):
        den = lattice(n, compact=True)
        for p in ((23*n//32, n//4, 0, 0), (25*n//32, 23*n//32, n//8, 0)):
            twin = (p[3], p[1], p[2], p[0])
            a, b = den(p), den(twin)
            check(a == -b and a != 0, ("paired bases", n, p, a, b))
        check(den((n+2, 0, 0, 0)) == 0, "flat collar")
        print(f"n={n}: two nonzero reflected pairs cancel, flat collar OK.")


if __name__ == "__main__":
    continuum()
    finite()
