"""К B54. Запись, у которой e и Phi зависят только от чётности номеров места, K = y = 0.
Счёт взят с настоящих петель (лемма 1 из docs/03, h = 1). Строки = производные по всем буквам места 0 (e, Phi, K, hy одной мерки),
в обычных шагах и после обратимых замен шагов. Отдельно по четвертям петли (s, u)."""
import itertools, numpy as np
eta = np.diag([1., -1, -1, -1]); I4 = np.eye(4)
G = [np.outer(I4[i], I4[j])@eta-np.outer(I4[j], I4[i])@eta for i in range(4) for j in range(i)]
def record(rng):
    cl = list(itertools.product((0, 1), repeat=4))
    e = {c: I4+.25*rng.normal(size=(4, 4))*.6 for c in cl}; f = {c: .3*rng.normal() for c in cl}
    return lambda x: (e[tuple(int(v) % 2 for v in x)], f[tuple(int(v) % 2 for v in x)])
def smooth(h):
    q = np.random.default_rng(5).normal(size=(4, 4, 4)); q += q.transpose(0, 2, 1)
    return lambda x: (I4+.15*h*np.einsum('mrs,s->mr', q, np.asarray(x, float)), 0.)
def letters(rec, A):
    """буквы в новых шагах: место p есть Ap, e' = eA; переносы единичные"""
    cache = {}
    def at(p, z):
        p = tuple(p)
        if p not in cache: E, f = rec(A@np.array(p)); cache[p] = (E@A, f)
        E, f = cache[p]
        if p == (0, 0, 0, 0): E = E+z[:16].reshape(4, 4); f = f+z[16]
        return E, f
    return at
def rot(p, r, s, z):
    """перенос от p на шаг s r; K живёт на ребре, у нас меняются рёбра (0, +r)"""
    lo = p if s == 1 else tuple(np.array(p)-I4[r].astype(int))
    if lo != (0, 0, 0, 0): return None
    K = sum(z[17+6*r+k]*g for k, g in enumerate(G)); return np.linalg.inv(I4-s*K/2)@(I4+s*K/2)
def quarter_counts(at, z):
    out = {}
    B = [tuple(v) for v in itertools.product((-1, 0, 1), repeat=4) if sum(map(abs, v)) <= 2]
    for s, u in itertools.product((1, -1), repeat=2):
        tot = 0
        for x in B:
            E, f = at(x, z); b = np.linalg.inv(E); Y = z[41:45] if x == (0, 0, 0, 0) else None; de = np.linalg.det(E)
            for r in range(4):
                for t in range(4):
                    if r == t: continue
                    er, et = I4[r].astype(int)*s, I4[t].astype(int)*u; xi, xj = tuple(np.array(x)+er), tuple(np.array(x)+et); w = tuple(np.array(xi)+et)
                    th = lambda p: (lambda q: np.exp(q[1])*q[0])(at(p, z))
                    m = lambda M, v: v if M is None else M@v
                    R1, R2, R3, R4 = rot(x, r, s, z), rot(xi, t, u, z), rot(x, t, u, z), rot(xj, r, s, z)
                    if Y is None and all(R is None for R in (R1, R2, R3, R4)): continue
                    Rw = m(R1, m(R2, I4)); Rv = m(R3, m(R4, I4)); Q = Rw@np.linalg.inv(Rv); L = (Q-I4)@eta
                    if Y is not None:
                        t0, ti, tj, tz = th(x), th(xi), th(xj), th(w)
                        Dw = s/2*(t0[:, r]+m(R1, ti[:, r]))+u/2*(m(R1, ti[:, t])+Rw@tz[:, t])
                        Dv = u/2*(t0[:, t]+m(R3, tj[:, t]))+s/2*(m(R3, tj[:, r])+Rv@tz[:, r])
                        L = L+np.outer(np.exp(-f)*(Dw-Q@Dv), Y)
                    c = b@L@b.T; tot = tot+s*u*de*(c[r, t]-c[t, r])
        out[s, u] = tot/32
    return out
def rows(rec, A):
    at = letters(rec, A); T = np.zeros((4, 45)); eps = 1e-30
    for k in range(45):
        z = np.zeros(45, complex); z[k] = 1j*eps
        T[:, k] = [v.imag/eps for v in quarter_counts(at, z).values()]
    return abs(T.sum(0)).max(), abs(T).max()
if __name__ == '__main__':
    rng = np.random.default_rng(2); bases = [np.eye(4, dtype=int)]
    for _ in range(3):
        A = np.eye(4, dtype=int)
        for _ in range(4): i, j = rng.choice(4, 2, replace=False); A[:, i] += rng.choice((-1, 1))*A[:, j]
        bases.append(A)
    rec = record(rng); a = np.array([rows(rec, A) for A in bases])
    print('чётная запись: наибольшая строка общего счёта %.0e, счёта по четвертям, наименьшая из четырёх наборов шагов %.2f' % (a[:, 0].max(), a[:, 1].min()))
    ok = a[:, 0].max() < 1e-12 and a[:, 1].min() > .02
    for h in (.1, .05, .025):
        s = np.array([rows(smooth(h), A) for A in bases[:2]]).max(0); print(f'плоская гладкая, h = {h}: общий {s[0]:.1e}, по четвертям {s[1]:.1e}, по четвертям / h^2 = {s[1]/h**2:.2f}')
    # хранение: деление на нечётное m не меняет чётности места, на чётное меняет
    P = [np.array(p) for p in itertools.product(range(3), repeat=4)]
    for m in (2, 3, 4, 5, 6, 7, 9):
        d = max(abs(rec(m*p)[0]-rec(p)[0]).max() for p in P); print(f'm = {m}: старая буква против новой на том же месте {d:.2f}'); ok &= (d == 0) == (m % 2 == 1)
    print('все ожидания выполнены:', bool(ok))
