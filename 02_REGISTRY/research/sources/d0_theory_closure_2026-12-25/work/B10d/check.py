#!/usr/bin/env python3
"""Проверки к RESULT_RU.md. 1) свободы против точных петель; 2) тождества определителя в случайных точках по модулю простого 2^61-1;
3) частоты, где все k_r равны 0 или pi. Нужны numpy, scipy. Запуск: python3 -B check.py"""
import itertools, os, random, sys
import numpy as np
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(D0, '..', 'B9')); sys.path.append(os.path.join(D0, '..', 'B11'))
from jitter import exact, ETA, GEN
R = range(4)
P = 2**61-1; inv = lambda x: pow(x % P, P-2, P)
def sgn(p): return (-1)**sum(p[i] > p[j] for i in R for j in range(i+1, 4))
EPS = {p: sgn(p) for p in itertools.permutations(R)}
def solve(A, B):
    """Гаусс по модулю P: решение A X = B и определитель."""
    n = len(A); M = [a[:]+b[:] for a, b in zip(A, B)]; det = 1
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] % P)
        if p != c: M[c], M[p] = M[p], M[c]; det = -det
        det = det*M[c][c] % P; v = inv(M[c][c]); M[c] = [x*v % P for x in M[c]]
        for r in range(n):
            if r != c and M[r][c]: f = M[r][c]; M[r] = [(x-f*y) % P for x, y in zip(M[r], M[c])]
    return [m[n:] for m in M], det % P
def form(t, g, w, Y):
    """Внутренняя форма z^T M z, неизвестные w_r^{pq} и Y."""
    s = [2*x*inv(1+x*x) for x in t]; c = [(1-x*x)*inv(1+x*x) for x in t]
    v = [[[w[r][p][q]*g[q] % P for q in R] for p in R] for r in R]
    f = sum(v[r][r][m]*w[q][m][q]-v[q][r][m]*w[r][m][q] for r in R for q in R for m in R)
    return (f+inv(2)*sum(2*c[q]*(v[r][r][q]*Y[q]-v[r][q][q]*Y[r])-t[r]*s[q]*(v[r][r][r]*Y[q]-v[r][q][r]*Y[r]) for r in R for q in R if r != q)) % P
def point(t, b, Y):
    """w по симметричной B (6 чисел) и Y, где sum s Y = sum C2 s Y = 0; калибровка B_{m0} = B_{0l} = 0, Z = 0."""
    s = [2*x*inv(1+x*x) for x in t]; C = [inv(1+x*x) for x in t]; B = [[0]*4 for _ in R]
    for x, (i, j) in zip(b, ((1, 1), (1, 2), (1, 3), (2, 2), (2, 3), (3, 3))): B[i][j] = B[j][i] = x
    def w_of(B): return [[[sum(e*s[j]*B[m][l] for (a, d, j, l), e in EPS.items() if (a, d) == (n, q)) % P for q in R] for n in R] for m in R]
    for a, (i, j) in {1: (2, 3), 2: (3, 1), 3: (1, 2)}.items():        # антисимметричная часть из W = -C2*Y/2
        U = [[0]*4 for _ in R]; U[i][j], U[j][i] = 1, -1; u = w_of(U); W = [sum(u[q][n][q] for q in R) % P for n in R]; z = -inv(2)*C[a]*Y[a]*inv(W[a]) % P; B[i][j] += z; B[j][i] -= z
    w = w_of(B); assert all((sum(w[q][n][q] for q in R)+inv(2)*C[n]*Y[n]) % P == 0 for n in R)
    for n in R:                                                      # все строки репера и мерки
        for m in R: assert sum(s[q]*w[m][n][q] for q in R) % P == 0
    return w
