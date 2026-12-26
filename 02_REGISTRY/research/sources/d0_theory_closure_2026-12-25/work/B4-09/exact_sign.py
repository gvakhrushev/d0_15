"""К EXACT_SIGN_RU.md. offshell: тождество для строки репера вдоль светового направления на произвольных полях сетки (не решениях);
matter: то же с y и Phi, коэффициент при y^2; cross: члены с w и y; probe: непостоянный множитель у пробной формы."""
import sys
import numpy as np
from rows import site_rows
eta = np.diag([1., -1, -1, -1]); LN = np.array([1., 1, 0, 0]); N = np.outer(LN, LN @ eta); n = 5
G = np.stack(np.meshgrid(range(n), range(n), indexing='ij'), -1).reshape(-1, 2); X = np.zeros((n * n, 4)); X[:, :2] = G
class F:
    """Поля от двух координат на торе n x n. Ke[r] на ребре x -> x + r, x_A в узлах."""
    def __init__(s, e, K, y, P): s.E, s.Ke, s.Y, s.P = e, K, y, P
    def ix(s, p): q = np.rint(p[..., :2]).astype(int) % n; return q[..., 0], q[..., 1]
    def e(s, p): return s.E[s.ix(p)]
    def phi(s, p, a): return s.P[s.ix(p)]
    def y(s, p, a): return s.Y[s.ix(p)]
    def K(s, p, r, a): r = np.broadcast_to(r, p.shape[:-1]); return s.Ke[s.ix(p - .5 * np.eye(4)[r]) + (r,)]
rg = np.random.default_rng(11); E = np.eye(4); E[:2, :2] = [[1.05, .2], [.1, .9]]; sh = (n, n)
def pack(e, names):                                              # разбиение на пары
    O = np.zeros(sh + (4, 4)); O[..., :2, :2] = E[:2, :2] + names; O[..., 2, 2] = 1 + e[..., 0]; O[..., 3, 3] = 1 + e[..., 1]; return O
def conn(x, w):                                                  # x[..., A, a], w[..., r]
    K = np.zeros(sh + (4, 4, 4))
    for A in (2, 3): K[..., A, :2, A] += x[..., A - 2, :]; K[..., A, A, :2] -= x[..., A - 2, :]
    for r in (0, 1): K[..., r, 0, 1] += w[..., r]; K[..., r, 1, 0] -= w[..., r]
    return K @ eta
rows = lambda e, K, y, P: site_rows(F(e, K, y, P), X, 1., eta)
O2, Ok, Oy, OP = np.zeros(sh + (2,)), np.zeros(sh + (4, 4, 4)), np.zeros(sh + (4,)), np.zeros(sh)
def deriv(e, K, y, P): I = np.eye(4); f = lambda t: rows((I + t * N) @ e, K, y, P); a, b = f(1e-3), f(-1e-3); return [(u - v) / 2e-3 for u, v in zip(a, b)]
def maps(amp, names, withP):
    A, B = [], []
    for _ in range(24):
        e = pack(amp * rg.normal(size=sh + (2,)), names * rg.normal(size=sh + (2, 2))); P = withP * amp * rg.normal(size=sh); r = rows(e, Ok, Oy, P); d = deriv(e, Ok, Oy, P); A.append(np.c_[r[1][0].reshape(-1, 64), r[3][0]]); B.append(np.c_[d[1][0].reshape(-1, 64), d[3][0]])
    A, B = np.vstack(A), np.vstack(B); L, *_ = np.linalg.lstsq(A, B, rcond=1e-8); return L, abs(A @ L - B).max(0), abs(B).max()
def total(e, K, y, P, L):
    r = rows(e, K, y, P); g = (r[0] * (N @ e).reshape(-1, 4, 4)).sum(); k = np.c_[r[1][0].reshape(-1, 64), r[3][0]] @ L; v = np.c_[(eta @ K).reshape(-1, 64) / 2, y.reshape(-1, 4)]; return g - (k * v).sum()
