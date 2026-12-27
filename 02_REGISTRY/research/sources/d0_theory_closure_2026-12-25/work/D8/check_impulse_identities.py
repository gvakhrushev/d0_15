"""Symbolic derivatives of the original 48 words for a linearly polarised null wave.

The letters a, b, p, q, c at three consecutive layers are algebraically independent.
Other components of the probe matrices are NOT restricted to the ansatz.
"""

import sympy as s
from itertools import product, combinations, permutations
from functools import lru_cache

axes = range(4)
h = s.symbols("h")
M = s.eye(4)
eta = s.diag(0, 0, -1, -1)
eta[0, 1] = eta[1, 0] = 1
D = {x: s.symbols(x + " " + x + "p " + x + "m") for x in "abpq"}
a, b, p, q = D.values()
c = s.symbols("c cp cm")
N = [s.zeros(4), s.zeros(4)]
for i in (2, 3):
    L = s.zeros(4)
    L[i, 0] = L[1, i] = 1
    assert L.T * eta + eta * L == s.zeros(4)
    assert L**3 == s.zeros(4)
    N.append(L)


def e(j):
    E = s.diag(1, 1, a[j], b[j])
    E[1, 0] = c[j]
    return E


@lru_cache(None)
def R(t, i, sg):
    if i in (0, 1):
        return M
    z = h * sg * (p if i == 2 else q)[t]
    return M + z * N[i] + z**2 / 2 * N[i] ** 2


def raw_rows(frame, rotation):
    # The same derivative routine for one or both transverse polarisations.
    count = 0
    K = [s.zeros(4) for i in axes]
    dY = s.zeros(4, 1)
    dE = s.zeros(4)
    for (i, j), x, y in product(permutations(axes, 2), (-1, 1), (-1, 1)):
        count += 1
        path = ((i, x), (j, y), (i, -x), (j, -y))
        ij = M[:, i] * M[:, j].T - M[:, j] * M[:, i].T
        for u in {0, -x} if i == 0 else {0, -y} if j == 0 else {0}:
            prefix = [M]
            rows = []
            B = frame(u).inv()
            v = frame(u).det()
            C = v * eta * B.T * ij.T * B  # tr(C A)
            t = u
            T = s.zeros(4, 1)
            for d, sg in path:
                r = rotation(t, d, sg)
                z = t + sg * int(d == 0)
                P = prefix[-1]
                T += h * sg * P * (frame(t)[:, d] + r * frame(z)[:, d]) / 2
                prefix.append(P * r)
                rows.append((d, sg, t if sg == 1 else z))
                t = z
            A = prefix[-1]
            for k, (d, sg, t) in enumerate(rows):
                if t != 0:
                    continue
                L = prefix[k + (sg == -1)]
                rr = M
                for direction, sign, row in rows[k + (sg == -1) :]:
                    rr = rr * rotation(row, direction, sign)
                K[d] += sg * x * y * (rr * C * L)
            if u == 0:
                dY += x * y * v * ij.T * B * T
                W = B * (A - M) * eta * B.T
                dE += x * y * v * ((ij.T * W).trace() * M - W * ij.T - W.T * ij)
    return count, K, dE, dY


def central(u):
    return (u[1] - u[-1]) / 2


def check():
    count, K, dE, dY = raw_rows(e, R)
    assert count == 48
    x, y, r, t = a[0], b[0], p[0], q[0]
    DAB = central([v * w for v, w in zip(a, b)])
    expected = {
        (1, 0, 1): 16 * (h * (x * t + y * r) - DAB),
        (2, 0, 2): 16 * (h * t - central(b)),
        (3, 0, 3): 16 * (h * r - central(a)),
    }
    for j, k in enumerate(K):
        for d, z in combinations(axes, 2):
            X = (M[:, d] * M[:, z].T - M[:, z] * M[:, d].T) * eta
            assert s.cancel((k * X).trace() - expected.get((j, d, z), 0)) == 0
    e_coeff = 16 * h * (x * central(q) + y * central(p))
    for i, j in product(axes, repeat=2):
        assert s.cancel(dE[j, i] - (e_coeff if (i, j) == (0, 1) else 0)) == 0
    y_coeff = (
        4
        * h
        * (x * (h * (q[1] + q[-1]) - 2 * central(b)) + y * (h * (p[1] + p[-1]) - 2 * central(a)))
    )
    assert (dY - y_coeff * M[:, 0]).applyfunc(s.cancel).is_zero_matrix
    # The ruler multiplies the linear shift, which pairs with the zero inlet.
    print("48 ordered signed loops: 16 frame, 24 spin and 4 inlet identities exact per ruler")
    print("Only J01, X1/01, X2/02, X3/03 and inlet 0 can have nonzero coefficients")


if __name__ == "__main__":
    check()
