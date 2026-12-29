"""Д4. Исключения C2 для разности двух мерок на диагональном фоне."""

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


g = sp.symbols("g0:4")
x0, x1, x2 = sp.symbols("x0:3")
s = (*sp.symbols("s0:3"), sp.S.Zero)
t = (*sp.symbols("t0:3"), sp.S.Zero)
z = sp.Matrix(sp.symbols("z0:4"))
x = (x0, x1, x2, sp.S.One)
h = ns["compact"](sp.diag(*g), s, [(1 + u) / 2 for u in x], t)
K = h[17:41, 17:41]
Y = h[17:41, 41:]
assert sp.factor(K.det(method="domain-ge")) == 2**32 * sp.prod(g) ** 6
v = -K.inv() * Y * z
a = [g[i] * t[i] * z[i] for i in range(4)]
for i in range(4):
    for j in range(4):
        if i == j:
            continue
        w = sp.sign(j - i) * v[6 * i + ns["pairs"].index((min(i, j), max(i, j)))]
        expected = 2 * g[j] * x[j] * z[j] + s[j] * (2 * a[i] + a[j] - sum(a))
        assert sp.expand(8 * g[j] * w - expected) == 0
    for k, pair in enumerate(ns["pairs"]):
        if i not in pair:
            assert sp.expand(v[6 * i + k]) == 0
print("all 24 angular components and det = 2^32 (det G)^6")
r, u = sp.symbols("p q")
L = -Y.T * K.inv() * Y
Yp = h[41:, 16]
for i in range(4):
    N = L.subs({x[i]: 1, s[i]: 0, t[i]: 0}, simultaneous=True) if i < 3 else L
    assert sp.expand(N[:, i] - sp.eye(4)[:, i] * 3 * g[i] / 4).is_zero_matrix
print("all inactive components: 3*g_i/4")
a, b = x0, x1
sub = {
    x2: 1,
    t[0]: s[0] / (1 + a),
    t[1]: s[1] / (1 + b),
    t[2]: 0,
    s[2]: 0,
    g[0]: 1 / r,
    g[1]: 1 / u,
}
scale = sp.diag(4 * r * (1 + a) / s[0], 4 * u * (1 + b) / s[1])
F = scale * Yp[:2, :].subs(sub) / (-2)
N = scale * L[:2, :2].subs(sub) * scale
D = sp.Matrix(
    [
        [
            12 * r * a**2 * (1 + a) / (1 - a) - u * (1 - b * b),
            -2 * (r * a * (1 + a) + u * b * (1 + b)),
        ],
        [0, 12 * u * b**2 * (1 + b) / (1 - b) - r * (1 - a * a)],
    ]
)
D[1, 0] = D[0, 1]
f = sp.Matrix([r * (1 + a) * (5 + b), u * (1 + b) * (5 + a)])


def clean(q):
    return sp.cancel(sp.cancel(q).subs({s[0] ** 2: 1 - a * a, s[1] ** 2: 1 - b * b}))


assert all(clean(e) == 0 for e in N - D)
assert all(sp.expand(e) == 0 for e in F - f)
P = sp.cancel((1 - a) * (1 - b) * (f.T * D.adjugate() * f)[0])
A, B = sp.symbols("A B")
P2 = sp.Poly(sp.expand(256 * P.subs({a: A / 2, b: B / 2})), r, u, A, B, domain=sp.ZZ)
Pbar = P2.set_modulus(2)
assert Pbar == sp.Poly(A**3 * B**3 * (r**3 * A**2 + u**3 * B**2), r, u, A, B, modulus=2)
print(
    "two components, 2^8 times determinant with denominators cleared mod 2:",
    Pbar.as_expr(),
)
nu = sp.cancel(P.subs(b, a) / ((a - 1) * (a + 1) ** 3 * (a + 5) ** 2 * (r + u)))
assert (
    sp.expand(nu - ((a - 1) ** 2 * (r * r + u * u) - (9 * a * a + 2 * a + 1) * r * u))
    == 0
)
R = (9 * a * a + 2 * a + 1) / (1 - a) ** 2
Dbl = 2 * a * a - 1
an = sp.factor(sp.fraction(sp.cancel(R - R.subs(a, Dbl)))[0])
assert sp.gcd(an, an.subs(a, Dbl)) == 1 + 2 * a
assert R.subs(a, -sp.Rational(1, 2)) == 1
print("equal cosines, difference numerator:", an)
print("common factor at next doubling: 2*x0+1, ratio at -1/2 = 1")
# Одиночная частота может портить первый шаг. Точная проверка
# положительного отношения при паре фаз порядка 7.
q = sp.Symbol("rho")
# Берём вместо приближения корень 8x³+4x²−4x−1 в (3/5,2/3).
J = sp.Poly(8 * a**3 + 4 * a**2 - 4 * a - 1, a)
assert J.count_roots(sp.Rational(3, 5), sp.Rational(2, 3)) == 1
assert sp.rem(sp.chebyshevt(7, a) - 1, J.as_expr(), a) == 0
assert (
    sp.expand(
        nu.subs({r: q, u: 1})
        - ((a - 1) ** 2 * (q * q + 1) - (9 * a * a + 2 * a + 1) * q)
    )
    == 0
)
assert J.gcd(sp.Poly(an, a)).degree() == 0
print(
    "control, equal phases of order 7: there is a positive ratio on a single level, none at the next"
)
