"""Д4. Скаляр вместо десяти компонент. Точные проверки к оценке до предела."""

import sympy as sp
from levels import (
    H,
    G,
    pairs,
    rows,
    cols,
    rat,
    moments,
    diag,
    zero,
    s,
    t,
    C,
    law,
    test,
    check,
    record,
    eye,
    beta,
    A,
    cv,
    sv,
    tv,
    alt,
    skew,
)


def simple():
    # Rotation is killed at nonzero sine by the divergence and the e-rows.
    z = sp.Matrix(sp.symbols("z:3"))
    b = -C * z / 4
    V, L, _ = test(*record(diag, zero, sp.zeros(3), b, z))
    check((V + s * t.dot(diag * z) / 8).subs(law))
    check(
        (
            L - diag * (C * (7 * C - 4 * eye) * z) / 4 + diag * t * ((C * s).dot(z)) / 8
        ).subs(law)
    )
    q = sp.Matrix(sp.symbols("u:3"))
    V, L, _ = test(*record(A, beta, sp.zeros(3), q, z))
    low = {cv[j]: 1 for j in range(3)}
    low.update({tv[j]: 0 for j in range(3)})
    check((V - A * (q + z / 4)).subs(low))
    check((V + L - 3 * A * z / 4).subs(low))
    # The only divisions used in the one-frequency computation are away from pi.
    f = alt(q)
    F = skew(f, -f * beta)
    g = (beta * beta.T - A).row_join(beta).col_join(beta.T.row_join(sp.ones(1)))
    V, L, _ = test(g, [v * F for v in sv], sp.zeros(4, 1))
    chk = L.subs(law).applyfunc(sp.expand)
    check(s.cross(chk))
    check(chk.subs({sv[i]: 0 for i in range(3)}))
    # Symbols in initial phases, including the two exceptional factors.
    u, v = sp.symbols("u v")
    assert sp.expand((u * u - 1) * (1 + v) - (u - 1) * (1 + u) * (1 + v)) == 0
    assert sp.cancel((1 - u**-1) * (u - 1) / 2 - (u + u**-1 - 2) / 2) == 0
    assert sp.cancel((1 + u**-1) * (u - 1) / 2 - (u - u**-1) / 2) == 0
    print("off lines: C (7 C - 4); low: V=A(b+Z/4), V+L=3 A Z/4; gauge OK")


def line(f, x, extra=False):
    ss = [sp.S.One] * f + [sp.S.Zero] * (4 - f)
    u = [(1 + x) / 2] * f + [sp.S.One] * (4 - f)
    ta = [1 - x] * f + [sp.S.Zero] * (4 - f)
    h = H(G, ss, u, ta)[:, cols]
    part = (
        sp.Matrix(ss[:3]).T * sp.Matrix.vstack(h[38, :], -h[36, :], h[35, :])
        if extra
        else sp.eye(25)[[15, 16, 18], :]
    )
    m = h[rows, :].col_join(part).col_join(sp.Matrix(ss[:3]).hat() * moments(h, u)[0])
    v = sp.Matrix.hstack(*m.nullspace()).applyfunc(sp.cancel)
    R = sp.diag(
        *([x] * 3 + [x if f > 1 else 1] * 6 + [x if f > 2 else 1] * 6 + [1] * 10)
    )
    return v, R * v, m


def joint(f):
    x = sp.Symbol("x")
    p, q, m = line(f, x)
    a = m.subs(x, rat(1, 3))
    nr = list(a.T.rref()[1])
    nc = list(a.rref()[1])
    assert len(nr) == 23 and len(nc) == 23
    assert p.shape == (25, 2)
    check((m * p).applyfunc(sp.cancel))
    assert p[[i for i in range(25) if i not in nc], :] == sp.eye(2)
    M = m.extract(nr, nc).det(method="domain-ge")
    if f == 2:
        d1 = 157 * x * x + 421 * x + 304
        assert sp.expand(M - 67108864 * (x + 5) * d1) == 0
        assert 421**2 < 4 * 157 * 304
    else:
        d1 = 251 * x * x + 663 * x + 484
        assert sp.expand(M + 134217728 * (x + 2) * d1) == 0
        assert 663**2 < 4 * 251 * 484
    print("line", f, "rows", nr, "cols", nc, "pivot", sp.factor(M))
    mat = p.subs(x, 2 * x * x - 1).row_join(q).row_join(q.subs(x, -x))
    for value in (rat(1, 3), rat(1, 2)):
        small = mat.subs(x, value)
        rr = list(small.T.rref()[1])
        assert len(rr) == 6
        nr = mat[rr, :]
        if value == rat(1, 3):
            N = sp.factor(nr.det(method="domain-ge"))
            if f == 2:
                V = (
                    9
                    * x**4
                    * (x * x - 1) ** 2
                    * (4 * x * x - 1)
                    * (604 * x**6 + 2447 * x**4 + 65177 * x * x + 1450)
                    / (32 * d1 * d1.subs(x, -x) * (314 * x**4 + 107 * x * x + 20))
                )
            else:
                assert 65608 > 5163
                V = (
                    6291
                    * x**4
                    * (x * x - 1) ** 2
                    * (4 * x * x - 1)
                    * (2 * x * x - 1)
                    * (834 * x**4 - 5163 * x * x + 65608)
                    / (1024 * d1 * d1.subs(x, -x) * (502 * x**4 + 161 * x * x + 36))
                )
            assert sp.cancel(N - V) == 0
        else:
            N = nr.subs(x, value).det()
            assert N != 0
        print("transfer", rr, "main" if value == rat(1, 3) else "x=1/2", N)


