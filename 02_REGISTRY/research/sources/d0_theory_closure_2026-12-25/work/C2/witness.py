"""C2. Прямая сверка осевого примера по развёртке 48 петель при малых δ.

mpmath для 70 десятичных знаков. NumPy для восстановления реперов
по трём начальным числам и проверки сигнатуры исходной пробы. Аналитическое доказательство в AXIS_RU.md.
"""
from itertools import product
import mpmath as mp
import numpy as np
import sympy as sp
from c2_symbol import polarize, pairs

mp.mp.dps = 70
M = mp.mpf
# Времениподобна четвёртая ось. Матрица в первых трёх направлениях
# отрицательно определена по главным минорам -4, 7 и -19.
metric = sp.Matrix([[-4, -1, -1, 0], [-1, -2, 0, 0], [-1, 0, -3, 0], [0, 0, 0, 1]])
g = mp.matrix([list(map(int, row)) for row in metric.tolist()])
v = mp.matrix([0, g[0, 2], -g[0, 1], 0])
L = g*v
I = range(3)
eps = list(product([1, -1], repeat=3))
pick = [0, 1, 2, 3, 4, 5, 6, 8, 10]


def signature():
    E = np.eye(4)+.2*np.random.default_rng(2).normal(size=(4, 4))
    G = E.T@np.diag([1, -1, -1, -1])@E
    w = np.linalg.eigvalsh(np.linalg.inv(G)[:3, :3])
    assert w[1] < 0 < w[2]
    print("B4-09 long.py background, eigenvalues of active inverse:",
          " ".join("%.8f" % a for a in w))
    minors = [metric[:i, :i].det() for i in (1, 2, 3)]
    assert minors == [-4, 7, -19]
    print("new spatial background: leading minors", minors)


def operator(background=metric, vector=False):
    t = sp.symbols('w0:3')
    H = polarize(background, [*t, sp.Integer(1)]).todok()
    evaluate = sp.lambdify(t, list(H.values()), modules='mpmath', cse=True)
    def apply(k, V):
        out = [M(0)]*45
        for ((i, j), c) in zip(H, evaluate(*(mp.exp(1j*x/2) for x in k[:3]))):
            out[i] += c*V[j]
        return out if vector else max(map(abs, out))
    return apply


def core(delta, n, g=g, v=v, L=L):
    u = M(1)/2**n
    q = (-1)**n*2*mp.pi/3
    k = [q, L[1]*delta*u, L[2]*delta*u, M(0)]
    A = mp.matrix(4)
    for j in range(4):
        A[0, j] = (u*L[j]/4-mp.sin(k[j])/delta)/mp.sin(q)
        for i in range(1, 4):
            A[i, j] = -u*v[i]*g[0, j]/mp.sin(q) if j else 0
    X = []
    for j in range(4):
        e = mp.eye(4)[:, j]
        W = (e*v.T-v*e.T)*u*mp.sinc(k[j]/2)/4 if j else mp.matrix(4)
        X.extend(W[r, t] for r, t in pairs)
    return k, list(A)+[M(0)]+X+list(u*v)


def lateral(k, diff):
    c = [mp.cos(x/2) for x in k]
    b = [mp.sin(x/2) for x in k]
    cols, waves = [], []
    for z in eps:
        if z[1:] == (1, 1):
            continue
        x = [a*r for a, r in zip(c, z)]
        w = [4+sum(x)-t for t in x]
        q = [k[i]/2+(mp.pi if z[i] < 0 else M(0)) for i in I]+[M(0)]
        for d in ([w[1], -w[0], 0], [w[2], 0, -w[0]]):
            A = mp.matrix(4)
            for i, j in product(I, repeat=2):
                A[i, j] = z[i]*z[j]*b[j]*d[i]/b[i]
            cols.append([A[i, j] for i, j in product(I, repeat=2)])
            waves.append((q, list(A)+[-sum(d)]+[M(0)]*28))
    rhs = mp.matrix([diff[4*i+j] for i, j in product(I, repeat=2)])
    coeff = mp.lu_solve(mp.matrix([cols[t] for t in pick]).T, rhs)
    for i, t in enumerate(pick):
        q, V = waves[t]
        yield q, [coeff[i]*a for a in V]


