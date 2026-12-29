"""К SYMMETRIC_RU.md. Вопросы, усреднённые по двум порядкам пути, и счёт по четвертям петли.
sym.py kernel: наименьшее число линейной системы на волнах, полусумма порядков против одного порядка; то же в точках чётности для счёта по четвертям.
sym.py records: Шварцшильд, складка, стена, волна, чередующаяся запись. sym.py product: отклик вопроса о произведении двух отличий."""
import sys, itertools
import numpy as np
from hidden_lib import eta, I4, T
import full_symbol as fs
from full_symbol import one, NODES, EDGES, VN, VE, NV, GAP, G, Delta
from quad import quad_rows, QUADS
I = I4
def stencil(E, q=None):
    x = np.zeros((NV, 4)); x[:, 0] = GAP * np.arange(NV); d = 1e-4; R = []
    for s in (d, -d): ge, gK, gP, gy = (32 * v for v in quad_rows(Delta(E, s), x, 1., eta, q=q)); R.append(np.concatenate([ge.reshape(NV, 16), np.einsum('gij,mqij->mqg', G @ np.linalg.inv(eta), gK[0]).reshape(NV, 24), gy[0], gP[0][:, None]], 1))
    return (R[0] - R[1]) / 2 / d
def path(A, k, order):
    P = np.zeros((4, 4), complex)
    for u in range(4):
        p = -A[:, u] / 2
        for r in order:
            for _ in range(int(abs(A[r, u]))): s = np.sign(A[r, u]); P[u, r] += s * np.exp(1j * (p + s * I[r] / 2) @ k); p = p + s * I[r]
    return np.kron(P, np.eye(6))
UP, DN = (0, 1, 2, 3), (3, 2, 1, 0)
def sysm(E, L, S, k, mode, rows=slice(0, 45)):
    """Наименьшее число одной мерки вне рамки. mode: 'one' один порядок, 'avg' полусумма. S[i] есть список шаблонов базиса i. rows: какие строки спрашивают."""
    H = np.zeros((45, 45), complex)
    for A, Ts in zip(L, S):
        P = path(A, k, UP) if mode == 'one' else (path(A, k, UP) + path(A, k, DN)) / 2; C = np.zeros((45, 45), complex); C[:16, :16] = np.kron(I, A.T); C[16:40, 16:40] = P; C[40:44, 40:44] = I; C[44, 44] = 1
        for t in Ts: M = (one(t, A.T @ k) @ C)[rows]; H += M.conj().T @ M
    V = np.zeros((45, 6), complex)
    for g in range(6):
        V[:16, g] = (G[g] @ E).ravel()
        for r in range(4): V[16 + 6 * r + g, g] = np.exp(-.5j * k[r]) - np.exp(.5j * k[r])
    V = np.linalg.qr(V)[0]; res = abs(H @ V).max(); w = np.linalg.eigvalsh(H + 1e3 * V @ V.conj().T); return np.sqrt(max(w[0], 0)), res
def kernel():
    ok = True; rng = np.random.default_rng(6); L = fs.bases(25); KY = slice(16, 44)
    ks = [np.array(q) * np.pi / 2 for q in itertools.product(range(4), repeat=4) if any(v % 2 for v in q)] + [np.array(q) * 2 * np.pi / 3 for q in itertools.product(range(3), repeat=4) if any(q)] + list(rng.uniform(-np.pi, np.pi, (60, 4)))
    par = [np.pi * np.array(q) for q in itertools.product((0, 1), repeat=4) if any(q)]
    for name, E in (('1', I + .15 * np.random.default_rng(3).normal(size=(4, 4))), ('2', I + .4 * np.random.default_rng(12).normal(size=(4, 4)))):
        S = [[stencil(E @ A)] for A in L]
        for lab, r in (('все строки', slice(0, 45)), ('только связь и y', KY)):
            v = {m: min(sysm(E, L, S, k, m, r)[0] for k in ks) for m in ('one', 'avg')}; f = max(sysm(E, L, S, k, 'avg', r)[1] for k in ks[::40]); print('метрика %s, %s, %d волн, %d базисов: один порядок %.2f, полусумма %.2f; рамка в ядре до %.0e' % (name, lab, len(ks), len(L), v['one'], v['avg'], f), flush=True); ok &= v['avg'] > .05 and f < 1e-3                 # рамка в ядре с точностью разностей
        n = 12; Q = [[stencil(E @ A, q) for q in QUADS] for A in L[:n]]
        for lab, r in (('все строки', slice(0, 45)), ('только связь и y', KY)):
            a = [sysm(E, L[:n], Q, k, 'avg', r)[0] for k in par]; b = [sysm(E, L, S, k, 'avg', r)[0] for k in par]; c = [sysm(E, L[:n], Q, k + .03 * rng.normal(size=4), 'avg', r)[0] for k in par]; d = min(sysm(E, L[:n], Q, k, 'avg', r)[0] for k in ks[::3])
            print('   точки чётности, %s: общий счёт %.0e; по четвертям, %d базисов: %.2f, рядом с ними %.2f, на прочих волнах %.2f' % (lab, max(b), n, min(a), min(c), d), flush=True); ok &= min(a) > .05 and max(b) < 1e-3
    print('выполнено:', bool(ok)); return ok