def quad(f): q = lambda t: (f(t) + f(-t) - 2 * f(0.)) / 2 / t**2; return (4 * q(5e-3) - q(1e-2)) / 3
def offshell():
    L, res, sc = maps(.1, .1, 0.); print(f'offshell: замена разности репера по строке связи: остаток {res[:64].max() / sc:.0e}'); ok = True
    L[:, 64:] = 0; L[64:] = 0
    for i in range(3):
        e = pack(.1 * rg.normal(size=sh + (2,)), .1 * rg.normal(size=sh + (2, 2))); x = rg.normal(size=sh + (2, 2)); xp = x @ (LN @ eta)[:2]; vol = np.linalg.det(e[..., :2, :2])
        a = quad(lambda t: total(e, conn(t * x, 0 * O2), Oy, OP, L)); b = (vol * xp[..., 0] * xp[..., 1]).sum(); w = rg.normal(size=sh + (2,)); c = quad(lambda t: total(e, conn(t * x, t * w), Oy, OP, L))
        print(f'   случайные поля {i}: сумма строк {a:.6f}, -сумма vol x2 x3 вдоль l {-b:.6f}, отношение {-a / b:.6f}; со связью поворота w {c:.6f}'); ok &= abs(a + b) < 1e-4 * abs(b) + 1e-4
    return ok
def matter():
    ok = True
    for nm, na in (('имена постоянны', 0.), ('имена дрожат как попало', 1.)):
        L, res, sc = maps(1e-4, 1e-4 * na, 1.); print(f'matter, {nm}: остаток замены для строки y {res[64:].max() / sc:.1e}'); 
        if na == 0: L0 = L; ok &= res.max() / sc < 1e-3
    e = pack(0 * O2, 0); 
    for nm, v in (('y вдоль l', (1, -1)), ('y поперёк', (1, 1))):
        y = Oy.copy(); y[..., :2] = np.array(v) / 2; print(f'matter: {nm}: коэффициент при y^2 на место, делённый на vol: {quad(lambda t: total(e, Ok, t * y, OP, L0)) / n**2 / np.linalg.det(E):.5f}')
    y = rg.normal(size=sh + (4,)); y[..., 2:] = 0; yp = y @ (LN @ eta); a = quad(lambda t: total(e, Ok, t * y, OP, L0)); b = (yp**2).sum() * np.linalg.det(E); print(f'matter: случайное y: сумма {a:.5f}, сумма vol y^2 вдоль l {b:.5f}, отношение {a / b:.5f}')
    x = rg.normal(size=sh + (2, 2)); xp = x @ (LN @ eta)[:2]; c = quad(lambda t: total(e, conn(t * x, 0 * O2), t * y, OP, L0)); d = quad(lambda t: total(e, conn(t * x, 0 * O2), Oy, OP, L0)); m = (np.linalg.det(E) * yp * (xp[..., 0] + xp[..., 1])).sum(); print(f'matter: смешанный член y (x2 + x3): {c - d - a:.5f}, отношение к сумме vol y (x2 + x3) {(c - d - a) / m:.5f}'); return ok
