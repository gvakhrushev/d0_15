"""Exact tests for (4313)-(4334). No estimate of a vacuum lifetime."""

from itertools import product

import sympy as sp


def sphere():
    r, m = sp.symbols("r m", positive=True)
    f = 1+m/(2*r)
    area_radius = r*f**2
    slope = area_radius.diff(r)/f**2
    G = area_radius*(1-slope**2)/2
    assert sp.cancel(G-m) == 0
    assert sp.simplify(G.subs(m, 0)) == 0
    # The timelike second form need not vanish in another normal frame.
    A = sp.Matrix([[1, 3], [3, -2]])
    B = sp.Matrix([[4, -1], [-1, 5]])
    c, q = sp.Rational(5, 3), sp.Rational(4, 3)
    assert c*c-q*q == 1
    Ar, Br = c*A+q*B, q*A+c*B
    assert Ar.det()-Br.det() == A.det()-B.det()
    assert Ar.det()+Br.det() != A.det()+B.det()
    assert (c*sp.eye(2)).det()-(q*sp.eye(2)).det() == 1
    print("4313-4319: isotropic Schwarzschild m, flat 0, boosted determinant sign")


def linear():
    # On a Euclidean unit sphere, vary its area measure and shape operator
    # directly. Compare with the flux, without the volume proof (4333).
    x, y, z = X = sp.symbols("x y z")
    n = sp.Matrix(X)
    P = sp.eye(3)-n*n.T
    def avg(f):
        val = sp.S.Zero
        for powers, c in sp.Poly(sp.expand(f), *X).terms():
            if any(i % 2 for i in powers):
                continue
            val += (c*sp.prod(sp.factorial2(i-1) for i in powers)
                    /sp.factorial2(sum(powers)+1))
        return val
    assert avg(1) == 1 and avg(x*x*y*y) == sp.Rational(1, 15)
    powers = [1, x, y*z, z**2, x**2*y**2, x*y*z**2, x**6+y**4*z**2]
    cases = 0
    nonzero = 0
    for i, j in product(range(3), repeat=2):
        if i > j:
            continue
        for f in powers:
            k = sp.zeros(3)
            k[i, j] = k[j, i] = f
            # Variation of det(A_nu)*dA, including dA.
            gamma = sum(n[a]*P[b, c]*(
                k[a, c].diff(X[b])+k[a, b].diff(X[c])-k[b, c].diff(X[a]))/2
                for a, b, c in product(range(3), repeat=3))
            area = (P*k).trace()/2
            dK = n.dot(k*n)-2*area-gamma
            from_shape = -avg(dK+area)/2
            div = sum(n[a]*(k[a, b].diff(X[b])-k[b, b].diff(X[a]))
                      for a, b in product(range(3), repeat=2))
            flux = avg(div)/4
            assert from_shape == flux
            if flux != 0:
                nonzero += 1
            cases += 1
    assert nonzero > 3
    print("4330-4333: direct shape and area variations agree in", cases,
          "cases,", nonzero, "nonzero")


def shift():
    # G has spatial block I. Verify the normal contraction at nonzero shift.
    v = sp.Matrix([1, -2, 2])
    L = 4
    G = sp.eye(4)
    G[0, 0] = v.dot(v)-L**2
    G[1:, 0] = v
    G[0, 1:] = v.T
    D = sp.sqrt(-G.det())
    X = sp.Matrix([1, -1, 2, -2])/L
    assert D == L and G*X == sp.Matrix([-L, 0, 0, 0])
    assert sp.eye(4)[:, 0] != X
    # All components of a first variation, independent of any gauge.
    inv = G.inv()
    for i, j in product(range(4), repeat=2):
        if i > j:
            continue
        k = sp.zeros(4)
        k[i, j] = k[j, i] = 1
        dInv = -inv*k*inv
        H = lambda A: A[0, 0]*A[1:, 1:] - A[1:, 0]*A[0, 1:]
        dH = D**2*((inv*k).trace()*H(inv)+H(inv+dInv)-H(inv)-H(dInv))
        block = k[1:, 1:]
        assert dH == block-block.trace()*sp.eye(3)
    print("4325/4332: nonzero shift, 10 cofactor variations, unit normal projection")


def median():
    # Different time per node, including an outlying surface.
    m = [1, 2, 5, 3, 1]
    errors = 0
    price = 0
    for i, mass in enumerate(m):
        worst, upper = 0, 0
        for t in range(7):
            trial = [mass+sp.Rational((i-t)*(u-2), 19) for u in range(9)]
            trial[(t+i) % 9] += 100
            med = sorted(trial)[4]
            worst = max(worst, abs(med-mass))
            upper = max(upper, sum(abs(a-mass) for a in trial)/9)
        errors += worst
        price += upper
    assert 0 < errors <= 2*price
    print("4317/4334: median bound with 5 nodes, 7 times, 9 radii and an outlier")


if __name__ == "__main__":
    sphere()
    linear()
    shift()
    median()
