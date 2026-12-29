"""B44, input 2. Integer tests and the rank of the single-site calibration.

The only real numbers needed for the input letters are computed by integer
root bounds and rational arithmetic. No samples of a continuum solution
are used to calculate ranks.
"""
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import isqrt

import numpy as np
import sympy as sp

from check_anti import GEN, I, NINE, R, Z, issue, move, rounded, sums, verdict

PAIR = tuple(combinations_with_replacement(R, 2))
ENTRIES = tuple(product(R, PAIR))
P = sp.Matrix([[1, sp.Rational(1, 2), 0, 0], [-1, sp.Rational(1, 2), 0, 0],
               [0, 0, 1, 0], [0, 0, 0, 1]])
ETA = sp.diag(1, -1, -1, -1)
G0 = P.T*ETA*P
MOD = 1009


def exponent(i, j):
    return pow(3, int(4*i+j), 17)


def monomial(k, coeff=1):
    out = np.zeros(81, dtype=np.int64)
    out[k] = coeff
    return out


def times(a, b):
    """Polynomial multiplication modulo t^81-2 and MOD."""
    ab = np.convolve(a, b)
    c = ab[:81].copy()
    c[:80] += 2 * ab[81:]
    return c % MOD


def det(a):
    if len(a) == 1:
        return a[0][0]
    return sum((-1)**i * times(v, det([row[:i]+row[i+1:] for row in a[1:]]))
               for i, v in enumerate(a[0])) % MOD


def elimination(vectors):
    a = np.array(vectors, dtype=np.int64) % MOD
    size = len(a)
    assert a.shape == (size, size)
    value = 1
    for j in range(size):
        pivot = next(i for i in range(j, size) if a[i, j])
        if pivot != j:
            a[[pivot, j]] = a[[j, pivot]]
            value = -value
        value = (value * int(a[j, j])) % MOD
        a[j] = a[j] * pow(int(a[j, j]), -1, MOD) % MOD
        a[j+1:] = (a[j+1:] - a[j+1:, j:j+1] * a[j]) % MOD
    return value


