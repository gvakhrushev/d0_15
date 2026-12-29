"""Exact checks for the three-mark test in roles/RESULT_RU.md. Run with -B."""

from itertools import product
from sympy import Matrix, Rational as Q, diag, eye, zeros


def unit(n, i, j):
    m = zeros(n)
    m[i, j] = 1
    return m


def units(n):
    return [unit(n, i, j) for i, j in product(range(n), repeat=2)]


def table(xs, pairing):
    return Matrix([[pairing(x, y) for y in xs] for x in xs])


def form(a):
    return lambda x, y: (a * (x * y - y * x)).trace()


def sign_test():
    p = diag(1, 0)
    for f in [Q(0), Q(1, 5), Q(1, 2), Q(4, 5), Q(1), Q(2)]:
        q = Matrix([[f, 1], [f * (1 - f), 1 - f]])
        assert p**2 == p and q**2 == q and (p * q).trace() == f
        X, Y = 2 * p - eye(2), 2 * q - eye(2)
        J, r = (X * Y - Y * X) / 2, 2 * f - 1
        g = table([eye(2), X, Y, J], lambda x, y: (x * y).trace() / 2)
        assert g == diag(1, Matrix([[1, r], [r, 1]]), r**2 - 1)
        assert g.det() == -16 * f**2 * (1 - f)**2
        assert (g.rank() == 4 and g[3, 3] < 0) == (0 < f < 1)
        D = form(eye(2) + J / 2)
        assert D(X, Y) / 2 == r**2 - 1
    q = Matrix([[1, 1], [1, 1]]) / 2
    X, Y = 2 * p - eye(2), 2 * q - eye(2)
    J = (X * Y - Y * X) / 2
    assert table([eye(2), X, Y, J], lambda x, y: (x * y).trace() / 2) == diag(1, 1, 1, -1)
    assert form(eye(2) + J / 2)(X, Y) == -2
    print("Защёлки при f = 0, 1/5, 1/2, 4/5, 1, 2. При f = 1/2 получено (1,1,1,-1).")


def common_scale():
    # Check the alternating identity behind (3), including a nilpotent source.
    xs = units(2)
    for a in [diag(1, 0), xs[1], xs[1] - xs[2]]:
        D = form(a)
        assert table(xs, D).rank() == 2
        t, b = next((u, v) for u, v in product(xs, repeat=2) if D(u, v) > 0)
        k = D(t, b)
        basis = [eye(2), a, t, b]
        assert table(basis, lambda x, y: (x * y).trace()).rank() == 4
        for x, y in product(xs, repeat=2):
            assert k * D(x, y) == D(t, x) * D(b, y) - D(t, y) * D(b, x)
        gram = Matrix([[D(t, t), D(t, b)], [D(b, t), D(b, b)]])
        coords = lambda u: gram.inv() * Matrix([D(t, u), D(b, u)])
        for c in [eye(2), a]:
            L = Matrix.hstack(coords(c * t), coords(c * b))
            R = Matrix.hstack(coords(t * c), coords(b * c))
            assert R == L.trace() * eye(2) - L
    print("M₂. Формула общей шкалы и оба действия для трёх источников, включая нильпотентный.")


def alphabet():
    # A multiplicative alphabet. Atoms only vs positive equal-size mixtures.
    xs = units(3)
    atoms = [zeros(3), eye(3), *xs]
    assert all(u * v in atoms for u, v in product(atoms, repeat=2))
    a, t, u, v, w = [xs[i] for i in [0, 1, 2, 3, 6]]
    D = form(a)
    assert table(xs, lambda x, y: (x * y).trace()).rank() == 9
    assert table(xs, D).rank() == 4
    assert max(sum(1 for z in atoms if D(s, z) > 0) for s in atoms) == 1
    marks = [[v, u, u, w], [v, u, w, w, t, t], [v, t]]
    samples = [m + [eye(3)] * (6 - len(m)) for m in marks]
    assert all(len(m) == 6 and all(e in atoms for e in m) for m in samples)
    x, y, z = [sum(m, zeros(3)) / 6 for m in samples]
    side = [D(t, h) for h in (x, y, z)]
    circle = [D(x, y), D(y, z), D(z, x)]
    assert side == [Q(1, 6)] * 3 and circle == [Q(1, 36)] * 3
    assert all(D(t, h) > 0 for h in (x, y, z))
    b = (x + y + z) / 3
    for n in (2, 17, 1024):
        m = [b + (h - b) / n for h in (x, y, z)]
        assert [D(m[i], m[(i + 1) % 3]) for i in range(3)] == [Q(1, 36 * n**2)] * 3
    print(f"M₃. На 11 отдельных буквах цикла нет. На смесях по 6 букв опора {side}, цикл {circle}.")


def invisible():
    xs = [diag(m, 0) for m in units(2)] + [diag(0, 0, 1)]
    B = lambda x, y: (x * y).trace() / 3
    assert table(xs, B).rank() == 5
    a, hidden = xs[0], xs[-1]
    assert B(hidden, hidden) == Q(1, 3)
    assert table(xs, form(a)).rank() == 2
    # Column z goes to every commutator [uzv,y]. Its kernel is the all-source K.
    rows = []
    for u, v, y in product(xs, repeat=3):
        cols = []
        for z in xs:
            m = u * z * v
            cols.append((m * y - y * m).reshape(9, 1))
        rows.append(Matrix.hstack(*cols))
    K = Matrix.vstack(*rows).nullspace()
    assert K == [eye(5)[:, 4]]
    print("M₂ ⊕ ℝ. Абсолютный ранг 5, по всем перестановкам и обрамлениям 4. Пятая цена 1/3.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Для проверки нужны включённые assert.")
    sign_test()
    common_scale()
    alphabet()
    invisible()
