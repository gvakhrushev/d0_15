"""К SLICE_LOOPS_RU.md. Строка буквы e_0 на срезе x0 = const, тор n x n, четвёртое направление 3 без сдвига. Буквы: связь a, b поворотов (0, 1, 2) на рёбрах 1, 2, вектор x на ребре 3,
поля j1, j2 (для пробы xi это e2 x xi / f и xi x e1 / f), постоянный бивектор P. Сумма по петлям до второго порядка по связи есть многочлен над Q; сверка с явной формулой."""
import sys, itertools, time
from sympy import ring, QQ
n = int(sys.argv[1]) if len(sys.argv) > 1 else 5; S = list(itertools.product(range(n), repeat=2)); L = ['a', 'b', 'x', 'j1', 'j2']
names = [f'{q}{k}_{i}_{j}' for i, j in S for q in L for k in range(3)] + ['P0', 'P1', 'P2']; R, *g = ring(names, QQ); V = dict(zip(names, g)); Z, O = R.zero, R.one; eta = [1, -1, -1, -1]
small = [k for k, m in enumerate(names) if m[0] in 'abx']; pr = [(0, 1), (0, 2), (1, 2)]; sh = lambda s, r, d: s if r == 3 else ((s[0] + d * (r == 1)) % n, (s[1] + d * (r == 2)) % n)
cut = lambda P: R.from_dict({m: c for m, c in P.items() if sum(m[k] for k in small) <= 2}); v = lambda q, s: [V[f'{q}{k}_{s[0]}_{s[1]}'] for k in range(3)]
def mul(A, B): return [[cut(sum((p * q for p, q in zip(r, c) if p and q), Z)) for c in zip(*B)] for r in A]
def anti(w, x):                                              # A eta, A кососимметрична
    A = [[Z] * 4 for _ in range(4)]
    for (i, j), c in zip(pr, w): A[i][j] = c * eta[j]; A[j][i] = -c * eta[i]
    for i in range(3): A[i][3] = x[i] * eta[3]; A[3][i] = -x[i] * eta[i]
    return A
z3 = [Z] * 3; K = lambda s, r: anti(z3, v('x', s)) if r == 3 else anti(v('ab'[r - 1], s), z3); neg = lambda A: [[-q for q in r] for r in A]; add = lambda *M: [[sum(q, Z) for q in zip(*r)] for r in zip(*M)]
def U(s, r, d): A = K(s, r) if d > 0 else neg(K(sh(s, r, -1), r)); B = mul(A, A); return [[(O if i == j else Z) + A[i][j] + B[i][j] / 2 for j in range(4)] for i in range(4)]
T = lambda M: [[M[j][i] * eta[i] * eta[j] for j in range(4)] for i in range(4)]; dot = lambda P, H: cut(sum((P[i][j] * H[i][j] * eta[j] for i in range(4) for j in range(4) if P[i][j]), Z))
def biv(w, x): A = anti(w, x); return [[A[i][j] * eta[j] for j in range(4)] for i in range(4)]
PP = biv([V['P0'], V['P1'], V['P2']], z3); J = lambda r, s: biv(z3, v(f'j{r}', s))
def loops(r, t, P):
    out = Z
    for s in S:
        Q = P(s)
        for g1, g2 in itertools.product((1, -1), repeat=2): H = mul(mul(U(s, r, g1), U(sh(s, r, g1), t, g2)), T(mul(U(s, t, g2), U(sh(s, t, g2), r, g1)))); out += g1 * g2 * dot(Q, H)
    return out
com = lambda A, B: add(mul(A, B), neg(mul(B, A)))
def flux(): return sum((dot(PP, com(add(K(s, 1), K(sh(s, 2, 1), 1)), add(K(s, 2), K(sh(s, 1, 1), 2)))) for s in S), Z)      # квадраты сетки: суммы противоположных рёбер
def field(r):                                                 # 2 sum_s sum_d d <перенос j_r(s + d) в s, x(s)>; у j значки нижние
    out = Z
    for s in S:
        for d in (1, -1): q = sh(s, r, d); u = U(q, r, -d); out += 2 * d * dot(J(r, q), mul(mul(u, K(s, 3)), T(u)))
    return out
if __name__ == '__main__':
    t = time.time(); ok = True
    A = loops(1, 2, lambda s: PP); B = flux(); m, c = next(iter(B.items())); k = A.get(m, 0) / c; ok &= A == k * B and k != 0; print(f'плоскость среза: членов {len(A)} и {len(B)}, множитель {k}, разность ноль: {A == k * B}')
    lin = [m for m in A if sum(m[q] for q in small) < 2]; print('   линейных членов после суммы:', len(lin)); ok &= not lin
    for r in (1, 2): A = loops(r, 3, lambda s: J(r, s)); B = field(r); m, c = next(iter(B.items())); k = A.get(m, 0) / c; ok &= A == k * B and k != 0; print(f'плоскость ({r}, 3): членов {len(A)} и {len(B)}, множитель {k}, разность ноль: {A == k * B}')
    q = (0, 0); N = biv([Z, Z, O], z3); a, b = v('a', q), v('b', q); D = dot(N, com(K(q, 1), K(q, 2))); d = a[0] * b[1] - a[1] * b[0]; c = [w for w in (1, -1, 2, -2) if D == w * d]
    print('проба вдоль нормали: квадратичная часть есть определитель наклонов рёбер a0 b1 - a1 b0, множитель', c); ok &= len(c) == 1
    print(f'время {time.time() - t:.0f} с'); print('все ожидания выполнены:', bool(ok)); sys.exit(0 if ok else 1)
