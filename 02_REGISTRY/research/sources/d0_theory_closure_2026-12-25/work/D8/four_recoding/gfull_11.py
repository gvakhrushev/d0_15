"""Exact calculation for FOUR_GFULL_RU §11."""

import sympy as S
from itertools import product, combinations

J = S.symbols("u:4", nonzero=True)


def power(q, coeff):
    return S.prod(q[i] ** coeff[i] for i in range(4))


for i, j in combinations(range(4), 2):
    for a, b in product([i, j], repeat=2):
        total = 0
        for sigma, tau, swap in product([1, -1], [1, -1], [False, True]):
            word = [(i, sigma), (j, tau), (i, -sigma), (j, -tau)]
            if swap:
                word = [(i, -s) for i, s in reversed(word)]
            p = [0] * 4
            var = []
            for ax, s in word:
                p[ax] += s
                q = power(J, p)
                # angular generator at positive edge initial position
                if s == 1:
                    q /= J[ax]
                var.append((s / q if ax == a else 0, s * q if ax == b else 0))
            total += (
                (-1 if swap else 1)
                * sigma
                * tau
                * sum(
                    var[t][0] * var[r][1] - var[t][1] * var[r][0]
                    for t in range(4)
                    for r in range(t + 1, 4)
                )
            )
        factor = 0 if a == b else (1 if a == i else -1) * (1 + J[a]) * (1 + 1 / J[b])
        assert S.expand(total - 4 * factor) == 0, (i, j, a, b, total, S.factor(total))
print("all 24 angular pair blocks checked")
