"""Световой генератор N = l^m. Повороты T_t = exp(lam_t N), U = exp(s N + th N*) унипотентны, строки суть многочлены.
Базис строк: l, m, m1, l1; l.l1 = 1, m.m = m1.m1 = -1. Печатает строки одного уровня в символах."""
import sympy as sp, itertools
G = sp.zeros(4); G[0, 3] = G[3, 0] = 1; G[1, 1] = G[2, 2] = -1; I = sp.eye(4)
def gen(u, v):   # строка w -> (w.u) v - (w.v) u, действие справа
    u, v = sp.Matrix([u]), sp.Matrix([v]); return G*u.T*v-G*v.T*u
E_ = [tuple(int(i == j) for j in range(4)) for i in range(4)]; l, m, m1, l1 = E_
N, M = gen(l, m), gen(l, m1); BAS = [gen(a, b) for a, b in itertools.combinations(E_, 2)]
def ex(A): return I+A+A*A/2
assert N**3 == sp.zeros(4) and N*M == M*N
def pair(br, bt, A): return (br*A*G*bt.T-bt*A*G*br.T)[0]   # G = G^-1 в этом базисе
def site(b, a, p, q):
    """b: строки (3 поперечные, n). a, p, q: тройки поворотов на месте и перенесённых соседей."""
    L = 0
    for t in range(3): ai = a[t][1]; L += pair(b[3], b[t], p[t][0]*ai+ai*p[t][0]-q[t][0]*ai-ai*q[t][0])
    for r in range(3):
        for t in range(r+1, 3):
            for i, j in itertools.product((0, 1), repeat=2): L += (-1)**(i+j)*pair(b[r], b[t], a[r][i]*a[t][j]*a[r][1-i]*a[t][1-j])
    return L
def rows(b, lam, s, th):
    """lam[x][t], s[x], th[x]: места 0..4, рёбра 0..3 и -1 (через словарь). Возвращает строки T_t(x) и U(x) по шести вариациям."""
    d = sp.Symbol('d'); T = {x: [[ex(v*N), ex(-v*N)] for v in lam[x]] for x in lam}; U = {x: [ex(s[x]*N+th[x]*M), ex(-s[x]*N-th[x]*M)] for x in s}
    def L(xs, T, U):
        o = 0
        for x in xs: o += site(b, T[x], [[U[x][0]*T[x+1][t][0]*U[x][1]] for t in range(3)], [[U[x-1][1]*T[x-1][t][0]*U[x-1][0]] for t in range(3)])
        return o
    return d, T, U, L