def divangle():
    # In a fixed local center the only mixed term contains one shift increment.
    y = sp.Matrix(sp.symbols("z:3"))
    b = sp.Matrix(sp.symbols("q:3"))
    r = sp.Symbol("r")
    omega = r * alt(s)
    g, W, z = record(A, beta, omega, b - omega * beta, y)
    m = H(g, sv, cv, tv)[:, 17:] * sp.Matrix(
        [v[i, j] for v in W for i, j in pairs] + list(z)
    )
    d = s.dot(sp.Matrix([m[38], -m[36], m[35]]))
    low = {cv[j]: 1 for j in range(3)}
    low.update({tv[j]: 0 for j in range(3)})
    m0 = sp.expand(d - 4 * r * s.dot(A.adjugate() * s))
    check(
        sp.Matrix(
            [
                m0.subs(
                    {
                        **{v: 0 for v in beta},
                        **{v: 0 for v in (A[0, 1], A[0, 2], A[1, 2])},
                    }
                )
            ]
        )
    )
    diff = m0 - s.dot(beta.cross(A * (4 * b + y)))
    check(sp.Matrix([diff.subs(low)]))
    check((moments(m, cv)[0] - A * (b + y / 4)).subs(low))
    check((moments(m, cv)[1] + A * (b - y / 2)).subs(low))
    check(
        sp.Matrix(
            [
                diff.subs(
                    {
                        sv[1]: 0,
                        sv[2]: 0,
                        cv[1]: 1,
                        cv[2]: 1,
                        tv[1]: 0,
                        tv[2]: 0,
                        b[0]: 0,
                        y[0]: 0,
                    }
                )
            ]
        )
    )
    # 3 x 3 spatial rotation tests on edge 3 (three orientations).
    x = sp.Matrix(4, 4, sp.symbols("a0:16"))
    F = H(g, sv, cv, tv)[:, :16] * sp.Matrix(list(x))
    z0 = sp.Matrix([F[38], -F[36], F[35]])
    check(z0 - 2 * s.cross(x[3, :3].T))
    print(
        "3 passive rotation tests; spatial divergence at low, on axis and diagonal background OK"
    )


def joint_extra(f):
    x = sp.Symbol("x")
    p, q, m = line(f, x, True)
    a = m.subs(x, rat(1, 3))
    nr = list(a.T.rref()[1])
    nc = list(a.rref()[1])
    assert len(nr) == 23 and len(nc) == 23
    assert p.shape == (25, 2)
    check((m * p).applyfunc(sp.cancel))
    assert p[[i for i in range(25) if i not in nc], :] == sp.eye(2)
    M = m.extract(nr, nc).det(method="domain-ge")
    if f == 2:
        d1 = (3 * x + 4) * (17 * x + 25)
        assert sp.expand(M + 7398752256 * (x + 5) * d1) == 0
    else:
        d1 = 251 * x * x + 663 * x + 484
        assert sp.expand(M + 7818182656 * (x + 2) * d1) == 0
    print("second test, line", f, "rows", nr, "cols", nc, "pivot", sp.factor(M))
    mat = p.subs(x, 2 * x * x - 1).row_join(q).row_join(q.subs(x, -x))
    for value in (rat(1, 3), rat(1, 2)):
        small = mat.subs(x, value)
        rr = list(small.T.rref()[1])
        assert len(rr) == 6
        nr = mat[rr, :]
        if value == rat(1, 3):
            N = sp.factor(nr.det(method="domain-ge"))
            c = (
                x**4
                * (x * x - 1) ** 2
                * (4 * x * x - 1)
                * (2 * x * x + 1)
                / (d1 * d1.subs(x, -x))
            )
            if f == 2:
                assert 262456 > 11075
                V = (
                    c
                    * (1606 * x**4 - 11075 * x**2 + 262456)
                    / (784 * (6 * x * x + 1) * (17 * x * x + 4))
                )
            else:
                assert 91601896 > 7880181
                V = (
                    -81
                    * c
                    * (1481958 * x**4 - 7880181 * x**2 + 91601896)
                    / (59648 * (502 * x**4 + 161 * x * x + 36))
                )
            assert sp.cancel(N - V) == 0
        else:
            N = nr.subs(x, value).det()
            assert N != 0
        print("transfer", rr, "main" if value == rat(1, 3) else "x=1/2", N)


if __name__ == "__main__":
    simple()
    joint(2)
    joint(3)
    divangle()
    joint_extra(2)
    joint_extra(3)
