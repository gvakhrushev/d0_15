"""Д4. Изолированные циклы и окружности вырождения полуразности."""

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

indices = range(4)
compact = ns["compact"]
pairs = ns["pairs"]
skew = ns["skew"]


def sch(g, s, C, t):
    M = compact(g, s, C, t)
    K = M[17:41, 17:41]
    Y = M[17:41, 41:]
    W = -K.inv() * Y
    L = Y.T * W
    return sp.expand(W), sp.expand(L), M[41:, 16]


def wedge(a, b):
    return a * b.T - b * a.T


def Wsplit(G, x, s, t, z):
    q = G.inv()
    D = sp.diag(*[1 - u for u in x])
    A = sp.diag(*[a * b for a, b in zip(t, z)])
    M = q * D * G - D
    S = M * q
    k = q * s
    w = G * z
    r = z - M * z - D * z / 2 - sp.trace(A * G) * k / 2
    return [
        (
            wedge(sp.eye(4)[:, i], r)
            + wedge(z, M[:, i])
            - w[i] * S
            + wedge((A * G)[:, i], k)
        )
        / 4
        for i in indices
    ]


def Krows(G, W, z, x, t, s):
    v = G * sum((W[i][:, i] for i in indices), sp.zeros(4, 1))
    a = G * sp.diag(*x) * z
    D = sp.eye(4) - sp.diag(*x)
    w1 = D * G - G * D
    wr = []
    for i in indices:
        B = sp.Matrix.hstack(*[(W[j] * G)[i, :].T for j in indices])
        ei = sp.eye(4)[:, i]
        val = (
            wedge(ei, 2 * v + a)
            + 2 * (B.T - B)
            + z[i] * w1
            + t[i] * wedge(z[i] * s - s.dot(z) * ei, G[:, i]) / 2
        )
        wr.extend(val[m, n] for m, n in pairs)
    return sp.Matrix(wr)


def formulas():
    # Произвольные фазы проверяются символьно в (1).
    entries = sp.symbols("g:10")
    lookup = dict(zip(((i, j) for i in indices for j in indices if i <= j), entries))
    g = sp.Matrix(4, 4, lambda i, j: lookup[min(i, j), max(i, j)])
    x = sp.Matrix((*sp.symbols("x:3"), 1))
    s = sp.Matrix((*sp.symbols("s:3"), 0))
    t = sp.Matrix((*sp.symbols("t:3"), 0))
    z = sp.Matrix(sp.symbols("z:4"))
    angles = sp.Matrix(sp.symbols("m:24"))
    W = [
        sum((angles[6 * i + j] * B for j, B in enumerate(skew)), sp.zeros(4))
        for i in indices
    ]
    M = compact(g, s, [(u + 1) / 2 for u in x], t)
    assert sp.expand(
        Krows(g, W, z, x, t, s) - M[17:41, 17:] * angles.col_join(z)
    ).is_zero_matrix
    print("angular rows: all 24, symbolic metric and phases")
    # Формула с s.z=0. Два нетривиальных сдвига, невырожденный
    # и вырожденный активный блок, весь трёхмерный слой z.
    for base in (sp.diag(1, 2, 3), sp.Matrix([[2, 1, 1], [1, 4, 1], [1, 1, 3]])):
        b = sp.Matrix([1, 0, 0, 1]) if base[0, 0] == 1 else sp.Matrix([2, -1, 3, 2])
        G = b * b.T - sp.diag(base, 0)
        for tt in [[1, 2, -3, 0], [-2, 0, 0, 0], [-2, 3, 0, 0]]:
            t = sp.Matrix(tt)
            x = sp.Matrix([(1 - u * u) / (1 + u * u) for u in t])
            s = sp.Matrix([2 * u / (1 + u * u) for u in t])
            c = [(1 + u) / 2 for u in x]
            W, _, _ = sch(G, s, c, t)
            for e in s.T.nullspace():
                expected = Wsplit(G, x, s, t, e)
                vec = sp.Matrix([w[i, j] for w in expected for i, j in pairs])
                assert vec == W * e
                v = G * sum((expected[i][:, i] for i in indices), sp.zeros(4, 1))
                D = sp.eye(4) - sp.diag(*x)
                a = sum(t[i] * e[i] * G[i, i] for i in indices)
                assert 8 * v == -6 * G * e + 2 * D * G * e + 3 * G * D * e + a * s
            assert W * sp.Matrix(s) != sp.Matrix(
                [w[i, j] for w in Wsplit(G, x, s, t, s) for i, j in pairs]
            )
    print("angular inverse and trace: transverse 18/18, longitudinal control excluded")
    x, y = sp.symbols("x y")
    assert (
        sp.expand(
            x * (5 + x) * (4 + 2 * y * y)
            - y * (5 + y) * (4 + 2 * x * x)
            + 2 * (x - y) * (5 * x * y - 2 * x - 2 * y - 10)
        )
        == 0
    )
    assert sp.discriminant(6 - 7 * x + 4 * x * x, x) == -47
    print("two active directions: transfer factor and discriminant -47")


