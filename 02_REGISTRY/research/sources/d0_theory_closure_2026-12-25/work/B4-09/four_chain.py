"""К FOUR_MARGIN_RU.md. Граница запаса на цепи уровней, поля от всех четырёх координат. Волна k есть сумма 16 волн k/2 + pi n следующего уровня; сохраняются репер, Phi и поворот старого ребра, y свободно.
Полусумма: 45 строк, видно обход шести клеток (и y отдельно). Полуразность: 29 строк при e = 0, видны |s| Phi, обход, y. Усиление есть наибольшее видимое при невязке всех L + 1 уровней не больше 1.
Запуск: four_chain.py [номер репера]."""
import sys, time, itertools
import numpy as np
from review_b9 import ETA, GEN, PR
from rows import site_rows
from chain_gain import reper, inv
np.seterr(all='ignore'); G = np.array(GEN); NN = np.array(list(itertools.product((0, 1), repeat=4))); BIG = 1000; PI = np.pi
class Imp:
    """Одна буква в месте 0, номер записи закодирован в x0."""
    def __init__(s, E, W): s.E, s.W = E, W
    def at(s, p): r = np.rint(p[..., 0] / BIG); q = p.copy(); q[..., 0] -= r * BIG; return s.W[r.astype(int)] * (abs(q).max(-1) < .25)[..., None]
    def e(s, p): a = s.at(p)[..., :16]; return s.E + s.E @ a.reshape(a.shape[:-1] + (4, 4))
    def phi(s, p, a): return s.at(p)[..., 16]
    def y(s, p, a): return s.at(p)[..., 41:]
    def K(s, p, r, a):
        r = np.broadcast_to(r, p.shape[:-1]); w = s.at(p - np.eye(4)[r] / 2)[..., 17:41]; w = w.reshape(w.shape[:-1] + (4, 6)); return np.einsum('...p,pab->...ab', np.take_along_axis(w, r[..., None, None], -2)[..., 0, :], G)
def stencil(E):
    S = np.array(list(itertools.product((-1, 0, 1), repeat=4)), float); J = []
    for d in (4e-3, 2e-3, 1e-3):
        W = np.concatenate([np.eye(45), -np.eye(45)]) * d; out = []
        for c in range(0, 90, 15):
            X = np.tile(S, (15, 1)); X[:, 0] += np.repeat(np.arange(c, c + 15), 81) * BIG; ge, gK, gP, gy = site_rows(Imp(E, W), X, 1., ETA); out.append(np.concatenate([(E.T @ ge).reshape(-1, 16), gP[0][:, None], np.stack([gK[0][:, r, a, b] for r in range(4) for a, b in PR], 1), gy[0]], 1).reshape(15, 81, 45))
        R = np.concatenate(out); J.append((R[:45] - R[45:]) / 2 / d)
    a, b, c = J; b2, c2 = (4 * b - a) / 3, (4 * c - b) / 3; return S, ((16 * c2 - b2) / 15).transpose(1, 2, 0)              # место, строка, буква
class Lin:
    def __init__(s, E): s.E = E; s.S, s.J = stencil(E)
    def mat(s, k):
        M = np.tensordot(np.exp(-1j * k @ s.S.T), s.J, 1); M[:, :, 17:41] *= np.repeat(np.exp(.5j * k), 6, 1)[:, None]; return M      # K в середине ребра
    def seen(s, k, half, what):
        n = len(k); t = 2j * np.sin(k / 2); O = np.zeros((n, 41, 45), complex); i = 0
        if what == 'y':
            for q in range(4): O[:, q, 41 + q] = 1
            return O
        for r in range(4):
            for u in range(r):
                for p in range(6): O[:, i, 17 + 6 * u + p] = t[:, r]; O[:, i, 17 + 6 * r + p] = -t[:, u]; i += 1
        if half: O[:, 40, 16] = np.linalg.norm(t, axis=1)
        return O
    def form(s, k, L, half, eta=1e-13):
        M = s.mat(k)
        if half: M[:, :16] = 0; M[:, :, :16] = 0
        Q = M.conj().swapaxes(1, 2) @ M
        if L:
            p = (k[:, None] / 2 + PI * NN).reshape(-1, 4); P = inv(s.form(p, L - 1, half, eta), eta)[:, :41, :41]; R = np.ones((len(p), 41)); R[:, 17:] = np.repeat(2 * np.cos(p / 2) * (-1.)**np.tile(NN, (len(k), 1)), 6, 1)
            P = R[:, :, None] * P * R[:, None]; Q[:, :41, :41] += inv(P.reshape(len(k), 16, 41, 41).sum(1), 1e-14)
        return Q
    def gain(s, k, L, half, what='H', eta=1e-13):
        out = []
        for c in range(0, len(k), 4):
            q = k[c:c + 4]; O = s.seen(q, half, what)
            if half: O[:, :, :16] = 0
            out.append(np.sqrt(np.linalg.eigvalsh(O @ inv(s.form(q, L, half, eta), eta) @ O.conj().swapaxes(1, 2))[:, -1]))
        return np.concatenate(out)