X0 = np.array([0, 1.7, .9, 1.1])
class Schw:
    """Шварцшильд массы 1 в падающих именах, перенос вдоль слова: шаги по осям в порядке o."""
    def __init__(s, h, A, o): from hidden_lib import mass, omega; s.h, s.A, s.o, s.f, s.om = h, A, o, mass(1.), omega
    def tr(s, x, n, M=8):
        R = np.broadcast_to(I, x.shape + (4,))
        for m in range(M): k = s.h / M * np.einsum('m,...mab->...ab', n, s.om(s.f, x + n * s.h * (m + .5) / M, 1e-4 * np.ones(x.shape[:-1]))) / 2; R = R @ np.linalg.solve(I - k, I + k)
        return R
    def R(s, x, q):
        P = np.broadcast_to(I, x.shape + (4,))
        for c in s.o:
            if s.A[c, q]: n = I[c] * s.A[c, q]; P = P @ s.tr(x, n); x = x + n * s.h
        return P
    def e(s, p): return s.f(p @ s.A.T + X0) @ s.A
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a):
        r = np.broadcast_to(r, p.shape[:-1]); out = np.zeros(p.shape + (4,))
        for q in range(4):
            on = r == q
            if on.any(): P = s.R((p[on] - I[q] * s.h / 2) @ s.A.T + X0, q); out[on] = 2 * T(np.linalg.solve(T(P + I), T(P - I)))
        return out
class Par:
    """Репер и Phi зависят только от чётности номеров места, K = y = 0."""
    def __init__(s, A): g = np.random.default_rng(2); s.A = A; s.E = I + .15 * g.normal(size=(16, 4, 4)); s.F = .3 * g.normal(size=16)
    def c(s, p): return (np.rint(p @ s.A.T).astype(int) % 2) @ np.array([8, 4, 2, 1])
    def e(s, p): return s.E[s.c(p)] @ s.A
    def phi(s, p, a): return s.F[s.c(p)]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a): return np.zeros(p.shape[:-1] + (4, 4))
def meas(mk, x, h, qs=(None,), avg=True):
    """Наибольшие производные по e, omega, y (мера поля). avg: полусумма двух порядков пути."""
    m = np.zeros(3)
    for q in qs:
        v = [quad_rows(mk(o), x, h, eta, q=q) for o in ((UP, DN) if avg else (UP,))]; m = np.maximum(m, [abs(sum(z[i] for z in v)).max() / len(v) * w for i, w in ((0, 1), (1, h), (3, h))])
    return m
def shears(): a = I.copy(); a[1, 2] = 1; b = I.copy(); b[1, 0] = 1; b[2, 3] = 1; b[3, 0] = -1; c = I.copy(); c[0, 1] = c[2, 1] = c[3, 1] = 1; return [a, b, c]
def records():
    ok = True; z0 = np.zeros((1, 4)); f = lambda r: ' '.join('%.1e' % v for v in r)
    print('Шварцшильд, производные по e, omega, y при h = 2^-3, 2^-5, 2^-7, три сдвига шагов')
    for lab, qs, avg in (('один порядок', (None,), False), ('полусумма', (None,), True), ('по четвертям, полусумма', QUADS, True), ('обход в одну сторону', (0,), True)):
        v = np.array([np.max([meas(lambda o: Schw(h, A, o), z0, h, qs, avg) for A in shears()], 0) for h in (2.**-3, 2.**-5, 2.**-7)]); print('   %-24s e %s | omega %s | y %s' % (lab, *(f(v[:, i]) for i in range(3))), flush=True); ok &= (v[2] < v[1] / (10 if lab in ('полусумма', 'обход в одну сторону') else 2.5)).all()
    import kink
    for n in (4, 8):
        h = 2.**-n; r = []
        for avg in (False, True):
            m = np.zeros(2); g = np.array(list(itertools.product(range(-3, 4), repeat=2))); c = np.round(np.array([1 / 3, 1 / 5]) / h); P = np.concatenate([g + c, np.zeros((len(g), 2))], 1); l0 = int(np.floor(kink.C0 / h)); l = l0 + np.arange(-6, 8); W = np.zeros((len(l), 4)); W[:, 1] = -l
            for A in kink.bases[:4] + kink.bases[-1:]: Ai = np.round(np.linalg.inv(A)); m = np.maximum(m, [meas(lambda o: kink.FoldA(A), P @ Ai.T * h, h, avg=avg)[1:].max(), meas(lambda o: kink.Wall(.5, 0, h, A, o), W @ Ai.T * h, h, avg=avg)[0]])
            r.append(m)
        print('h = 2^-%d, наибольшая строка: складка (omega, y) один порядок %.3g, полусумма %.3g; стена (e) %.3g, %.3g' % (n, r[0][0], r[1][0], r[0][1], r[1][1]), flush=True); ok &= r[1].min() > 1 and (r[1] > .8 * r[0]).all()
    v = [np.array([meas(lambda o: Par(A), z0, 1., q) for A in [I] + shears()]) for q in ((None,), QUADS, (0,))]; print('чередующаяся запись: общий счёт %.0e, наименьшая по базисам: по четвертям %.2f, обход в одну сторону %.2f' % (v[0].max(), v[1].max(1).min(), v[2].max(1).min())); ok &= v[0].max() < 1e-12 and v[1].max(1).min() > .02
    print('выполнено:', bool(ok)); return ok
