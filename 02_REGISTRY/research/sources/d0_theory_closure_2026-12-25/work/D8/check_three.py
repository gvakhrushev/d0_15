"""Д8. Три сверки, две внутренние системы и точные показания на перегибе."""

from functools import lru_cache
from math import isqrt
from fractions import Fraction
from check_resonance import full
from check_record import identity, issued, original
from sympy import integer_nthroot
from sympy import Matrix, Poly, Rational as R, diag, expand, eye, symbols, zeros
from itertools import combinations

eye2 = eye(2)
zero2 = zeros(2)
J = Matrix([[0, 1], [-1, 0]])
A = (
    diag(eye2, -eye2),
    zero2.row_join(eye2).col_join(eye2.row_join(zero2)),
    zero2.row_join(J).col_join((-J).row_join(zero2)),
)
K = A[0] * A[1] * A[2]
assert K.T == -K and K * K.T == eye(4)
for i, U in enumerate(A):
    assert U.T == U and U * U == eye(4) and U * K == K * U
    assert all(U * V + V * U == zeros(4) for V in A[i + 1 :])
s = Matrix(symbols("s:4"))
B = Matrix.hstack(*(M * s for M in A + (K,)))
assert (B.T * B - s.dot(s) * eye(4)).applyfunc(expand) == zeros(4)
print("Clifford products and all projection identities: exact")

x = Matrix(symbols("x:4"))
e = symbols("e")
x3 = x.applyfunc(lambda v: v**3)
L = Matrix(4, 4, symbols("l:16"))
ss = e * x - e**3 * x3 / 6
D = eye(4) - e**2 * diag(*x.applyfunc(lambda v: v**2)) / 4
poly = expand(((D.trace() * eye(4) - D) * ss).dot(L * ss))
assert expand(poly.coeff(e, 2) - 3 * x.dot(L * x)) == 0
assert expand(4 * poly.coeff(e, 4) + x3.dot((L + 2 * L.T) * x) + x.dot(x) * x.dot(L * x)) == 0
x0 = x[:3, 0]
P = Poly(sum(x0) ** 3 * x0.dot(Matrix(symbols("b:3"))), *x0)
mat = Matrix(
    3,
    3,
    lambda i, j: P.coeff_monomial(tuple(1 + int(axis == i) for axis in range(3))).coeff(
        symbols("b:3")[j]
    ),
)
assert mat == 3 * (eye(3) + Matrix.ones(3, 3)) and mat.det() == 108
print("Fourth-order coefficient and cubic syzygy test: exact")

# Check the full gauge kernel, including the scalar row, in (6) RESONANCE.
cs = [R(3, 5), R(-5, 13), R(7, 25), R(-20, 29)]
ss = Matrix([R(-4, 5), R(12, 13), R(-24, 25), R(21, 29)])
DD = diag(*[(1 + c) / 2 for c in cs])
p = DD.trace() * ss - DD * ss
assert Matrix.hstack(ss, DD * ss).rank() == 2
E = Matrix([[1, 0, 1, 2], [1, 1, 0, -1], [0, 1, 1, 0], [1, -1, 1, 1]])
for G in (diag(1, -1, -1, -1), E.T * diag(1, -1, -1, -1) * E):
    assert G.det() != 0
    M = Matrix.vstack(*[(V * ss).T * G for V in A], p.T)
    assert M.det() != 0
    assert M[:, 0:4].rank() == 4
    for cut in combinations(A, 2):
        T = Matrix.vstack(*[(V * ss).T * G for V in cut], p.T)
        b = T.nullspace()[0]
        assert b != zeros(4, 1)
        B = b * ss.T
        dg = G * B + B.T * G
        psi = -ss.dot(b)
        assert dg != zeros(4)
        assert all((V * dg).trace() == 0 for V in cut)
        assert -DD * B.T * ss + (B * DD).trace() * ss + psi * p == zeros(4, 1)
        for j in range(4):
            for a, axis in combinations(range(4), 2):
                X = zeros(4)
                X[a, axis] = 1
                X[axis, a] = -1
                assert ss.dot((B.trace() * X - B * X - X * B.T)[:, j]) == 0
    projected = Matrix.hstack(ss, ss.applyfunc(lambda z: z**3))
    assert (projected.T * G.inv() * projected).det() != 0
print("Full three probes, every two-probe deletion, diagonal and mixed frames: exact")

# The critical probability factor for a translated rank-two spectrum.
for m in (4, 16, 36):

    def ipair(a, b):
        return ((a + b) % m, (2 * a + 3 * b) % m, a % m, b % m)

    orbit = {ipair(a, b) for a in range(m) for b in range(m)}
    assert len(orbit) == m * m
    assert R(len(orbit), m**4) * m**2 == 1
    assert R(len(orbit), m**4) < 1
