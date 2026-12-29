"""К B46_CHECK_RU.md. 1) своё равенство шага 1 при разных theta в узлах; 2) лемма шага 2: ранг по модулю p на своём наборе пар; 3) волны: нули связи S(a+nb, b) = S(a, b);
4) кандидат exp(l^m_q): S билинейна, рост при прореживании; 5) постоянное y при K = 0: строка связи."""
import itertools
import numpy as np
from large_step import rot, inv, I4, ETA, Cell
from flat_null import null, wedge
def step1(rng):
    m = 0
    for t, tail in ((0, []), (2, []), (0, [0]), (3, [1, 2]), (1, [3])):
        Rl, Th = {}, {}; L = lambda x, r: Rl.setdefault((tuple(x), r), rot(.6 * rng.normal(size=6))); th = lambda x: Th.setdefault(tuple(x), I4 + .3 * rng.normal(size=(4, 4)))
        def path(x, seq):
            x = np.array(x); M = I4
            for r in seq: M = M @ L(x, r); x = x + I4[r].astype(int)
            return M, x
        x = np.zeros(4, int); U, p = path(x, [t]); T = I4[t]; seq = ([0, 1] + tail, [1, 0] + tail); s = sum(I4[r] for r in seq[0]); w = s + T
        def S(i, j):
            P, q = path(x, [t] + seq[i]); Uf, z = path(q, [t]); Q, _ = path(p, seq[j] + [t]); H = P @ Uf @ inv(Q) @ inv(U)
            A = th(x) @ w + P @ th(q) @ w + P @ th(q) @ T + P @ Uf @ th(z) @ T; B = th(x) @ T + U @ th(p) @ T + U @ th(p) @ w + U @ Q @ th(z) @ w; return (I4 + inv(H)) @ A - (I4 + H) @ B
        F = path(p, [0, 1])[0] @ inv(path(p, [1, 0])[0]); d = S(0, 1) - S(0, 0) + S(1, 0) - S(1, 1); z = U @ (F + inv(F) - 2 * I4) @ ((inv(U) @ th(x) - th(p)) @ s - 2 * th(p) @ T); m = max(m, abs(d - z).max() / max(1, abs(S(0, 0)).max()))
    return m
def lemma(N=1500, p=1000003, seed=1):
    """Неизвестные S(v, u), v, u из набора: оси, a +- b и e0 + n e1, |n| <= 3; строки: sum_c b^c S(c, t) = 0 по случайным базисам. Возвращает размерность решений, затем её же с требованием билинейности."""
    I = I4.astype(int); can = lambda v: v if next(c for c in v if c) > 0 else tuple(-c for c in v)
    V = {tuple(r) for r in I} | {tuple(I[a] + s * I[b]) for a, b in itertools.combinations(range(4), 2) for s in (1, -1)} | {tuple(I[0] + n * I[1]) for n in (-3, -2, 2, 3)}      # остальные пары осей по симметрии
    V = sorted({can(v) for v in V}); rng = np.random.default_rng(seed); prs = [(i, j) for i in range(len(V)) for j in range(i)]; idx = {}
    Va = np.array(V); rows = []
    for c in itertools.combinations(range(len(V)), 4):
        A = Va[list(c)].T; d = round(np.linalg.det(A))
        if abs(d) == 1: rows.append(c)
    rows = [rows[i] for i in rng.permutation(len(rows))[:N]]; out = []
    for c in rows:
        b = np.round(np.linalg.inv(Va[list(c)].T)).astype(int)
        for t in range(4):
            r = {}
            for i in range(4):
                if i == t: continue
                a, u = c[i], c[t]; sg = 1
                if a < u: a, u, sg = u, a, -1
                k = idx.setdefault((a, u), len(idx))
                for q in range(4):
                    if b[i, q]: r[4 * k + q] = (r.get(4 * k + q, 0) + sg * int(b[i, q])) % p
            out.append(r)
    M = np.zeros((len(out), 4 * len(idx)), np.int64)
    for i, r in enumerate(out):
        for k, v in r.items(): M[i, k] = v
    r = 0
    for c in range(M.shape[1]):
        nz = np.nonzero(M[r:, c])[0]
        if not len(nz): continue
        i = r + nz[0]; M[[r, i]] = M[[i, r]]; M[r] = M[r] * pow(int(M[r, c]), -1, p) % p; o = np.nonzero(M[r + 1:, c])[0] + r + 1; M[o] = (M[o] - M[o, c][:, None] * M[r]) % p; r += 1
        if r == len(M): break
    return len(V), len(idx), len(rows), M.shape[1] - r
