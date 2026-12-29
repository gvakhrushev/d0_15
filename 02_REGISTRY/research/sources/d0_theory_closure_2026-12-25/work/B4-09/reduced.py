"""К REDUCED_RU.md. Действие по 48 петлям на торе 5 x 5 как многочлен над Q от всех букв (до второго порядка по связи и y), разбиение на пары.
Сверка с явной формулой: разность должна быть нулевым многочленом."""
import sys, itertools, time
from sympy import ring, QQ
n = int(sys.argv[1]) if len(sys.argv) > 1 else 5; S = list(itertools.product(range(n), repeat=2)); names = []
for i, j in S: names += [f'{q}_{i}{j}' for q in ('E00', 'E01', 'E10', 'E11', 'f2', 'f3', 'x20', 'x21', 'x30', 'x31', 'w0', 'w1', 'y0', 'y1', 'p')]
R, *g = ring(names, QQ); V = dict(zip(names, g)); Z, O = R.zero, R.one; eta = [1, -1, -1, -1]
v = lambda q, s: V[f'{q}_{s[0] % n}{s[1] % n}']
small = [k for k, m in enumerate(names) if m[0] in 'xwy']
def cut(P): return R.from_dict({m: c for m, c in P.items() if sum(m[k] for k in small) <= 2})
def mul(A, B): return [[cut(sum((a * b for a, b in zip(r, c) if a and b), Z)) for c in zip(*B)] for r in A]
def e(s, d):                                      # столбец репера, буква p = exp(Phi) умножает столбец при переносе
    return [v('E0%d' % d, s), v('E1%d' % d, s), Z, Z] if d < 2 else [Z, Z, v('f2', s) if d == 2 else Z, v('f3', s) if d == 3 else Z]
def K(s, d):                                      # связь на ребре s -> s + d, верхний и нижний значок рамки; половина ребра в узле s
    M = [[Z] * 4 for _ in range(4)]
    if d < 2: M[0][1] = -v('w%d' % d, s); M[1][0] = -v('w%d' % d, s)
    else:
        for a in (0, 1): x = v('x%d%d' % (d, a), s); M[a][d] = -x; M[d][a] = -x * eta[a]
    return M
I = [[O if i == j else Z for j in range(4)] for i in range(4)]
def U(s, d, g):
    a = K(s, d) if g > 0 else [[-q for q in r] for r in K(sh(s, d, -1), d)]; b = mul(a, a); return [[I[i][j] + a[i][j] + b[i][j] / 2 for j in range(4)] for i in range(4)]
def sh(s, d, g): return s if d > 1 else ((s[0] + g * (d == 0)) % n, (s[1] + g * (d == 1)) % n)
def act(M, u): return [cut(sum((a * b for a, b in zip(r, u)), Z)) for r in M]
def loops():
    tot = Z
    for s in S:
        E = [[v('E%d%d' % (a, r), s) for r in (0, 1)] for a in (0, 1)]; vol = E[0][0] * E[1][1] - E[0][1] * E[1][0]; F = v('f2', s) * v('f3', s); y = [v('y0', s), v('y1', s), Z, Z]
        co = {0: [E[1][1], -E[0][1], Z, Z], 1: [-E[1][0], E[0][0], Z, Z]}          # vol * обратный репер
        for r, t in itertools.combinations(range(4), 2):
            if (r, t) == (0, 1): P = [[Z] * 4 for _ in range(4)]; P[0][1], P[1][0] = F, -F
            elif (r, t) == (2, 3): P = [[Z] * 4 for _ in range(4)]; P[2][3], P[3][2] = vol, -vol
            else: P = [[Z] * 4 for _ in range(4)]; ff = v('f3' if t == 2 else 'f2', s); P[0][t], P[1][t] = co[r][0] * ff, co[r][1] * ff; P[t][0], P[t][1] = -P[0][t], -P[1][t]
            for g1, g2 in itertools.product((1, -1), repeat=2):
                a = sh(s, r, g1); b = sh(a, t, g2); c = sh(s, t, g2); U1, U2, U3, U4 = U(s, r, g1), U(a, t, g2), U(s, t, g2), U(c, r, g1); A = mul(U1, U2); B = mul(U3, U4)
                Bi = [[B[j][i] * eta[i] * eta[j] for j in range(4)] for i in range(4)]; H = mul(A, Bi); pe = lambda q, d, g: [v('p', q) * z * g / 2 for z in e(q, d)]
                T1 = [p + q for p, q in zip(pe(s, r, g1), act(U1, [i + j for i, j in zip(pe(a, r, g1), pe(a, t, g2))]))]; T1 = [p + q for p, q in zip(T1, act(A, pe(b, t, g2)))]
                T2 = [p + q for p, q in zip(pe(s, t, g2), act(U3, [i + j for i, j in zip(pe(c, t, g2), pe(c, r, g1))]))]; T2 = [p + q for p, q in zip(T2, act(B, pe(b, r, g1)))]; T = [p - q for p, q in zip(T1, act(H, T2))]
                tot += g1 * g2 * cut(sum((P[i][j] * (H[i][j] * eta[j] + T[i] * y[j]) for i in range(4) for j in range(4) if P[i][j]), Z))
    return cut(tot)
