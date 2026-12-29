"""One retained name, exact comparison counts, nonlinear coding obstructions."""

from collections import Counter
from itertools import product

from sympy import Matrix, diag, eye, zeros


def matrix_unit(n, i, j):
    return eye(n)[:, i] * eye(n)[j, :]


def adjoint(x):
    """Linear map on all letters, row-major coordinates."""
    n = x.rows
    return Matrix.hstack(
        *[
            (x * u - u * x).reshape(n**2, 1)
            for i, j in product(range(n), repeat=2)
            for u in (matrix_unit(n, i, j),)
        ]
    )


def frobenius_case():
    x = matrix_unit(2, 0, 1)
    t = adjoint(x)
    assert x**2 == zeros(2)
    assert (t.rank(), (t**2).rank(), (t**3).rank()) == (2, 1, 0)
    assert t * eye(2).reshape(4, 1) == t * x.reshape(4, 1) == zeros(4, 1)
    assert (x * x).trace() == 0 and (x.T * x).trace() == 1
    print("M2 nilpotent, ranks of ad and its powers: 2 1 0")


def matrices(n):
    x = diag(*range(n))
    y = eye(n)[list(range(1, n)) + [0], :]
    return x, y


def two_calls():
    for n in range(2, 8):
        x, y = matrices(n)
        a, b = adjoint(x), adjoint(y)
        assert n**2 - a.rank() == n
        assert n**2 - a.col_join(b).rank() == 1
    x = diag(-1, 0, 1)
    z = diag(1, -2, 1)
    assert x * z == z * x and z.trace() == (x * z).trace() == 0
    assert (z * matrix_unit(3, 0, 0)).trace() == 1
    print("M2..M7 dimensions invisible to X and to (X,Y): s and 1; M3 trace witness 1")


def exact_menu():
    """One comparison plus an arbitrary code. Count even when the grids overlap."""
    x, y = matrices(3)
    bases = [[matrix_unit(3, i, i) for i in range(3)], [eye(3), y, y**2]]
    q = 5
    n = q**3
    counts = [Counter(), Counter()]
    total = set()
    for i, u in enumerate((x, y)):
        maps = []
        for base in bases:
            values = [
                sum((a * r for a, r in zip(coeff, base)), zeros(3))
                for coeff in product(range(q), repeat=3)
            ]
            records = {tuple(b): tuple(u * b - b * u) for b in values}
            assert len(records) == n
            maps.append(records)
        assert len(set(maps[i].values())) == 1
        assert len(set(maps[1 - i].values())) > 1
        for one in maps[i]:
            for other, code in maps[1 - i].items():
                value = tuple(int(a + b) for a, b in zip(one, other))
                total.add(value)
                counts[i][(other, code)] += 1
        assert len(counts[i]) == n and set(counts[i].values()) == {n}
    assert len(total) < n**2
    upper = sum(sum(min(q * q, size) for size in c.values()) for c in counts)
    assert upper < n * n
    print(
        f"M3 adaptive menu q={q}: {n * n} preparations ({len(total)} distinct), "
        f"two q-valued counters cover at most {upper}"
    )


def precision_choice():
    """One bounded name depends on N. Use integer numerator of [X+Y/N,b]."""
    n, N = 3, 32
    x, y = matrices(n)
    a, b = adjoint(x), adjoint(y)
    scale = N * a + b
    assert scale.rank() == 6
    seen = set()
    old = Counter()
    for point in product(range(-1, 2), repeat=n * n):
        # b has numerator point and denominator N.
        comm = tuple(int(t) for t in scale * Matrix(point))
        code = (sum(point[:: n + 1]), comm)
        assert code not in seen
        seen.add(code)
        rounded = tuple((2 * t + N) // (2 * N) for t in comm)
        old[(code[0], rounded)] += 1
    assert max(old.values()) == 7
    assert len(old) == 3**6 * 7
    print(f"At scale 1/{N} only {len(old)} outputs, maximum multiplicity {max(old.values())}")
    print(f"M3 X+Y/{N}: {len(seen)} inputs decoded uniquely at denominator {N * N}")


def mul(a, b, p_square, q_square):
    """Signed group, signs in bit 2. Individual squares -1 are encoded by 1."""
    i, j, k, h = a & 1, (a >> 1) & 1, b & 1, (b >> 1) & 1
    return a ^ b ^ (4 * ((j * k + p_square * i * k + q_square * j * h) % 2))


def signatures():
    labels = tuple(range(8))
    signs = []
    for ps, qs in product(range(2), repeat=2):

        def op(a, b):
            return mul(a, b, ps, qs)

        for a, b, c in product(labels, repeat=3):
            assert op(a, op(b, c)) == op(op(a, b), c)
        table = [
            [(1 if op(i, j) == 0 else -1 if op(i, j) == 4 else 0) for j in range(4)]
            for i in range(4)
        ]
        assert abs(Matrix(table).det()) == 1
        signs.append(int(Matrix(table).trace()))
        left, right = [], []
        for i in range(4):

            def signed(b):
                return (-1 if b & 4 else 1) * eye(4)[:, b & 3]

            left.append(Matrix.hstack(*(signed(op(i, j)) for j in range(4))))
            right.append(Matrix.hstack(*(signed(op(j, i)) for j in range(4))))
        assert all((a - b).rank() == 2 for a, b in zip(left[1:], right[1:]))
        if not ps:
            assert op(1, 1) == 0
            assert op(1, 2) == op(op(0, 1), 2) != op(2, 1)
    assert signs == [2, 2, 2, -2]
    # Q8: check each response to each possible continuation by linear extension.
    assert (ps, qs) == (1, 1)
    p = left[1]
    for b, w in product(range(4), repeat=2):
        u, v = eye(4)[:, b], eye(4)[:, w]
        term = (v[3] * left[2] - v[2] * left[3]) / 2
        delta = (term * (p - right[1]) * u)[0]
        assert (left[b] * v)[0] == u[0] * v[0] - u[1] * v[1] - delta
    print(f"Signed groups: square sums {signs}, Q8 reconstruction for all 16 basis pairs")


if __name__ == "__main__":
    frobenius_case()
    two_calls()
    exact_menu()
    precision_choice()
    signatures()
