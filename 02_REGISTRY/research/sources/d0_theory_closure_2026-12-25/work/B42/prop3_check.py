"""К B42. Предложение 3 из B4-09/LARGE_STEP_RU.md: каждое равенство счётом, большие повороты. Строки из B14/lat.py."""
from loop_check import *
inv = np.linalg.inv; O4 = np.eye(4, dtype=int)
class Net:
    def __init__(s, seed, sz): s.g = np.random.default_rng(seed); s.sz = sz; s.U = {}
    def link(s, q, a):
        k = (tuple(int(v) for v in q), a)
        if k not in s.U: s.U[k] = rot(np.einsum('p,pab->ab', s.sz*s.g.normal(size=6), GEN))
        return s.U[k]
    def path(s, q, st):
        R = I4; q = np.array(q)
        for a in st: R = R@s.link(q, a); q = q+O4[a]
        return R
def pairS(E, P, Ut, Pp, U, Ew, Et):
    H = P@Ut@inv(Pp)@inv(U); A = Ew+P@Ew+P@Et+P@Ut@Et; B = Et+U@Et+U@Ew+U@Pp@Ew; return A+inv(H)@A-B-H@B
if __name__ == '__main__':
    ok = True; rng = np.random.default_rng(7)
    # 1. вклад пары петель и шаг 2: меняем одно ребро P' в решётке с шагами (t, w, v2, v3), сравниваем строку счёта с S
    m1 = 0; sgn = set()
    for sd in range(3):
        N = Net(sd, .5); E = I4+.2*rng.normal(size=(4, 4)); st_t = [0]; w0 = [0, 1]; st_w = w0+st_t; A = np.array([[1, 2, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]); G = Torus((5,)*4); X = G.X-2; w = np.zeros((G.N, 4, 6)); e = np.broadcast_to(E@A, (G.N, 4, 4)).copy()
        for i, x in enumerate(X):
            q = A@x
            for a in range(4): w[i, a] = coef(N.path(q, [0, 0, 1]) if a == 1 else N.link(q, a))
        i0 = np.where(~X.any(1))[0][0]; ip = np.where((X == [1, 0, 0, 0]).all(1))[0][0]; x0 = np.zeros(4, int); p = O4[0]; Et, Ew = (E@A)[:, 0], (E@A)[:, 1]; r, s = [], []
        for st in ([0, 0, 1], [1, 0, 0]):
            w[ip, 1] = coef(N.path(p, st)); r.append(G.grad(e, np.zeros(G.N), np.zeros((G.N, 4)), w)[3][i0]); s.append(pairS(E, N.path(x0, [0, 0, 1]), N.link(2*O4[0]+O4[1], 0), N.path(p, st), N.link(x0, 0), Ew, Et))
        d = (r[1]-r[0])*32/abs(np.linalg.det(E)); D = s[1]-s[0]; b = inv(E@A); pr = b[1]*(b[0]@D)-b[0]*(b[1]@D); c = d@pr/(pr@pr); sgn.add(round(c, 6)); m1 = max(m1, abs(d-c*pr).max()/abs(d).max())
    print(f'шаги 1-2: разность строки y против b^w b^t(dS) - b^t b^w(dS): расхождение {m1:.0e}, множитель {sorted(sgn)}'); ok &= m1 < 1e-8 and len(sgn) == 1
    # 2. шаг 3: сумма двух опор, все дальние переносы случайные
    m2 = 0; mm = 0
    for sd in range(8):
        N = Net(100+sd, .5); E = I4+.2*rng.normal(size=(4, 4)); t = [[0], [1], [2], [3], [0, 1], [2, 0], [0], [1]][sd]; tail = [[], [2], [3], [0], [1, 2], [0], [0, 3], [1]][sd]; x0 = np.zeros(4, int); p = sum(O4[a] for a in t); U = N.path(x0, t); out = []; Et = sum(E[:, a] for a in t); Ew0 = E[:, 0]+E[:, 1]+sum((E[:, a] for a in tail), np.zeros(4)); Ew = Ew0+Et
        for h, h2 in (([0, 1], [1, 0]), ([1, 0], [0, 1])):
            P = N.path(x0, t+h+tail); q = x0+sum(O4[a] for a in t+h+tail); Ut = N.path(q, t); f = lambda z: pairS(E, P, Ut, N.path(p, z+tail+t), U, Ew, Et); out.append(f(h2)-f(h))
        F = N.path(p, [0, 1])@inv(N.path(p, [1, 0])); rhs = U@(F+inv(F)-2*I4)@(inv(U)@Ew0*0+inv(U)@Et*0+(inv(U)@Ew0-Ew0-2*Et)); s = out[0]+out[1]; k = s@rhs/(rhs@rhs); m2 = max(m2, abs(s-k*rhs).max()/abs(out[0]).max()); mm = max(mm, abs(abs(k)-1)); last = (F, U, k)
    print(f'шаг 3: сумма двух опор против U(F+1/F-2)(U^-1 E_w0 - E_w0 - 2 E_t): расхождение {m2:.0e}, множитель {k:.6f}'); ok &= m2 < 1e-8 and mm < 1e-8
    F = last[0]; print(f'F+1/F-2 = F^-1 (F-1)^2: {abs(F+inv(F)-2*I4-inv(F)@(F-I4)@(F-I4)).max():.0e}')
    # 3. шаг 4: замены (t, w), наборы разностей и дополнение до базиса
    from math import gcd
    for t in range(4):
        L = []
        for add in itertools.product(range(3), repeat=4):
            w0 = np.array(add)+[1, 1, 0, 0]; w = w0+O4[t]; g = np.gcd.reduce([abs(w[i]) for i in range(4) if i != t]); L += [w0] if g == 1 and w.max() <= 3 else []
        L = np.array(L); r = np.linalg.matrix_rank(L-L[0]); ok &= r == 4; print(f't = ось {t}: годных w0 {len(L)}, ранг разностей {r}')
    g = np.gcd.reduce; print('w0 из текста при t = a:', [[int(v) for v in x] for x in ([1, 1, 0, 0], [1, 1, 1, 0], [1, 1, 0, 1], [2, 1, 0, 0], [1, 2, 1, 0])], 'НОД без t', [int(g(x[1:])) for x in ([1, 1, 0, 0], [1, 1, 1, 0], [1, 1, 0, 1], [2, 1, 0, 0], [1, 2, 1, 0])])
    # 4. шаг 6: кососимметричные N с N^2 = 0 при одном времени и пример при двух
    n = np.array([1., 1, 0, 0]); l = np.array([0, 0, 1., 0]); N1 = (np.outer(n, l)-np.outer(l, n))@ETA; E2 = np.diag([1., 1, -1, -1]); a, b_ = np.array([1., 0, 1, 0]), np.array([0, 1., 0, 1]); N2 = (np.outer(a, b_)-np.outer(b_, a))@E2
    print('шаг 6: одно время, световой бивектор: |N^2| =', abs(N1@N1).max(), 'и |N^3| =', abs(N1@N1@N1).max(), '; два времени: |N| =', abs(N2).max(), ', |N^2| =', abs(N2@N2).max()); ok &= abs(N1@N1).max() > 0 and abs(N2@N2).max() == 0
    print('все ожидания выполнены:', bool(ok))
