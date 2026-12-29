#!/usr/bin/env python3
"""Одна запись, все наборы имён, места по всей области. Нужен numpy. Части независимы: python3 -B check.py brute | waves | kasner | fields | inner | exact"""
import sys, itertools, math
from fractions import Fraction as Q
from rows import *
SETS = ((0, 1), (0, 2), (1, 2), (0, 1, 2)); P = SETS[:3]
def coef(bad=False): return {ab: {c: ((i + 1.) * (1 if c == ab[0] else (1 if bad else -1)) if c in ab else 0.) for c in range(3)} for i, ab in enumerate(P)}
def top(r): assert all(np.isfinite(v).all() for v in r); return [abs(v).max() for v in r]
def show(v): return ' '.join(f'{x:.1e}' for x in v)

def waves():
    print('waves) вакуумные волны во всех парах, рамка своя в каждом месте; наибольшие строки e, K, Phi, y')
    big = Waves((0, 1, 2), coef(), .1, boost=.3); rng = np.random.default_rng(3); x = rng.uniform(-1, 1, (50, 9)); worst = 0
    for S in P:                                                     # вырезанные буквы дают ту же связь без кручения и для набора S: строки ниже это проверяют
        class Cut:
            ix = [big.at[(a, b)] for a in S for b in S]; eta = frame([(a, b) for a in S for b in S])
        for n in (8, 16, 32):
            big.h = 1 / n; base = np.floor(rng.uniform(-1, 1, 9) * n) / n; ix = Cut.ix; lift = lambda p: base + (p[..., None, :] * np.eye(9)[ix].T).sum(-1) - np.isin(np.arange(9), ix) * base
            F = Cut(); F.e = lambda p: big.e(lift(p))[..., ix, :][..., ix]; F.K = lambda p, r, a: big.K(lift(p), np.array(ix)[r], a)[..., ix, :][..., ix]; F.phi = lambda p, a: 0 * p[..., 0]; F.y = lambda p, a: 0 * p
            s = np.floor(rng.uniform(-1, 1, (300, 4)) * n) / n; v = top(site_rows(F, s, 1 / n, F.eta)); print(f'   имена {S}, n = {n:2}, 300 мест: {show(v)}   n * наибольшая: {n*max(v):.2f}', flush=True)
    for bad in (False, True):
        for n in (4, 8, 16):
            W = Waves((0, 1, 2), coef(bad), 1 / n, boost=.3); s = np.floor(rng.uniform(-1, 1, (40, 9)) * n) / n; v = top(site_rows(W, s, 1 / n, W.eta))
            print(f'   имена (0, 1, 2), n = {n:2}, 40 мест{", ИСПОРЧЕННАЯ" if bad else ""}: {show(v)}   n * наибольшая: {n*max(v):.2f}', flush=True)
    W = Waves((0, 1), coef(), 1 / 4, boost=.3); s = np.array(list(itertools.product(np.arange(-4, 4) / 4, repeat=4))); print('   имена (0, 1), n = 4, вся область, 4096 мест:', show(np.max([top(site_rows(W, c, 1 / 4, W.eta)) for c in np.array_split(s, 16)], 0)))

def kasner():
    print('kasner) решение Казнера на одной паре, 1 <= t <= 2, все отметки t')
    for N, ns in ((4, (8, 16, 32, 64)), (9, (8, 16, 32))):
        for n in ns:
            F = Kasner(N, 1 / n); s = np.zeros((n + 1, N)); s[:, 0] = 1 + np.arange(n + 1) / n; v = top(site_rows(F, s, 1 / n, F.eta)); print(f'   N = {N}, n = {n:2}: {show(v)}', flush=True)
    F = Kasner(9, 1 / 16, (.3, .5, .6)); s = np.zeros((5, 9)); s[:, 0] = 1 + np.arange(5) / 4; print('   контроль, показатели не решения:', show(top(site_rows(F, s, 1 / 16, F.eta))))

def fields():
    print('fields) переменные мерки Phi = w u_01 на двух мерках, y = c * e g^-1 dPhi; какое c требует каждый набор')
    w = {(0, 1): .3}; k = 2 * .3**2; rng = np.random.default_rng(4)
    C = {ab: {c: 0. for c in range(3)} for ab in P}; C[(0, 1)] = {0: -1.5 * k, 1: -1.5 * k, 2: -25 * k}
    for S in ((0, 1), (0, 1, 2)):
        for yc in (4., 14.):
            out = []
            for n in (8, 16, 32):
                W = Waves(S, C, 1 / n, w, yc); s = np.floor(rng.uniform(-1, 1, (12, W.N)) * n) / n; out.append(max(top(site_rows(W, s, 1 / n, W.eta, (0, 1)))))
            print(f'   имена {S}, c = {yc:.0f}: наибольшая строка при n = 8, 16, 32: {show(out)}', flush=True)

