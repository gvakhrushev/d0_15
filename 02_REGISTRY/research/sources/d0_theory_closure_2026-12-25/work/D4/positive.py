"""Д4. Положительные обходы, шесть плоскостей, перенос двух масштабов."""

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


from itertools import combinations

I = sp.eye(4)
pairs = ns["pairs"]
skew = ns["skew"]
Q = sp.Rational
G = sp.Matrix(4, 4, lambda i, j: sp.Symbol("g%d%d" % (min(i, j), max(i, j))))
v = [*sp.symbols("v0:3", nonzero=True), sp.S.One]
d = [u - 1 for u in v]
m = [(u + 1) / 2 for u in v]
n = [(1 + 1 / u) / 2 for u in v]
x = sp.Matrix(sp.symbols("x0:24"))
X = [sum((x[6 * i + j] * B for j, B in enumerate(skew)), sp.zeros(4)) for i in range(4)]
p = sp.Symbol("p")


def check(A):
    assert all(sp.expand(q) == 0 for q in A)


def right(i, j, U):
    return U[i] * (v[j] * I[:, j] + d[j] / 2 * I[:, i]) - U[j] * (
        v[i] * I[:, i] + d[i] / 2 * I[:, j]
    )


# Строим смещение исходным проходом по четырём сторонам. Вектор
# места середины умножается на минус изменение поворота.
B = sp.Matrix(4, 4, sp.symbols("b0:16"))


def read(i, j):
    r = sp.zeros(4, 1)
    shift = sp.zeros(4, 1)
    u = sp.S.One
    for k, sign in [(i, 1), (j, 1), (i, -1), (j, -1)]:
        end = r + sign * I[:, k]
        unext = u * v[k] ** sign
        L = (u if sign == 1 else -unext) * X[k] * G
        shift += sign * (u + unext) / 2 * B[:, k] - L * (r + end) / 2
        u, r = sp.cancel(unext), end
    assert u == 1 and r.is_zero_matrix
    return sp.expand(shift)


R = {}
for i, j in pairs:
    R[i, j] = read(i, j)
    check(
        R[i, j]
        - d[i] * m[j] * B[:, j]
        + d[j] * m[i] * B[:, i]
        - right(i, j, [a * G for a in X])
    )
print("oriented ++, arbitrary coframe and metric: 24/24")


def cyc(i, j, k):
    return ((i, j, k), (j, k, i), (k, i, j))


for i, j, k in combinations(range(4), 3):
    left = sp.zeros(4, 1)
    check(
        sum(
            (
                d[a] * R[min(b, c), max(b, c)] * (1 if b < c else -1)
                - (d[a] * X[b] - d[b] * X[a]) * v[c] * G[:, c]
                for a, b, c in cyc(i, j, k)
            ),
            left,
        )
    )
print("cyclic differences in 4 triples: 16/16, no coframe variation remains")
A = [G * a * G for a in X]
for i in range(3):
    Y = G * R[i, 3].subs(dict(zip(B, p * I)))
    check(
        [
            Y[3] - d[i] * p * G[3, 3] + v[i] * A[3][3, i],
            Y[i] - d[i] * p * G[i, 3] + A[i][3, i] - d[i] / 2 * A[3][3, i],
        ]
    )
    # Хранение p и 03 у пассивного ребра, затем 03 у активного.
    u = v[i]
    a, b = sp.symbols("a b")
    old = (1 - u**-2) * (a + b)
    kids = (1 - 1 / u) * a + (1 + 1 / u) * b

    def comp(u, p):
        return (u - 1) * p * (G[i, 3] + G[3, 3] * (1 - 1 / u) / 2)

    residual = comp(u**2, a + b) - (1 + u) * comp(u, a) - (1 - u) * comp(-u, b)
    check([2 * residual - (u**2 - 1) * G[3, 3] * (old - kids)])
    check([4 * residual - (u**2 - 1) * G[3, 3] * (old + (old - 2 * kids))])
