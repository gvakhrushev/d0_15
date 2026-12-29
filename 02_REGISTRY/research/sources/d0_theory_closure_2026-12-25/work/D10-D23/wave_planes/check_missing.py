"""Д19. Действительная недостающая строка на оси и её передача."""

from itertools import combinations, permutations, product

import sympy as sp


axes = range(4)
planes = list(combinations(axes, 2))
unit = sp.eye(4)


def blade(i, j):
    return unit[:, i] * unit[:, j].T - unit[:, j] * unit[:, i].T


def cross(v):
    a, b, c = v
    return sp.Matrix([[0, -c, b], [c, 0, -a], [-b, a, 0]])


def zero(v):
    for item in v:
        assert sp.expand(item) == 0, sp.factor(item)


def check_loops():
    # Все десять независимых компонент метрики. t = exp(i*q/2).
    g = sp.Matrix(4, 4, lambda i, j: sp.Symbol("g%d%d" % (min(i, j), max(i, j))))
    G = g[1:, 1:]
    b, u = g[1:, 0], G[:, 2]
    t = sp.Symbol("t", nonzero=True)
    sine = (t**2 - t**-2) / (2 * sp.I)

    # Весь проверяемый столбец (1) умножен на g33*sin(q).
    B = 2 * u * u.T - g[3, 3] * G
    a = sp.zeros(4)
    a[1:, 1:] = -sp.I * cross(b) * B
    X = [sp.zeros(4) for _ in axes]
    for r in range(1, 4):
        X[r][1:, 1:] = -sine * cross(B[r-1, :])
    assert sp.expand(a.trace()) == 0

    # Поляризуем действие из C2 SYMBOL, §1, со знаками обоих порядков.
    # Градиенты вычисляются в 16+1+24+4 независимых направлениях.
    rep = sp.zeros(4)
    scale = sp.S.Zero
    spin = [sp.zeros(4) for _ in axes]
    origin = sp.zeros(4, 1)
    pairs = {}
    for i, j in permutations(axes, 2):
        for si, sj in product((-1, 1), repeat=2):
            D = 4 * sp.Rational(si * sj, 32) * blade(i, j)  # H имеет множитель 4
            x = sp.zeros(4, 1)
            shift = sp.zeros(4, 1)
            test_log = sp.S.Zero
            links = []
            for r, sign in ((i, si), (j, sj), (i, -si), (j, -sj)):
                y = x + sign * unit[:, r]
                mid = (x + y) / 2
                phase = t**(x[0] + y[0])
                L = sign * phase * X[r]
                shift += sign * (t**(2*x[0]) + t**(2*y[0])) * a[:, r] / 2
                shift -= L * g * mid
                test_log += sp.I * (t**(-2*y[0]) - t**(-2*x[0]))
                links.append((r, sign / phase, L))
                x = y
            assert x.is_zero_matrix
            total = sum((L for _, _, L in links), sp.zeros(4))
            local_rep = sp.I * ((D.T * total).trace() * unit
                                - D * total.T - D.T * total)
            rep += local_rep
            # В пробе мерки сдвиг умножен на входное z = 0.
            # В угловой части сумма приращений мерки на петле равна 0.
            scale += test_log * (D.T * total).trace()
            local_origin = D.T * shift
            origin += local_origin
            local_spin = [sp.zeros(4) for _ in axes]
            before = sp.zeros(4)
            for r, test_phase, L in links:
                after = total - before - L
                local_spin[r] += test_phase * (g * before.T * D + D * after.T * g
                                               - a.T * D - D * a)
                before += L
            for r in axes:
                spin[r] += local_spin[r]
            # Обратная петля меняет знак клинка и порядок множителей.
            # В тех же кососимметричных пробах ответ должен совпасть.
            item = sp.Matrix([*local_rep, *local_origin] + [
                M[h, l] - M[l, h] for M in local_spin for h, l in planes
            ])
            pairs[i, j, si, sj] = item
            if i > j:
                zero(item - pairs[j, i, sj, si])

    zero(rep)
    zero([scale])
    zero(origin)
    for r in axes:
        for i, j in planes:
            row = spin[r][i, j] - spin[r][j, i]
            expected = 4 * sine * G.det() if (r, i, j) == (3, 1, 2) else 0
            zero([row - expected])
    assert len(pairs) == 48
    print("48 ordered signed loops, 24 reversal checks, 10 metric entries, 44 zero rows")
    print("scaled residual at W3[12] = +4*sin(q)*det(G)")


def check_transfer():
    c, b = sp.symbols("c b", nonzero=True)
    positive, negative = (1 + 1/c) / 4, (1 - 1/c) / 4
    zero([2*(positive + negative) - 1,
          positive/b - negative/b - 1/(2*b*c)])
    # Старое центральное приращение и две дочерние половины.
    left, center, right = sp.symbols("left center right")
    d = (right - left) / 2
    child = ((right + center)/2 - (left + center)/2) / 2
    zero([d - 2*child])
    h = sp.Symbol("h", positive=True)

    def diff(n):
        return (abs(n+1) - abs(n-1)) * h / 2

    zero([diff(1) - diff(0) - h])
    print("two active children out of eight: exact X, A, p, z transfer")
    print("piecewise linear interpolation: Delta0(delta_h |x0|)(0) = h")


def check_normals():
    normals = set()
    for seed in ((1, 1, 1), (2, 1, 1)):
        for i, j, k in permutations(seed):
            for a, b in product((-1, 1), repeat=2):
                normals.add((i, a*j, b*k))
    assert len(normals) == 16
    z = sp.Symbol("z")
    value = sp.prod(z**n[0] - 1 for n in normals)
    zero([value - (z-1)**12 * (z**2-1)**4])
    assert sp.expand(value.subs(z, sp.I)) != 0
    print("16 normals: P(z,1,1) = (z-1)^12*(z^2-1)^4")


if __name__ == "__main__":
    check_loops()
    check_transfer()
    check_normals()
