#!/usr/bin/env python3
"""Одна запись конечной точности для всех наборов имён: строки уравнений на сетке при измельчении. Нужен numpy. Запуск: python3 -B check.py"""
import itertools
import numpy as np
np.seterr(all='ignore')
class Record:
    def __init__(s, q, n, M, T, good=True):
        s.q, s.h, s.M, s.T, s.good = q, 1/n, M, T, good; s.pairs = list(itertools.combinations(range(q), 2)); s.m = len(s.pairs); s.N = q*q
        s.eta = np.array([1., -1]*s.m+[-1.]*q); s.memo = {}
    def pos(s, i): return .11*np.arange(1, s.N+1)/s.N+s.h*np.asarray(i, float)
    def H(s, i, p):
        x = s.pos(i); a, b = s.pairs[p]; xa, xb = x[2*s.m+a], x[2*s.m+b]; u = x[2*p]-x[2*p+1]; k = (p+1)*(1+np.sin(u)); sg = -1 if s.good else 1
        return k*(xa*xa+sg*xb*xb), 2*k*xa, 2*sg*k*xb
    def e(s, i):                                                      # столбцы репера, доли 1/T
        E = np.eye(s.N)
        for p in range(s.m):
            H = s.H(i, p)[0]
            for a in (2*p, 2*p+1): E[a, 2*p] += H/2; E[a, 2*p+1] -= H/2
        return np.round(E*s.T)/s.T
    def K(s, i, r):                                                   # половины углов на середине ребра, доли 1/M
        K = np.zeros((s.N, s.N))
        if r < 2*s.m:
            p = r//2; c = (1 if r % 2 == 0 else -1)*s.h; mid = np.array(i, float); mid[r] += .5; _, da, db = s.H(mid, p)
            for ax, d in zip(s.pairs[p], (da, db)):
                j = 2*s.m+ax; v = np.round(c*d/2*s.M)/s.M; K[2*p, j] = K[2*p+1, j] = v; K[j, 2*p] = v; K[j, 2*p+1] = -v
        return K
    def turn(s, i, r, g, extra=None):
        lo = tuple(i) if g > 0 else tuple(np.array(i)-(np.arange(s.N) == r)); key = (lo, r, g); hit = extra and extra[0] == (lo, r)
        if not hit and key in s.memo: return s.memo[key]
        K = s.K(lo, r)+(extra[1] if hit else 0); I = np.eye(s.N); R = np.linalg.solve(I-g*K/2, I+g*K/2)
        if not hit: s.memo[key] = R
        return R
def step(i, r, g): j = list(i); j[r] += g; return tuple(j)
def loops(R, i, r, g, t, f, ix, extra=None):
    """Две доставки обратного репера через клетку, обе округлены до 1/T."""
    R1 = R.turn(i, r, g, extra)@R.turn(step(i, r, g), t, f, extra); R2 = R.turn(i, t, f, extra)@R.turn(step(i, t, f), r, g, extra)
    return (R1@np.linalg.inv(R2))[np.ix_(ix, ix)]
def rows(R, i, S, rng, many=60):
    q, m = R.q, R.m; ix = [k for p, ab in enumerate(R.pairs) if set(ab) <= set(S) for k in (2*p, 2*p+1)]+[2*m+a for a in S]; n = len(ix); et = np.diag(R.eta[ix]); h = R.h
    rd = lambda A: np.round(A*R.T)/R.T
    E = R.e(i)[np.ix_(ix, ix)]; b = np.linalg.inv(E); F = np.zeros((n, n, n, n)); w = rd(et@b.T); curv = 0
    for a, c in itertools.combinations(range(n), 2):
        for g, f in itertools.product((1, -1), repeat=2):
            Q = loops(R, i, ix[a], g, ix[c], f, ix); d = g*f*(rd(Q@w)-rd(w))/h**2/4; F[a, c] += d; F[c, a] -= d
    curv = abs(F).max(); ric = np.einsum('rm,rtmc->tc', b, F); G = ric-np.eye(n)*np.trace(ric)/2   # строки по 16 (вообще n^2) числам репера
    worst = 0
    for _ in range(many):                                             # строки по связи: одно ребро, случайная компонента
        r = rng.integers(n); j, k = rng.choice(n, 2, replace=False); D = np.zeros((R.N, R.N)); D[ix[j], ix[k]] = et[k, k]; D[ix[k], ix[j]] = -et[j, j]; val = 0; ed = 1e-3
        for sg in (1, -1):
            extra = ((tuple(i), ix[r]), sg*ed*D); tot = 0
            for t in range(n):
                if t == r: continue
                for f in (1, -1):
                    for base, g in ((i, 1), (step(i, ix[r], 1), -1), (step(i, ix[t], -f), 1), (step(step(i, ix[r], 1), ix[t], -f), -1)):
                        Eb = R.e(base)[np.ix_(ix, ix)]; bb = np.linalg.inv(Eb); Q = loops(R, base, ix[r], g, ix[t], f, ix, extra); X = bb@(Q-np.eye(n))@et@bb.T; tot += g*f*np.linalg.det(Eb)*(X[r, t]-X[t, r])
            val += sg*tot/(2*ed)/4/h
        worst = max(worst, abs(val))
    return n, abs(G).max(), worst, curv
if __name__ == '__main__':
    print('1) строки уравнений на одной записи, M = n^6, T = n^10; q = 3, направлений 9')
    for good in (True, False):
        print('   верная запись' if good else '   контроль: испорченная запись (x_a^2 + x_b^2)')
        for n in (4, 8, 16):
            R = Record(3, n, n**6, n**10, good); i = (1, 0, 0, 1, 2, 0, 1, 2, 1)
            for S in ((0, 1), (0, 2), (1, 2), (0, 1, 2)):
                N, G, w, c = rows(R, i, S, np.random.default_rng(5)); print(f'   n = {n:2}, имена {S}: направлений {N}, репер {G:.1e}, связь {w:.1e}, кривизна {c:.2f}')
    print('2) округление: та же запись при n = 8 и разных T, сдвиг строк репера против T = 2^45')
    ref = None
    for k in (45, 20, 25, 30, 35):
        R = Record(3, 8, 8**6, 2**k); v = rows(R, (1, 0, 0, 1, 2, 0, 1, 2, 1), (0, 1, 2), np.random.default_rng(5), 0)[1]
        ref = v if ref is None else ref; print(f'   T = 2^{k}: сдвиг {abs(v-ref):.1e}, n^2/T = {64/2**k:.1e}')
    print('3) обратимость U -> (tr U) I - U, наименьшее |собственное число|:', [(N, round(float(np.abs(np.linalg.eigvals(np.outer(np.eye(N).ravel(), np.eye(N).ravel())-np.eye(N*N))).min()), 6)) for N in (4, 9, 16)])
    print('4) ширина T для порога N_D n^(N+4)/T при N_D ~ n^N: показатель 2N+4:', {N: 2*N+4 for N in (4, 9, 16)})