def identities(rnd, zero, equal):
    t = [0 if i in zero else rnd.randrange(2, P) for i in R]
    if equal: t = [0 if i in zero else t[0]*rnd.choice((1, -1)) % P for i in R]
    g = [rnd.randrange(1, P) for _ in R]; s = [2*x*inv(1+x*x) % P for x in t]; C = [inv(1+x*x) for x in t]; sup = [i for i in R if t[i]]
    if equal or len(sup) == 1: base = [[int(j == i)-(s[i]*inv(s[0]) if j == 0 else 0) if i else 0 for j in R] for i in (1, 2, 3)]
    else:                                                              # два условия на Y решаем относительно Y0, Y_p
        p = next(i for i in sup[1:]); base = []
        for f in [i for i in R if i not in (0, p)]:
            X, _ = solve([[s[0], s[p]], [C[0]*s[0] % P, C[p]*s[p] % P]], [[-s[f]], [-C[f]*s[f]]]); y = [0]*4; y[f] = 1; y[0], y[p] = X[0][0], X[1][0]; base.append(y)
    vec = [([int(i == j) for j in range(6)], [0]*4) for i in range(6)]+[([0]*6, y) for y in base]; n = len(vec)
    val = lambda b, Y: form(t, g, point(t, b, Y), Y); d = [val(*v) for v in vec]; H = [[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n): H[i][j] = 2*d[i] % P if i == j else (val([a+b for a, b in zip(vec[i][0], vec[j][0])], [a+b for a, b in zip(vec[i][1], vec[j][1])])-d[i]-d[j]) % P
    X, det = solve([r[:6] for r in H[:6]], [r[6:] for r in H[:6]]); N = [[(H[6+i][6+j]-sum(H[6+i][k]*X[k][j] for k in range(6))) % P for j in range(n-6)] for i in range(n-6)]
    adj = sum(s[i]**2*np.prod([g[j] for j in R if j != i], dtype=object) for i in R) % P; ok1 = det == -1024*pow(s[0], 8, P)*adj**2 % P
    kap = [c*(7*c-4)*inv(8) % P for c in C]; ok2 = all((N[i][j]-2*sum(kap[k]*g[k]*base[i][k]*base[j][k] for k in R)) % P == 0 for i in range(n-6) for j in range(n-6)); return n, ok1 and ok2
def freedoms(rng):
    worst = 0; en = 0; d = 1e-4
    for _ in range(4):
        e = np.eye(4)+.3*rng.normal(size=(4, 4)); H = exact(e); m = rng.normal(size=(4, 4)); Hp, Hm = exact(e@(np.eye(4)+d*m)), exact(e@(np.eye(4)-d*m))
        for _ in range(3):
            k = rng.uniform(-3, 3, 4); s = np.sin(k); C = np.cos(k/2)**2; z = rng.normal(size=4); q = s*(C.sum()-C); z -= q*(q@z)/(q@q); v = np.zeros(45, complex); v[:16] = (e@np.outer(z, s)).ravel(); v[16] = -s@z
            worst = max(worst, np.linalg.norm(H(k)@v)/np.linalg.norm(v)); en = max(en, abs(v.conj()@(Hp(k)-Hm(k))@v)/2/d)
    print('1) переименования: невязка строк %.0e, энергия при любом изменении репера %.0e' % (worst, en))
def corners(rng):
    """15 частот, где все k_r равны 0 или pi: энергия решений, связь которых есть чистый поворот рамки."""
    worst = 0; d = 1e-4
    for _ in range(2):
        e = np.eye(4)+.3*rng.normal(size=(4, 4)); m = rng.normal(size=(4, 4)); H, Hp, Hm = exact(e), exact(e@(np.eye(4)+d*m)), exact(e@(np.eye(4)-d*m))
        for n in itertools.product((0, 1), repeat=4):
            if not any(n): continue
            k = np.pi*np.array(n, float); s, vh = np.linalg.svd(H(k))[1:]; r = (s < 1e-9).sum(); N = vh[-r:].conj().T; G = np.vstack([2j*np.sin(x/2)*np.eye(6) for x in k]); q = np.linalg.qr(G)[0]
            O = N[21:45]; z = np.linalg.svd(O-q@(q.conj().T@O)); X = N@z[2].conj().T[:, np.r_[z[1], np.zeros(r-len(z[1]))][:r] < 1e-8]; Q = X.conj().T@(Hp(k)-Hm(k))@X/2/d; worst = max(worst, abs(np.linalg.eigvalsh((Q+Q.conj().T)/2)).max())
    print('3) 15 частот из 0 и pi, два репера: наибольшая энергия %.0e' % worst)
if __name__ == '__main__':
    freedoms(np.random.default_rng(4)); rnd = random.Random(7); print('2) тождества по модулю 2^61-1: частоты, размер формы, все ли точки сошлись')
    for name, zero, eq in (('все k_r разные', (), 0), ('одно k_r = 0', (3,), 0), ('два k_r = 0', (2, 3), 0), ('линия, четыре', (), 1), ('линия, три', (3,), 1), ('линия, два', (2, 3), 1), ('линия, одно', (1, 2, 3), 1)):
        r = [identities(rnd, zero, eq) for _ in range(12)]; print('  ', name, r[0][0], all(x[1] for x in r))
    corners(np.random.default_rng(1))
