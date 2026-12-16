"""PE16 checks on two R2 archive loops and finite golden packet schedules.

Exact integer checks cover the rank and clock counts. Floating-point checks
use scalar or diagonal spatial data, including all 33 spatial directions.
Finite differences diagonalize the full perturbed matrix independently.
Run with python3 -B -W error or python3 -OB -W error.
"""
from fractions import Fraction
from itertools import product
from math import copysign, exp, fsum, hypot, isclose, log, sqrt


def need(ok, why):
    if not ok:
        raise ArithmeticError(why)


def close(x, y, tol=2e-11):
    need(isclose(x, y, rel_tol=tol, abs_tol=tol), ("mismatch", x, y))


def matrix(n, entry):
    return [[entry(i, j) for j in range(n)] for i in range(n)]


def subtract(a, b):
    return matrix(len(a), lambda i, j: a[i][j] - b[i][j])


def gram(v):
    n = len(v)
    t = matrix(n, lambda i, j: int(i == j) - v[i][j])
    a = matrix(n, lambda i, j: sum(row[i]*row[j] for row in t))
    b = matrix(n, lambda i, j: sum(u*w for u, w in zip(t[i], t[j])))
    return a, b


def loop(perm):
    m = len(perm)
    v = matrix(2*m, lambda i, j: 0)
    for j, row in enumerate(perm):
        v[m+j][j] = 1
        v[m+row][m+j] = 1
    return v


def rank(a):
    rows = [[Fraction(x) for x in r] for r in a]
    k = 0
    for j in range(len(a[0])):
        pivot = next((i for i in range(k, len(a)) if rows[i][j]), None)
        if pivot is None:
            continue
        rows[k], rows[pivot] = rows[pivot], rows[k]
        for i in range(k+1, len(a)):
            q = rows[i][j] / rows[k][j]
            rows[i] = [u-q*v for u, v in zip(rows[i], rows[k])]
        k += 1
    return k


def eigenvalues(a):
    """Symmetric Jacobi rotations, without using any R2 block structure."""
    d = [list(row) for row in a]
    n = len(d)
    pairs = [(i, j) for i in range(n) for j in range(i+1, n)]
    for _ in range(100*n*n):
        i, j = max(pairs, key=lambda ij: abs(d[ij[0]][ij[1]]))
        if abs(d[i][j]) < 1e-14:
            roots = sorted(d[k][k] for k in range(n))
            close(fsum(roots), fsum(a[k][k] for k in range(n)))
            close(fsum(x*x for x in roots), fsum(x*x for row in a for x in row))
            return roots
        tau = (d[j][j]-d[i][i]) / (2*d[i][j])
        t = copysign(1, tau) / (abs(tau)+hypot(1, tau))
        c = 1/hypot(1, t)
        s = t*c
        d[i][i] -= t*d[i][j]
        d[j][j] += t*d[i][j]
        d[i][j] = d[j][i] = 0
        for k in range(n):
            if k != i and k != j:
                u, v = d[k][i], d[k][j]
                d[i][k] = d[k][i] = c*u-s*v
                d[j][k] = d[k][j] = s*u+c*v
    raise ArithmeticError("Jacobi did not converge")


BETA = 2*((sqrt(5)-1)/2)**2
WORDS = ("AA", "AB", "BA", "BB")
PLUS, MINUS = loop(range(4)), loop(tuple(WORDS.index(w[::-1]) for w in WORDS))
# Each pair is (diagonal entry of partial R, diagonal entry of R).
SCALAR = ((0., 1.),)*33
DIAGONAL = tuple(((j % 7)/8, (j+5)/24) for j in range(33))


def roots2(sign):
    return (0., 2.) if sign == 1 else (3-sqrt(5), 3+sqrt(5))


def block(sign):
    return [[0, 0], [1, sign]]


