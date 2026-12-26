"""Световая волна теоремы 10 как целая запись: старые цифры не меняются, строки малы, точный целый счёт проходит порог."""
import sys, math, itertools
from fractions import Fraction as Q
import numpy as np
from rows import site_rows
from exceptional import Wave, PAIRS, ETA, k, N
FULL = list(range(N)); cay = lambda K: np.linalg.solve(np.eye(N) - K / 2, np.eye(N) + K / 2)

class Digits:
    """Запись шага h = 1/n: e, e^Phi, y в узлах и K на рёбрах, все числа обрезаны до целых долей 1/M, M = n^6. K берётся из точного переноса вдоль ребра."""
    def __init__(s, n, bad=0.):
        s.n, s.h, s.M = n, 1 / n, float(n)**6; s.w = Wave(None, 1 / n, bad); s.tab = {}
    def cut(s, A): return np.floor(A * s.M) / s.M
    def edges(s, j):
        """K всех девяти рёбер из узла u = j h. Перенос: пошаговый RK4 для R' = -R w."""
        if j not in s.tab:
            m = 16; d = s.h / m; W = lambda u: s.w.fields(np.array(u))[4]; R = np.broadcast_to(np.eye(N), (N, N, N)).copy()   # по столбцам r
            for i in range(m):
                u0 = j * s.h + i * d * k; f = lambda u, X: np.array([X[r] @ W(u[r])[r] for r in range(N)])
                a = f(u0, R); b = f(u0 + d / 2 * k, R + d / 2 * a); c = f(u0 + d / 2 * k, R + d / 2 * b); e = f(u0 + d * k, R + d * c); R = R + d / 6 * (a + 2 * b + 2 * c + e)
            K = np.array([2 * np.linalg.solve(X + np.eye(N), X - np.eye(N)) for X in R]); low = ETA @ K; up = s.cut(np.triu((low - low.swapaxes(1, 2)) / 2, 1)); s.tab[j] = ETA @ (up - up.swapaxes(1, 2))
        return s.tab[j]
    def at(s, S):
        class F: pass
        lift = lambda p: s.w.u(p) if len(S) == N else p @ k[S]; g = lambda X: X[(...,) + np.ix_(S, S)]; F = F()
        F.e = lambda p: g(s.cut(s.w.fields(lift(p))[0])); F.phi = lambda p, a: np.log(s.cut(np.exp(s.w.fields(lift(p))[1])))
        F.y = lambda p, a: s.cut((1 + s.w.bad) * 2 * (N - 2) * (lambda f: f[2][..., None] * (f[3] @ ETA))(s.w.fields(lift(p))))[..., S]
        def K(p, r, a):
            r = np.asarray(S)[np.broadcast_to(r, p.shape[:-1])]; j = np.rint((lift(p) - k[r] * s.h / 2) * s.n).astype(int); u = np.unique(j); T = np.array([s.edges(int(v)) for v in u]); return g(T[np.searchsorted(u, j), r])
        F.K = K; return F

def old():
    print('old) старые буквы: запись n и её измельчение 2n, все узлы и рёбра |u| <= 1')
    for n in (4, 8, 16, 32):
        A, B = Digits(n), Digits(2 * n); us = np.arange(-n, n + 1) / n; chg = 0
        for S in (FULL,):
            p = np.zeros((len(us), N)); p[:, int(np.argmax(k))] = us; FA, FB = A.at(S), B.at(S)
            for f in (lambda F: F.e(p), lambda F: np.exp(F.phi(p, 0)), lambda F: F.y(p, 0)): chg += int((np.rint(f(FA) * A.M) != np.floor(np.rint(f(FB) * B.M) / 64)).sum())
        out = []
        for S in (FULL, PAIRS[0]):
            I = np.eye(len(S)); c = lambda K: np.linalg.solve(I - K / 2, I + K / 2); d = 0
            for j in range(-n, n):
                for r in S:
                    g = lambda X: X[np.ix_(S, S)]; d = max(d, abs(c(g(A.edges(j)[r])) - c(g(B.edges(2 * j)[r])) @ c(g(B.edges(2 * j + int(k[r]))[r]))).max())
            out.append(d * n)
        print(f'   n = {n:2}: изменённых старых цифр e, e^Phi, y: {chg}; старый перенос минус два новых, делённое на h: полный {out[0]:.1e}, пара {out[1]:.1e}', flush=True)