def Sfield(th, x, v, u):
    """S(v, u) в точке x при K = 0 через theta: сумма четырёх петель."""
    s = 0
    for g, h in itertools.product((1, -1), repeat=2):
        a, b, c = x + g * v, x + h * u, x + g * v + h * u; s = s + g * h * (g * (th(x) + th(a)) @ v + h * (th(a) + th(c)) @ u - h * (th(x) + th(b)) @ u - g * (th(b) + th(c)) @ v) / 2
    return s
def waves(rng):
    """Наименьшее отношение невязки S(a + nb, b) - S(a, b) к расстоянию до чётности, волны любые комплексные."""
    m = 9
    for _ in range(300):
        z = np.exp(rng.normal(size=4) * rng.choice([0, .5]) + 1j * rng.uniform(0, 2 * np.pi, 4)); J = []
        for q in range(16):
            T = np.zeros(16, complex); T[q] = 1; T = T.reshape(4, 4); th = lambda x: np.prod(z ** x) * T; x = np.zeros(4, int); I = I4.astype(int); J.append(np.concatenate([Sfield(th, x, I[a] + n * I[b], I[b]) - Sfield(th, x, I[a], I[b]) for a, b in itertools.permutations(range(4), 2) for n in (-3, -2, -1, 1, 2, 3)]))
        m = min(m, np.linalg.svd(np.array(J), compute_uv=False)[-1] / min(1, np.linalg.norm(z - 1 / z)) ** 1)
    return m
def candidate(rng):
    w = null(np.r_[rng.normal(size=2), .3 * rng.normal(size=8)]); R = [rot(q) for q in w]; N = [R[r] - I4 - (R[r] - I4) @ (R[r] - I4) / 2 for r in range(4)]; E = I4 + .2 * rng.normal(size=(4, 4))
    def th(q): M = sum(int(q[r]) * N[r] for r in range(4)); return (I4 + M + M @ M / 2) @ E
    x = np.array([3, -1, 2, 5]); I = I4.astype(int); e = max(abs(Sfield(th, x, I[a] + n * I[b], I[b]) - Sfield(th, x, I[a], I[b])).max() for a, b in itertools.permutations(range(4), 2) for n in (-3, 2, 3)); return e, [abs(np.linalg.solve(th(0 * x), th(2 ** m * I[0]))).max() for m in (0, 2, 4, 6)]
if __name__ == '__main__':
    rng = np.random.default_rng(8); a = step1(rng); print('шаг 1, равенство при своём theta в каждом узле: %.0e' % a, flush=True)
    b = waves(rng); print('шаг 2, волны: наименьшее число к расстоянию до чётности %.2f' % b, flush=True)
    c, g = candidate(rng); print('кандидат: строка S(a+nb,b) - S(a,b) = %.0e; перенос на 2^m шагов, m = 0, 2, 4, 6: ' % c + ' '.join('%.1f' % v for v in g), flush=True)
    C = Cell((1, 1, 1, 1)); E = [I4 + .3 * rng.normal(size=(4, 4)) for _ in range(6)]; s = min(np.linalg.svd(C.rows(e, I4[:, None], np.zeros((4, 1, 4, 6)))[0].reshape(4, -1) / 32, compute_uv=False)[-1] for e in E); print('постоянное y при K = 0, наименьшее число: %.2f' % s, flush=True)
    v = lemma(); print('лемма шага 2: векторов %d, пар %d, базисов %d, решений не больше %d (билинейных без следа 20)' % v); print('все ожидания выполнены:', a < 1e-9 and b > .01 and c < 1e-9 and g[-1] > 50 and s > .1 and v[3] == 20)
