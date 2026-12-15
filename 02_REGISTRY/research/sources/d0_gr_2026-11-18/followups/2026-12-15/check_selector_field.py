"""Exact IG44 selector calibration on independent trials.

Both deterministic tables use the same fixed-length input words and binary
labels. Their probability comparison presumes the stated product law.
"""
from itertools import product
from math import comb

import sympy as sp


def need(test, label):
    if not test:
        raise ArithmeticError(label)


a, x, y = sp.symbols("a x y", real=True)
p = a**2
golden = a**4+a**2-1
G = sp.Matrix([[a, -p], [p, a]])
v = G[:, 0]


def reduce_a(expr):
    return sp.rem(expr, golden, a, domain=sp.QQ)


def selector():
    # CX with the first wire controlling the second, then G on the first.
    state = sp.kronecker_product(v, v).as_mutable()
    state.row_swap(2, 3)
    out = sp.kronecker_product(G, sp.eye(2))*state
    need(reduce_a(out.dot(out)-1) == 0, "unit output")
    theta = reduce_a(out[2]**2+out[3]**2)
    need(theta == -12*a**3+4*a**2+8*a-2, "selector in quartic basis")
    need(reduce_a(theta-2*p**4*(1+a)**2) == 0, "IG44")
    c = sp.Poly(sp.resultant(golden, x-theta, a), x)
    need(c.as_expr() == x**4+16*x**3+1272*x**2-1216*x+16, "resultant")
    need(c.is_irreducible and reduce_a(c.eval(theta)) == 0, "minimal polynomial")
    inverse = (109*x**3+1774*x**2+142220*x-67960)/84032
    need(reduce_a(inverse.subs(x, theta)-a) == 0, "recover a")
    need(sp.rem(golden.subs(a, inverse), c.as_expr(), x) == 0, "inverse field")
    need(sp.rem(theta.subs(a, inverse)-x, c.as_expr(), x) == 0, "round trip")

    # The positive a lies between lo and hi by strict monotonicity.
    # Bound both real images using the unreduced positive product in IG44.
    lo, hi = sp.Rational(786151, 10**6), sp.Rational(786152, 10**6)
    need(golden.subs(a, lo) < 0 < golden.subs(a, hi), "positive root")
    need(c.count_roots(-sp.oo, sp.oo) == 2, "exactly two real images")
    for sign, left, right in [(1, 930, 931), (-1, 13, 14)]:
        u, w = sorted((1+sign*lo, 1+sign*hi))
        lower, upper = 2*lo**8*u**2, 2*hi**8*w**2
        L, R = sp.Rational(left, 1000), sp.Rational(right, 1000)
        need(L < lower < upper < R and c.count_roots(L, R) == 1, "root interval")
        need(min(sign*(2*t-1) for t in (L, R)) > 0, "one vs zero label")
    return theta, c.as_expr()


def differences(poly, k):
    """Coefficients of (x(1-x))^k poly in the unnormalised word basis."""
    poly = sp.Poly(poly, x, domain=sp.ZZ)
    d = poly.degree()
    counts = [sum(int(poly.nth(j))*comb(d-j, i-j) for j in range(i+1))
              for i in range(d+1)]
    return [0]*k + counts + [0]*k


def fits(counts):
    return all(abs(b) <= comb(len(counts)-1, i) for i, b in enumerate(counts))


def compare(counts):
    """Assign label 1 on the first |b_i| words at weight i in one table."""
    need(fits(counts), "available distinct words")
    n = len(counts)-1
    seen, plus, minus = ([0]*(n+1) for _ in range(3))
    for word in product((0, 1), repeat=n):
        i = sum(word)
        rank = seen[i]
        plus[i] += int(rank < counts[i])
        minus[i] += int(rank < -counts[i])
        seen[i] += 1
    need(seen == [comb(n, i) for i in range(n+1)], "all words")
    need([u-v for u, v in zip(plus, minus)] == counts, "signed counts")

    def mass(table):
        return sum(b*x**i*(1-x)**(n-i) for i, b in enumerate(table))

    return sp.expand(mass(plus)-mass(minus))


def main():
    theta, c = selector()
    k = next(j for j in range(6) if fits(differences(c, j)))
    need(k == 5, "least exponent at natural degree")
    # Degree elevation cannot help any smaller k. At x=1/2 the required
    # difference would exceed one in magnitude even for arbitrary lengths.
    half = sp.Rational(1, 2)
    need(c.subs(x, half)/4**4 == -sp.Rational(4351, 4096), "all-length obstruction")
    counts = differences(c, k)
    need(counts == [0]*5+[16, -1152, -2280, -1024, 89]+[0]*5, "14-bit witness")
    delta = compare(counts)
    need(sp.expand(delta-(x*(1-x))**k*c) == 0, "full polynomial identity")
    need(reduce_a(delta.subs(x, theta)) == 0, "equal label probabilities")
    # One strict comparison on two individual words selects the larger
    # root and rejects both spurious endpoints of the padded identity.
    orient = compare([0, -1, 1, 0])  # first words 011 (plus), 001 (minus)
    need(sp.expand(orient-x*(1-x)*(2*x-1)) == 0, "orientation including endpoints")

    # A further independent bit of unknown bias y. Each of its two values
    # selects a table on six fresh IG44 bits. Equality fixes y in the interior.
    G_one = reduce_a((G*v)[1]**2)
    need(reduce_a(G_one-4*p**3) == 0, "G on v")
    target = y*(4+x-x**2)-(17*x**2-16*x+4)
    tables = [differences(target.subs(y, bit), 2) for bit in (0, 1)]
    need([t[2:5] for t in tables] == [[-4, 8, -5], [0, 17, -1]], "G counts")
    mix = (1-y)*compare(tables[0])+y*compare(tables[1])
    need(sp.expand(mix-(x*(1-x))**2*target) == 0, "G mixture identity")
    need(reduce_a(mix.subs({x: theta, y: G_one})) == 0, "G calibration")
    print("IG44 roots in (13,14)/1000 and (930,931)/1000, physical x > 1/2")
    print("k=5 n=14 counts", counts[5:10], "G mixture y=(17x^2-16x+4)/(4+x-x^2)")


if __name__ == "__main__":
    main()
