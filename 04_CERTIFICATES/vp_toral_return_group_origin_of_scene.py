"""Toral counts and the separate choice of a return threshold in Book 01."""
from fractions import Fraction
from itertools import product
from math import gcd, prod

from vp_global_return_sterility_golden_forcing import det_minus_i, det_plus_i
from vp_three_zones_seed_orbit_functor import I, T, check, mat_mul, mat_vec, signed_return


def mpow(a, n):
    r = I
    for _ in range(n):
        r = mat_mul(r, a)
    return r


def det(a):
    return a[0][0]*a[1][1] - a[0][1]*a[1][0]


def fix_group(a, n):
    """Smith factors for a nonsingular 2x2 return matrix."""
    (u, v), (x, y) = mpow(a, n)
    u, y = u-1, y-1
    size = abs(u*y - v*x)
    if not size:
        raise ValueError("the fixed group is infinite")
    divisor = gcd(u, v, x, y)
    check(size % (divisor**2), 0)
    return divisor, size // divisor


def lucas(k):
    seq = [2, 1]
    for _ in range(2, k+1):
        seq.append(seq[-1] + seq[-2])
    return seq


def first_above(threshold):
    for n in range(1, 13):
        size = abs(signed_return(n))
        if size > threshold:
            return n, size
    raise ValueError("no qualifying return among the twelve checked groups")


def toral_inventory():
    factors = fix_group(T, 3)
    roles, exponent = prod(factors), factors[1]
    signs = 2 if det(T) < 0 else 1
    capacity = signs*roles
    n, centre = first_above(capacity)
    check(fix_group(T, n), (1, centre))
    return roles, exponent, capacity, centre, roles*centre


def main():
    seq = lucas(60)
    for n in range(1, 61):
        check(abs(signed_return(n)), seq[n] if n % 2 else seq[n] - 2)
    groups = [fix_group(T, n) for n in range(1, 13)]
    check(groups[:6], [(1, 1), (1, 1), (2, 2), (1, 5), (1, 11), (4, 4)])
    check(groups[9], (11, 11))
    for n, factors in enumerate(groups, 1):
        check(prod(factors), abs(signed_return(n)))
    for n in range(1, 31):
        power = mpow(T, n)
        check(all(mat_vec(power, v) == v for v in ((1, 0), (0, 1))), n % 3 == 0)
    half = {(1, 0), (0, 1), (1, 1)}
    for v in half:
        check({mat_vec(mpow(T, n), v) for n in range(3)}, half)
    hits = {(t, d) for t in range(-10, 11) for d in (-1, 1)
            if abs(det_minus_i(t, d)) == abs(det_plus_i(t, d)) == 1}
    check(hits, {(-1, -1), (1, -1)})
    count = 0
    for a, b, c, d in product(range(-4, 5), repeat=4):
        matrix = ((a, b), (c, d))
        if (a+d, det(matrix)) in hits:
            check([fix_group(matrix, n) for n in range(1, 9)], groups[:8])
            count += 1
    check(count > 0, True)
    cat = ((2, 1), (1, 1))
    check([fix_group(cat, n) for n in (1, 2)], [(1, 1), (1, 5)])

    roles, step, capacity, centre, total = toral_inventory()
    check((roles, step, capacity, centre, total), (4, 2, 8, 11, 44))
    zones = (centre-step, centre, centre+step)
    check(zones, (9, 11, 13))
    n, squares, triangles = sum(zones), sum(x*x for x in zones), prod(zones)
    check((n, squares, triangles), (33, 371, 1287))
    check((squares - n*n//3, centre**3 - triangles), (capacity, total))
    check((n*n - squares, 6*triangles), (718, 7722))
    for m in range(1, 40):
        for k in range(m):
            parts = (m-k, m, m+k)
            check(sum(x*x for x in parts) - 3*m*m, 2*k*k)
            check(m**3 - prod(parts), m*k*k)
    for b, expected in ((4, (4, 5, Fraction(83, 225))), (8, (5, 11, Fraction(371, 1089))),
                        (9, (5, 11, Fraction(371, 1089))), (11, (6, 16, Fraction(97, 288)))):
        i, m = first_above(b)
        check((i, m, Fraction(3*m*m + 2*step*step, (3*m)**2)), expected)
    print(f"PASS Smith factors through 12, sample of {count} matrices through 8")
    print("PASS toral tuple", toral_inventory(), "with strict threshold", capacity)


if __name__ == "__main__":
    main()