print("Second moment versus occupied residue fraction: exact")


def full_rows(g):
    H = full(g, ss, cs)
    split = H[16:, 16:]
    assert split.shape == (29, 29) and split.to_DM().rank() == 29
    projected = zeros(3, 45)
    for i, v in enumerate(A):
        for j in range(16):
            frame = eye(4).col(j // 4) * eye(4).row(j % 4)
            projected[i, j] = ((g * frame + frame.T * g) * v).trace()
    assert H.to_DM().rank() == 36
    # After retaining the frame gauge, there must be just six null columns.
    assert H.col_join(projected).to_DM().rank() == 39
    for pair in combinations(range(3), 2):
        assert H.col_join(projected[list(pair), :]).to_DM().rank() == 38
    # Both stationary eliminations at zero wave number after scaling.
    z = Matrix([1, 2, -2, 3])
    xi = Matrix([0, 1, 1, 0])
    assert z.dot(xi) == 0 and xi.dot(g.inv() * xi) != 0
    H0 = full(g, xi, [R(1)] * 4)
    # Under the rescaling s/delta -> xi while a_j*s_i -> 0.
    # Isolate precisely the angular-y mixed block, the only one with a.
    angular_y = full(g, zeros(4, 1), [R(1)] * 4)[16:40, 41:]
    H0[16:40, 41:] = angular_y
    H0[41:, 16:40] = angular_y.T
    Xs = [(eye(4).col(i) * z.T - z * eye(4).row(i)) / 4 for i in range(4)]
    vect = Matrix(
        [Xs[i][a, b] for i in range(4) for a, b in combinations(range(4), 2)] + [0] + list(z)
    )
    assert H0[16:41, 16:] * vect == zeros(25, 1)
    assert vect.dot(H0[16:, 16:] * vect) / 2 == 3 * z.dot(g * z) / 8
    # Solve the independent equations for B, X and psi in the common sector.
    left = H0[:41, :41].row_join(-H0[:41, 41:] * z)
    solution = left.to_DM().to_field().rref()[0].to_Matrix()
    val = zeros(41, 1)
    for row in solution.tolist():
        pivot = next((i for i, n in enumerate(row) if n), None)
        if pivot is not None:
            assert pivot < 41
            val[pivot] = row[41]
    val = val.col_join(z)
    assert H0[:41, :] * val == zeros(41, 1)
    assert val.dot(H0 * val) / 2 == 3 * z.dot(g * z) / 8


for base in (diag(1, -1, -1, -1), E.T * diag(1, -1, -1, -1) * E):
    full_rows(base)
print("45+29 rows, common ranks 36 / 38 / 39, relative rank 29, two stationary forms: exact")


def cusp(n, k):
    """floor(n^6 * (1 + |k/n|^(2/3))) using only integers."""
    a = int(integer_nthroot(k * k * n**16, 3)[0])
    assert a**3 <= k * k * n**16 < (a + 1) ** 3
    return n**6 + a


def pulse(n, k):
    scale = n**6
    assert scale % 4 == 0 and isqrt(n) ** 2 == n

    @lru_cache(None)
    def read(x):
        odd = sum(a % 2 for a in x)
        assert odd in (0, 1)
        if odd:
            return (0,) * 74
        v = identity(scale)
        v[0] = cusp(n, k + x[0] // 2)
        v[2] = v[3] = scale // 4
        return tuple(v)

    rows, slots, _, missed = issued(n, markers, read)
    assert missed == [[], []]
    return Fraction(max(abs(v) for pair in rows for v in pair), slots)


markers = original.late_marker_table()
ratios = [pulse(n, k) for n in (64, 2304, 4**44) for k in (-1, 0, 1)]
print("Cusp, 1332 signed integer checks, worst fraction", float(max(ratios)))


def triple(n, k):
    a = Fraction(cusp(n, k), n**6)
    return (a * a + 1 - Fraction(1, 8), a / 2, a / 2)


# The other three coordinates are constant, hence each time offset has p^3 copies.
for p in (4, 4 * 16 * 4, 36 * 4 * 4):
    n = 16 * p
    left = triple(n, 0)
    right = triple(n, 1)
    for a in range(3):
        assert n * (right[a] - left[a]) > 0
        pos = sum(triple(n, k)[a] for k in range(p)) / p
        neg = sum(triple(n, -k)[a] for k in range(p)) / p
        assert pos == neg > left[a]
        assert sum(((a + 1) * k + (a + 1) * (-k)) for k in range(p)) == 0
for n in (4**6, 4**12, 4**36):
    assert all(
        n**3 * (v - u) ** 4 > Fraction(1, 32) * (integer_nthroot(n, 3)[0])
        for u, v in zip(triple(n, 0), triple(n, 1))
    )
print("Centered blocks, three integer levels and all three diverging fourth moments: exact")
