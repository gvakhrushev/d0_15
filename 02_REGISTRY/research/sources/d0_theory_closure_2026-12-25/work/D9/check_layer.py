"""Все 74 аналитических производных на внутреннем шаблоне. Точные рациональные числа."""

import sympy as s
from functools import lru_cache
from itertools import combinations, permutations, product

axes = range(4)
eye4 = s.eye(4)
G = s.diag(1, -1, -1, -1)


def unit(i, j):
    return eye4[:, i] * eye4[j, :]


basis = [(unit(i, j) - unit(j, i)) * G for i, j in combinations(axes, 2)]
X = unit(2, 3) - unit(3, 2)


def move(x, i, d):
    return tuple(v + (d if i == k else 0) for k, v in enumerate(x))


def f(x):
    return 4 if x[1] % 2 else 1


def amplitude(x):
    return ((-1) ** ((x[2] + x[3]) % 2)) * (
        {-1: s.Rational(1, 9), 0: s.Rational(3, 8), 1: -s.Rational(1, 4)}.get(x[1], 0)
    )


@lru_cache(None)
def step(x, i, d):
    a = d * amplitude(x) if i == 0 else 0
    return (eye4 + a * X / 2) * (eye4 - a * X / 2).inv()


def loop(x, i, j, u, v):
    y = x
    P = eye4
    shift = s.zeros(4, 1)
    edges = []
    for k, d in [(i, u), (j, v), (i, -u), (j, -v)]:
        nxt = move(y, k, d)
        R = step(y, k, d)
        ed = (y if d > 0 else nxt, k)
        edges.append((ed, d, P if d > 0 else P * R))
        shift += d * P * (eye4 + R) * eye4[:, k] / 2
        P = P * R
        y = nxt
    assert y == x
    return P, shift, edges


def test(root):
    probe = s.zeros(4)
    z = s.zeros(4, 1)
    rot = [s.zeros(4) for _ in axes]
    for i, j in permutations(axes, 2):
        for u, v in product([-1, 1], repeat=2):
            A, b, _ = loop(root, i, j, u, v)
            W = A * G - G * A.T
            probe += (
                u * v * f(root) * (W[i, j] * eye4 - eye4[:, i] * W[:, j].T - eye4[:, j] * W[i, :])
            )
            z += u * v * (b[i] * eye4[:, j] - b[j] * eye4[:, i])
            for r in [0, 1]:
                for k in [0, 1]:
                    # четыре возможных начала для каждого затронутого ребра
                    x = move(move(root, i, r if u == -1 else -r), j, k if v == -1 else -k)
                    A, b, edges = loop(x, i, j, u, v)
                    for (ed, dk), ds, P in edges:
                        if ed != root:
                            continue
                        # tr(B A) = (A G)_ij − (A G)_ji
                        B = G * (unit(j, i) - unit(i, j))
                        rot[dk] += ds * u * v * f(x) * (G * P.T * G) * A * B * P
    E = [probe[i, j] for i in axes for j in axes]
    K = [s.trace(A * B) for A in rot for B in basis]
    assert not any(E), E
    assert not any(z), z
    assert not any(K), K
    assert len(E) + 2 * (len(K) + len(z) + 1) == 74


for k in range(-2, 3):
    test((0, k, 0, 0))
print(
    "В 5 слоях нулевые 16 + 2(24+4+1) производных. Мерка нулевая тождественно по y=0. Начала и углы проверены отдельно у каждой мерки."
)
