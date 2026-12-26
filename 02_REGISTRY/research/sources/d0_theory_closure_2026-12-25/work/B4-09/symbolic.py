# -*- coding: utf-8 -*-
"""К TWO_COORD_THEOREM_RU.md. Точный вывод матрицы closed.py: вторая вариация действия по петлям на двух волнах exp(ikx) и exp(-ikx),
все 48 петель, репер E = (Z в именах 0, 1), Z и частота символьные. Коэффициенты рациональные, округлений нет."""
import itertools, sys, time
from sympy import QQ
from sympy.polys.rings import ring
R, z00, z01, z10, z11, iD, w0, v0, w1, v1 = ring('z00 z01 z10 z11 iD w0 v0 w1 v1', QQ)  # v = 1/w, w_r = exp(i k_r / 2), iD = 1 / det Z
D = z00 * z11 - z01 * z10; O, I1 = R.zero, R.one; ETA = [1, -1, -1, -1]; F = [1, 2]  # рамка 1, 2 отвечает именам 0, 1; рамка 0, 3 отвечает именам 2, 3
def norm(p):
    """w v = 1; степени iD остаются."""
    d = {}
    for (a, b, c, e, n, i, j, k, l), q in p.terms(): m = min(i, j); o = min(k, l); t = (a, b, c, e, n, i - m, j - m, k - o, l - o); d[t] = d.get(t, 0) + q
    return R.from_dict({k: v for k, v in d.items() if v})
def zero(p):
    p = norm(p); n = max([t[4] for t in p.monoms()] or [0]); q = O
    for (a, b, c, e, m, i, j, k, l), x in p.terms(): q += R.from_dict({(a, b, c, e, 0, i, j, k, l): x}) * D**(n - m)
    return norm(q) == 0
def Mx(n, m): return [[O] * m for _ in range(n)]
def mul(A, B): return [[sum((A[i][k] * B[k][j] for k in range(len(B)) if A[i][k] and B[k][j]), O) for j in range(len(B[0]))] for i in range(len(A))]
def add(*Ms): return [[sum((M[i][j] for M in Ms), O) for j in range(len(Ms[0][0]))] for i in range(len(Ms[0]))]
def sc(c, A): return [[c * x for x in r] for r in A]
Id = lambda n: [[I1 if i == j else O for j in range(n)] for i in range(n)]
E0 = Mx(4, 4); E0[1][0], E0[1][1], E0[2][0], E0[2][1], E0[0][2], E0[3][3] = z00, z01, z10, z11, I1, I1
B0 = Mx(4, 4); B0[0][1], B0[0][2], B0[1][1], B0[1][2], B0[2][0], B0[3][3] = z11 * iD, -z01 * iD, -z10 * iD, z00 * iD, I1, I1  # обратная E0
def gen(a, b): m = Mx(4, 4); m[a][b] = R(ETA[b]); m[b][a] = R(-ETA[a]); return m
Z = [[z00, z01], [z10, z11]]
def letters(j):
    """Буква j блока: ('a', 4x4), ('phi',), ('K', r, 4x4), ('y', 4)."""
    if j < 6: m = Mx(4, 4); p = [(0, 0), (0, 1), (1, 0), (1, 1), (2, 2), (3, 3)][j]; m[p[0]][p[1]] = I1; return 'a', m
    if j == 6: return 'phi', None
    if j < 9: return 'K', (j - 7, sc(D, gen(1, 2)))
    if j < 13: q = (j - 9) % 2; r = 2 + (j - 9) // 2; f = 0 if r == 2 else 3; return 'K', (r, add(*[sc(Z[i][q], gen(min(f, F[i]), max(f, F[i]))) for i in (0, 1)]))
    y = [O] * 4
    for i in (0, 1): y[F[i]] = Z[i][j - 13]
    return 'y', y
L = [letters(j) for j in range(15)]
def ph(p2, sg):
    """exp(i sg k.p), p2 удвоенные координаты."""
    q = I1
    for n, a, b in ((p2[0] * sg, w0, v0), (p2[1] * sg, w1, v1)): q *= a**n if n >= 0 else b**(-n)
    return q
def par(i, sg, p2):  # репер, мерка, y волны i в месте p
    k, d = L[i]; c = ph(p2, sg); return (sc(c, mul(E0, d)) if k == 'a' else None), (c if k == 'phi' else O), ([c * x for x in d] if k == 'y' else None)