example = sp.Matrix([[-7, 0, 2, 0], [0, -1, 0, 0], [2, 0, -1, 0], [0, 0, 0, 1]])
d3 = sp.sqrt(3)


def half(v, g=example):
    t = list(map(sp.S, v)) + [0]
    c = [sp.S.One / (1 + u * u) for u in t]
    s = sp.Matrix([2 * u * d for u, d in zip(t, c)])
    return compact(g, s, c, t)[16:, 16:]


A0, B0, C0 = sp.symbols("t0 t1 t2")


def dets(ts, g=example):
    M = half(ts, g)
    K = M[1:25, 1:25]
    Y = M[1:25, 25:]
    N = (-Y.T * K.inv() * Y).applyfunc(sp.cancel)
    f = M[25:, 0]
    # z3 decoupled
    assert N[3, :3].is_zero_matrix
    T = N[:3, :3].row_join(f[:3, :])
    T = T.col_join(f[:3, :].T.row_join(sp.zeros(1)))
    T = T.applyfunc(sp.cancel)
    den = sp.prod((1 + u * u) ** 2 for u in ts)
    poly = T.applyfunc(lambda x: sp.cancel(x * den))
    D = sp.factor(poly.det(method="domain-ge"))
    return sp.factor(N[3, 3]), sp.factor(D / den**4)


u, v = sp.symbols("u v")