def cross():
    """Члены w (x2 + x3) и y (x2 + x3): какие усреднения стоят. w берётся средним по двум рёбрам у места, y вдоль имени p средним по местам x +- p."""
    L, *_ = maps(.1, .1, 0.); L[:, 64:] = 0; L[64:] = 0; L0, *_ = maps(1e-4, 0., 1.); ok = True
    for nm, na in (('постоянный репер', 0.), ('случайный репер', .1)):
        e = pack(na * rg.normal(size=sh + (2,)), na * rg.normal(size=sh + (2, 2))); x = rg.normal(size=sh + (2, 2)); xp = x @ (LN @ eta)[:2]; w = rg.normal(size=sh + (2,)); f = lambda s: quad(lambda t: total(e, conn(t * x, s * t * w), Oy, OP, L))
        a = (f(1) - f(-1)) / 2; b2 = (f(1) + f(-1)) / 2 - f(0); up = (LN @ eta)[:2] @ e[..., :2, :2]; u = np.stack([up[..., 1], -up[..., 0]], -1)         # vol * l^r = +-u_r
        g = xp[..., 0] * e[..., 3, 3] + xp[..., 1] * e[..., 2, 2]; sw = xp[..., ::-1] * 0; S = lambda q, r: np.roll(q, -1, r); same = sum((w[..., r] * (u[..., r] * g + S(u[..., r] * g, r))).sum() for r in (0, 1)) / 2
        ea = np.stack([e[..., 3, 3], e[..., 2, 2]], -1); cr = sum((w[..., r][..., None] * ((u[..., r][..., None] * ea) * S(xp, r) + S(u[..., r][..., None] * ea, r) * xp)).sum() for r in (0, 1)) / 2
        print(f'cross, {nm}: член w x {a:.6f}; репер и x в одном конце ребра {same:.6f}, в разных {cr:.6f}; отношения {a / same:.6f} {a / cr:.6f}; член w^2 {b2:.1e}'); ok &= abs(b2) < 1e-4 and min(abs(abs(a / same) - 1), abs(abs(a / cr) - 1)) < 1e-4
    e = pack(0 * O2, 0); y = 0 * Oy; y[..., :2] = rg.normal(size=sh + (2,)); x = rg.normal(size=sh + (2, 2)); xp = x @ (LN @ eta)[:2]; f = lambda s: quad(lambda t: total(e, conn(t * x, 0 * O2), s * t * y, OP, L0)); a = (f(1) - f(-1)) / 2
    yn = y[..., :2] @ np.linalg.inv(E[:2, :2]).T; lo = (LN @ eta)[:2] @ E[:2, :2]; A1 = [np.stack([g(yn[..., p], p) for p in (0, 1)], -1) for g in (lambda q, p: q, lambda q, p: (np.roll(q, 1, p) + np.roll(q, -1, p)) / 2, lambda q, p: (np.roll(q, 1, 1 - p) + np.roll(q, -1, 1 - p)) / 2)]
    B = np.array([(np.linalg.det(E) * (z @ lo) * (xp[..., 0] + xp[..., 1])).sum() for z in A1]); print('cross: член y x', round(a, 6), '; y на месте, среднее вдоль p, среднее поперёк:', np.round(B, 6)); ok &= abs(a / B[1] + .5) < 1e-4; return ok, a, B
def probe():
    """Непостоянный множитель phi у пробной формы; и остаток замены с веществом при непостоянном репере конечного размаха."""
    L, *_ = maps(.1, .1, 0.); L[:, 64:] = 0; L[64:] = 0; e = pack(.1 * rg.normal(size=sh + (2,)), .1 * rg.normal(size=sh + (2, 2))); f = rg.normal(size=sh); x = rg.normal(size=sh + (2, 2)); xp = x @ (LN @ eta)[:2]
    def T(t):
        K = conn(t * x, 0 * O2); r = rows(e, K, Oy, OP); g = (f.reshape(-1, 1, 1) * r[0] * (N @ e).reshape(-1, 4, 4)).sum(); k = np.c_[r[1][0].reshape(-1, 64), r[3][0]] @ L; return g - (f.reshape(-1, 1) * k * np.c_[(eta @ K).reshape(-1, 64) / 2, 0 * y0]).sum()
    y0 = Oy.reshape(-1, 4); lin = (T(1e-4) - T(-1e-4)) / 2e-4; up = (LN @ eta)[:2] @ e[..., :2, :2]; u = np.stack([up[..., 1], -up[..., 0]], -1); ea = np.stack([e[..., 3, 3], e[..., 2, 2]], -1); S = lambda q, r: np.roll(q, -1, r)
    cr = sum(((S(f, r) - f)[..., None] * ((u[..., r][..., None] * ea) * S(xp, r) + S(u[..., r][..., None] * ea, r) * xp)).sum() for r in (0, 1)) / 2; q = quad(T); b = (f * np.linalg.det(e[..., :2, :2]) * xp[..., 0] * xp[..., 1]).sum()
    print(f'probe: линейный член с разностью множителя {lin:.6f}, сумма по рёбрам {cr:.6f}, отношение {lin / cr:.6f}; квадратичный: отношение к -phi vol x2 x3 {-q / b:.6f}')
    for amp in (.1, .01, .001): _, res, sc = maps(amp, amp, 1.); print(f'probe: вещество, размах репера и Phi {amp}: остаток замены: связь {res[:64].max() / sc:.1e}, y {res[64:].max() / sc:.1e}')
    return abs(q / b + 1) < 1e-4
if __name__ == '__main__':
    r = [offshell(), matter(), cross()[0], probe()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