print("half-difference, both edges: 3 Laurent identities, including parity")
# У полного оператора по косым матрицам есть треугольная разбивка.
L = sp.Matrix.vstack(*[right(i, j, X) for i, j in pairs]).jacobian(x)
a = [4 * q + k for q, pair in enumerate(pairs) for k in pair]
b = [6 * k + q for q, pair in enumerate(pairs) for k in pair]
c = [q for q in range(24) if q not in a]
e = [q for q in range(24) if q not in b]
assert L.extract(a, e).is_zero_matrix
Q1 = L.extract(a, b)
Q2 = L.extract(c, e)
D = sp.prod((v[i] * v[j] - d[i] * d[j] / 4) for i, j in pairs)
assert sp.cancel(Q1.det() / D) in (1, -1)
assert sp.cancel(Q2.det() / sp.prod(v) ** 3) in (16, -16)
print(
    "torsion determinant magnitude: 16 times product of 6 pair factors and the cube of the phase product"
)
for q in [(1, 1, 1), (-1, 1, 1), (-1, -1, 1), (-1, -1, -1)]:
    M = L.subs(dict(zip(v, q)))
    assert M.rank() == 24 - q.count(-1) * (q.count(-1) - 1) // 2
    print("corner", q, "rank", M.rank())

# Проверка формулы, исключающей остаточное z, на матрице C2.
s = sp.Matrix([*sp.symbols("s:3"), 0])
t = [*sp.symbols("t:3"), 0]
co = [*sp.symbols("C0:3"), 1]
z = sp.Matrix(sp.symbols("z:4"))
H = ns["compact"](G, s, co, t)
Y = H[17:41, 41:] * z
D = sp.diag(*[2 * a - 1 for a in co])
vec = G * D * z


def wedge(a, b):
    return a * b.T - b * a.T


U = sum((D[i, i] * wedge(I[:, i], G[:, i]) for i in range(4)), sp.zeros(4))
for i in range(4):
    F = (
        wedge(I[:, i], vec)
        - z[i] * U
        - t[i] * wedge(s.dot(z) * I[:, i] - z[i] * s, G[:, i]) / 2
    )
    check([Y[6 * i + j] - F[u, w] for j, (u, w) in enumerate(pairs)])
print("z equations for independent s,C,t,g: 24/24")


# Асимметрия последнего столбца. Вещественное усреднение теряет ранг.
# При t=(1/3,5,0) подберём положительную H0 с s' C^-1 H0 s=0.
def trace_test(ts):
    C = sp.diag(*(1 / (1 + u * u) for u in ts))
    p = 2 * C * sp.Matrix(ts)
    A = sp.Matrix([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
    a = sp.Symbol("a")
    A[0, 1] = A[1, 0] = a
    A = A.subs(a, sp.solve((p.T * C.inv() * A * p)[0], a)[0])
    assert A.det() > 0 and (p.T * C.inv() * A * p)[0] == 0
    E = sp.diag(*(1 / (1 - sp.I * u) for u in ts))
    r = sp.expand((p.T * E.inv() * A * p)[0])
    assert sp.re(r) == p.dot(A * p) > 0
    print("real averages vanish, ++ real part", sp.re(r), "det", A.det())


trace_test([Q(1, 3), Q(5), Q(0)])


# Короткие частоты всех типов с π, π/2. Остальные уже не возвращаются
# к этим значениям при извлечении квадратного корня на окружности.
def depth(k, forbidden):
    if not set(k) & forbidden:
        return 0
    return 1 + max(
        depth(j, forbidden)
        for j in product(*[({0, 1} if u == 0 else {2} if u == 1 else {3}) for u in k])
    )


for bad in [{1}, {1, 2}]:
    r = max(depth(k, bad) for k in product(range(4), repeat=3) if any(k))
    assert r == 3 * len(bad)
    print("depth before the final local test", r)