br = lambda a, b: cut(a[0] * b[1] - a[1] * b[0])            # [a, b]: площадь в рамке
def tr(s, d, g, u):                                          # перенос вектора плоскости (0, 1) из s + g d в s
    w = v('w%d' % d, s) if g > 0 else -v('w%d' % d, sh(s, d, -1)); q = w * w / 2; return [cut(u[0] - w * u[1] + q * u[0]), cut(u[1] - w * u[0] + q * u[1])]
def formula():
    tot = Z; bil = lambda a, b: a[0] * b[0] - a[1] * b[1]
    for s in S:
        E = lambda q, r: [v('E0%d' % r, q), v('E1%d' % r, q)]; F = lambda q: v('f2', q) * v('f3', q); vol = br(E(s, 0), E(s, 1)); y = [v('y0', s), v('y1', s)]; X = {A: [v('x%d0' % A, s), v('x%d1' % A, s)] for A in (2, 3)}
        tot -= 8 * vol * bil(X[2], X[3])                                                               # x2 x3
        sg = {0: -1, 1: 1}
        for r, g in itertools.product((0, 1), (1, -1)):
            q = sh(s, r, g); H = lambda u: tr(s, r, g, u)
            for A, B in ((2, 3), (3, 2)):
                fB, fA = v('f%d' % B, s), v('f%d' % A, s)
                tot += 4 * sg[r] * g * br(X[A], [z * v('f%d' % B, q) for z in H(E(q, 1 - r))])          # x_A и разность E f_B
                a = br(y, E(s, 1 - r)) * fB; xq = H([v('x%d0' % A, q), v('x%d1' % A, q)]); eb = [z * v('p', s) + t * v('p', q) for z, t in zip(E(s, r), H(E(q, r)))]
                tot += sg[r] * a * (2 * g * v('f%d' % A, q) * v('p', q) + bil(xq, eb))                   # y и разность f_A p, y и x
        for a, b in itertools.product((1, -1), repeat=2):                                               # петли плоскости (0, 1): поток и обход репера
            m1, m2 = sh(s, 0, a), sh(s, 1, b); e = lambda q, r: [z * v('p', q) for z in E(q, r)]; add = lambda *u: [sum(z, Z) for z in zip(*u)]; k = lambda c, u: [c * z / 2 for z in u]; c = sh(m1, 1, b)
            t1 = add(k(a, e(s, 0)), tr(s, 0, a, add(k(a, e(m1, 0)), k(b, e(m1, 1)), tr(m1, 1, b, k(b, e(c, 1)))))); t2 = add(k(b, e(s, 1)), tr(s, 1, b, add(k(b, e(m2, 1)), k(a, e(m2, 0)), tr(m2, 0, a, k(a, e(c, 0))))))
            W = lambda q, d, g: v('w%d' % d, q) if g > 0 else -v('w%d' % d, sh(q, d, -1)); fl = W(s, 0, a) + W(m1, 1, b) - W(m2, 0, a) - W(s, 1, b)
            t2 = [t2[0] - fl * t2[1], t2[1] - fl * t2[0]]; T = [p - q for p, q in zip(t1, t2)]; tot += a * b * F(s) * (2 * fl + br(T, y))
    return cut(tot)
if __name__ == '__main__':
    t = time.time(); L = loops(); P = formula(); D = L - P; kind = lambda m: ''.join(sorted(names[k][0] for k in small for _ in range(m[k])))
    print(f'loops: членов в действии {len(L)}, в явной формуле {len(P)}, время {time.time() - t:.1f} с')
    for z in sorted({kind(m) for m in list(L) + list(P)}): print(f'   {z:3s} членов {sum(kind(m) == z for m in L):4d}, разность {sum(kind(m) == z for m in D)}')
    print('все ожидания выполнены:', D == 0); sys.exit(0 if D == 0 else 1)