REP = [lambda: reper(8), lambda: reper(8) + .1 * np.random.default_rng(9).normal(size=(4, 4)), lambda: reper(5) + .1 * np.random.default_rng(10).normal(size=(4, 4))]
def slow(A, k, L):
    """Наибольшее |k| |y_n(k) - 2 y_{n+1}(k/2)| полусуммы при невязке не больше 1 и |k| |y_n| не больше 1."""
    n = len(k); p = (k[:, None] / 2 + PI * NN).reshape(-1, 4); F = A.form(p, L - 1, 0).reshape(n, 16, 45, 45); R = np.ones((n * 16, 45)); R[:, 17:41] = np.repeat(2 * np.cos(p / 2) * (-1.)**np.tile(NN, (n, 1)), 6, 1); R = R.reshape(n, 16, 45); N = 45 * 17
    H = np.zeros((n, N, N), complex); M = A.mat(k); H[:, :45, :45] = M.conj().swapaxes(1, 2) @ M; D = np.zeros((n, 41, N)); D[:, :, :41] = np.eye(41); w = np.arange(41)
    for i in range(16): j = 45 + 45 * i; H[:, j:j + 45, j:j + 45] = F[:, i]; D[:, w, j + w] = -R[:, i, :41]
    H += D.swapaxes(1, 2) @ D; H[:, range(41, 45), range(41, 45)] += (k**2).sum(1)[:, None]; O = np.zeros((4, N)); O[range(4), range(41, 45)] = 1; O[range(4), range(86, 90)] = -2
    return np.linalg.norm(k, axis=1) * np.sqrt(np.linalg.eigvalsh(O @ inv(H, 1e-13) @ O.T)[:, -1])
def cone(E, rg, n, lo, hi):
    g = np.linalg.inv(E.T @ ETA @ E); w = rg.normal(size=(n, 3)); a, b, c = g[0, 0], w @ g[0, 1:], np.einsum('ni,ij,nj->n', w, g[1:, 1:], w); k = np.c_[(-b + rg.choice([-1, 1], n) * np.sqrt(b * b - a * c)) / a, w]; return k / np.linalg.norm(k, axis=1)[:, None] * rg.uniform(lo, hi, (n, 1))
if __name__ == '__main__':
    from two_scales import matrix
    r = int(sys.argv[1]) if len(sys.argv) > 1 else 0; t0 = time.time(); E = REP[r](); A = Lin(E); k = np.array([.7, -1.1, 2.3, .4]); a, b = np.linalg.svd(A.mat(k[None])[0], compute_uv=0), np.linalg.svd(matrix(E, k), compute_uv=0); assert abs(a - b).max() < 1e-9
    print('репер', r, 'строки совпали с прежними до %.0e; числа: медиана/наибольшее' % abs(a - b).max(), flush=True); rg = np.random.default_rng(1); top = 0; bad = []; W = [(0, 'H'), (0, 'y'), (1, 'H'), (1, 'y')]; NM = ['полусумма обход', 'полусумма y', 'полуразность обход', 'полуразность y']
    k = rg.uniform(-PI, PI, (60, 4)); K = {'любые': k[np.linalg.norm(k, axis=1) > .5], 'световые 0,5-1': cone(E, rg, 40, .5, 1), 'световые 1-2,5': cone(E, rg, 40, 1, 2.5)}
    for nm, k in K.items():
        for L in (0, 1, 2): g = [A.gain(k, L, *w) for w in W]; print(f'{nm}, уровней {L + 1}: ' + '; '.join(f'{m} {np.median(x):.0f}/{x.max():.0f}' for m, x in zip(NM, g)), flush=True)
        top = max(top, max(x.max() for x in g))
    print(f'медленные волны, |k| |y_n - 2 y_(n+1)|, три уровня: ' + '; '.join(f'|k| = {q}: любые {slow(A, u * q, 2).max():.0f}, световые {slow(A, c * q, 2).max():.0f}' for u, c in [((lambda d: d / np.linalg.norm(d, axis=1)[:, None])(rg.normal(size=(6, 4))), cone(E, rg, 6, 1, 1))] for q in (.4, .1, .025)), flush=True)
    print('особые множества: 0, p = pi, буквы a b c d общие; сдвиг 0,1 0,01 0,001 0,0001; три уровня; наибольшее по 4 точкам', flush=True)
    sets = [''.join(q) for q in itertools.product('0pa', repeat=4) if q.count('a') < 4 and set(q) != {'0'}]; sets = [''.join(chr(97 + sum(c == 'a' for c in q[:i])) if c == 'a' else c for i, c in enumerate(q)) for q in sets] + ['aabc', 'abbc', 'abac', 'abca', 'aabb', 'abab', 'aaab', 'aaaa', 'Aabc', 'abBc', 'aab0', 'aabp', 'abb0', 'bpaa', 'aA0p']
    for q in sets:
        v = dict(zip('abcd', rg.uniform(.6, 2.6, 4) * rg.choice([-1, 1], 4))); v.update({'0': 0, 'p': PI, 'A': -v['a'], 'B': PI + v['b']}); k = np.array([v[c] for c in q]); d = rg.normal(size=(4, 4)); d /= np.linalg.norm(d, axis=1)[:, None]; k = np.concatenate([k + s * d for s in (.1, .01, .001, .0001)])
        g = [A.gain(k, 2, *w).reshape(4, 4).max(1) for w in W]; top = max(top, g[0].max(), g[2].max(), g[3].max()); m = [x[3] > 3 * x[1] or x.max() > 3e4 for x in g]
        if any(m): bad.append(q); print('   ', q, '; '.join(f'{n} ' + ' '.join('%.0f' % z for z in x) for n, x, b in zip(NM, g, m) if b), flush=True)
    print(f'множеств {len(sets)}, с ростом или больше 3e4: {bad or "нет"}; наибольшее без y полусуммы {top:.0f}; {time.time() - t0:.0f} с')