def rows():
    print('rows) строки обрезанной записи с переносами вдоль рёбер, наибольшие e, K, Phi, y')
    rng = np.random.default_rng(7)
    for S, ns, m in ((PAIRS[0], (8, 16, 32), 60), (PAIRS[1], (8, 16, 32), 60), (PAIRS[2], (8, 16, 32), 60), (FULL, (8, 16, 32), 6)):
        for n in ns:
            x = np.rint(rng.uniform(-.4, .4, (m, len(S))) * n) / n; g = site_rows(Digits(n).at(S), x, 1 / n, ETA[np.ix_(S, S)]); print(f'   направлений {len(S)}, n = {n:2}:', ' '.join('%.1e' % abs(v).max() for v in g), flush=True)

BITS = 400; ONE = 1 << BITS
class Count:
    """Точный счёт: буквы суть целые, переносы с точностью 2^-400, каждый столбец сравнён с порогами 1/T."""
    def __init__(s, D, S, x, T):
        s.D, s.S, s.n, s.T = D, S, D.n, T; s.N = len(S); s.M = D.n**6; s.F = D.at(S); s.eta = ETA[np.ix_(S, S)].astype(int).astype(object); s.ch = {}; s.nod = {}; s.edg = {}; s.G = {}
    def big(s, A): return np.vectorize(lambda v: int(round(v * s.M)), otypes=[object])(A)
    def node(s, i):
        if i not in s.nod: p = np.array(i) / s.n; s.nod[i] = (s.big(s.F.e(p)), int(round(float(np.exp(s.F.phi(p, 0))) * s.M)), s.big(s.F.y(p, 0)))
        e, l, y = s.nod[i]; c = s.ch
        if c.get('x') == i:
            if c['k'] == 'e': e = e.copy(); e[c['c']] += 1
            if c['k'] == 'l': l += 1
            if c['k'] == 'y': y = y.copy(); y[c['c']] += 1
        return e, l, y
    def step(s, i, r, g):
        q = tuple(v + g * (j == r) for j, v in enumerate(i)); lo = min(i, q); hit = s.ch and (s.ch['x'] in (i, q) if s.ch['k'] != 'K' else (s.ch['x'], s.ch['r']) == (lo, r))
        if not hit and (i, r, g) in s.G: return s.G[i, r, g], q
        if (lo, r) not in s.edg: p = np.array(lo, float) / s.n; p[r] += .5 / s.n; s.edg[lo, r] = s.big(s.D and s.F.K(p, np.array(r), 0))
        K = s.edg[lo, r]
        if hit and s.ch['k'] == 'K': D = np.zeros((s.N, s.N), int).astype(object); a, b = s.ch['c']; D[a, b] = 1; D[b, a] = -1; K = K + s.eta.dot(D)
        I = np.eye(s.N, dtype=int).astype(object); A = np.concatenate([2 * s.M * I - g * K, 2 * s.M * I + g * K], 1) * Q(1)
        R = solve(A); (e0, l0, _), (e1, l1, _) = s.node(i), s.node(q); B = np.vectorize(lambda v: (v.numerator * l1 << BITS) // (v.denominator * l0), otypes=[object])(R)
        G = np.zeros((s.N + 1, s.N + 1), int).astype(object); G[:s.N, :s.N] = B; G[s.N, s.N] = ONE; G[:s.N, s.N] = [g * ((int(a) << BITS) + int(b)) // (2 * s.n * s.M) for a, b in zip(e0[:, r], B.dot(e1[:, r]))]
        if not hit: s.G[i, r, g] = G
        return G, q
    def term(s, i, r, a, t, b):
        m = lambda A, B: np.vectorize(lambda v: v >> BITS, otypes=[object])(A.dot(B)); G1, q = s.step(i, r, a); G2, _ = s.step(q, t, b); G3, q = s.step(i, t, b); G4, _ = s.step(q, r, a)
        W, V = m(G1, G2), m(G3, G4); e, _, y = s.node(i); E = e * Q(1, s.M); c = s.ch if s.ch and s.ch['x'] == i and s.ch['k'] in 'e' else None; key = ('b', i, c is not None and c['c'])
        if key not in s.G: I = np.eye(s.N, dtype=int).astype(object) * Q(1); s.G[key] = solve(np.concatenate([E, I], 1), True)
        b_, D = s.G[key]; val = Q(0)
        # H = W V^{-1}: верх = Rw Rv^{-1}, сдвиг = dw - H dv; обратный перенос через форму с множителем ell
        n = s.N; Rw, dw, Rv, dv = W[:n, :n], W[:n, n], V[:n, :n], V[:n, n]; rho2 = s.node(tuple(v + a * (j == r) + b * (j == t) for j, v in enumerate(i)))[1]; l0 = s.node(i)[1]
        H = np.vectorize(lambda v: (v * l0 * l0 // (rho2 * rho2)) >> BITS, otypes=[object])(Rw.dot(s.eta.dot(Rv.T).dot(s.eta))); sh = [x - (z >> BITS) for x, z in zip(dw, H.dot(dv))]
        for p, q, sg in ((r, t, 1), (t, r, -1)):
            by = sum((x * int(v) for x, v in zip(b_[q], y)), Q(0)) / s.M; z = s.eta.dot(b_[q]); vec = [(sum((h * v for h, v in zip(row, z)), Q(0)) + d * by) / ONE for row, d in zip(H, sh)]
            vec = [Q(math.floor(s.T * v + Q(1, 2)), s.T) for v in vec]; val += sg * a * b * D * sum((x * v for x, v in zip(b_[p], vec)), Q(0))
        return val
    def d(s, ch):
        st = lambda i, *m: tuple(v + sum(g * (j == r) for r, g in m) for j, v in enumerate(i)); S = set(); x = ch['x']
        for r, t in itertools.permutations(range(s.N), 2):
            for a, b in itertools.product((1, -1), repeat=2):
                for z in (x, st(x, (r, -a)), st(x, (t, -b)), st(x, (r, -a), (t, -b))):
                    c = {z, st(z, (r, a)), st(z, (t, b)), st(z, (r, a), (t, b))}; ok = True
                    if ch['k'] == 'K': ok = ch['r'] in (r, t) and x in c and st(x, (ch['r'], 1)) in c
                    if ch['k'] == 'e': ok = z == x or ch['c'][1] in (r, t)
                    if ch['k'] == 'y': ok = z == x
                    if ok: S.add((z, r, a, t, b))
            if ch['k'] == 'K' and ch['r'] in (r, t):
                y = st(x, (ch['r'], 1)); o = t if ch['r'] == r else r
                for b in (1, -1):
                    for z, g in ((x, 1), (y, -1), (st(x, (o, -b)), 1), (st(y, (o, -b)), -1)): S.add((z, r, g, t, b) if ch['r'] == r else (z, r, b, t, g))
        tot = Q(0)
        for z in S: s.ch = ch; v = s.term(*z); s.ch = {}; tot += v - s.term(*z)
        return tot * Q(s.n**2 * s.M, 32)

def solve(A, det=False):
    n = len(A); A = A.copy(); D = Q(1)
    for c in range(n):
        p = next(j for j in range(c, n) if A[j, c] != 0); D *= A[p, c] if p == c else -A[p, c]; A[[c, p]] = A[[p, c]]; A[c] = A[c] / A[c, c]
        for j in range(n):
            if j != c and A[j, c] != 0: A[j] = A[j] - A[j, c] * A[c]
    return (A[:, n:], D) if det else A[:, n:]

def exact(dirs, n):
    S = PAIRS[0] if dirs == 4 else FULL; Nn = len(S); c = Nn * (Nn - 1) * math.factorial(Nn) * 8**(Nn - 1) // 2; T = 2**(c - 1).bit_length() * n**(Nn + 8) * math.isqrt(n); lim = Q(c * n**(Nn + 8), T)
    rng = np.random.default_rng(3); x = tuple(int(v) for v in rng.integers(-n // 4, n // 4 + 1, Nn))
    for bad in (0., .5):
        D = Digits(n, bad); F = D.at(S); C = Count(D, S, x, T); g = site_rows(F, np.array([x]) / n, 1 / n, ETA[np.ix_(S, S)]); i = np.unravel_index(abs(g[0][0]).argmax(), g[0][0].shape); r, a, b = np.unravel_index(abs(g[1][0, 0]).argmax(), g[1][0, 0].shape); a, b = sorted((a, b)); j = int(abs(g[3][0, 0]).argmax()); out = []
        for ch, fl in ((dict(k='e', c=tuple(map(int, i))), g[0][0][i]), (dict(k='K', r=int(r), c=(int(a), int(b))), g[1][0, 0, r, a, b]), (dict(k='l'), 0.), (dict(k='y', c=j), g[3][0, 0, j])):
            v = float(C.d(dict(ch, x=x))); out.append((ch['k'], v, float(fl)))
        print(f'   направлений {Nn}, n = {n}, y*{1 + bad}: порог {float(lim):.3f};', '; '.join('%s: точно %.2e, производная %.2e' % o for o in out), '; проходит:', all(abs(v) <= lim for _, v, _ in out), flush=True)

if __name__ == '__main__':
    if sys.argv[1] == 'exact': exact(int(sys.argv[2]), int(sys.argv[3]))
    else: globals()[sys.argv[1]]()
