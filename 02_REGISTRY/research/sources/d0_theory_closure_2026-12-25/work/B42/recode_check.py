"""К B42. Другие названия шагов, требование (П) из B4-09/RECODE_RU.md. Строки из B14/lat.py, программы третьей ветки не использованы.
Новый узел p есть прежний A p; буква e(A p) A; перенос вдоль нового шага есть произведение прежних по короткому пути (сначала ось 0, потом 1, 2, 3)."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31', 'B41')]; from lat import *
from fold_check import letter, C, Q
def mat(p): A = np.eye(4, dtype=int); A[:3, :3] = p; return A
AS = [np.eye(4, dtype=int)]+[mat(p) for p in ([[1, 1, 0], [0, 1, 0], [0, 0, 1]], [[1, 0, 0], [-1, 1, 0], [0, 0, 1]], [[2, 1, 0], [1, 1, 0], [0, 0, 1]], [[1, 1, 0], [0, 1, 1], [0, 0, 1]], [[1, 0, 1], [1, 1, 0], [0, 1, 1]] if False else [[1, 0, 1], [1, 1, 1], [0, 1, 1]])]
for A in AS: assert abs(round(np.linalg.det(A))) == 1
def cay(R): return 2*np.linalg.solve(np.swapaxes(R+I4, -1, -2), np.swapaxes(R-I4, -1, -2)).swapaxes(-1, -2)
def rot(K): return np.linalg.solve(I4-K/2, I4+K/2)
MIX = False
def back(A, Kfun, x, r, N):
    q = x.astype(float).copy(); R = np.broadcast_to(I4, (N, 4, 4)).copy()
    for a in (3, 2, 1, 0):
        for _ in range(abs(A[a, r])):
            s = np.sign(A[a, r]); u = I4[a]*s; R = R@(rot(Kfun(q+u/2, a)) if s > 0 else np.linalg.inv(rot(Kfun(q+u/2, a)))); q = q+u
    return R
def rows(A, efun, Kfun, c, h, n=7):
    """Наибольшие строки во внутренних узлах, в мере контракта: e, Phi делим на h^2, y и связь на h."""
    G = Torus((n, n, n, 1)); X = G.X-np.array([n//2]*3+[0]); x = (np.asarray(c)+X@A.T); e = efun(x)@A; w = np.zeros((G.N, 4, 6))
    if Kfun is not None:
        for r in range(4):
            q = x.astype(float).copy(); R = np.broadcast_to(I4, (G.N, 4, 4)).copy()
            for a in range(4):
                for _ in range(abs(A[a, r])):
                    s = np.sign(A[a, r]); u = I4[a]*s
                    R = R@(rot(Kfun(q+u/2, a)) if s > 0 else np.linalg.inv(rot(Kfun(q+u/2, a)))); q = q+u
            if MIX and (abs(A).sum(0) > 1).any(): R = np.where((np.random.default_rng(4).random(G.N) < .5)[:, None, None], back(A, Kfun, x, r, G.N), R)
            K = cay(R)
            for p, m in enumerate(GEN): i, j = np.argwhere(m)[0]; w[:, r, p] = K[:, i, j]/m[i, j]
    g = G.grad(e, np.zeros(G.N), np.zeros((G.N, 4)), w); inn = (abs(X[:, :3]).max(1) <= n//2-2); f = lambda v, d: abs(v.reshape(G.N, -1)[inn]).max()/h**d
    return f(g[1], 2), f(g[3], 1), f(g[4], 1), f(g[2], 2)
def fold(j):
    H = 2**j
    def e(x):
        o = np.zeros((len(x), 4, 4))
        for i, q in enumerate(x): o[i, 1:3, :2] = letter(Q(int(q[0]), H), Q(int(q[1]), H)); o[i, 3, 2] = o[i, 0, 3] = 1
        return o
    return e, None, [round(C[0]*H), round(C[1]*H), 0, 0]
def coframe(z, mass=1., src=0.):   # Шварцшильд в изотропных координатах; src портит решение
    r = np.linalg.norm(z[..., :3], axis=-1); q = mass/2/r; N = (1-q)/(1+q)+src*r**2; p = (1+q)**2; o = np.zeros(z.shape[:-1]+(4, 4)); o[..., 0, 3] = N
    for i in range(3): o[..., i+1, i] = p
    return o
def spin(z, **k):   # связь без кручения: d_r e_t - d_t e_r + w_r e_t - w_t e_r = 0
    n = len(z); d = 1e-3; D = np.stack([(8*(coframe(z+d*I4[r], **k)-coframe(z-d*I4[r], **k))-(coframe(z+2*d*I4[r], **k)-coframe(z-2*d*I4[r], **k)))/12/d for r in range(4)], 1); e = coframe(z, **k); M = np.zeros((n, 24, 24)); b = np.zeros((n, 24)); l = 0
    for r, t in PAIRS:
        for p in range(6): M[:, l:l+4, 6*r+p] += np.einsum('ab,nb->na', GEN[p], e[:, :, t]); M[:, l:l+4, 6*t+p] -= np.einsum('ab,nb->na', GEN[p], e[:, :, r])
        b[:, l:l+4] = -(D[:, r, :, t]-D[:, t, :, r]); l += 4
    return np.einsum('nrp,pab->nrab', np.linalg.solve(M, b[..., None])[..., 0].reshape(n, 4, 6), GEN)
def schw(j, **k):
    h = 2.**-j; z0 = np.array([2., 1., 1.5, 0]); return (lambda x: coframe(z0+h*x, **k)), (lambda x, r: h*spin(z0+h*x, **k)[:, r]), [0, 0, 0, 0]
if __name__ == '__main__':
    ok = True; F = lambda v: 'e %.0e y %.0e K %.0e' % tuple(v[:3])
    for nm, f, lv in (('складка', fold, (4, 8)), ('Шварцшильд', schw, (3, 5, 7)), ('испорченный Шварцшильд', lambda j: schw(j, src=.05), (3, 5, 7))):
        t = []
        for j in lv:
            r = [rows(A, *f(j)[:2], f(j)[2], 2.**-j) for A in AS]; t.append(r); print(f'{nm}, шаг 2^-{j}: прежние шаги {F(r[0])}; переименования: '+'; '.join(F(v) for v in r[1:]), flush=True)
        a = np.array(t)
        ok &= (a[:, 0].max() == 0 and a[-1, 1:].max(1).min() > 1) if nm == 'складка' else (a[-1] < a[0]/10+1e-6).all() if nm == 'Шварцшильд' else a[-1, :, 0].min() > .01
    MIX = True; m = [np.array([rows(A, *schw(j)[:2], [0]*4, 2.**-j) for A in AS[1:]]).max(0) for j in (3, 5, 7)]   # порядок осей в каждом месте случайный: прямой или обратный
    print('Шварцшильд, путь свой в каждом месте, шаги 2^-3, 2^-5, 2^-7: '+'; '.join(F(v) for v in m)); ok &= m[2][1] < m[0][1]/8 and m[2][2] < m[0][2]/8 and m[2][0] > m[0][0]/3
    # знак: e = sigma E, волна sigma; строка y пропорциональна s_r (sum C - C_r)
    from margin_check import Full
    E = I4+.2*np.random.default_rng(3).normal(size=(4, 4)); M = Full(E); rng = np.random.default_rng(0); q = []
    for _ in range(5): k = rng.uniform(-3, 3, 4); v = np.linalg.inv(E)@np.zeros(4); y = M(k)[17:21, :16]@E.reshape(-1); f = np.sin(k)*(np.cos(k/2)**2-sum(np.cos(k/2)**2)); z = E.T@y; q.append(z/f)
    q = np.array(q); d = abs(q/q[0, 0]-1).max(); print(f'знак рамки: строка y на волне sigma E против s_r (C_r - sum C): разброс отношения {d:.0e}'); ok &= d < 1e-8
    print('все ожидания выполнены:', bool(ok))
