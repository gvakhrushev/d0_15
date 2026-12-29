"""Exact algebra of RARE_RU.md, no floating point or network access."""

import sympy as s
from itertools import combinations, product
from fractions import Fraction as Q

eye4 = s.eye(4)
idx = range(4)
r = [eye4[:, i] for i in idx]
pairs = list(combinations(idx, 2))
E = {(i, j): r[i] * r[j].T - r[j] * r[i].T for i, j in pairs}


def skew(M, i, j):
    return M[i, j] - M[j, i]


def wedge(u, v, G):
    return (u * v.T - v * u.T) * G


def comm(U, V):
    return U * V - V * U


def check_mask():
    p = s.symbols("p", real=True)
    G = s.diag(s.Matrix([[0, 1], [1, p]]), -1, -1)
    x = s.symbols("x:18", real=True)
    X = [s.zeros(4)] + [
        sum((x[k * 6 + col] * E[i, j] for col, (i, j) in enumerate(pairs)), s.zeros(4))
        for k in range(3)
    ]
    Z = [A * G for A in X]
    P = sum((X[i] * G * X[j] - X[j] * G * X[i])[i, j] for i, j in product(idx, repeat=2))
    c = [-1, 1, 1, 1]
    Y = [
        sum(
            c[i] * (Z[j][j, i] * int(col == i) - Z[j][i, i] * int(col == j))
            for j, i in product(idx, repeat=2)
        )
        for col in idx
    ]
    # Independently reconstruct the leading shift in each of the 48 true oriented loops.
    direct = s.zeros(4, 1)
    count = 0
    for (i, j), sg, th in product([(i, j) for i in idx for j in idx if i != j], (-1, 1), (-1, 1)):
        ang = s.zeros(4)
        sec = s.zeros(4, 1)
        phase = 1
        for d, t in ((i, sg), (j, th), (i, -sg), (j, -th)):
            # Mask only on axis 0 and Z_0=0, so backward and forward bases have same phase.
            gen = t * phase * Z[d]
            sec += t * (ang + gen / 2) * r[d]
            ang += gen
            phase *= c[d]
        direct += sg * th * (sec[i] * r[j] - sec[j] * r[i])
        count += 1
    assert s.simplify(direct - 8 * s.Matrix(Y)) == s.zeros(4, 1)
    M = s.linear_eq_to_matrix([P.diff(a) for a in x] + Y, x)[0]
    rows = (0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 15, 16, 19, 20, 21)
    cols = (0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 17)
    assert M.extract(rows, cols).det() == -110592
    a, b, v = s.symbols("a b v", real=True)
    ans = s.Matrix([0, a, b, 0, 0, v, 0, 0, -v, 0, 0, 0, 0, v, 0, 0, 0, 0])
    assert M * ans == s.zeros(M.rows, 1) and ans.jacobian([a, b, v]).rank() == 3
    W = [z.subs(dict(zip(x, ans))) for z in Z]
    assert comm(W[1], W[2]) * G.inv() == v**2 * E[0, 2]
    assert comm(W[1], W[3]) * G.inv() == v**2 * E[0, 3]
    assert comm(W[2], W[3]) == s.zeros(4)
    J = s.Matrix(4, 4, s.symbols("f:16"))

    def H(T):
        return J.trace() * T - J * T - T * J.T

    response = sum(skew(H(comm(W[i], W[j]) * G.inv()), i, j) for i, j in product(idx, repeat=2)) / 8
    assert s.simplify(response + v**2 * J[1, 0]) == 0
    print(
        "Null sheet: all",
        count,
        "oriented starting responses, symbolic minor -110592, three parameters and exact operator -v² J[1,0]",
    )
    # Same coefficient from true loop products expanded to second order in a formal variable.
    total = 0
    count = 0
    for i, j in product(idx, repeat=2):
        if i == j:
            continue
        for sg, th in product((-1, 1), repeat=2):
            primary = s.zeros(4)
            quadratic = s.zeros(4)
            phase = 1
            for d, t in ((i, sg), (j, th), (i, -sg), (j, -th)):
                gen = t * phase * W[d]
                quadratic += primary * gen + gen * gen / 2
                primary += gen
                phase *= c[d]
            total += sg * th * skew(H(quadratic * G.inv()), i, j) / 32
            count += 1
    assert s.simplify(total + v**2 * J[1, 0]) == 0
    print(
        "Actual Cayley germ on",
        count,
        "oriented loops: second coefficient has exactly the same sign and normalization",
    )


def shifts():
    # Coefficient of a single varied endpoint column in the shift at identity.
    count = 0
    for i, j in pairs:
        for sg, th in product((-1, 1), repeat=2):
            for a in idx:
                u = s.Matrix(s.symbols("u:4"))
                J = u * r[a].T
                X = s.Matrix(4, 4, s.symbols("M:16"))
                T = s.trace(J) * X - J * X - X * J.T
                if a in (i, j):
                    assert s.expand(skew(T, i, j)) == 0
                locations = {}
                x = (0,) * 4
                for k, t in ((i, sg), (j, th), (i, -sg), (j, -th)):
                    y = tuple(b + t * int(c == k) for c, b in enumerate(x))
                    if k == a:
                        for z in (x, y):
                            locations[z] = locations.get(z, 0) + t
                    x = y
                assert all(
                    sum(c for z, c in locations.items() if z[a] == d) == 0 for d in (-1, 0, 1)
                )
                count += 1
    print("Restricted column support and absence of normal differences:", count, "tests")


def three_plane():
    forms = [s.diag(1, -1, -1, -1), s.diag(s.Matrix([[0, 1], [1, 0]]), -1, -1)]
    S = eye4 + r[0] * r[1].T + 2 * r[1] * r[3].T
    forms.append(S.T * forms[0] * S)
    n = 0
    for G in forms:
        for A in combinations(idx, 3):
            u = G.inv()[:, A]
            B = u.T * G * u
            if not B.det():
                continue
            v = u * B.inv()
            J = [[wedge(u[:, i], u[:, j], G) for j in range(3)] for i in range(3)]
            for c in (s.Matrix([0, 1, 0]), s.Matrix([2, -1, 4])):
                w = u * c
                X = [wedge(w, v[:, i], G) for i in range(3)]
                for i in range(3):
                    assert sum((comm(J[i][j], X[j]) for j in range(3)), s.zeros(4)) == wedge(
                        w, u[:, i], G
                    )
                assert (
                    sum(-s.trace(wedge(w, u[:, i], G) * X[i]) / 2 for i in range(3))
                    == 2 * (w.T * G * w)[0]
                )
                n += 1
    print("Nondegenerate three-fold restricted torsion and trace equations:", n, "rational cases")


def cutoffs():
    def f(t, a):
        return min(1, max(0, 2 * abs(t) / a - 1))

    hs = [Q(2) ** k for k in range(-4, 6)]
    strokes = [Q(i, 4) for i in range(-32, 33)]
    n = 0
    for u, w in product(strokes, repeat=2):
        assert sum(a * abs(f(u, a) - f(w, a)) for a in hs) <= 2 * abs(u - w)
        assert sum(a * a * abs(f(u, a) - f(w, a)) for a in hs) <= 8 * abs(u - w) * (abs(u) + abs(w))
        n += 1
    print("Dyadic clipping bounds across arbitrary jumps:", n, "signed pairs")


if __name__ == "__main__":
    check_mask()
    shifts()
    three_plane()
    cutoffs()