def product():
    """Вопрос f^2 вместо f, f = s u (Z_rt - Z_tr): отклик полного счёта на поворот одной буквы связи и отклик одного места начала."""
    ok = True; keep = []
    for h in (2.**-3, 2.**-4, 2.**-5, 2.**-6):
        r = []
        for A, o in ((I, UP), (shears()[0], UP)):
            S = Schw(h, A, o); C = {}
            def tr(n, q, g, d):
                if g < 0: m = tuple(np.array(n) - I[q].astype(int)); return np.linalg.inv(tr(m, q, 1, d))
                if (n, q) not in C: C[n, q] = S.R(np.array(n) * h @ A.T + X0, q)
                return (np.linalg.solve(I - d / 2, I + d / 2) @ C[n, q]) if n == (0, 0, 0, 0) and q == 2 else C[n, q]
            def loop(n, a, t, g, u, d): mv = lambda n, r, g: tuple(np.array(n) + g * I[r].astype(int)); E = S.e(np.array(n) * h); b = np.linalg.inv(E); H = tr(n, a, g, d) @ tr(mv(n, a, g), t, u, d) @ np.linalg.inv(tr(n, t, u, d) @ tr(mv(n, t, u), a, g, d)); Z = b @ (H - I) @ eta @ b.T; return g * u * np.linalg.det(E) * (Z[a, t] - Z[t, a])
            tot = {}
            for n in itertools.product((-1, 0, 1), repeat=4):
                if sum(map(abs, n)) > 2: continue
                for a, t in itertools.permutations(range(4), 2):
                    for g, u in QUADS:
                        for k in (0, 3): tot.setdefault((n, k), []).append((loop(n, a, t, g, u, 1e-5 * G[k])**2 - loop(n, a, t, g, u, -1e-5 * G[k])**2) / 2e-5)
            r += [max(abs(sum(sum(v) for (n, k), v in tot.items() if k == q)) for q in (0, 3)), max(abs(sum(v)) for v in tot.values())]
        keep.append(r); print('h = 2^%d: свои шаги, весь счёт / h^2 %.3f, одно место начала / h^2 %.3f; сдвиг: %.3f, %.3f' % (np.log2(h), *(np.array(r) / h**2)), flush=True)
    ok = all(keep[-1][i] / keep[0][i] < 1.5 / 8**3 * 2 for i in (0, 2)); print('весь счёт убывает как h^3:', bool(ok)); return ok
def parity():
    """Точки чётности: только петли вперёд (1, 1) или только обход в одну сторону (1, 1) + (-1, -1), с переименованиями, в том числе r -> -r; спрашивают лишь связь и y."""
    ok = True; rng = np.random.default_rng(4); f = np.diag([1., -1, 1, 1]); L = fs.bases(9); L = L + [A @ np.diag(d) for A in L[:5] for d in ((-1., 1, 1, 1), (1., -1, 1, 1), (1., 1, -1, 1), (1., 1, 1, -1))] + [I + 2 * np.outer(I[a], I[b]) for a, b in itertools.permutations(range(4), 2)]
    par = [np.pi * np.array(q) for q in itertools.product((0, 1), repeat=4) if any(q)]; tq = np.array([[1, 1, 0, 0], [1, 0, .5, 0], [0, 0, 1, 0], [0, 0, 0, 1.]]).T
    for name, E in (('1', I + .15 * np.random.default_rng(3).normal(size=(4, 4))), ('2', I + .4 * np.random.default_rng(12).normal(size=(4, 4))), ('световой шаг', tq)):
        r = []
        for q in ((1, 1), 0):
            S = [[stencil(E @ A, q)] for A in L]; r += [min(sysm(E, L, S, k, 'avg', slice(16, 44))[0] for k in par), min(sysm(E, L, S, k + .3 * rng.normal(size=4), 'avg', slice(16, 44))[0] for k in par)]
        print('метрика %s, %d базисов: петли вперёд %.2f, рядом %.2f; обход в одну сторону %.2f, рядом %.2f' % (name, len(L), *r), flush=True); ok &= min(r[:2]) > .05
    print('выполнено:', bool(ok)); return ok
if __name__ == '__main__': ok = {'kernel': kernel, 'parity': parity, 'records': records, 'product': product}[sys.argv[1]](); sys.exit(not ok)