def check_rank():
    # R2 amplitudes are a^2, ap, pa, p^2. Swapping AB and BA fixes them.
    p = (sqrt(5)-1)/2
    omega = [p, sqrt(p)*p, sqrt(p)*p, p*p]
    for v in (PLUS, MINUS):
        out = [sum(u*x for u, x in zip(row, [0]*4+omega)) for row in v]
        need(out == [0]*4+omega, "R2 constant changed")
    need(rank(subtract(PLUS, MINUS)) == 1, "wrong update rank")
    a, b = gram(PLUS)
    c, d = gram(MINUS)
    need((rank(subtract(a, c)), rank(subtract(b, d))) == (2, 1), "Gram ranks")
    for v, signs, nullity in ((PLUS, [1]*4, 4), (MINUS, [1]*3+[-1], 3)):
        target = sorted(x for s in signs for x in roots2(s))
        for g in gram(v):
            need(len(g)-rank(g) == nullity, "nullity")
            for x, y in zip(eigenvalues(g), target):
                close(x, y)
        # d maps 33D inputs to 392D outputs for R=I, partial R=0.
        r = 33*(len(v)-nullity)
        need((392*len(v)-r)-(33*len(v)-r) == 359*len(v), "kernel balance")
    for sign, tr, det in ((1, 2, 0), (-1, 6, 4)):
        for g in gram(block(sign)):
            need((g[0][0]+g[1][1], g[0][0]*g[1][1]-g[0][1]*g[1][0]) ==
                 (tr, det), "wrong characteristic polynomial")
    print("R2: D=8, rank(delta V)=1; nullities 4,3; changed spectra {0,2}, {3 +/- sqrt(5)}")


def g(t, spatial):
    return fsum(exp(-BETA*(a*a+t*b*b)) for a, b in spatial)


def psi(t, spatial):
    return -BETA*t*fsum(b*b*exp(-BETA*(a*a+t*b*b)) for a, b in spatial)


def z_value(v, spatial):
    roots = eigenvalues(gram(v)[0])
    d = len(v)
    need(len(spatial) == 33 and min(roots) >= -1e-12, "invalid scene or spectrum")
    z = 359*d + 2*fsum(g(t, spatial) for t in roots)
    need(359*d <= z <= 425*d, "PE16")
    return z


def two_degrees(v, spatial):
    """Independent count in each spatial copy.

    For diagonal data the active part of d is [a I; b (I-V)].
    Retain the remaining 326D coordinates in the second degree.
    """
    d = len(v)
    t = matrix(d, lambda i, j: int(i == j)-v[i][j])
    zero, one = [], []
    for a, b in spatial:
        rows = matrix(d, lambda i, j: a if i == j else 0.)
        rows.extend([[b*x for x in row] for row in t])
        dt_d = matrix(d, lambda i, j: sum(row[i]*row[j] for row in rows))
        d_dt = matrix(2*d, lambda i, j: sum(x*y for x, y in zip(rows[i], rows[j])))
        zero.extend(eigenvalues(dt_d))
        one.extend(eigenvalues(d_dt))
    one.extend([0.] * (326*d))
    need((len(zero), len(one)) == (33*d, 392*d), "degree dimensions")
    tr0 = fsum(exp(-BETA*x) for x in zero)
    tr1 = fsum(exp(-BETA*x) for x in one)
    close(tr1-tr0, 359*d)
    return tr0+tr1


def block_trace(sign, left, right, spatial):
    """Tr L[psi(B)-psi(A)] by affine interpolation on two eigenvalues."""
    a, b = gram(block(sign))
    low, high = roots2(sign)
    slope = (psi(high, spatial)-psi(low, spatial))/(high-low)
    return slope*(left*(b[0][0]-a[0][0])+right*(b[1][1]-a[1][1]))


def predicted(v, credits, spatial):
    if len(v) == 2:
        tr = block_trace(v[1][1], *credits, spatial)
    else:
        # In the AB +/- BA basis both diagonal entries are the mean.
        # Off-block terms of L have zero trace against block diagonal psi.
        terms = [(1, credits[i], credits[4+i]) for i in (0, 3)]
        left = (credits[1]+credits[2])/2
        right = (credits[5]+credits[6])/2
        terms.extend(((1, left, right), (1 if v == PLUS else -1, left, right)))
        tr = fsum(block_trace(*item, spatial) for item in terms)
    return 4*tr/(BETA*z_value(v, spatial))


def finite_difference(v, credits, spatial, h):
    def heat(s):
        w = matrix(len(v), lambda i, j: v[i][j]*exp(s*(credits[i]-credits[j])))
        return log(z_value(w, spatial))/BETA
    return (8*(heat(h)-heat(-h))-(heat(2*h)-heat(-2*h)))/(12*h)


