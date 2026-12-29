"""Independent exact checks for (4837)-(4881), no Einstein evolution solver."""

from fractions import Fraction as F
from itertools import product

from sympy import Matrix, Poly, Rational, diff, expand, symbols, zeros


def exponents():
    table = []
    for p in (F(4), F(401, 100), F(9, 2), F(5), F(8), F(1000)):
        # Hölder in a time-space cylinder (u,rho*u): exponent of u after
        # replacing (u+rho) by a constant, for the squared comparison.
        tube = 1-3+4*(1-2/p)
        assert tube == 2-8/p
        alpha = min(F(1, 2), tube/2)
        theta, beta = alpha/3, alpha/2
        # Space oscillation + the comparison of the two averages.
        osc, mean = theta*beta, alpha-F(3, 2)*theta
        assert mean == alpha/2
        assert (min(osc, mean) > 0) == (p > 4)
        if p in (4, 5, 8):
            table.append((p, min(osc, mean)))
    print("4840-4854: p -> gamma for this proof:", ", ".join(str(p)+" -> "+str(g) for p, g in table))


def shrinking():
    # Solve the one-dimensional worst normal components of the two boundary
    # tests exactly. An interior margin b is allowed at the final time t.
    n = fail_static = 0
    for j, m, b, sign, endpoint in product(range(1, 10), range(1, 9),
                                           (F(0), F(1, 1000)), (-1, 1), (1, 2)):
        t, rho = F(j, 36), F(1, 100)
        s = t/2**m
        old = t-s/endpoint
        radius = rho*s/4
        margin = b+rho*(t-old)+sign*radius
        assert margin >= b+radius
        fail_static += int(b+sign*radius < 0)
        n += 1
    assert fail_static > 0
    print("4850:", n, "normal tests; fixed boundary would fail", fail_static, "tests")


def substitution():
    # Characteristic cancellations of two different polarization components
    # must also hold for mixed derivatives and coefficients depending on x.
    t, x = symbols("t x")
    u, v, f, g, m, n = symbols("u v f g m n")
    H, K = symbols("H K")
    a = Matrix([[-2, 1], [1, 3]])
    z = Matrix([u*t+v*x+H*t*x, f*t+g*x+K*t*x])
    coords = (t, x)
    C = [Matrix([[1+t, 2+x], [2+x, 4+t*x]]),
         Matrix([[1-2*x, 3+t], [3+t, 5+x]])]

    def wave(w):
        return Matrix([sum(a[i,j]*diff(s, coords[i], coords[j])
                           for i, j in product(range(2), repeat=2)) for s in w])

    def pure(w):
        return Matrix([sum(a[i,j]*(w.diff(coords[i]).T*c*w.diff(coords[j]))[0]
                           for i, j in product(range(2), repeat=2)) for c in C])

    def change(w, coeff):
        return w+coeff*Matrix([(w.T*c*w)[0] for c in C])

    def point(w):
        return w.subs({t: 0, x: 0}).applyfunc(expand)

    target = point(wave(z)+pure(z))
    assert point(wave(change(z, Rational(1, 2)))) == target
    assert point(wave(change(z, -Rational(1, 2))))-target == -2*point(pure(z))
    assert point(pure(z)) != zeros(2, 1)
    # Change the base value as well. In (4865) all residual terms contain
    # m or n, and no coefficient of the second jet H,K survives at any m,n.
    w = z+Matrix([m,n])
    J = Matrix.vstack(*[(c*w).T for c in C])
    rem = point((J+Matrix.eye(2))*(wave(w)+pure(w))-wave(change(w, Rational(1, 2))))
    assert rem.subs({m:0,n:0}) == zeros(2, 1)
    assert not rem.has(H, K)
    count = sum(len(Poly(r).terms()) for r in rem)
    print("4865: all", count, "residual monomials carry a field value; opposite sign doubles the derivative error")


def beam():
    # Column ordering: sup on a linear beam, R contribution, Lq norm at
    # each time, line lower bound (squared), volume lower bound (squared).
    for z in (F(11,40), F(7,8)):
        for m in range(4):
            source = m-F(11,4)+z
            assert m-F(15,4)+2*z < source
            assert source+F(3,2)-1 == m-F(9,4)+z
        assert -1+z < 0 and z-F(1,4) < z and 2*z-1 < z
        q5 = max(z-F(3,10), z-F(1,4)-F(3,5))
        line, vol = 2*z-F(1,2), 2*z-F(3,2)
        assert line > 0 and z-F(3,2) < 0
        if z == F(11,40):
            assert q5 == -F(1,40) and line == F(1,20)
        else:
            assert vol == F(1,4) and z-F(1,4) > 0
        print("4876/4881: zeta", z, "L5 beam/remainder upper power", q5, "line^2", line, "volume^2", vol)


if __name__ == "__main__":
    exponents()
    shrinking()
    substitution()
    beam()