def inner():
    print('inner) внутренние буквы (связь и y) при e = 1: обратима ли их система, и что даёт исключение')
    for N in (4, 9):
        pr = list(itertools.combinations(range(N), 2)); m = N * len(pr); A = np.zeros((m + N, m + N)); B = np.zeros((m, N, N, N))
        for r in range(N):
            for i, (a, b) in enumerate(pr): B[r * len(pr) + i, r, a, b] = 1; B[r * len(pr) + i, r, b, a] = -1
        A[:m, :m] = np.einsum('irrc,jttc->ij', B, -B, optimize=True) - np.einsum('itrc,jrtc->ij', B, -B, optimize=True); A[:m, :m] += A[:m, :m].T   # b^r b^t [C_r, C_t]
        T = np.einsum('irrt->it', B) - np.einsum('itrr->it', B); A[:m, m:] = T; A[m:, :m] = T.T                                                 # след кручения на y
        ev = abs(np.linalg.eigvalsh(A)); rhs = np.zeros(m + N); rhs[m] = N - 1; z = np.linalg.solve(A, rhs)
        print(f'   N = {N}: наименьшее |собственное число| {ev.min():.3f}; |y|/|dPhi| = {abs(z[m]):.6f}, ожидалось 2(N-2) = {2*(N-2)}; остаток {abs(z @ A @ z) / 2:.6f}, ожидалось (N-1)(N-2) = {(N-1)*(N-2)}')
    w = {(0, 1): .3}; rng = np.random.default_rng(6); C = {ab: {c: float(c + 1) for c in range(3)} for ab in P}; big = Waves((0, 1, 2), C, .1, w, 1.); dif = 0
    for S in P:
        W = Waves(S, C, .1, w, 1.); ix = [big.at[p] for p in W.names]; x = rng.uniform(-1, 1, (50, 9))
        for c in range(3):
            if c not in S: x[:, big.at[(c, c)]] = 0
        z = x[:, ix]; dif = max(dif, abs(big.e(x)[:, ix][:, :, ix] - W.e(z)).max(), abs(big.y(x, 0)[:, ix] - W.y(z, 0)).max(), *(abs(big.K(x, np.array(ix[r]), 0)[:, ix][:, :, ix] - W.K(z, np.array(r), 0)).max() for r in range(4)))
    print(f'   запись с переменными мерками: вырезанные e, K и y/c совпадают с буквами набора, расхождение {dif:.1e}')

