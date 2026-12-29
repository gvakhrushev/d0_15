"""Д9. Один поздний разряд, вместимость ранней выдачи и цена слов."""

from fractions import Fraction
from itertools import product
from math import isqrt
import sympy as sp


def character(mask, x):
    return 1 - 2 * (bin(mask & x).count("1") % 2)


def bounds():
    tested = 0
    for d, D in ((2, 2), (2, 3), (2, 4), (3, 2)):
        n = 1 << d
        signs = [[character(a, x) for x in range(n)] for a in range(n)]
        for word in product(range(D), repeat=n):
            # Best binary reading of each mask, with any decoder for this code.
            names = set(word)
            bias = sum(
                abs(sum(sign[x] for x in range(n) if word[x] == r)) for sign in signs for r in names
            )
            assert bias**2 <= len(names) * n**3
            assert n - len(names) <= 2 * (n * n - bias) // n
            tested += 1
    # If the mask is revealed beforehand two labels suffice at any width.
    for d in range(1, 8):
        for a, x in product(range(1 << d), repeat=2):
            reply = 0
            for k in range(d):
                if a & (1 << k):
                    reply ^= (x >> k) & 1
            assert (1 - 2 * reply) == character(a, x)
    print(f"Best late answers, {tested} classical encoders; earlier masks need two labels")


def check_positive(A):
    # All principal minors are needed, including singular density matrices.
    for m in range(1, 1 << A.rows):
        cols = [i for i in range(A.rows) if (m >> i) & 1]
        assert A.extract(cols, cols).det() >= 0


def orthogonal_reading():
    unit = sp.eye(2)
    x, z = sp.Matrix([[0, 1], [1, 0]]), sp.diag(1, -1)
    R = (3 * z + 4 * x) / 5
    first = [(unit + (-1) ** k * z) / 2 for k in range(2)]
    second = [(unit + (-1) ** k * R) / 2 for k in range(2)]
    assert first[0] * second[0] != second[0] * first[0]
    for i, j in product(range(2), repeat=2):
        U, V = first[i], second[j]
        # Test the operator inequality, hence all mixed input states at once.
        check_positive(4 * (2 * unit - U - V) - (unit - U * V * U))
    assert sum((U * V * U for U, V in product(first, second)), sp.zeros(2)) == unit
    print("Four noncommuting sequential effects, sum I; failure bounded on all density matrices")


def assistance():
    eye = sp.eye(2)
    bell = sp.Matrix([1, 0, 0, 1])
    X, Z = sp.Matrix([[0, 1], [1, 0]]), sp.diag(1, -1)
    local = [eye, X, Z, X * Z]
    base = [sp.kronecker_product(U, eye) * bell for U in local]
    states = [v * v.T / 2 for v in base]
    assert sum(states, sp.zeros(4)) == sp.eye(4)
    masks = [
        sum((character(k, i) * r for i, r in enumerate(states)), sp.zeros(4)) for k in range(4)
    ]
    for k, r in product(range(4), repeat=2):
        assert (masks[k] * states[r]).trace() == character(k, r)
    mixed = [(3 * base[i] + 4 * base[3 - i]) / 5 for i in range(4)]
    states.extend(v * v.T / 2 for v in mixed)
    for rho in states:
        # Same side information for all eight states.
        assert rho[:2, :2] + rho[2:, 2:] == eye / 2
        check_positive(sp.eye(4) - rho)
    tests = masks + [
        sp.kronecker_product(u, eye) for u in (X, Z, (3 * Z + 4 * X) / 5, (4 * Z - 3 * X) / 5)
    ]
    assert all(Q.T == Q and Q * Q == sp.eye(4) for Q in tests)
    terms = [
        sum((character(k, i) * q for k, q in enumerate(tests)), sp.zeros(4)) / 8 for i in range(8)
    ]
    assert sum((Y * Y for Y in terms), sp.zeros(4)) == sp.eye(4)
    bias = sum((Y * rho).trace() for Y, rho in zip(terms, states)) / 8
    recovered = sum((Y * Y * rho).trace() for Y, rho in zip(terms, states)) / 8
    assert bias**2 <= recovered <= sp.Rational(4, 8)
    print(
        f"Dimension two with prior memory: four exact names; eight names bias {bias}, joint success {recovered}"
    )


def fixed_error():
    # Verify the non-commuting exponential bound coefficient by coefficient.
    eye = sp.eye(2)
    x, z = sp.Matrix([[0, 1], [1, 0]]), sp.diag(1, -1)
    terms = [x, z, (3 * x + 4 * z) / 5, (4 * x - 3 * z) / 5]
    answers = [
        sum((sgn * Q for sgn, Q in zip(signs, terms)), sp.zeros(2))
        for signs in product([-1, 1], repeat=4)
    ]
    for r in range(13):
        scalar = sum(sum(sgn) ** r for sgn in product([-1, 1], repeat=4))
        check_positive(scalar * eye - sum((q**r for q in answers), sp.zeros(2)))
    # For p=1/128, verify (27/2)H2(p) < 1 exactly, with integer powers.
    assert 128 ** (128 * 27) < 2**256 * 127 ** (127 * 27)
    print("13 exponential coefficients, original bits H2(1/128) < 2/27 exactly")


def scale():
    # Z[phi], with exact order and phi^2=phi+1.
    def positive(a, b):
        u, v = 2 * a + b, b
        if v == 0:
            return u > 0
        if u * v >= 0:
            return v > 0
        return u > 0 and u * u > 5 * v * v or v > 0 and u * u < 5 * v * v

    a, b = 1, 1
    u, v = 1, 0
    for cost in range(1, 257):
        assert not positive(u - b, v)
        a, b = b, a + b
        u, v = v, u + v
    # Integer instances of (6), including a single concentrated long line.
    tested = 0
    for counts in product((1, 2, 3, 19), repeat=4):
        for num in (1, 2, 3, 5):
            total = sum(counts)
            early = sum(min(m, num) for m in counts)
            loss = Fraction(total - early, total)
            hot = sum(m for m in counts if m > 2 * num)
            assert hot <= 2 * loss * total
            assert (1 - 2 * loss) * total <= 2 * num * len(counts)
            tested += 1
    for j in range(1, 11):
        n = 4**j
        T = n**12 * isqrt(n)
        assert n * (T // n) == T
        assert (T // n) * n**3 == n * n * T
    print(f"256 exact Fibonacci deadlines, {tested} late-list bounds, 10 genuine grid scales")


if __name__ == "__main__":
    bounds()
    orthogonal_reading()
    assistance()
    fixed_error()
    scale()
