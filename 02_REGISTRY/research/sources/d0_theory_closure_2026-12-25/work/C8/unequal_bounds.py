"""C8. Exact powers and finite difference checks in the two-exponent argument."""
from itertools import product
from fractions import Fraction as F
import numpy as np
import sympy as sp


def exponents(a):
    b = 1-a
    lam = 1-a/2
    s1 = a*(lam-b)/(4+a)
    s2 = a*s1/(9+a)
    s3 = s2/36
    eta = (1-b)*s3/(3*(2-b))
    assert b+s1 == lam-4*s1/a
    assert b+s2 == b+s1-9*s2/a
    assert s2*b < a
    assert b+eta == b+s3/3-s3/(3*(2-b))
    # Changes of the frozen frame and the two applications of telescope.
    assert (1-s3/(3*(2-b)))*a >= eta
    assert b+s3/2 < 1 and eta < s3/2
    kap, q0, b0 = a/4, a/4, a*a/16
    u, low = eta*b0/8, a*eta/16
    assert 0 < eta < a and b+eta < 1
    assert 1-u >= lam and 0 < u < a
    assert min(a-kap, a*kap-u, 1-kap-u) >= low
    # J_t(v), including the shifted argument of the coefficient, (89).
    assert kap < (1-eta)*b
    costs = [a*(1-eta)-a+eta, 1-a+eta-(1-eta)*b, b*(1-eta/2)-b*(1-eta),
             a-a*(1-eta/2), 1-a*(1-eta/2)-b*(1-eta)]
    assert min(costs) >= a*eta/2
    # Quadratic minors and (90).
    assert min((-a+eta)*(1+eta), b*(1+eta)-1, b+a*(1+eta)-1) >= -a+b*eta
    assert min(a*eta/2, a+(-a+b*eta)*(1+eta/2)) >= low
    # External rows, narrow and wide tubes, (91)-(93).
    assert 2*u < kap*b and b-a+a*eta-u > 0 and u/eta < b0
    assert a-(1/kap-1)*b0 >= a/2 > low
    assert q0 > b0 and min(a*b, q0-b0, b-q0, a) >= low
    return eta, b0, low


def product_formula():
    # Integer arrays: 8*T is delta^c times 4*C in each mixed difference.
    n = 15
    i = np.indices((n,)*3)
    rng = np.random.default_rng(807)
    q = rng.integers(-16, 17, (n,)*3)

    def coefficients(a, b):
        if a == 3:
            return
        for sign, pos in product((1, -1), (-1, 0, 1)):
            v = np.zeros(3, dtype=int)
            v[a] += sign
            if b < 3:
                v[b] += pos
            yield tuple(-v), (2 if pos == 0 else 1)*sign

    def D(a, b, x):
        return sum(c*np.roll(x, v, axis=(0, 1, 2)) for v, c in coefficients(a, b))

    def product_term(a, b, x):
        return sum(c*(np.roll(q, v, axis=(0, 1, 2))-q)
                   *np.roll(x, v, axis=(0, 1, 2)) for v, c in coefficients(a, b))

    def zero(x):
        return not np.any(x)

    count = 0
    for a in product((-1, 0, 1), repeat=3):
        if a <= (0, 0, 0):
            continue
        f = rng.integers(-99, 100, n)[np.einsum("i,ixyz->xyz", a, i) % n]
        L = [c*f for c in (*a, 0)]
        for r, t in product(range(4), repeat=2):
            assert zero(D(t, r, L[r])-D(r, t, L[t]))
            lhs = D(t, r, q*L[r])-D(r, t, q*L[t])
            rhs = product_term(t, r, L[r])-product_term(r, t, L[t])
            assert zero(lhs-rhs)
            count += 1
    print("Trapezoid commutator: integer identities on", count, "direction/row pairs")


def normalized_limit():
    # At each profile frequency, the sampled sine vector is either zero or
    # parallel to the direction. No division by a midpoint cosine is used.
    axes = [a for a in product((-1, 0, 1), repeat=3) if a > (0, 0, 0)]
    cases = 0
    for a, m in product(axes, range(2, 16)):
        for k in range(m):
            phase = np.asarray(a)*(2*np.pi*k/m)
            s, C = np.sin(phase), np.cos(phase/2)**2
            assert np.linalg.norm(np.cross(s, a)) < 1.e-12
            assert np.linalg.norm(np.cross(C*s, a)) < 1.e-12
            cases += 1
    print("All sampled directions, including parity zeros:", cases)
    # Derivatives of a skew infinitesimal rotation which is a gradient.
    H = sp.symbols("H:64")
    t = lambda i, j, k: H[16*i+4*j+k]
    rows = []
    for i, j, k in product(range(4), repeat=3):
        rows += [t(i, j, k)+t(j, i, k), t(i, j, k)-t(i, k, j)]
    assert sp.Matrix(rows).jacobian(H).rank() == 64
    print("Skew infinitesimal rotation and closed coframe: rank 64/64")


if __name__ == "__main__":
    values = {F(i, 1000) for i in range(1, 500)}
    values.update(F(1, 10**j) for j in (6, 12, 30))
    values.update(F(1, 2)-F(1, 10**j) for j in (6, 12, 30))
    for alpha in values:
        exponents(alpha)
    print(len(values), "exact examples; eta at 1/3:", exponents(F(1, 3))[0])
    product_formula()
    normalized_limit()
