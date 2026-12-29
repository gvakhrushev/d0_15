"""Д18. Исходные 48 петель, все четыре частоты, энергия и ложный знак."""
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import subprocess

import sympy as sp


ref = "e9cc504e104f3378d4c4b54fc6c1c9fc94476bc1"
name = "02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C2/c2_symbol.py"
digest = "85751b00662d3c6ad564d8adae5ceba098b8e18470c257f8773c368aaeebab56"
here = Path(__file__).resolve().parent
other = here.parents[1] / "C2" / "c2_symbol.py"
if other.is_file() and sha256(other.read_bytes()).hexdigest() == digest:
    src = other.read_bytes()
else:
    src = subprocess.check_output(["git", "show", ref + ":" + name], cwd=here)
if sha256(src).hexdigest() != digest:
    raise ValueError("Проверьте версию поляризации C2")
c2 = {"__name__": "c2_fixed"}
exec(compile(src, name, "exec"), c2)
I = range(4)
J = range(1, 4)
pairs = c2["pairs"]
compact = c2["compact"]
axes = list(permutations(I, 2))
g = sp.symbols("g0:4", nonzero=True)
G = sp.diag(*g)


def same(x, y):
    diff = sp.expand(x - y)
    if diff != 0:
        assert sp.cancel(diff) == 0, diff


def oriented(j, i, r):
    return (17 + 6*j + pairs.index((min(i, r), max(i, r))),
            1 if i < r else -1)


# Сопоставление с прямым обходом. Каждая u_i формальна.
u = sp.symbols("u0:4")
sine = [(z**2-z**-2)/(2*sp.I) for z in u]
half = [(z+z**-1)/2 for z in u]
sinh = [(z-z**-1)/(2*sp.I) for z in u]
t = sp.symbols("t0:4")
C = [c*c for c in half]
raw = c2["polarize"](G, u)
H = compact(G, sine, C, t)
weight = [1]*17 + [c for c in half for _ in pairs] + [1]*4
for i in range(45):
    for j in range(45):
        v = H[i, j]
        if v == 0:
            assert raw[i, j] == 0
            continue
        m = i if 17 <= i < 41 else j
        if 17 <= m < 41:
            r = (m-17)//6
            v = v.subs(t[r], sinh[r]/half[r])
        same(raw[i, j], v*weight[i]*weight[j])
print("48 signed loops: independent u0,u1,u2,u3; all 45*45 entries agree")


# Строки при трёх угловых индексах, затем решение на повторе двух.
s = sp.symbols("s0:4")
C = sp.symbols("C0:4")
c = [2*y-1 for y in C]
H = compact(G, s, C, t)
cols = [17+6*j+n for j in I for n, p in enumerate(pairs) if j not in p]
A = H.extract(cols, cols)
det = sp.factor(A.det())
same(det, 65536*sp.prod(g)**3)
assert all(H[i, j] == 0 for i in cols for j in [*range(0, 16, 5), *range(41, 45)])
print("distinct indices:", len(cols), "det =", det)
v = sp.symbols("v0:4")
P = sp.Symbol("P")
D = sp.symbols("D0:4")
Y = sp.Matrix([0]*45)
uij = {}
for i in I:
    Y[5*i], Y[41+i] = D[i], v[i]/g[i]
Y[16] = P
for i, j in axes:
    m, sign = oriented(j, i, j)
    a = sum(t[l]*v[l] for l in I if l != i)-2*t[j]*v[j]
    uij[i, j] = -c[i]*v[i]/4+s[i]*a/8-s[i]*D[j]
    Y[m] = sign*uij[i, j]/g[i]
rows = H*Y
for i in range(17, 41):
    same(rows[i], 0)
for i in I:
    y = -sum(C[j]*(s[i]*D[j]+s[i]*P) for j in I if j != i)
    y -= c[i]*sum(uij[i, j] for j in I if j != i)
    y += t[i]*sum(s[r]*g[i]*uij[r, i]/g[r] for r in I if r != i)/2
    same(rows[41+i], y)