def check_ranks():
    assert len(ENTRIES) == 40
    # For the cubic flat preparation each symmetric pair has its own row
    # (output coordinate, power), including the four doubled diagonal tests.
    slots = [(r//3, r % 3) for r in range(10)]
    assert len(set(slots)) == len(PAIR) and max(r for r, _ in slots) == 3
    assert {k+1 for k, _ in enumerate(ENTRIES)} == set(range(1, 41))
    print("Flat. 10 independent pair slots over Q in degree 3, 1+40 powers in degree 41.")
    assert all(MOD % i for i in range(2, isqrt(MOD)+1))
    b = [[monomial(0, 512*int(i == j)) + monomial(exponent(i, j)) for j in R] for i in R]
    # Column 1 of adj(B), with 0-based indexing.
    w = [(-1)**(1+i) * det([row[:i]+row[i+1:] for k, row in enumerate(b) if k != 1])
         for i in R]
    d = det(b)
    for j in R:
        assert np.array_equal(sum(times(b[j][k], w[k]) for k in R) % MOD, d * int(j == 1))
    g = {(i, j): (times(b[0][i], b[1][j]) + times(b[1][i], b[0][j])
                   - times(b[2][i], b[2][j]) - times(b[3][i], b[3][j])) % MOD
         for i, j in PAIR}
    vectors = ([d] + [times(d, monomial(k+41)) for k in range(40)]
               + [times(w[a], g[i, j]) for a, (i, j) in ENTRIES])
    minor = elimination(vectors)
    assert minor == 99
    # Check the trace reversal used in passing from g tensor u to the two jets.
    def trace(v, i):
        return sum(v[a, tuple(sorted((i, a)))] for a in R)
    v = dict(zip(ENTRIES, vectors[41:]))
    c = {(a, (i, j)): int(i == a)*trace(v, j) + int(j == a)*trace(v, i) - v[a, (i, j)]
         for a, (i, j) in ENTRIES}
    assert all(np.array_equal(trace(c, j), 4*trace(v, j)) for j in R)
    # Exact columns 1, 512*A_m multiplied by det(B_*).
    jets = [d] + [8*vectors[r+1] + l*c[key]
                  for l in (1, 0) for r, key in enumerate(ENTRIES)]
    assert elimination(jets) != 0
    print(f"Joint. det = {minor} mod {MOD}, rank 81; both scalar jets have full joint rank.")


def read_flat(n, kind, site=0):
    m = n**6

    @lru_cache(None)
    def read(y):
        x = sp.Matrix(y)/(2*n)
        if kind == "radial":
            x += I[:, site]/64
            e = (1+x.dot(x))*I + 2*x*x.T
        else:
            assert kind == "cross"
            # X_2=x_2+x_0*x_1+x_2*x_3.
            e = I + I[:, 2]*sp.Matrix([[x[1], x[0], x[3], x[2]]])
        assert all((m*v).is_Integer for v in e)
        return tuple(int(m*v) for v in e) + (0,)*48 + (m, m) + (0,)*8
    return read


@lru_cache(None)
def coefficient(d, k, N):
    """Return t^k to within 1/N, t is the positive real root of t^d=2."""
    return sp.Rational(sp.integer_nthroot(2**k * N**d, d)[0], N)


def calibrated(n, d, extra=0):
    # p=dX0+extra*dX1.  extra=0 for the degree-81 rank certificate.
    alpha = I[:, 0] + extra*I[:, 1]
    w = G0.inv()*alpha
    assert (alpha.T*w)[0] == 2*extra
    m, N = n**6, n**10
    B = I.copy()
    tensors = [sp.zeros(4) for _ in R]
    if d == 3:
        for j, (i, k) in enumerate(PAIR):
            a = j//3
            tensors[a][i, k] = tensors[a][k, i] = coefficient(d, j % 3, N)/64
    else:
        assert d in (41, 81)
        for j, (a, (i, k)) in enumerate(ENTRIES):
            p = j + (1 if d == 41 else 41)
            tensors[a][i, k] = tensors[a][k, i] = coefficient(d, p, N)/64
        if d == 81:
            B += sp.Matrix(4, 4, lambda i, j: coefficient(d, exponent(i, j), N)/512)

    @lru_cache(None)
    def read(y):
        x = sp.Matrix(y)/(2*n)
        U = sp.Matrix.vstack(*[x.T*A for A in tensors])
        DX = B*(I+U)
        if d != 81:
            return tuple(rounded(a*m) for a in DX) + (0,)*48 + (m, m) + (0,)*8
        X = B*(I + U/2)*x
        z = 1 + (alpha.T*X)[0]
        assert sp.Rational(3, 4) < z < sp.Rational(5, 4)
        f = sp.Rational(isqrt(int(sp.floor(N*N*z))), N)
        assert f*f <= z < (f+sp.Rational(1, N))**2
        frame = f*P*DX
        angular = []
        for i in R:
            v = DX[:, i]
            omega = P*(v*alpha.T - w*v.T*G0)*P.inv()/z
            coeff = [sp.trace(omega.T*g)/2 for g in GEN]
            assert sum((a*g for a, g in zip(coeff, GEN)), sp.zeros(4)) == omega
            angular.extend(rounded(m*a/n) for a in coeff)
        raw = ([rounded(v*m) for v in frame] + angular + [0]*24
               + [rounded(m*f), rounded(m/f)]
               + [rounded(sign*2*m*v/f**3) for sign in (1, -1) for v in P*w])
        assert len(raw) == 74 and max(map(abs, raw))+1 < 8*m
        return tuple(raw)

    return read


def check_letters(n, read):
    rows, delivered = issue(n, read)
    assert all(abs(v)*8*isqrt(n) <= 9 for row in rows for v in row)
    for a in (0, 1):
        matrices = sums(n, read, delivered, a)
        assert all(not verdict(n, matrices[w][:, i], k=0) for w in NINE for i in R)
        assert all(n*n*abs(z) < 8 for mat in matrices.values() for z in mat)


def test_or(n):
    labels = []
    for r in range(5):
        read = read_flat(n, "cross" if r == 4 else "radial", site=r)
        check_letters(n, read)
        old = sp.Matrix(4, 4, read(Z)[:16])
        def increment(i, j):
            return (old.inv()*sp.Matrix(4, 4, read(move(Z, i, 2))[:16])-I)[:, j]
        c = increment(0, 1)
        d = increment(2, 3)
        results = tuple(not verdict(n, 8*v, verify=True, k=0) for v in [c, d])
        assert results == ((False, True) if r < 2 else (True, False) if r < 4 else (False, False))
        if r == 4:
            assert c == d == I[:, 2]/n
        labels.append(''.join(str(int(x)) for x in results))
    print(f"n={n}, 148 and 36 x 2 pass on all 5. Two answers {', '.join(labels)}. OR = 11110.")


if __name__ == "__main__":
    check_ranks()
    test_or(4096)
    for degree in (3, 41, 81):
        read = calibrated(256, degree)
        check_letters(256, read)
        print(f"n=256, degree {degree}. Both edits of all 74 letters and 36 x 2 pass.")

    for extra in (-1, 1):
        check_letters(256, calibrated(256, 81, extra))
        print(f"n=256, squared length {2*extra}. Both edits of all 74 letters and 36 x 2 pass.")
