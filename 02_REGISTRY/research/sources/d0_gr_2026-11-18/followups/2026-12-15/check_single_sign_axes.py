"""JU finite one-link secants in B25's null metric and full CAR16 order.

The symbolic identity is for a left Cayley update of the actual link.
It does not assert that a simultaneous SAM exponential or the completed
Julia matrix has the same secant. The B25 field replay is numerical.
"""
from itertools import product

import numpy as np
import sympy as sp

from check_compact_julia import (CREATORS, ETA, axes, close, dg, direct, exterior,
                                 mm, nu_h_inv2, planes, require)
from check_paired_source import ORDER


metric = sp.Matrix(ETA)
creators = [sp.Matrix(c) for c in CREATORS]
grades = [tuple(i for i in ORDER if mask & (1 << i)) for mask in range(16)]


def lift(U):
    # All exterior minors, including vacuum and occupied volume.
    return sp.Matrix([[U.extract(I, J).det() if len(I) == len(J) else 0
                       for J in grades] for I in grades])


def generator(X):
    return sum((X[i, j]*creators[i]*creators[j].T
                for i, j in product(axes, repeat=2) if X[i, j]), sp.zeros(16))


def cayley(X):
    return (sp.eye(4)-X/2).inv()*(sp.eye(4)+X/2)


def exact():
    t = sp.Symbol("t")
    e = sp.eye(4)
    # B25 uses eta on the LEFT, including the four null generators.
    X = [metric*(e[:, i]*e[:, j].T-e[:, j]*e[:, i].T) for i, j in planes]
    U = cayley((X[0]+X[1]+X[5])/13)
    V = cayley((X[2]-X[3]+X[4])/17)
    require(U.T*metric*U == V.T*metric*V == metric, "proper base and frame")
    W, R = lift(U), lift(V)
    H = lift(metric)
    Wi, Ri = H*W.T*H, H*R.T*H
    require(Wi == lift(U.inv()) and R*Ri == sp.eye(16), "full inverse lift")
    seen = []
    h = sp.Rational(1, 8)
    for x in X:
        a = sp.trace(x*x)/2
        seen.append(a)
        D = generator(x)
        require(x.T*metric+metric*x == sp.zeros(4) and D**3 == a*D, "simple cubic")
        # Symbolic CAR16 proof on all six axes. Multiplication by arbitrary
        # Lambda(U) on the right, or conjugation by Lambda(V), is linear.
        delta = lift(cayley(t*x))-lift(cayley(-t*x))
        require(((1-a*t*t/4)*delta-2*t*D).applyfunc(sp.cancel) == sp.zeros(16),
                "symbolic exterior-minor secant")
        for y, d in ((x, D), (V*x*V.inv(), R*D*Ri)):
            require(generator(y) == d and d**3 == a*d, "conjugated simple axis")
            plus, minus = (cayley(s*h*y)*U for s in (1, -1))
            scale = 2*h/(1-a*h*h/4)
            require(lift(plus)-lift(minus) == scale*d*W, "left multiplication")
            require(lift(plus.inv())-lift(minus.inv()) == -scale*Wi*d, "inverse, right action")
    require(sorted(seen) == [-1, 0, 0, 0, 0, 1], "all six planes")
    # Two addressed edges in the same nonlinear face. Flat base links,
    # The same two columns 0 and 2 as the B25 current coframe. Keep the
    # trace before multiplication by -1/(8 nu^2 h_grid^2).
    u = sp.Rational(3, 5)*metric*sp.diag(1, 1, -1, -1)
    area = generator((u[:, 0]*u[:, 2].T-u[:, 2]*u[:, 0].T)*metric)
    x, y = X[0], X[3]
    paired = [lift(cayley(s*h*x)*cayley(s*h*y)) for s in (1, -1)]
    actual = sp.trace(area*(paired[0]-paired[1]))
    separate = sum(2*h*sp.trace(area*generator(g))/(1-sp.trace(g*g)*h*h/8) for g in (x, y))
    require(actual-separate == -sp.Rational(6, 2125), "two-edge correction")
    require(separate == -sp.Rational(18, 25), "individual rows")
    mixed = X[0]+X[5]
    non_simple = generator(mixed)
    require(non_simple**3 != sp.trace(mixed**2)*non_simple/2,
            "two generators on one edge need not be simple")
    require(lift(cayley(h*mixed))-lift(cayley(-h*mixed)) !=
            2*h*non_simple/(1-sp.trace(mixed**2)*h*h/8), "one combined update fails")
    print("two-edge CAR trace", actual, "sum of single secants", separate)


def scene():
    # Interior B25 SITE (1,1,1,1), face 02, order U0 U2(+0) U0(+2)^-1 U2^-1.
    with np.load(direct.parent/"open/round25/CENTRE_FIELDS.npz") as data:
        z = 85
        u = data["current_mark_u"][z]
        links = data["current_mark_links"]
    U = [links[i, j] for i, j in ((z, 0), (z+64, 2), (z+4, 0), (z, 2))]
    close(u[:, (0, 2)], np.eye(4)[:, (1, 2)]*.6, "B25 coframe columns")
    area = dg(mm(np.outer(u[:, 0], u[:, 2])-np.outer(u[:, 2], u[:, 0]), ETA))
    blocks = [exterior(v if k < 2 else np.linalg.inv(v)) for k, v in enumerate(U)]

    def face(items):
        value = area
        for v in items:
            value = mm(value, v)
        return -float(nu_h_inv2)*np.trace(value)/8

    require(np.linalg.norm(mm(U[0], np.linalg.inv(U[2]))-np.eye(4)) > .001, "nonflat face")
    eye = np.eye(4)
    step = 1/8
    live = 0
    together, separate = [blocks.copy(), blocks.copy()], 0
    for i, j in planes:
        x = mm(ETA, np.outer(eye[i], eye[j])-np.outer(eye[j], eye[i]))
        d = dg(x)
        scale = 2*step/(1-step**2*np.trace(mm(x, x))/8)
        for k, v in enumerate(U):
            slope = blocks.copy()
            slope[k] = mm(d, blocks[k]) if k < 2 else -mm(blocks[k], d)
            values = []
            for index, s in enumerate((1, -1)):
                half = x*(s*step/2)
                w = mm(np.linalg.solve(eye-half, eye+half), v)
                close(mm(w.T, mm(ETA, w)), ETA, "Lorentz endpoint")
                changed = blocks.copy()
                changed[k] = exterior(w if k < 2 else np.linalg.inv(w))
                values.append(face(changed))
                if (i, j, k) in ((0, 1, 0), (1, 2, 1)):
                    together[index][k] = changed[k]
            if (i, j, k) in ((0, 1, 0), (1, 2, 1)):
                separate += scale*face(slope)
            close(values[0]-values[1], scale*face(slope), "B25 oriented edge", 1e-12)
            live += int(abs(face(slope)) > 1e-12)
    require(live >= 4, "nonzero geometric responses")
    defect = face(together[0])-face(together[1])-separate
    require(abs(defect) > .01, "B25 simultaneous two-edge defect")
    print("B25 face 02, all 24 edge axes,", live, "nonzero, two-edge defect", defect)


if __name__ == "__main__":
    exact()
    scene()
