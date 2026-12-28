"""Д4. Восемь чтений грани, поляризация C2 и ненулевой гладкий исход."""

from hashlib import sha256
from itertools import product
from pathlib import Path
import subprocess
import sympy as sp

here = Path(__file__).resolve().parent
ref = "e9cc504e104f3378d4c4b54fc6c1c9fc94476bc1"
name = "02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C2/c2_symbol.py"
digest = "85751b00662d3c6ad564d8adae5ceba098b8e18470c257f8773c368aaeebab56"
path = here.parent / "C2" / "c2_symbol.py"
if path.is_file() and sha256(path.read_bytes()).hexdigest() == digest:
    src = path.read_bytes()
else:
    src = subprocess.check_output(["git", "show", ref + ":" + name], cwd=here)
if sha256(src).hexdigest() != digest:
    raise ValueError("C2 source differs")
ns = {"__name__": "c2_frozen"}
exec(compile(src, name, "exec"), ns)


eye = sp.eye(4)
eta = sp.diag(1, -1, -1, -1)
a, b, c, d = sp.symbols("a b c d", real=True)


def rot(x, y):
    r = sp.eye(4)
    r[1:3, 1:3] = sp.Matrix([[x, -y], [y, x]])
    return r


A = rot(a, b)
B = rot(c, d)


def mix(p, j):
    return eye[:, j] * eye[:, p].T - eta[p, p] * eta[j, j] * eye[:, p] * eye[:, j].T


def face(p, i):
    J = eye[:, i] * eye[:, p].T - eye[:, p] * eye[:, i].T
    path = [(p, 1, A), (i, 1, eye), (p, -1, B.T), (i, -1, eye)]
    grad = sp.zeros(4, 4)
    origin = sp.zeros(4, 4)
    for start, sg in product(range(4), (1, -1)):
        pref = eye
        edges = []
        tau = sp.zeros(4, 1)
        for k in range(4):
            r = (start + sg * k - int(sg == -1)) % 4
            t, v, R = path[r]
            V = pref * (R if sg == 1 else R.T)
            tau += sg * v * (pref + V) * eye[:, t] / 2
            edges.append((r, v * sg, pref if v * sg > 0 else V))
            pref = V
        origin[:, start] += sg * J * tau
        for r, v, W in edges:
            for col in (1, 2):
                grad[col, r] += (
                    sg * v * sp.trace(J * W * mix(p, col) * W.T * pref * eta)
                )
    return grad, origin


gb = sp.groebner([a * a + b * b - 1, c * c + d * d - 1], b, d, a, c)


def reduce_unit(x):
    return gb.reduce(sp.expand(x))[1]


def test_faces():
    u, v, pv = (a * c + b * d, b * c - a * d, a + c)
    C = 1 + u + pv
    for p, i in product((0, 3), (1, 2)):
        grad, origin = face(p, i)
        target = sp.zeros(4)
        for j, y in enumerate([b + d + v, -b - d, -b - d + v, -b - d]):
            target[:, j] = -4 * eta[p, p] * rot(C if j < 2 else -C, y) * eye[:, i]
        t = eye[:, p] * sp.Matrix([[1, -1, -1, 1]]) * (1 + u - pv)
        assert (grad - target).applyfunc(reduce_unit).is_zero_matrix
        assert (origin - t).applyfunc(reduce_unit).is_zero_matrix
        assert (
            not (grad - target.subs({b: -b, d: -d}))
            .applyfunc(reduce_unit)
            .is_zero_matrix
        )
    print(
        "4 mixed planes, 4 starts and both orders: all mixed angle columns and shifts; inverse sign caught"
    )