d = sum(s[i]*v[i]/g[i] for i in I)
L = sum(s[i]*uij[i, j]/g[i] for i, j in axes)
for i, j in axes:
    same(rows[4*j+i], s[j]*(C[i]*v[i]+2*sum(uij[i, l] for l in I if l not in (i, j)))/g[i])
for j in I:
    R = -C[j]*(d-s[j]*v[j]/g[j])
    R -= 2*sum(s[i]*uij[i, l]/g[i] for i, l in axes if j not in (i, l))
    same(rows[5*j], R)
same(sum(rows[5*i] for i in I), -4*L+rows[16])
for i in I:
    same(sum(s[j]*rows[4*i+j] for j in I), s[i]*(rows[16]+(sum(C)-C[i])*d))
print("solution: 24 angular, 4 origin, 16 frame, trace and contraction")


# Испытание полуразности и дерева c -> T4(c).
x = sp.symbols("x")
f = lambda y: (1-y)/(5-9*y)
T = lambda y: sp.chebyshevt(4, y)
poly = sp.cancel(T(f(x))-f(T(x))).as_numer_denom()[0]
assert sp.degree(poly) == 8
assert sp.Poly(poly, x, domain="QQ").gcd(sp.Poly(poly.subs(x, T(x)), x, domain="QQ")).is_one
print("consecutive resonance: degree", sp.degree(poly), "gcd over Q = 1")


# Начальная строка убирает кривую до единственной точки.
ratio = 2-2*x/(1-x)
alpha = (ratio-1)/4
same(-2*x*alpha+(1-x)*alpha, (1-3*x)**2/(4*(1-x)))
same(f(sp.Rational(1, 3)), sp.Rational(1, 3))
# При c=1/3 возьмём все синусы положительными и отношение b^2/a^2=3.
tr = 1/sp.sqrt(2)
sr = 2*sp.sqrt(2)/3
Hr = compact(sp.diag(1, -3, -3, -3), [sr]*4, [sp.Rational(2, 3)]*4, [tr]*4)
zr = sp.zeros(45, 1)
zr[41:, 0] = sp.Matrix([3, -1, -1, -1])
assert (Hr*zr)[16:, :].is_zero_matrix
assert not (Hr*zr)[:16, :].is_zero_matrix
print("one-level resonance: cos = 1/3, b^2 = 3 a^2, antisymmetric reading only")

# Совместимая струя. Первая струя фона и ковектор пробы независимы.
p = sp.symbols("p0:4")
V = sp.symbols("V0:4")
gradV = [-p[0], *V[1:]]
gradA = [sp.Symbol("free_time"), *(-p[i] for i in J)]
H0 = compact(G, s, [1]*4, [0]*4)
jet = sp.zeros(45, 1)
for i in I:
    jet[41+i] = 4*p[i]/g[i]
for i, j in permutations(J, 2):
    idx, sign = oriented(j, i, j)
    jet[idx] = -sign*(V[i]+p[i])/g[i]
out = H0*jet
for j in range(17, 45):
    # Приращения репера, мерки входят только через производную.
    val = out[j]
    for k in I:
        val += H0[j, 16].coeff(s[k])*p[k]
        for i in I:
            val += sp.expand(H0[j, 5*i]).coeff(s[k])*(gradA if i == 0 else gradV)[k]
    same(val, 0)