def edge(i, j, p, r, g):
    """Матрица ребра: части [1, u_i, v_j, u_i v_j]."""
    q = tuple(a + 2 * g * (n == r) for n, a in enumerate(p)); mid = tuple((a + b) // 2 for a, b in zip(p, q)); X = []; e = []; f = []
    for n, sg in ((i, -1), (j, 1)):
        k, d = L[n]; X.append(sc(QQ(g) * ph(mid, sg), d[1]) if k == 'K' and d[0] == r else None); a, b = par(n, sg, p), par(n, sg, q); e.append((a[0], b[0])); f.append(b[1] - a[1])
    N = lambda A: A if A is not None else Mx(4, 4); U = [add(N(X[n]), sc(f[n], Id(4))) for n in (0, 1)]
    UV = add(sc(QQ(1, 2), add(mul(N(X[0]), N(X[1])), mul(N(X[1]), N(X[0])))), sc(f[0], N(X[1])), sc(f[1], N(X[0])), sc(f[0] * f[1], Id(4)))
    col = lambda A: [[x[r]] for x in A]; h = QQ(g, 2); b0 = col(E0); Ep = [col(N(e[n][0])) for n in (0, 1)]; Eq = [col(N(e[n][1])) for n in (0, 1)]
    T = [sc(QQ(g), b0)] + [sc(h, add(Ep[n], Eq[n], mul(U[n], b0))) for n in (0, 1)] + [sc(h, add(mul(U[0], Eq[1]), mul(U[1], Eq[0]), mul(UV, b0)))]
    out = []
    for n, (A, t) in enumerate(zip([Id(4)] + U + [UV], T)): out.append([A[a] + t[a] for a in range(4)] + [[O] * 4 + [I1 if n == 0 else O]])
    return out
def prod(A, B): return [mul(A[0], B[0]), add(mul(A[0], B[1]), mul(A[1], B[0])), add(mul(A[0], B[2]), mul(A[2], B[0])), add(mul(A[0], B[3]), mul(A[1], B[2]), mul(A[2], B[1]), mul(A[3], B[0]))]
def inv(A):
    b = add(sc(QQ(2), Id(5)), sc(QQ(-1), A[0])); m = lambda *q: mul(mul(q[0], q[1]), q[2]); u, v = m(b, A[1], b), m(b, A[2], b)
    return [b, sc(QQ(-1), u), sc(QQ(-1), v), add(sc(QQ(-1), m(b, A[3], b)), mul(mul(u, A[2]), b), mul(mul(v, A[1]), b))]
def form(i, j, r, t):
    """D (b_r Z(b_t) - b_t Z(b_r)) в начале петли, части по u_i, v_j."""
    o = (0, 0, 0, 0); P = [par(i, -1, o), par(j, 1, o)]; a = [L[n][1] if L[n][0] == 'a' else Mx(4, 4) for n in (i, j)]; tr = [sum((x[q][q] for q in range(4)), O) for x in a]; t2 = mul(a[0], a[1]); t2 = sum((t2[q][q] for q in range(4)), O)
    d = [D, D * tr[0], D * tr[1], D * (tr[0] * tr[1] - t2)]; b = [B0, sc(QQ(-1), mul(a[0], B0)), sc(QQ(-1), mul(a[1], B0)), add(mul(mul(a[0], a[1]), B0), mul(mul(a[1], a[0]), B0))]
    y = [None, P[0][2], P[1][2]]; dot = lambda n, m, q: sum((b[n][q][x] * y[m][x] for x in range(4)), O) if y[m] else O
    Zv = lambda q: [[ETA[x] * b[n][q][x] for x in range(4)] for n in range(4)]
    last = lambda q: [O, dot(0, 1, q), dot(0, 2, q), dot(1, 2, q) + dot(2, 1, q)]
    zt, zr, lt, lr = Zv(t), Zv(r), last(t), last(r); out = [Mx(4, 5) for _ in range(4)]; mask = [(A, B, C) for A in range(4) for B in range(4) for C in range(4) if A & B == 0 and A & C == 0 and B & C == 0]
    for A, B, C in mask:
        if not d[A]: continue
        for x in range(4):
            p, q = b[B][r][x], b[B][t][x]
            for n in range(5): out[A | B | C][x][n] += d[A] * (p * (zt[C][n] if n < 4 else lt[C]) - q * (zr[C][n] if n < 4 else lr[C]))
    return out
def entry(i, j):
    s = O
    for r, t in itertools.permutations(range(4), 2):
        P = form(i, j, r, t)
        for a, b in itertools.product((1, -1), repeat=2):
            o = (0, 0, 0, 0); p1 = tuple(2 * a * (n == r) for n in range(4)); p3 = tuple(2 * b * (n == t) for n in range(4))
            H = prod(prod(edge(i, j, o, r, a), edge(i, j, p1, t, b)), inv(prod(edge(i, j, o, t, b), edge(i, j, p3, r, a))))
            for A in range(4): s += a * b * sum((P[A][x][n] * H[3 - A][x][n] for x in range(4) for n in range(5) if P[A][x][n] and H[3 - A][x][n]), O)
    return norm(s)
def target():
    """closed.py в кольце: i sin k, cos k, cos(k/2), i sin(k/2) через w; G = Z^T Z."""
    is_ = [(w0**2 - v0**2) / 2, (w1**2 - v1**2) / 2]; co = [(w0**2 + v0**2) / 2, (w1**2 + v1**2) / 2]; c = [(w0 + v0) / 2, (w1 + v1) / 2]; ih = [(w0 - v0) / 2, (w1 - v1) / 2]; C = [x**2 for x in c]
    G = [[z00**2 + z10**2, z00 * z01 + z10 * z11], [z00 * z01 + z10 * z11, z01**2 + z11**2]]; M = Mx(15, 15); X2, X3, Y = 9, 11, 13
    for q in (0, 1):
        n, sg = 1 - q, (1 if q == 0 else -1)
        for col, v, w in ((2 * n, is_[1], C[0]), (2 * n + 1, -is_[0], C[1])):
            M[X2 + q][col] = M[X3 + q][col] = M[col][X2 + q] = sg * v / 2; M[col][X3 + q] = -sg * v / 2; M[Y + q][col] = sg * v * w / 4; M[col][Y + q] = -sg * v * w / 4
        M[X2 + q][5] = M[X3 + q][4] = M[5][X2 + q] = -is_[q] / 2; M[4][X3 + q] = is_[q] / 2; M[Y + q][4] = M[Y + q][5] = -is_[q] / 4; M[4][Y + q] = M[5][Y + q] = is_[q] / 4
        f = is_[q] * (2 + C[1 - q]) / 4; M[Y + q][6] = -f; M[6][Y + q] = f
        for p in (0, 1): M[X2 + q][X3 + p] = G[q][p] / 2; M[X3 + q][X2 + p] = -G[q][p] / 2; M[X2 + q][Y + p] = M[X3 + q][Y + p] = G[q][p] * co[p] / 4; M[Y + q][X3 + p] = G[q][p] * co[q] / 4; M[Y + q][X2 + p] = -G[q][p] * co[q] / 4
        a, b = -c[0] * G[1][q] / 2, c[1] * G[0][q] / 2
        for x, t in ((X2, -1), (X3, 1)): M[x + q][7], M[x + q][8] = a, b; M[7][x + q], M[8][x + q] = t * a, t * b
        a, b = -ih[0] * is_[1] * G[0][q] / 8 - c[0] * co[1] * G[1][q] / 4, c[1] * co[0] * G[0][q] / 4 + ih[1] * is_[0] * G[1][q] / 8
        M[Y + q][7], M[Y + q][8] = a, b; M[7][Y + q], M[8][Y + q] = a, b
    for r in (4, 5): M[r][7], M[r][8] = -is_[1] * c[0] / 2, is_[0] * c[1] / 2; M[7][r], M[8][r] = is_[1] * c[0] / 2, -is_[0] * c[1] / 2
    return M
def side():
    """Векторный и тензорный блоки: нужные свойства строк."""
    global L
    is_ = [(w0**2 - v0**2) / 2, (w1**2 - v1**2) / 2]; c = [(w0 + v0) / 2, (w1 + v1) / 2]; unit = lambda a, b: [[I1 if (x, y) == (a, b) else O for y in range(4)] for x in range(4)]
    vecK = lambda f, q: add(*[sc(Z[i][q], gen(min(f, F[i]), max(f, F[i]))) for i in (0, 1)])
    # t0 t1 b0 b1 P0^0 P0^1 P1^0 P1^1 kappa y Q
    L = [('a', unit(0, 2)), ('a', unit(1, 2)), ('a', unit(2, 0)), ('a', unit(2, 1))] + [('K', (r, vecK(0, q))) for r in (0, 1) for q in (0, 1)] + [('K', (3, gen(0, 3))), ('y', [I1, O, O, O]), ('K', (2, gen(1, 2)))]
    H = QQ(1, 2); T = [{5: is_[1] * c[0] * H, 7: -is_[0] * c[1] * H, 8: -is_[0] * H, 9: -is_[0] / 4}, {4: -is_[1] * c[0] * H, 6: is_[0] * c[1] * H, 8: -is_[1] * H, 9: -is_[1] / 4}, None, None,
        {1: -is_[1] * c[0] * H, 7: c[0] * c[1] * H, 8: c[0] * H, 9: c[0] / 4}, {0: is_[1] * c[0] * H, 6: -c[0] * c[1] * H}, {1: is_[0] * c[1] * H, 5: -c[0] * c[1] * H}, {0: -is_[0] * c[1] * H, 4: c[0] * c[1] * H, 8: c[1] * H, 9: c[1] / 4},
        {0: -is_[0] * H, 1: -is_[1] * H, 4: c[0] * H, 7: c[1] * H, 9: R(QQ(1, 4))}, {0: is_[0] / 4, 1: is_[1] / 4, 4: -c[0] / 4, 7: -c[1] / 4, 8: R(QQ(-1, 4))}]
    ok = True
    for i in range(10):
        row = [entry(i, j) for j in range(11)]
        if T[i] is None: ok &= all(r == 0 for r in row[:10]) and any(zero(row[10] - f * is_[3 - i]) for f in (16, -16)); continue
        f = next((f for f in (32, -32) if all(zero(row[j] - f * D * T[i].get(j, O)) for j in range(10))), None); ok &= f is not None
    print('векторный блок: строки без Q не зависят от метрики, строки b дают s Q = 0:', ok)
    # f = a23, g = a32, K_r в плоскости (2, 3), u = x2 в плоскости (a, 3), w = x3 в плоскости (a, 2)
    L = [('a', unit(2, 3)), ('a', unit(3, 2))] + [('K', (r, gen(0, 3))) for r in (0, 1)] + [('K', (2, vecK(3, q))) for q in (0, 1)] + [('K', (3, vecK(0, q))) for q in (0, 1)]
    M = [[entry(i, j) for j in range(8)] for i in range(8)]; G = [[z00**2 + z10**2, z00 * z01 + z10 * z11], [z00 * z01 + z10 * z11, z01**2 + z11**2]]; good = False
    for e in (1, -1):  # u-строка + e w-строка не содержит K_r
        for a, b, d in itertools.product((1, -1), repeat=3):
            good |= all(zero(M[4 + q][x] + e * M[6 + q][x] - y) for q in (0, 1) for x, y in ((0, 16 * a * D * is_[q]), (1, 16 * b * D * is_[q]), (2, O), (3, O))) and all(zero(M[4 + q][4 + p] + e * M[6 + q][4 + p] - 16 * d * D * G[q][p]) and zero(M[4 + q][6 + p] + e * M[6 + q][6 + p] - 16 * d * f * D * G[q][p]) for q in (0, 1) for p in (0, 1) for f in (next((f for f in (1, -1) if zero(M[4][6] + e * M[6][6] - 16 * d * f * D * G[0][0])), 1),))
    r0 = all(M[0][x] == 0 for x in (0, 1, 2, 3, 6, 7)) and all(M[1][x] == 0 for x in range(6)) and all(any(zero(M[0][4 + q] - f * D * is_[q]) for f in (16, -16)) and any(zero(M[1][6 + q] - f * D * is_[q]) for f in (16, -16)) for q in (0, 1))
    print('тензорный блок: s u = 0, s w = 0 и i s (f -+ g) = +-G (u +- w):', good and r0); return ok and good and r0
if __name__ == '__main__':
    t0 = time.time(); T = target(); bad = []; fac = {}; n = 0
    for i in range(15):
        for j in range(15):
            s = entry(i, j); t = norm(D * T[i][j])
            if t == 0: ok = zero(s)
            else:
                if i not in fac:  # множитель строки один на всю строку
                    m = s.monoms()[0] if s else None; fac[i] = next((f for f in [QQ(a, b) for b in (1, 2, 4, 8) for a in (1, -1, 2, -2, 4, -4, 8, -8, 16, -16, 32, -32, 64, -64)] if zero(s - f * t)), None)
                ok = fac[i] is not None and zero(s - fac[i] * t); n += 1
            if not ok: bad.append((i, j))
        print(f'строка {i}: множитель {fac.get(i)}, расхождений {sum(b[0] == i for b in bad)}, {time.time() - t0:.0f} с', flush=True)
    print(f'ненулевых элементов {n} из 225, расхождений {len(bad)}', bad[:20]); good = side(); print('все ожидания выполнены:', good and not bad); sys.exit(0 if good and not bad else 1)
