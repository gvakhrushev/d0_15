"""Д4. Высокие частоты с хранением z. Прямые проверки по C2."""

import sympy as sp
from two_curls import G, H, cols, ns, rat, rows

pairs = list(ns["pairs"])
zero = sp.zeros(3, 1)
eye = sp.eye(3)
sv = sp.symbols("s:3") + (sp.S.Zero,)
cv = sp.symbols("c:3") + (sp.S.One,)
tv = sp.symbols("t:3") + (sp.S.Zero,)
s = sp.Matrix(sv[:3])
t = sp.Matrix(tv[:3])
C = sp.diag(*cv[:3])
D = eye - C
a = sp.Matrix(sp.symbols("a:3"))
beta = sp.Matrix(sp.symbols("b:3"))
diag = sp.diag(*a)
A = sp.Matrix(3, 3, lambda i, j: a[i] if i == j else sp.Symbol("e%d" % (3 - i - j)))
law = {cv[i]: 1 - tv[i] * sv[i] / 2 for i in range(3)}


def check(v):
    for elt in v:
        assert sp.cancel(elt) == 0, sp.factor(elt)


def alt(v):
    return sp.Matrix.hstack(*[eye[:, j].cross(v) for j in range(3)])


def skew(P, d):
    return P.row_join(d).col_join((-d.T).row_join(sp.zeros(1)))


def moments(M, c):
    B = M[[37, 39, 40], :] / 2
    act = sp.zeros(3, M.cols)
    for i in range(3):
        for j in range(3):
            if i != j:
                n = pairs.index(tuple(sorted((i, j))))
                act[i, :] += (1 if i < j else -1) * M[17 + 6 * j + n, :] / 2
    return (act - B) / 2, -M[41:44, :] + sp.diag(*c[:3]) * B


def test(g, W, z):
    h = H(g, sv, cv, tv)
    m = h[:, 17:] * sp.Matrix([w[i, j] for w in W for i, j in pairs] + list(z))
    return (*moments(m, cv), m[rows, :])


def record(A0, b, omega, d, Z):
    B = b * b.T - A0
    g = B.row_join(b).col_join(b.T.row_join(sp.ones(1)))
    T = omega * B + d * b.T
    m = -rat(8, 3) * sp.trace(D * T)
    v = sp.diag(*b) * Z
    U = (
        T
        + m * eye / 4
        - Z * (D * b).T
        - sp.diag(*v) * t * s.T / 4
        + (b.dot(D * Z)) * eye / 2
    )
    W = []
    for i in range(3):
        f = d + C * Z / 2
        P = eye[:, i] * f.T - f * eye[:, i].T
        W.append(skew(P, U[:, i] - P * b))
    W.append(skew(omega, d))
    z = Z.col_join(sp.Matrix([m - b.dot(C * Z)]))
    return g, W, z


def ordinary():
    Z = sp.Matrix(sp.symbols("z:3"))
    u = sp.Matrix(sp.symbols("u:3"))
    o = alt(s)
    w = s.cross(C * s)
    r = sp.Symbol("r")
    g, W, z = record(A, beta, r * o, alt(u) * s, w)
    V, L, eq = test(g, W, z)
    check(eq.subs(law))
    boost = rows[17:]
    assert H(g, sv, cv, tv).extract(boost, boost).det() == 768
    P = alt(u)
    F = skew(P, -P * beta)
    Vg, Lg, eqg = test(g, [val * F for val in sv], sp.zeros(4, 1))
    check(eqg)
    check(Vg)
    check(s.cross(Lg).subs(law))
    g, W, z = record(A, beta, r * o, u, zero)
    V, L, eq = test(g, W, z)
    check(V - A * (u + r * o * beta) + D * beta * z[3] / 2)
    V, L, eq = test(*record(diag, zero, sp.zeros(3), zero, Z))
    check((V - C * diag * Z / 4 + s * t.dot(diag * Z) / 8).subs(law))
    V, L, eq = test(*record(diag, beta, o, -o * beta, zero))
    check(V)
    check((L + 2 * diag * o * D * beta).subs(law))
    print("27 rows and both projections; determinant 768; gauge; diagonal metric OK")


def plane():
    J = sp.zeros(3)
    Z = eye[:, 2]
    o = alt(s)
    d = sp.Matrix([sv[1], -sv[0], 0]) * sp.Symbol("u") + Z * sp.Symbol("v")
    eps = sp.Symbol("e")
    A0 = diag + eps * (eye[:, 0] * Z.T + Z * eye[:, 0].T)
    sub = {cv[2]: 1, sv[2]: 0, tv[2]: 0}
    sub1 = {tv[i]: 2 * (1 - cv[i]) / sv[i] for i in (0, 1)}

    def val(v):
        return v.subs(sub).subs(sub1)

    V, L, eq = test(*record(diag, zero, J, d, Z))
    check(val(V - diag * (d + Z / 4)))
    check(val(L[2:, :] - a[2] * (-d + Z / 2)[2:, :]))
    V, L, eq = test(*record(A0, beta, o, -o * beta, zero))
    check(val(L[2:, :] + 2 * a[2] * (o * D * beta)[2:, :]))
    bdir = {beta[i]: sv[i] / D[i, i] for i in (0, 1)}
    check(val(V).subs(bdir) - rat(4, 3) * eps * (1 - cv[0]) * sv[1] * val(s))
    print("plane: nonzero mixed coefficient from A02 and D beta = s")