L0, Ls, Lp = out[0], sum(out[5*r] for r in J), out[16]
T0 = s[0]*p[0]/g[0]
PV = sum(s[i]*V[i]/g[i] for i in J)
PP = sum(s[i]*p[i]/g[i] for i in J)
same(L0, 4*PV)
same(Ls, -12*T0-4*PP+4*PV)
same(Lp, -12*(T0+PP))
test = sp.Rational(5, 2)*(Ls-L0)-sp.Rational(3, 2)*Lp
same(test, -12*T0+8*PP)
energy = L0.subs(dict(zip(s, gradV))) + test.subs(dict(zip(s, p)))
same(energy, -12*p[0]**2/g[0]+sum((4*V[i]**2+8*p[i]**2)/g[i] for i in J))
print("all internal rows zero; positive weights with common minus: 12, 8, 4")
null = {**dict(zip(g, (1, -1, -1, -1))), **dict(zip(p, (1, 1, 0, 0))),
        **dict(zip(s, (1, 1, 0, 0))), **dict(zip(V, (0, 0, 0, 0)))}
assert Lp.subs(null) == 0 and energy.subs(null) == -20
print("null control: scalar alone", Lp.subs(null), "coupled", energy.subs(null))

# Независимая диагональ, все углы единичны.
zero_spin = sp.zeros(45, 1)
for i in I:
    zero_spin[41+i] = 4*p[i]/g[i]
out = H0*zero_spin
for r in I:
    same(out[5*r], -4*sum(s[i]*p[i]/g[i] for i in I if i != r))
weights = (-5, 1, 1, 1)
same(sum(weights[r]*out[5*r] for r in I),
     -12*T0+12*PP)
print("diagonal identity case: column weights", weights)


# Две некоммутирующие оси в настоящих двадцати четырёх углах каждой мерки.
from fractions import Fraction as Q
from functools import lru_cache
from types import ModuleType
import sys

import numpy as np


d4 = "6620319677a03d80cac6da6f981658961b7b42f6"
for module, expected in (
    ("mass_data", "1884857ad166bdb95fca06a3358bd3ab3b0fffe3839e70745f9d68759d8ee6a6"),
    ("mass_rows", "dbc9ae31447c0a63c5682b2959f2517a1c94b29a10f2c6f48e39c299c55d18ea")
):
    path = name.split("/C2/")[0]+"/D4/"+module+".py"
    local = here.parents[1] / "D4" / (module+".py")
    if local.is_file() and sha256(local.read_bytes()).hexdigest() == expected:
        contents = local.read_bytes()
    else:
        contents = subprocess.check_output(["git", "show", d4+":"+path], cwd=here)
    if sha256(contents).hexdigest() != expected:
        raise ValueError("Проверьте версию целого опыта Д4")
    model = ModuleType(module)
    sys.modules[module] = model
    exec(compile(contents, path, "exec"), model.__dict__)


def integer_case(n, bad, drop=False):
    M = n**6

    @lru_cache(None)
    def node(x, meter):
        q = Q(x[1], n)
        psi = 1+q+bad*q*q
        d = 1+2*bad*q
        root = model.sqrt_round
        a = root(M*M/psi)
        b = root(M*M*psi**3)
        y = -root(4*M*M*d*d/psi**5)
        return (np.diag(np.array([a, b, b, b], dtype=object)),
                root(M*M*psi), np.array([0, y, 0, 0], dtype=object))

    @lru_cache(None)
    def angular(x, meter, r):
        q = Q(2*x[1]+int(r == 1), 2*n)
        psi = 1+q+bad*q*q
        d = 1+2*bad*q
        l = model.rounded(-2*Q(M, n)*d/psi)
        return [l if i == 1 and j == r and not (drop and r == 3) else 0 for i, j in pairs]

    cut, worst, failed, values = model.all_tests(n, "spatial", (node, angular))
    assert len(values) == 148 and bool(failed) == bool(bad or drop)
    mask = [sum(z[0] == key for z in failed) for key in ("e", "l", "K", "y")]
    print("n", n, "quadratic", bad, "drop", int(drop), "failed", len(failed),
          "/148", "by e,l,K,y", mask, "max/cut %.6g" % float(max(worst.values())/cut))


for n in (64, 256):
    integer_case(n, 0)
    integer_case(n, 1)
    integer_case(n, 0, True)
