"""Точные проверки для роли знака в опытах LINE, SHELL и DIAL."""
from itertools import combinations_with_replacement, permutations, product
from fractions import Fraction as Q

ROLES = range(4)
NAMES = tuple(product(ROLES, range(2)))
STATES = tuple(product(range(2), NAMES))
START = (0, (0, 0))
TESTS = ((0, 1, 0), (0, 1, 2), (0, 2, 3))


def opposite(x):
    return (x[0], x[1] ^ 1)


def register(a, b, c):
    """Квадраты p,q заданы a,b. Третий представитель равен z^c pq."""
    def mul(x, y):
        i, u = x
        j, v = y
        change = ((i == 3) ^ (j == 3) ^ ((i ^ j) == 3)) * c
        s = ((i >> 1) * (j & 1)) ^ (a * (i & j & 1)) ^ (b * ((i & j) >> 1))
        return (i ^ j, u ^ v ^ s ^ change)

    for x, y, z in product(NAMES, repeat=3):
        assert mul(mul(x, y), z) == mul(x, mul(y, z))
    return mul


def choices(mul, i):
    """Все вторые входы из U^2=Z, без требования совпадения ролей."""
    x = (i, 0)
    for s, y in product(range(2), NAMES):
        if s:
            if mul(y, x) == (0, 1):
                yield (s, x, y)
        elif mul(x, x) == mul(y, y) == (0, 1):
            yield (s, x, y)


def play(mul, commands):
    def call(i, state):
        side, x = state
        s, a, b = commands[i]
        return (side ^ s, mul((a, b)[side], x))

    def compare(word, state=START):
        r, t, i = word
        a = call(r, call(t, call(i, state)))
        b = call(i, call(r, call(t, state)))
        return a, b

    def ok(word):
        a, b = compare(word)
        r, t, i = word
        return a == ((b[0], opposite(b[1])) if i in (r, t) and r != t else b)

    return call, compare, ok


def tables():
    survivors = set()
    counter = 0
    for a, b, c in product(range(2), repeat=3):
        mul = register(a, b, c)
        for cmd in product(*(choices(mul, i) for i in ROLES)):
            call, compare, ok = play(mul, cmd)
            if all(ok(t) for t in TESTS):
                assert (a, b) == (1, 1)
                s = cmd[1][0]
                assert all(cmd[i] == (s, (i, 0), (i, 1 ^ s)) for i in (1, 2, 3))
                survivors.add((c, s))
                for r, t, i in product(ROLES, repeat=3):
                    for state in STATES:
                        first, second = compare((r, t, i), state)
                        if r == t or i not in (r, t):
                            assert first == second
                        else:
                            assert first == (second[0], opposite(second[1]))
                            expected = call(t if i == r else r, state)
                            if i == t:
                                expected = (expected[0], opposite(expected[1]))
                            assert first == expected
            counter += 1
    assert survivors == set(product(range(2), repeat=2))
    print("all signed tables and second inputs", counter, "=> XXX, DDD for either orientation")


def smaller():
    mul = register(1, 1, 0)
    tests = [(r, t, i) for r in ROLES for t in ROLES for i in ROLES if r != t]
    errs = []
    for v in product((0, 1), repeat=3):
        if not any(v):
            continue
        cmd = [(1, (0, 0), (0, 1))]
        cmd += [(1 ^ v[i-1], (i, 0), (i, 0)) for i in (1, 2, 3)]
        _, _, ok = play(mul, cmd)
        errs.append({t for t in tests if not ok(t)})
    for a, b in combinations_with_replacement(tests, 2):
        assert any(not ({a, b} & bad) for bad in errs)
    print("two comparisons alone: always a counterexample under the first command right")

    # Одинаковые имена. На обоих входах даже сторона и знак
    # активного столбца согласованы с одной одиночной командой.
    cmd = ((1, (0, 0), (0, 1)), (1, (1, 0), (1, 0)),
           (0, (2, 0), (2, 1)), (0, (3, 0), (3, 0)))
    call, compare, ok = play(mul, cmd)
    for r, t, i in tests:
        signs = set()
        for state in STATES:
            f, g = compare((r, t, i), state)
            if f == g:
                signs.add(0)
                continue
            assert f == (g[0], opposite(g[1]))
            ref = call(r ^ t ^ i, state)
            assert f[0] == ref[0] and f[1][0] == ref[1][0]
            signs.add(1 if f == ref else -1)
        assert len(signs) == 1
    assert ok(TESTS[0]) and not ok(TESTS[1])
    print("OXDI: same signed names and metric, different off-plane loss")


def form():
    # Прямые копии знакового базиса. След формы обращения и
    # попарные произведения четырёх операторов считаются точно.
    for a, b in ((1, 1), (1, 0)):
        mul = register(a, b, 0)
        for extra in (1, 2, 4):
            basis = list(product(range(extra), ROLES))
            matrices = []
            for j in ROLES:
                t = (j, 0)
                inv = (j, mul(t, t)[1])
                col = []
                for e, i in basis:
                    x = mul(inv, (i, 0))
                    y = mul(t, (x[0], x[1] ^ mul(x, x)[1]))
                    col.append((e, y[0], (-1)**y[1]))
                matrices.append(col)
            d = len(basis)
            for i, j in product(ROLES, repeat=2):
                gram = sum(x[2]*y[2] for x, y in zip(matrices[i], matrices[j])
                           if x[:2] == y[:2])
                assert gram == d*(i == j)
                tr = sum(x[2] for x, y in zip(matrices[i], basis) if x[:2] == y)
                assert 2*abs(tr) == d
    print("inertia: four orthogonal operators, smaller multiplicity d/4 attained")

    perms = list(permutations(range(3)))
    def prod(x, y):
        return tuple(x[i] for i in y)
    assert any(prod(x, y) != prod(y, x) for x, y in product(perms, repeat=2))
    assert sum(prod(x, x) == perms[0] for x in perms) == 4
    print("S3 with separate signs: inversion inertia (5,1), no opposite name pair")


def shell():
    # Символ смешанного шаблона и сокращение второго порядка
    # для недиагональной положительной B в трёх измерениях.
    matrix = ((3, 1, 0), (1, 2, 0), (0, 0, 1))
    weights = [((1, 0, 0), 3), ((0, 1, 0), 2), ((0, 0, 1), 1),
               ((1, 1, 0), Q(1, 2)), ((1, -1, 0), -Q(1, 2))]
    ij = list(product(range(3), repeat=2))
    assert all(sum(w*v[i]*v[j] for v, w in weights) == matrix[i][j] for i, j in ij)
    inv = ((Q(2, 5), -Q(1, 5), 0), (-Q(1, 5), Q(3, 5), 0), (0, 0, 1))
    assert all(sum(matrix[i][k]*inv[k][j] for k in range(3)) == int(i == j)
               for i, j in ij)
    x = (2, 3, -1)
    y = [sum(row[j]*x[j] for j in range(3)) for row in inv]
    q = sum(u*v for u, v in zip(x, y))
    assert sum(matrix[i][j]*(3*y[i]*y[j]-q*inv[i][j]) for i, j in ij) == 0
    print("shell: mixed stencil moment and anisotropic harmonic contraction exact")


if __name__ == "__main__":
    form()
    smaller()
    tables()
    shell()