def compare():
    apply = operator()
    for delta in map(M, ('0.01', '0.0001', '0.000001')):
        residual = store = side = M(0)
        for n in range(4):
            k, V = core(delta, n)
            residual = max(residual, 4**n*apply(k, V))
            if not n:
                curl = 2*mp.sin(k[0]/2)*max(map(abs, V[23:35]))
            q, U = core(delta, n+1)
            parts = list(lateral(k, [a-b for a, b in zip(V, U)]))
            for p, B in parts:
                side = max(side, apply(p, B))
            parts.append((q, U))
            acc = list(V)
            for p, B in parts:
                for j in range(45):
                    if j < 17:
                        t = 1
                    elif j >= 41:
                        t = 2
                    else:
                        r = (j-17)//6
                        t = 2*mp.cos(p[r]/2)*mp.exp(1j*(p[r]-k[r]/2))
                    acc[j] -= t*B[j]
            store = max(store, max(map(abs, acc)))
        assert store < M("1e-45") and side < M("1e-45")
        assert curl > M('0.4') and residual < 50*delta
        print("delta", mp.nstr(delta, 4), "max 4^n row", mp.nstr(residual, 8),
              "curl", mp.nstr(curl, 8), "storage and lateral rows < 1e-45")


def margin(seed):
    """Проверка именно на реперах 8 и 5 из MARGIN. Не инвертируем H*H."""
    data = np.eye(4)
    data[:3, :3] += .15*np.random.default_rng(seed).normal(size=(3, 3))
    E = sp.Matrix([[sp.Rational(*float(x).as_integer_ratio()) for x in row] for row in data])
    G = E.T*sp.diag(1, -1, -1, -1)*E
    assert E.det() > 0 and all(G[i, 3] == 0 for i in I)
    V = sp.Matrix([0, G[0, 2], -G[0, 1], 0])
    D = G*V
    assert D[0] == D[3] == 0 and D[1]*D[2]*(D[1]**2-D[2]**2) != 0

    def high(A):
        return mp.matrix([[M(int(x.p))/int(x.q) for x in row] for row in A.tolist()])

    def change(u, frame):
        Z = mp.matrix(4)
        for (i, j), x in zip(pairs, u):
            Z[i, j], Z[j, i] = x, -x
        Z = frame*Z*frame.T
        return [Z[i, j] for i, j in pairs]

    e = high(E)
    dual = (e**-1).T
    g, v, L = high(G), high(V), high(D)
    apply = operator(G, vector=True)
    print("MARGIN frame", seed, "exact nonvanishing test true, L1 L2",
          mp.nstr(L[1], 9), mp.nstr(L[2], 9))
    prev = None
    for delta in map(M, ("1e-2", "1e-4", "1e-6", "1e-8")):
        squares = M(0)
        for n in range(3):
            k, u = core(delta, n, g, v, L)
            a = apply(k, u)
            R = list(a[:17])
            for r in range(4):
                R.extend(change(a[17+6*r:23+6*r], dual))
            R.extend(dual*mp.matrix(a[41:]))
            squares += sum(abs(x)**2 for x in R)*(mp.det(e)/4)**2
            if n == 0:
                X = [change(u[17+6*r:23+6*r], e) for r in I]
                F = [2*(mp.sin(k[i]/2)*X[j][l]-mp.sin(k[j]/2)*X[i][l])
                     for i in I for j in I if i < j for l in range(6)]
                curl = mp.norm(F)
        gain = curl/mp.sqrt(squares)
        if prev is not None:
            assert 90 < gain/prev < 110
        assert gain > 0
        print("delta", mp.nstr(delta, 3), "3 levels, curl norm", mp.nstr(curl, 8),
              "row norm", mp.nstr(mp.sqrt(squares), 8), "ratio", mp.nstr(gain, 8))
        prev = gain


if __name__ == '__main__':
    signature()
    compare()
    for seed in (8, 5):
        margin(seed)
