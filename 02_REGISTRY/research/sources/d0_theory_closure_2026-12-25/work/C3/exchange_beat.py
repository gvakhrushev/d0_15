"""Exact finite checks for (4887)-(4917). No integration of Einstein's equations."""

from fractions import Fraction as F
from itertools import product

from sympy import Matrix, Rational, diag, eye, zeros


def scales():
    # Worst errors created by the spatial cutoffs in (4889).
    b0, d = F(1, 4), F(1, 24)
    xi = F(1, 2)+d
    v0, v1, v2 = F(3, 2)-b0, 1-b0, F(1, 2)-b0
    assert min(v0-xi, v1) > xi and min(v2, v1-xi, v0-2*xi) > 0
    assert min(2-b0-xi, 2-b0) > xi and 2-b0-2*xi > 0
    error = -2
    assert error+F(1, 2) == F(-3, 2)
    assert error+F(3, 2) == F(-1, 2)
    print("4889/4906: C1 margin", min(v0-xi, v1)-xi, "C2 margin",
          min(v2, v1-xi, v0-2*xi), "remainder powers -3/2 -1/2")


def harmonics():
    # Support of cos_j, D cos_j in two independent phase variables.
    def support(j):
        return [(-1, 0), (1, 0)] if j == 0 else [(0, -1), (0, 1)]

    mixed = set()
    pure = set()
    for degree in (1, 2, 3):
        for args in product((0, 1), repeat=degree):
            coeff = {}
            for freq in product(*(support(j) for j in args)):
                # Drop the common i**(degree-1), 2**(-degree), and phase shift.
                factor = 1
                for j, v in zip(args[1:], freq[1:]):
                    factor *= v[j]
                q = tuple(map(sum, zip(*freq)))
                coeff[q] = coeff.get(q, 0)+factor
            assert coeff.get((0, 0), 0) == 0
            for (n, m), val in coeff.items():
                if val:
                    (mixed if n*m else pure).add((n, m))
    # Timelike and spacelike mixed frequencies are both needed in (4900).
    assert len(pure) == len(mixed) == 12
    assert any(n*m < 0 for n, m in mixed) and any(n*m > 0 for n, m in mixed)
    print("4899: no constant term;", len(pure), "pure and", len(mixed), "mixed modes")
    return sorted(mixed)


def spatial_average(g, plus, minus, stop, a, keep_square=True, two=True):
    # theta is the full + phase on the observation slice. Uniform quadrature
    # at the four quarter turns integrates all harmonics of degree <=2.
    # At s=0 the minus phase is pi/2-theta, at s=pi/4 it is -theta.
    v = Matrix([0, 0, 1, 0])
    out = zeros(4)
    for sn, cs in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
        w = sn*plus
        if two:
            w += (-sn if stop else cs)*minus
        shear = a*v*w.T
        assert shear**2 == zeros(4)
        assert (eye(4)-shear).inv() == eye(4)+shear
        if keep_square:
            out += (eye(4)+shear).T*g*(eye(4)+shear)
        else:
            out += g+shear.T*g+g*shear
    return out/4


def radius_squared_twice(mat):
    assert mat[0, 0] < 0
    return sum(mat[j, j]-mat[0, j]**2/mat[0, 0] for j in (1, 3))


def readout(modes):
    a = Rational(1, 4)
    for shift in (0, Rational(1, 2), Rational(-1, 2)):
        g = diag(-1, 1, 1, 1)
        g[0, 0] += shift**2
        g[0, 1] = g[1, 0] = shift
        p = Matrix([-1+shift, 1, 0, 0])
        q = Matrix([-1-shift, -1, 0, 0])
        ip = lambda k, l: (k.T*g.inv()*l)[0]
        assert ip(p, p) == ip(q, q) == 0 and ip(p, q) == -2
        for n, m in modes:
            k = n*p+m*q
            principal = -ip(k, k)
            correction = 1/(2*n*m*ip(p, q))
            assert 1+principal*correction == 0
            assert 1-principal*correction == 2
        samples = [spatial_average(g, p, q, s, a) for s in (0, 1)]
        for s, sample in enumerate(samples):
            expected = g+a**2*(p*p.T+q*q.T-s*(p*q.T+q*p.T))/2
            assert expected == sample
        for key in ("two", "keep_square"):
            assert spatial_average(g, p, q, 0, a, **{key: False}) == \
                   spatial_average(g, p, q, 1, a, **{key: False})
        delta = samples[1]-samples[0]
        assert delta[1:, 1:] == diag(a**2, 0, 0)
        change = radius_squared_twice(samples[1])-radius_squared_twice(samples[0])
        assert change > 0
        if shift == 0:
            assert samples == [diag(-1+a**2, 1+a**2, 1, 1), diag(-1, 1+2*a**2, 1, 1)]
            assert change == a**2
        print("4900/4910-4914: shift", shift, "spatial trace", a**2,
              "rest trace change", change, "one wave / linear only: 0 / 0")


def lower():
    # Check the compensation in (4917) for arbitrarily small positive inputs
    # on a sample diagonal. Use c3=1 and |I|<=2/lambda for this algebra test.
    for n in range(2, 30):
        a, mu, m, target = F(1, n**3), F(1, n**2), F(1, n**3), n**7
        freq = 8*target/(m*a**4*mu**2)
        length = 2/freq
        assert length < a**2*mu/2
        assert m*(a**2*mu/2)**2/length == target
    print("4917: 28 rational scales; lower bound m*lambda*a^4*mu^2/8")


if __name__ == "__main__":
    scales()
    readout(harmonics())
    lower()