def line(f, x):
    ss = [sp.S.One] * f + [sp.S.Zero] * (4 - f)
    u = [(1 + x) / 2] * f + [sp.S.One] * (4 - f)
    ta = [1 - x] * f + [sp.S.Zero] * (4 - f)
    h = H(G, ss, u, ta)[:, cols]
    m = h[rows, :].col_join(moments(h, u)[0])
    v = sp.Matrix.hstack(*m.nullspace()).applyfunc(sp.cancel)
    D = sp.diag(
        *([x] * 3 + [x if f > 1 else 1] * 6 + [x if f > 2 else 1] * 6 + [1] * 10)
    )
    return v, D * v, m


def diagonals():
    x = sp.Symbol("x")
    for f in (2, 3):
        p, q, m = line(f, x)
        small = m.subs(x, rat(1, 3))
        nr = list(small.T.rref()[1])
        nc = list(small.rref()[1])
        assert len(nr) == 23 and len(nc) == 23
        assert p.shape == (25, 2)
        check((m * p).applyfunc(sp.cancel))
        assert p[[i for i in range(25) if i not in nc], :] == sp.eye(2)
        M = m.extract(nr, nc).det(method="domain-ge")
        P = 251 * x * x + 663 * x + 484
        if f == 2:
            assert sp.expand(M + 15418261504 * (x - 1) ** 2 * (x + 5)) == 0
        else:
            assert sp.expand(M - 4194304 * (x - 1) * (x + 2) * P) == 0
            assert 663**2 < 4 * 251 * 484
        print("line", f, "rows", nr, "cols", nc, "pivot", sp.factor(M))
        parent = 2 * x * x - 1
        mat = p.subs(x, parent).row_join(q).row_join(q.subs(x, -x))
        for value in (rat(1, 3), rat(1, 2)):
            small = mat.subs(x, value)
            rr = list(small.T.rref()[1])
            cc = list(small.rref()[1])
            assert len(rr) == 8 - f
            nr = mat.extract(rr, cc)
            if value == rat(1, 3):
                N = sp.factor(nr.det(method="domain-ge"))
                if f == 2:
                    V = (
                        -1337193
                        * x**4
                        * (4 * x * x - 1)
                        * (4 * x * x - 5)
                        / 24836849888
                    )
                else:
                    assert 223913884 > 43369359
                    V = (
                        -99
                        * x**3
                        * (x - 1) ** 2
                        * (x + 1)
                        * (4 * x * x - 1)
                        * (15020064 * x**4 - 43369359 * x * x + 223913884)
                        / (4 * P * P.subs(x, -x) * (502 * x**4 + 161 * x**2 + 36))
                    )
                assert sp.cancel(N - V) == 0
            else:
                N = nr.subs(x, value).det()
                assert N != 0
            print("transfer", rr, cc, "main" if value == rat(1, 3) else "x=1/2", N)


def axis():
    Z = sp.Matrix([0, sp.Symbol("u1"), sp.Symbol("u2")])
    x = sp.Symbol("x")
    sub = {
        cv[0]: (x + 1) / 2,
        cv[1]: 1,
        cv[2]: 1,
        tv[0]: 1 - x,
        tv[1]: 0,
        tv[2]: 0,
        sv[0]: 1,
        sv[1]: 0,
        sv[2]: 0,
    }
    R = sp.Symbol("r")
    Q = sp.Matrix([0, sp.Symbol("q1"), sp.Symbol("q2")])
    omega = alt(eye[:, 0]) * R
    g, W, z = record(A, beta, omega, Q - omega * beta, Z)
    V, L, eq = test(g, W, z)
    check(eq.subs(sub))
    check((V - A * (Q + Z / 4))[1:, :].subs(sub))
    check((L + A * (Q - Z / 2))[1:, :].subs(sub))
    check(
        ((W[0] * g)[:3, 3] - beta[0] * (Q - (1 - x) * Z / 2) + omega * A[:, 0]).subs(
            sub
        )
    )
    check(z.subs(sub) - Z.col_join(sp.Matrix([-beta.dot(Z)])))
    # Once u vanishes the mixed temporal contribution has to disappear too.
    g, W, z = record(eye, zero, omega, -Z / 4, Z)
    W = [w.subs(sub) for w in W]
    T = sp.Matrix(4, 4, lambda i, j: sp.Symbol("t%d%d" % (min(i, j), max(i, j))))
    q = sum(
        (W[i] * T * W[j] - W[j] * T * W[i])[i, j] + (W[i] * T)[i, j] * z[j]
        for i in range(4)
        for j in range(4)
    )
    diff = (
        q + 2 * R**2 * (T[1, 1] + T[2, 2] + T[3, 3]) - rat(3, 8) * Z.dot(T[:3, :3] * Z)
    )
    assert sp.expand(diff) == 0

    # Three axial equations with p=0. Columns are the parent, + and -.
    def u(v):
        return v / 2 - rat(3, 4)

    m = sp.Matrix(
        [
            [1, -1, -1],
            [1, -2 * (1 + x), -2 * (1 - x)],
            [u(2 * x * x - 1), -x * u(x), x * u(-x)],
        ]
    )
    assert sp.expand(m.det() + x * (4 * x * x - 13) / 2) == 0
    assert m[:2, :].subs(x, rat(1, 2)) * sp.Matrix([1, 0, 1]) == sp.zeros(2, 1)
    assert m.subs(x, rat(1, 2)) * sp.Matrix([1, 0, 1]) != sp.zeros(3, 1)
    print(
        "axis, full tensor, transfer determinant",
        sp.factor(m.det()),
        "period 3 rejected",
    )


if __name__ == "__main__":
    ordinary()
    plane()
    diagonals()
    axis()