def linear():
    s = sp.symbols("s:4")
    h = sp.symbols("C:4")
    t = sp.symbols("t:4")
    a, b, d = sp.symbols("a b d", positive=True)
    g = sp.diag(a, -b, -b, -d)
    H = ns["compact"](g, s, h, t)
    L = [20, 26, 32, 38]
    A, B, D, f = sp.symbols("A B D f")
    w = sp.symbols("w:4")
    z = sp.symbols("z:4")
    M = H[:, [0, 5, 10, 15, 16] + L + [41, 42, 43, 44]] * sp.Matrix(
        (A, B, B, D, f) + w + z
    )
    pairs = ns["pairs"]

    def K(j, k, col):
        return M[17 + 6 * j + pairs.index((k, col))]

    assert K(1, 0, 2) == -2 * b * w[0] and K(1, 2, 3) == 2 * b * w[3]
    R = range(4)
    F = {A: 0, B: 0, D: 0}
    for r in R:
        for j in R if r in (0, 3) else [3 - r]:
            if j == r:
                continue
            k, col = sorted((j, r))
            test = K(j, k, col).subs(F)
            y = (1 - 2 * h[r]) * g[r, r] * z[r] + s[r] * g[j, j] * t[j] * z[j] / 2
            assert (test - y).expand() == 0 or (test + y).expand() == 0
    assert (M[16] + sum(s[i] * z[i] * (sum(h) - h[i]) for i in R)).expand() == 0
    assert (
        sp.factor(M[0].subs({v: 0 for v in z}) + 2 * (s[1] * w[2] - s[2] * w[1])) == 0
    )
    # Disconnect different cross derivatives and eliminate all algebraic rows.
    U, V = sp.symbols("U:4"), sp.symbols("V:4")
    W, X = sp.symbols("W:4"), sp.symbols("X:4")
    P = M[17:45, :].subs(dict.fromkeys(h, 1) | dict.fromkeys(t, 0))
    P = P.applyfunc(
        lambda expr: sp.expand(expr).subs(
            {s[i] * r: q[i] for r, q in zip([A, B, D, f], [U, V, W, X]) for i in R}
        )
    )
    cols = U[1:] + W[:3] + V + w + z
    P0, P1 = sp.linear_eq_to_matrix(P, cols)
    conditions = {U[i]: -X[i] for i in (1, 2, 3)} | {W[i]: -X[i] for i in (0, 1, 2)}
    conditions.update({z[i]: 4 * X[i] / g[i, i] for i in R})
    conditions.update(
        {
            V[0]: -X[0],
            V[3]: -X[3],
            w[0]: 0,
            w[3]: 0,
            w[1]: -(V[2] + X[2]) / b,
            w[2]: (V[1] + X[1]) / b,
        }
    )
    assert P.subs(conditions).applyfunc(sp.cancel).is_zero_matrix
    assert P0.rank() == len(cols) - 2
    print(
        "C2: separated critical rows verified; low algebra rank",
        P0.rank(),
        "/",
        len(cols),
        "free transverse B1,B2",
    )

    def rank(x, g):
        H = ns["compact"](
            g, [2 * v / (1 + v * v) for v in x], [1 / (1 + v * v) for v in x], x
        )
        NN = H[:, [0, 5, 10, 15, 16] + L + [41, 42, 43, 44]]
        N = NN[:, [0, 2, 3] + list(range(4, 13))]
        N[:, 1] += NN[:, 1]
        return N.rank(), N[16:, 3:].rank()

    crit = sp.sqrt(2) / 2
    x = [crit] * 4
    assert rank(x, sp.diag(1, -3, -3, -3)) == (12, 8)
    assert rank([2 * u / (1 - u * u) for u in x], sp.diag(1, -3, -3, -3)) == (12, 9)
    print("cos k=1/3, g=(1,-3,-3,-3): plus 12, minus 8; doubled minus 9")


def plus_check():
    # Extra columns keep A and D whenever gradients along their own axes are missing.
    g = sp.diag(1, -4, -4, -9)
    s = sp.symbols("s:4")
    t = sp.symbols("t:4")
    C = sp.symbols("C:4")
    M = ns["compact"](g, s, C, t)
    w = [20, 26, 32, 38]
    rest = M[:, [5, 16] + w + list(range(41, 45))]
    rest[:, 0] += M[:, 10]
    N = sp.zeros(45, 16)
    idx = 10
    N[:45, :10] = rest
    for i, indices in [(0, [1, 2, 3]), (15, [0, 1, 2])]:
        for j, r in enumerate(indices):
            N[:45, idx + j] = M[:, i].diff(s[r])
        idx += 3
    for mask in range(1, 16):
        x = [sp.Rational(j + 1, 2) if mask >> j & 1 else sp.S.Zero for j in range(4)]
        q = N.subs(
            dict(zip(t, x))
            | dict(zip(s, [2 * z / (1 + z * z) for z in x]))
            | dict(zip(C, [1 / (1 + z * z) for z in x]))
        )
        assert q.rank() == 16
    print("separated cross derivatives: rank 16 on all 15 supports")


def record(n, bad):
    from fractions import Fraction as Q
    from functools import lru_cache
    from mass_rows import UNIT, all_tests, sqrt_round
    import numpy as np

    M = n**6

    @lru_cache(None)
    def node(x, meter):
        v = Q(x[0] + x[1], n)
        H = 1 + v + bad * v * v
        v0 = sqrt_round(4 * M * M * (1 + 2 * bad * v) ** 2 / H**3)
        return (
            UNIT * sqrt_round(M * M * H),
            sqrt_round(M * M / H),
            np.array([-v0, v0, 0, 0], dtype=object),
        )

    cut, worst, fail, values = all_tests(n, "circle", (node, lambda x, a, i: [0] * 6))
    assert len(values) == 148 and bool(fail) == bool(bad)
    print(
        "n",
        n,
        "H=1+u+" + str(bad) + "u^2",
        "max/threshold %.6g" % float(max(worst.values()) / cut),
        "fail",
        len(fail),
        "/148",
    )


if __name__ == "__main__":
    test_faces()
    linear()
    plus_check()
    for n, bad in product((64, 256), (0, 1)):
        record(n, bad)
