"""Тождества для ENERGY_TWO_COORD_RU.md: Риччи метрики двух координат, численно с высокой точностью.
Производные метрики берутся символьно, потом подставляется случайная точка."""
import sympy as S
u, v, y, z = X = S.symbols("u v y z")
R = S.Rational


def ricci(g, pt):
    """Риччи в точке: точные g, dg, ddg, дальше рациональная арифметика."""
    n = 4
    ev = lambda e: S.nsimplify(S.sympify(e).subs(pt))
    G = g.applyfunc(ev); Gi = G.inv()
    d = [[[ev(S.diff(g[a, b], X[c])) for c in range(n)] for b in range(n)] for a in range(n)]
    dd = [[[[ev(S.diff(g[a, b], X[c], X[e])) for e in range(n)] for c in range(n)] for b in range(n)] for a in range(n)]
    low = lambda m, b, c: (d[m][b][c] + d[m][c][b] - d[b][c][m]) / 2
    L = [[[low(m, b, c) for c in range(n)] for b in range(n)] for m in range(n)]
    Gam = [[[sum(Gi[a, m] * L[m][b][c] for m in range(n)) for c in range(n)] for b in range(n)] for a in range(n)]
    def Riem(a, b, c, e):
        s = (dd[a][e][b][c] + dd[b][c][a][e] - dd[a][c][b][e] - dd[b][e][a][c]) / 2
        return s + sum(L[m][b][c] * Gam[m][a][e] - L[m][b][e] * Gam[m][a][c] for m in range(n))
    return S.Matrix(n, n, lambda b, e: sum(Gi[a, c] * Riem(a, b, c, e) for a in range(n) for c in range(n)))


# полиномиальные общие функции, кручение включено
p = lambda *c: c[0] + R(1, 10) * (c[1] * u + c[2] * v + c[3] * u * v + c[4] * u**2 + c[5] * v**2)
h = S.Matrix([[p(-3, 1, 2, 1, -1, 2), p(R(1, 2), 1, -1, 2, 1, 1)], [0, p(-2, -1, 1, 1, 2, 1)]]); h[1, 0] = h[0, 1]
w = p(1, 1, -2, 1, 1, -1)                      # q = 2 w du dv
A = S.Matrix([[p(0, 1, 2, 1, 0, 1), p(0, 2, 1, -1, 1, 0)], [p(0, 1, 1, 2, 1, 1), p(0, -1, 2, 1, 0, 2)]])  # A[C, a]
g = S.zeros(4)
for a in range(2):
    for b in range(2):
        g[a, b] = (w if a != b else 0) + (A[:, a].T * h * A[:, b])[0]
    for C in range(2):
        g[a, 2 + C] = g[2 + C, a] = (h * A[:, a])[C]
g[2:, 2:] = h
pt = {u: R(1, 7), v: R(-2, 9)}
Ric = ricci(g, pt)
D = S.diff; at = lambda e: S.sympify(e).subs(pt)
hi = h.inv(); r2 = h.det(); lr = S.log(r2) / 2
F = A[:, 1].diff(u) - A[:, 0].diff(v)          # F_uv
hor = lambda a: S.Matrix([int(a == 0), int(a == 1), -A[0, a], -A[1, a]])
e = [hor(0).subs(pt), hor(1).subs(pt)]
res = {}
gamma = D(S.log(w), v)
H = hi * h.diff(v)
vv = -(D(lr, v, 2) - gamma * D(lr, v)) - (H * H).trace() / 4
res["Ric_vv: кручение в неё не входит"] = S.simplify((e[1].T * Ric * e[1])[0] - at(vv))
H0 = H - H.trace() / 2 * S.eye(2)
s = r2 ** R(1, 4)
con = -2 * (D(s, v, 2) - gamma * D(s, v)) / s - (H0 * H0).trace() / 4
res["Ric_vv = -2 s''/s - tr H0^2/4, s = sqrt(r)"] = S.simplify(at(con - vv))
r = S.sqrt(r2)
div = (r * hi * h.diff(v)).diff(u) + (r * hi * h.diff(u)).diff(v)
tw = (h * F) * (h * F).T / (2 * w**2)
AB = -h * div / (2 * r * w) - tw
res["Ric_AB: уравнение для h с кручением"] = max(abs(S.N(x, 30)) for x in (Ric[2:, 2:] - AB.subs(pt)))
cur = r * h * F / w
mx = [(e[1].T * Ric[:, 2 + C])[0] for C in range(2)]
k = [S.simplify(S.N(mx[C] / at(D(cur[C], v) / r), 20)) for C in range(2)]
res["Ric_vA = +-(1/2r) d_v(r h F/w)"] = max(abs(abs(x) - R(1, 2)) for x in k)
ok = True
for name, val in res.items():
    t = abs(S.N(val, 25)) < 1e-15; ok &= bool(t)
    print(name, "|", S.N(val, 5), "|", bool(t))
raise SystemExit(0 if ok else 1)