def check_heat():
    error, count = 0., 0
    for name, spatial in (("scalar", SCALAR), ("diagonal", DIAGONAL)):
        zp, zm = z_value(PLUS, spatial), z_value(MINUS, spatial)
        close(zp, two_degrees(PLUS, spatial))
        close(zm, two_degrees(MINUS, spatial))
        gap = 2*fsum(g(t, spatial) for t in roots2(1))-2*fsum(
            g(t, spatial) for t in roots2(-1))
        close(zp-zm, gap)
        need(0 < zp-zm < 66*rank(subtract(PLUS, MINUS)), "PE17 or strict sign")
        print(f"{name}: Z+={zp:.12g}, Z-={zm:.12g}, H(+) - H(-) = {log(zp/zm)/BETA:.12g}")
        for v in (block(1), block(-1), PLUS, MINUS):
            n = len(v)
            directions = ([1.]*n, [0.]*(n//2)+[1.]*(n//2),
                          [((7*j+1) % 11-5)/6 for j in range(n)])
            for k, credits in enumerate(directions):
                exact = predicted(v, credits, spatial)
                if k == 0:
                    need(exact == 0, "constant credit")
                if k == 1:
                    need(abs(exact) > 1e-5, "degenerate derivative test")
                for h in (1/512, 1/1024):
                    actual = finite_difference(v, credits, spatial, h)
                    close(actual, exact, 2e-9)
                    error = max(error, abs(actual-exact))
                    count += 1
    print(f"{count} centered five-point checks of DH; max absolute error {error:.3g}")


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a+b
    return a


def golden_sizes(length):
    """Counts by last bit, independent of the Fibonacci formula."""
    zeros, ones = 1, 0
    sizes = [1]
    for _ in range(length):
        zeros, ones = zeros+ones, zeros
        sizes.append(zeros+ones)
    return sizes


def dimensions(q, packets, births):
    n = len(packets)
    need(n and n == len(births) and all(h > 0 and h % 6 == 0 for h in packets),
         "bad packet schedule")
    need(all(b in (0, 1) for b in births), "birth count")
    length = sum(packets)
    counts = golden_sizes(length)
    d0 = (1 << q)*counts[length]
    need(d0 == (1 << q)*fib(length+2), "first stage")
    sizes = [d0]
    multiplicity = 1 << q
    remaining = length
    for j, (h, birth) in enumerate(zip(packets, births), 1):
        remaining -= h
        # Every admissible suffix with one retained boundary bit extends
        # backwards through a prefix of zeros.
        multiplicity *= 2 << birth
        d = multiplicity*counts[remaining+1]
        need(d == (1 << (q+j+sum(births[:j])))*fib(remaining+3), "working stage")
        need(d*fib(h) <= (2 << birth)*sizes[-1], "packet contraction")
        sizes.append(d)
    total = sum(sizes)+2*sizes[-1]
    need((total-d0)*fib(min(packets)) <= 12*d0, "two technical stages")
    return d0, total


def check_sizes():
    for length in (6, 12, 18):
        words = [""]
        for _ in range(length):
            words = [w+b for w in words for b in "01" if not (b == "1" and w.endswith("1"))]
        need(len(words) == fib(length+2), "raw golden enumeration")
        for cut in range(6, length+1, 6):
            retained = {w[cut-1:] for w in words}
            need(len(retained) == fib(length-cut+3), "boundary bit enumeration")
    cases = 0
    for n in range(1, 5):
        for hs in product((6, 12, 18), repeat=n):
            for births in product((0, 1), repeat=n):
                dimensions(4, hs, births)
                cases += 1
    for h in (6, 12, 24):
        pairs = []
        for n in (1, 2, 7, 20, 22, 44, 50):
            hs = [h*(51-n)] + [h]*(n-1)
            births = [int(j < 4) for j in range(n)]
            pairs.append(dimensions(4, hs, births))
        need(len({d0 for d0, _ in pairs}) == 1, "inconsistent initial dimension")
        for (d0, a), (_, b) in product(pairs, repeat=2):
            # PE18 followed by the common packet estimate.
            numerator = 66*(max(a, b)-d0) + 425*abs(a-b)
            need(numerator*fib(h) <= 491*12*min(a, b), "different N")
    print(f"{cases} exact schedules; shared H for N=1,2,7,20,22,44,50; two technical stages")


if __name__ == "__main__":
    check_rank()
    check_heat()
    check_sizes()
