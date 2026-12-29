"""Д4. Оба порядка смешанной петли. Вариация и добавление активного угла."""

from itertools import combinations, permutations, product
import sympy as s

from two_curls import H

e = s.eye(4)
eta = s.diag(-1, -1, -1, 1)
A = s.diag(1, 1, 1, 0)
identity = s.eye(3)
pairs = list(combinations(range(4), 2))


def skew(f, v):
    return f * v.T - v * f.T


def raised(L):
    return (A * L * eta + L * eta * A - 3 * L * eta) * eta


def extend(b):
    return s.diag(b, 0)


def path(E, i, j, r, u):
    x = s.zeros(4, 1)
    for k, d in ((i, r), (j, u), (i, -r), (j, -u)):
        z = x + d * e[:, k]
        b = x if d == 1 else z
        yield x, z, k, d, b
        x = z


def precompute(E, f):
    S = E[:3, :3]
    p = S.inv().T * f
    C = [-extend(skew(p, S[:, i])) for i in range(3)] + [s.zeros(4)]
    a = s.Matrix([*f, 0])
    traces = [[s.zeros(4) for j in range(4)] for i in range(4)]
    for i, j in permutations(range(4), 2):
        B = E.det() * skew(E.inv().T[:, i], E.inv().T[:, j])
        traces[i][j] = B
    res = []
    for (i, j), (r, u) in product(
        permutations(range(4), 2), product((-1, 1), repeat=2)
    ):
        M = traces[i][j] * r * u
        T = s.zeros(4, 1)
        L = s.zeros(4)
        terms = []
        for x, z, k, d, b in path(E, i, j, r, u):
            q = (L + d * C[k] / 2) * E[:, k]
            T += d * (a.dot((x + z) / 2) * A * E[:, k] + q)
            terms.append((k, d, L + d * C[k] / 2, a.dot(b)))
            L += d * C[k]
        assert L.is_zero_matrix
        res.append((M, T, terms))
    return res


def constant(E, f):
    # Для постоянных K,y на звезде C6 и вариация по активному углу.
    R = precompute(E, f)
    coeff = [s.zeros(4) for _ in range(4)]
    y = s.zeros(4, 1)
    for B, T, terms in R:
        y += B.T * T
        for k, d, J, phi in terms:
            # <B, (phi L_A(K)+[J,K]) eta>.
            # Приращение внутри Кэли посередине ребра даёт половину коммутатора.
            BE = B * eta
            coeff[k] += d * (
                phi * (A.T * BE + BE * eta * A * eta - 3 * BE) + J.T * BE - BE * J.T
            )
    assert y.is_zero_matrix, y
    for q in coeff:
        assert (q * eta - eta * q.T).is_zero_matrix, q * eta - eta * q.T


def exact(E, f, wrong=False):
    # K_3(y) - пространственное вращение в соседнем узле. При расчёте
    # отдельно сохраняется признак, находится ли пассивный угол в центре.
    S = E[:3, :3]
    p = S.inv().T * f
    C = [-extend(skew(p, S[:, i])) for i in range(3)] + [s.zeros(4)]
    a = s.Matrix([*f, 0])
    R = extend(s.Matrix(s.symbols("r:3")).hat())
    val = {(i, d): 0 for i in range(3) for d in (-1, 0, 1)}
    for (i, j), (r, u) in product(
        permutations(range(4), 2), product((-1, 1), repeat=2)
    ):
        if 3 not in (i, j):
            continue
        axis = min(i, j)
        B = E.det() * skew(E.inv().T[:, i], E.inv().T[:, j])
        J = s.zeros(4)
        for x, z, k, d, y in path(E, i, j, r, u):
            if k == 3:
                P = a.dot(y) * raised(R) + (J * R - R * J) * (-1 if wrong else 1)
                val[axis, int(y[axis])] += s.expand(r * u * d * s.trace(B.T * P * eta))
            J += d * C[k]
    return {k: s.expand(v) for k, v in val.items()}


def shift(S, rho, f):
    b = s.symbols("b:3")
    E = s.diag(S, rho)
    for j in range(3):
        E[3, j] = rho * b[j]
    ans = exact(E, f)
    r = s.Matrix(s.symbols("r:3"))
    p = S.inv().T * f
    T = S.inv().T
    for i in range(3):
        assert ans[i, 0] == 0
        assert ans[i, 1] == ans[i, -1]
        assert s.diff(ans[i, 1], b[i]) == 0
        R = r.hat()
        C = -skew(p, S[:, i])
        P = -f[i] * R + C * R - R * C
        u = T[:, i]
        assert (
            s.expand(ans[i, 1] + 8 * S.det() * rho * (T * s.Matrix(b)).dot(P * u)) == 0
        )
    assert s.expand(sum(ans.values())) == 0
    assert s.expand(sum(exact(E, f, True).values())) != 0
    return ans


def run():
    frames = [
        (identity, s.S.One),
        (s.Matrix([[2, 3, 0], [1, 4, 5], [0, 2, 7]]), s.Integer(3)),
    ]
    for S, rho in frames:
        E = s.diag(S, rho)
        for j in range(3):
            E[3, j] = [2, -5, 8][j]
        for i in range(3):
            constant(E, identity[:, i])
        print("48 loops, all 28 letters, three first derivatives", S.det(), rho)
        shift(S, rho, s.Matrix(s.symbols("f:3")))
        print(
            "orders, base vs neighbour, opposite signs, three transverse differences, wrong sign",
            S.det(),
        )
    weak()


def weak():
    b = s.Matrix(s.symbols("b:3"))
    E = s.eye(4)
    E[3, :3] = b.T
    g = E.T * eta * E
    Q = s.Matrix(6, 6, lambda i, j: E.inv().extract(pairs[i], pairs[j]).det())
    C = s.diag(Q, Q, Q, Q, E.inv())
    r = s.Matrix(s.symbols("p:3"))
    R = r.hat()
    fields = [
        b[i] * extend(R) + skew(e[:, 3], s.Matrix([*R[:, i], 0])) for i in range(3)
    ]
    fields.append(extend(R))
    variables = s.Matrix([B[i, j] for B in fields for i, j in pairs] + [0] * 4)
    m = C.T * H(g, [0] * 4, [1] * 4, [0] * 4)[17:, 17:] * C
    h = C.T * H(E.T * s.diag(1, 1, 1, -3) * E, [0] * 4, [1] * 4, [0] * 4)[17:, 17:] * C
    proj = (m * variables).applyfunc(s.expand)
    assert all(x == 0 or i in (18, 19, 21) for i, x in enumerate(proj)), proj.T
    assert s.expand((variables.T * h * variables)[0] - 4 * r.dot(r)) == 0
    print("weak kernel at arbitrary constant shift, 25 rows, 4|r|^2")


if __name__ == "__main__":
    run()
