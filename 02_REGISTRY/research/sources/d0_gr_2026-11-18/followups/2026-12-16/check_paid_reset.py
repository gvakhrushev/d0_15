"""Exact controls for KY. No files, external scorers or floating-point arithmetic."""
from fractions import Fraction as F
from itertools import product
from math import prod


def check(ok, label):
    if not ok:
        raise ArithmeticError(label)


def one_dark(mass, candidate, i):
    """Squared ratio test at each nonempty background. Zero on both sides is harmless."""
    for z in range(len(mass)):
        lo, hi = z & ~(1 << i), z | (1 << i)
        if mass[lo] * candidate[hi] != mass[hi] * candidate[lo]:
            return False
    return True


def cleared(mass, i):
    return [0 if z >> i & 1 else mass[z] + mass[z | (1 << i)] for z in range(len(mass))]


def all_pairs(mass, n):
    return all(one_dark(mass, cleared(mass, i), j)
               for i in range(n) for j in range(n) if i != j)


def cyclic(mass, n):
    shift = [mass[(z >> 1) | ((z & 1) << (n - 1))] for z in range(1 << n)]
    return all(one_dark(mass, shift, i) for i in range(n))


def polynomial():
    # Each (bit, mask) is G_bit conjugated by CX to all other bits in mask.
    axes = [(0, 1), (1, 2), (2, 4), (2, 7), (3, 8), (4, 16), (4, 31)]
    terms = {}
    for sine in product((0, 1), repeat=len(axes)):
        z, sign = 0, 1
        for use, (i, mask) in zip(sine, axes):
            if use:
                sign *= (-1) ** ((z >> i) & 1)
                z ^= mask
        if z == 0:
            terms[sum(sine)] = terms.get(sum(sine), 0) + sign
    return terms


def golden_value(terms):
    # Evaluate after dividing by cos^7 in Q[p], p^2 = 1-p.
    a, b = 0, 0
    for degree, coeff in terms.items():
        check(degree % 2 == 0, "odd return")
        u, v = coeff, 0
        for _ in range(degree // 2):
            u, v = v, u-v
        a, b = a+u, b+v
    return a, b


def main():
    n = 5
    # Non-product exchangeable law. Local resets all work with different angles.
    corr = [1 + bin(z).count("1") for z in range(1 << n)]
    check(cyclic(corr, n) and not all_pairs(corr, n), "correlated births")
    check(all(one_dark(corr, corr, i) for i in range(n)), "local test")
    factors = [2, 3, 4, 5, 6]
    heterogeneous = [prod(w for i, w in enumerate(factors) if z >> i & 1)
                     for z in range(1 << n)]
    check(all_pairs(heterogeneous, n) and not cyclic(heterogeneous, n), "unequal angles")
    same = [2 ** bin(z).count("1") for z in range(1 << n)]
    check(cyclic(same, n) and all_pairs(same, n), "common wrong angle")
    terms = polynomial()
    check(terms == {0: 1, 4: -2, 6: -1} and golden_value(terms) == (0, 0), "HQ5")
    check(sum(c * 2 ** (k//2) for k, c in terms.items()) != 0, "wrong root")
    for w in (F(1, 3), F(2), F(7, 9)):
        leaf = [w ** bin(z).count("1") for z in range(1 << n)]
        for k in range(n, 0, -1):
            low, high = leaf[:1 << (k-1)], leaf[1 << (k-1):]
            check(all(b == w*a for a, b in zip(low, high)), "old conditional")
            leaf = [a+b for a, b in zip(low, high)]
        check(leaf == [(1+w)**n], "root")
    # One full-norm reset is blind to attenuation on the orthogonal input.
    c, d, h = F(3, 5), F(4, 5), F(1, 2)
    def bad(x, y):
        return (c*x-d*y, h*(d*x+c*y))
    check(bad(c, -d) == (1, 0), "first reset misses defect")
    check(sum(x*x for x in bad(1, 0)) < 1, "second use sees defect")
    check(c*c + d*d == 1, "fresh unattenuated second use")
    diag = [1, h, 1, h]
    def final_mass(initial):
        return sum(a*v*v for a, v in zip(initial, diag))
    check(final_mass([h, 0, h, 0]) == 1 and final_mass([h*h]*4) < 1, "Spin coverage")
    b, x = F(2, 5), F(3, 5)
    check(b/(b+x*h*h) > b/(b+x) == (h*h*b)/(h*h*b+h*h*x), "anchor")
    print("KY exact: conditioned resets, cyclic transfer, HQ5, earlier marginals, hostile controls")


if __name__ == "__main__":
    main()