def circular(a, b, p):
    P = sp.Poly(p, a, b)
    ma, mb = P.degree(a), P.degree(b)
    assert all((i + j) % 2 == 0 for (i, j), coeff in P.terms())
    return sp.Poly(
        sum(
            coeff
            * (-1) ** ((i + j) // 2)
            * (u - 1) ** i
            * (u + 1) ** (ma - i)
            * (v - 1) ** j
            * (v + 1) ** (mb - j)
            for (i, j), coeff in P.terms()
        ),
        u,
        v,
    ).primitive()[1]


def pairdata(a, b):
    ts = [s if s in [a, b] else sp.S.Zero for s in (A0, B0, C0)]
    d, p = dets(ts)
    d1 = sp.numer(sp.together(d))
    p1 = sp.numer(sp.together(p))
    common = sp.gcd(p1, d1)
    assert sp.total_degree(common) == (0 if b == B0 else sp.total_degree(d1))
    return circular(a, b, sp.exquo(p1, common, a, b))


def value_res(f, g, P):
    # Resultant with declared degrees. Lists low to high.
    a = 1
    while True:
        m, n = len(f) - 1, len(g) - 1
        if not m and not n:
            return a
        if m and f[-1] == 0:
            if g[-1] == 0:
                return 0
            f = f[:-1]
            a = (a * (-1) ** n * g[-1]) % P
            continue
        if n and g[-1] == 0:
            g = g[:-1]
            a = a * f[-1] % P
            continue
        if not n:
            return a * pow(g[0], m, P) % P
        if not m:
            return a * pow(f[0], n, P) % P
        if m < n:
            a = a * (-1) ** (m * n)
            f, g = g, f
            continue
        # res(f,g)=(-1)^n g_n res(f-(f_m/g_n)x^{m-n}g, g) with new deg m-1
        b = f[-1] * pow(g[-1], -1, P) % P
        f = f[: m - n] + [(u - b * v) % P for u, v in zip(f[m - n : -1], g[:-1])]
        a = a * g[-1] * (-1) ** n % P


def gcd_poly(a, b, P):
    def cut(f):
        while f and f[-1] == 0:
            f.pop()
        return f

    a, b = cut(a[:]), cut(b[:])
    while b:
        if len(a) < len(b):
            a, b = b, a
            continue
        k = len(a) - len(b)
        c = a[-1] * pow(b[-1], -1, P) % P
        for i, d in enumerate(b):
            a[k + i] = (a[k + i] - c * d) % P
        cut(a)
    if not a:
        return []
    c = pow(a[-1], -1, P)
    return [c * d % P for d in a]


def map_poly(f):
    return [(i, j, int(c)) for (i, j), c in f.terms()]


def sample(f, m, n, x, P):
    X = [1]
    for _ in range(m):
        X.append((X[-1] * x) % P)
    Y = [0] * (n + 1)
    for i, j, c in f:
        Y[j] += c * X[i]
    return [w % P for w in Y]


def interp(values, P):
    n = len(values)
    assert n <= P
    arr = [0] * n
    basis = [1]
    for i in range(n):
        e = values[0]
        values = [(b - a) % P for a, b in zip(values, values[1:])]
        for j, z in enumerate(basis):
            arr[j] = (arr[j] + z * e) % P
        if i == n - 1:
            break
        k = pow(i + 1, -1, P)
        basis = [((b - i * a) * k) % P for a, b in zip(basis + [0], [0] + basis)]
    return arr


def rr(F, power, P):
    m, n = map(int, F.degree_list())
    v0 = map_poly(F)
    R = []
    limit = 2 * m * n * power
    for x0 in range(limit + 2):
        y0 = sample(v0, m, n, x0, P)
        y1 = sample(v0, m, n, pow(x0, power, P), P)
        y2 = [0] * (n * power + 1)
        y2[::power] = y1
        R.append(value_res(y0, y2, P))
    c = interp(R, P)
    assert c[-1] == 0
    return c


def verify_res():
    # Проверка соглашения о знаке и степенях на независимых матрицах.
    for m, n in product(range(1, 4), repeat=2):
        for t0, t1 in product((0, 1, 3), repeat=2):
            f = [j * j + 3 for j in range(m)] + [t0]
            g = [1 - 2 * j for j in range(n)] + [t1]
            M = sp.Matrix(
                [[0] * j + f[::-1] + [0] * (n - 1 - j) for j in range(n)]
                + [[0] * j + g[::-1] + [0] * (m - 1 - j) for j in range(m)]
            )
            assert M.det() % 2017 == value_res(f, g, 2017)
    print("resultant, degree drops included: 81 Sylvester matrices")


def testpair(a, b):
    p = pairdata(a, b)
    for h in [2017, 2027]:
        assert sp.isprime(h)
        for F in [p] + ([sp.Poly(p.as_expr(), v, u)] if b == C0 else []):
            R = gcd_poly(rr(F, 2, h), rr(F, 4, h), h)
            assert R
            H = sp.Poly.from_list(R[::-1], u, modulus=h)
            EQ = sp.Poly(u * (u**6 - 1), u, modulus=h)
            assert (EQ**24).rem(H).is_zero
            assert H.degree() == (72 if b == B0 else 64)
            print(
                a,
                b,
                F.gens[0],
                "mod",
                h,
                "gcd degree",
                H.degree(),
                "divides (u(u^6-1))^24",
            )
    if b == B0:
        k = p.as_expr().subs(u, (-1 + sp.sqrt(-3)) / 2)
        co = sp.Poly(k, v, extension=True)
        k2 = p.as_expr().subs({u: (-1 - sp.sqrt(-3)) / 2, v: v**2})
        assert (
            sp.factor(sp.gcd(co, sp.Poly(k2, v, extension=True)).as_expr())
            == (v - 1) ** 2
        )
        print(a, b, "first phase of order 3 -> gcd (v-1)^2")


def test_lines():
    x = sp.Matrix([*sp.symbols("c0:3"), 1])
    s = sp.Matrix([*sp.symbols("f0:3"), 0])
    t = sp.Matrix([*sp.symbols("w0:3"), 0])
    W, L, f = sch(example, s, [(1 + u) / 2 for u in x], t)
    assert L[3, :3].is_zero_matrix and f[3] == 0
    assert sp.expand(L[3, 3] - sp.Rational(3, 4) + (x[0] - x[2]) ** 2 / 3) == 0
    print("passive factor 3/4-(cos k0-cos k2)^2/3, exactly decoupled")
    for i in [0, 2]:
        sub = {x[i]: -sp.S.Half, x[2 - i]: 1}
        # На оставшемся столбце z3 нет s,t.
        a = sp.expand(W[6 * i + pairs.index((i, 3)), 3].subs(sub))
        b = sp.expand(W[6 + pairs.index((1, 3)), 3].subs(sub))
        assert a == -sp.Rational(1, 4) and b == sp.Rational(1, 4)
        print("line", i, "two coefficients", a, b)
    spatial = []
    allbad = []
    for row in product(range(3), repeat=3):
        ts = [(0, d3, -d3)[i] for i in row]
        M = half(ts)

        def rank(N):
            return sp.polys.matrices.DomainMatrix.from_Matrix(N, extension=True).rank()

        if rank(M[:28, :28]) < 28:
            spatial.append(row)
        if rank(M) < 29:
            allbad.append(row)
    assert set(spatial) == {(0, 0, 0), (1, 0, 0), (2, 0, 0), (0, 0, 1), (0, 0, 2)}
    assert len(allbad) == 13
    points = set(spatial) - {(0, 0, 0)}
    assert all(
        tuple((-a - b) % 3 for a, b in zip(x, y)) not in points
        for x, y in product(points, repeat=2)
        if x != y
    )
    print(
        "cube roots, 27 sites: full singular",
        len(allbad),
        ", spatial singular",
        len(spatial),
        ", nonzero spatial points contain no line",
    )


if __name__ == "__main__":
    formulas()
    verify_res()
    test_lines()
    for a, b in ((A0, B0), (C0, B0), (A0, C0)):
        testpair(a, b)