def brute():
    print('brute) строки программы против прямой суммы определителей (Ск35) на случайных полях, N = 4')
    rng = np.random.default_rng(0); N, h, I = 4, .5, np.eye(4); names = list(itertools.product((0, 1), repeat=2)); eta = frame(names); x0 = np.array([.1, .2, .3, .4]); c = {k: rng.normal(size=(6,) + v) for k, v in dict(b=(N,), e=(N, N), K=(N, N, N), y=(N,), p=()).items()}; ch = {}
    class F:
        b = staticmethod(lambda p: np.sin(p @ c['b'].T))
        hit = staticmethod(lambda k, p: (abs(p - ch['x']).max(-1) < 1e-9) * ch['eps'] if ch.get('k') == k else 0 * p[..., 0])
        e = staticmethod(lambda p: I + .1 * np.einsum('...k,kij->...ij', F.b(p), c['e']) + np.multiply.outer(F.hit('e', p), ch.get('D', I)))
        phi = staticmethod(lambda p, a: .2 * F.b(p) @ c['p'] + F.hit('Phi', p)); y = staticmethod(lambda p, a: .3 * F.b(p) @ c['y'] + np.multiply.outer(F.hit('y', p), ch.get('D', I[0]) if ch.get('k') == 'y' else I[0]))
        def K(p, r, a):
            r = np.broadcast_to(r, p.shape[:-1]); W = .03 * np.einsum('...k,...kij->...ij', F.b(p), np.moveaxis(c['K'][:, r], 0, -3)); return eta @ (W - W.swapaxes(-1, -2)) + np.multiply.outer(F.hit('K', p) * (r == ch.get('r', 0)), ch.get('D', I) if ch.get('k') == 'K' else I)
    e0 = F.e; F.e = staticmethod(lambda p: e0(p) if ch.get('k') in (None, 'e') else I + .1 * np.einsum('...k,kij->...ij', F.b(p), c['e']))
    def G(p, d, g):
        q = p + g * h * I[d]; K = F.K((p + q) / 2, np.array(d), 0); B = np.exp(F.phi(q, 0) - F.phi(p, 0)) * np.linalg.solve(I - g * K / 2, I + g * K / 2); M = np.eye(N + 1); M[:N, :N] = B; M[:N, N] = g * h / 2 * (F.e(p)[:, d] + B @ F.e(q)[:, d]); return M, q
    def action():
        tot = 0
        for o in itertools.product((-1, 0, 1), repeat=N):
            if sum(map(abs, o)) > 2: continue
            x = x0 + h * np.array(o, float); e = F.e(x); b = np.linalg.inv(e); Z = np.vstack([eta @ b.T, (b @ F.y(x, 0))[None]])
            for r, t in itertools.permutations(range(N), 2):
                for s, u in itertools.product((1, -1), repeat=2):
                    G1, q = G(x, r, s); G2, _ = G(q, t, u); G3, q = G(x, t, u); G4, _ = G(q, r, s); V = (G1 @ G2 @ np.linalg.inv(G3 @ G4) @ Z)[:N]
                    for i, j, sg in ((r, t, s * u), (t, r, -s * u)): m = e.copy(); m[:, i] = sg * V[:, j]; tot += np.linalg.det(m)
        return tot / 32 / h**2
    ge, gK, gP, gy = site_rows(F, x0[None], h, eta); D = np.outer(I[1], I[2]); U = np.outer(I[0], I[3]); out = []
    for k, D, r, x, v in (('e', D, 0, x0, ge[0, 1, 2]), ('K', eta @ (U - U.T), 2, x0 + h / 2 * I[2], gK[0, 0, 2, 0, 3]), ('Phi', I, 0, x0, gP[0, 0]), ('y', I[1], 0, x0, gy[0, 0, 1])):
        w = []
        for eps in (1e-4, -1e-4): ch.update(k=k, D=D, r=r, x=x, eps=eps); w.append(action())
        ch.clear(); out.append((k, abs((w[0] - w[1]) / 2e-4 - v), abs(v)))
    print('   ' + '; '.join(f'{k}: расхождение {d:.0e} при величине {v:.2f}' for k, d, v in out))

BITS = 420
class Exact:
    """Целые буквы: e, K, y в долях 1/M; отклик на смену одной буквы считается как разность двух целых счетов с порогами 1/T."""
    def __init__(s, W, n, M, T): s.W, s.n, s.M, s.T = W, n, M, T; s.N = W.N; s.eta = W.eta.astype(int).astype(object); s.ch = {}; s.memo = {}
    def rat(s, A): return np.vectorize(lambda v: Q(round(v * s.M), s.M), otypes=[object])(A)
    def e(s, i):
        E = s.rat(s.W.e(np.array(i) / s.n))
        if s.ch.get('k') == 'e' and s.ch['x'] == i: E[s.ch['c']] += Q(1, s.M)
        return E
    def R(s, i, r, g):
        lo = i if g > 0 else tuple(v - (j == r) for j, v in enumerate(i)); hit = s.ch.get('k') == 'K' and s.ch['x'] == lo and s.ch['r'] == r
        if not hit and (lo, r, g) in s.memo: return s.memo[lo, r, g]
        mid = np.array(lo, float) / s.n; mid[r] += .5 / s.n; low = s.W.eta @ s.W.K(mid, np.array(r), 0); U = s.rat(np.triu(low - low.T, 1) / 2)
        if hit: U[s.ch['c']] += Q(1, s.M)
        K = s.eta.dot(U - U.T); I = np.array([[Q(int(a == b)) for b in range(s.N)] for a in range(s.N)], object); A = np.concatenate([I - g * K / 2, I + g * K / 2], 1)   # eta обратна себе
        for c in range(s.N):
            p = next(j for j in range(c, s.N) if A[j, c] != 0); A[[c, p]] = A[[p, c]]; A[c] = A[c] / A[c, c]
            for j in range(s.N):
                if j != c and A[j, c] != 0: A[j] = A[j] - A[j, c] * A[c]
        out = np.vectorize(lambda v: (v.numerator << BITS) // v.denominator, otypes=[object])(A[:, s.N:])
        if not hit: s.memo[lo, r, g] = out
        return out
    def inv(s, R): return (s.eta.dot(R.T).dot(s.eta))                # перенос сохраняет форму
    def term(s, i, r, a, t, b):
        st = lambda i, r, g: tuple(v + g * (j == r) for j, v in enumerate(i)); m = lambda A, B: np.vectorize(lambda v: v >> BITS, otypes=[object])(A.dot(B))
        H = m(m(s.R(i, r, a), s.R(st(i, r, a), t, b)), m(s.inv(s.R(st(i, t, b), r, a)), s.inv(s.R(i, t, b))))
        E = s.e(i); I = np.array([[Q(int(x == y)) for y in range(s.N)] for x in range(s.N)], object); A = np.concatenate([E, I], 1); D = Q(1)
        for c in range(s.N):
            p = next(j for j in range(c, s.N) if A[j, c] != 0); D *= A[c, c] if p == c else -A[p, c]; A[[c, p]] = A[[p, c]]; A[c] = A[c] / A[c, c]
            for j in range(s.N):
                if j != c and A[j, c] != 0: A[j] = A[j] - A[j, c] * A[c]
        B = A[:, s.N:]; val = Q(0)
        for p, q, sg in ((r, t, 1), (t, r, -1)):
            z = s.eta.dot(B[q]); V = [sum((h * v for h, v in zip(row, z)), Q(0)) / (1 << BITS) for row in H]; V = [Q(math.floor(s.T * v + Q(1, 2)), s.T) for v in V]
            val += sg * a * b * D * sum((x * v for x, v in zip(B[p], V)), Q(0))
        return val
    def d(s, ch, only=None):
        """(k^1 - k^0)/L'_h, точная дробь."""
        N = s.N; x = ch['x']; st = lambda i, r, g: tuple(v + g * (j == r) for j, v in enumerate(i)); S = set()
        if ch['k'] == 'e': S = {(x, r, a, t, b) for r, t in itertools.permutations(range(N), 2) for a in (1, -1) for b in (1, -1)}   # y = 0: сдвиг начала в счет не входит
        else:
            r = ch['r']
            for t in range(N):
                if t == r: continue
                for z, a in ((x, 1), (st(x, r, 1), -1)):
                    for b in (1, -1): S |= {(z, r, a, t, b), (z, t, b, r, a)}
        tot = Q(0)
        for z in S:
            s.ch = ch; v = s.term(*z); s.ch = {}; tot += v - s.term(*z)
        return tot * Q(1, 32 * s.n**2) * s.n**4 * s.M

def exact():
    print('exact) точный счёт: |d| против порога N(N-1) N! 8^(N-1)/2 * N_D n^8/T, N_D = n^N, T = 2^ceil(log2 c_N) n^(N+8) sqrt(n), M = n^6')
    rng = np.random.default_rng(5)
    for S, ns in (((0, 1), (4, 16)), ((0, 1, 2), (4, 16))):
        for bad in (False, True):
            for n in ns:
                N = len(S)**2; c = N * (N - 1) * math.factorial(N) * 8**(N - 1) // 2; T = 2**(c - 1).bit_length() * n**(N + 8) * math.isqrt(n); lim = Q(c * n**(N + 8), T)
                W = Waves(S, coef(bad), 1 / n, boost=.3); X = Exact(W, n, n**6, T); x = tuple(int(v) for v in rng.integers(-n, n, N)); at = W.at; ds = []
                u, v, a = at[(0, 1)], at[(1, 0)], at[(0, 0)]
                ds.append(X.d(dict(k='e', x=x, c=(v, u)))); ds.append(X.d(dict(k='e', x=x, c=(u, u)))); ds.append(X.d(dict(k='e', x=x, c=(a, u))))
                ds.append(X.d(dict(k='e', x=x, c=(u, v))))
                ds.append(X.d(dict(k='K', x=x, r=u, c=tuple(sorted((a, v)))))); ds.append(X.d(dict(k='K', x=x, r=a, c=tuple(sorted((u, v))))))
                print(f'   имена {S}, n = {n:2}{", ИСПОРЧЕННАЯ" if bad else ""}: порог {float(lim):.3f}, |d| = {show([abs(float(z)) for z in ds])}, проходит: {all(abs(z) <= lim for z in ds)}', flush=True)
if __name__ == '__main__':
    for part in sys.argv[1:] or ('brute', 'waves', 'kasner', 'fields', 'inner', 'exact'): globals()[part]()
