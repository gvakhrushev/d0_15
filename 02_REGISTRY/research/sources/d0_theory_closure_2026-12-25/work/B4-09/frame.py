"""К FRAME_RU.md. cascade: плоская метрика в именах, близких к исходным, где средний квадрат разностей волны не ограничен;
axes: имена, дрожащие вдоль одной оси сетки, растяжения не копят; witten: алгебра тождества Виттена на случайной кривизне."""
import sys, itertools
import numpy as np
Q = 8
def chi(t):                                       # 1 при |t|<1/2, 0 при |t|>1, гладкая; возвращает chi, chi', chi''
    a = np.clip((np.abs(t) - .5) * 2, 0, 1); s = np.sign(t); return 1 - a**3 * (10 - 15 * a + 6 * a * a), -s * 2 * 30 * a**2 * (1 - a)**2, -4 * 60 * a * (1 - a) * (1 - 2 * a)
def jac(p, m, th, N):                             # X = f_1 o ... o f_N, f: (P,M) -> (P2,M2), P = P2 - W_M(P2,M), M2 = M - W_P(P2,M): площадь сохраняется точно
    P, M = p.copy(), m.copy(); J = np.zeros((len(p), 2, 2)); J[:] = np.eye(2); w = 2 * np.pi
    for n in range(N, 0, -1):
        l = Q**-float(n); f = M / l * w; S, S1, S2 = np.sin(f) / w, np.cos(f), -w * np.sin(f); t0 = P / l; t = t0.copy()
        for _ in range(60): t = t0 + th * t * chi(t)[0] * S1
        c, c1, c2 = chi(t); F, F1, F2 = t * c, c + t * c1, 2 * c1 + t * c2; A = 1 / (1 - th * F1 * S1); B = th * F * S2 * A
        D = np.zeros_like(J); D[:, 0, 0] = A; D[:, 0, 1] = B; D[:, 1, 0] = -th * F2 * S * A; D[:, 1, 1] = 1 - th * F1 * S1 - th * F2 * S * B
        P, M = l * t, M - th * l * F1 * S; J = D @ J
    return J
def dev(J):                                       # отличие du dv от dp dm
    v, u = J[:, 0], J[:, 1]; return np.maximum.reduce([abs(v[:, 0] * u[:, 0]), abs(v[:, 1] * u[:, 1]), abs(v[:, 0] * u[:, 1] + v[:, 1] * u[:, 0] - 1)]).max()
def cascade():
    rg = np.random.default_rng(0); th = .15; m = rg.random(400000); d = []; A = []; q = []
    for N in range(1, 9):
        a = jac(np.zeros_like(m), m, th, N)[:, 0, 0]; A.append(a.mean()); q.append(a.max())
        r = Q**-(rg.random(len(m)) * (N + 1)) * rg.choice([-1, 1], len(m)); d.append(dev(jac(r, m, th, N)))
    print('cascade: N = 1..8, наибольшее отличие метрики от постоянной:', ' '.join('%.3f' % x for x in d)); print('   среднее растяжение на линии (множитель среднего квадрата):', ' '.join('%.4f' % x for x in A)); print('   наибольшее растяжение:', ' '.join('%.2f' % x for x in q))
    g = np.diff(np.log(A)); print('   прирост логарифма на масштаб:', ' '.join('%.4f' % x for x in g)); return max(d) < 6 * th and g.min() > .3 * th**2 and d[-1] < 1.3 * d[2]
def witten():
    s = [np.array(x, complex) for x in ([[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]])]; O = np.zeros((2, 2)); I = np.eye(2)
    g = [np.block([[O, I], [I, O]])] + [np.block([[O, x], [-x, O]]) for x in s]; eta = np.diag([-1., 1, 1, 1]); g = [1j * x for x in g]      # {g,g} = 2 eta
    ok = max(abs(g[a] @ g[b] + g[b] @ g[a] - 2 * eta[a, b] * np.eye(4)).max() for a in range(4) for b in range(4)); rg = np.random.default_rng(3); R = rg.normal(size=(4,) * 4)
    R = R - R.transpose(1, 0, 2, 3); R = R - R.transpose(0, 1, 3, 2); R = R + R.transpose(2, 3, 0, 1); R = R - (R + R.transpose(0, 2, 3, 1) + R.transpose(0, 3, 1, 2)) / 3
    Ric = np.einsum('ac,abcd->bd', eta, R); G = Ric - eta * np.trace(eta @ Ric) / 2; gu = [eta[a, a] * g[a] for a in range(4)]; L = np.zeros((4, 4), complex)
    for i, j in itertools.product((1, 2, 3), repeat=2):
        if i != j: L += .5 * g[i] @ g[j] @ sum(R[i, j, a, b] * gu[a] @ gu[b] for a in range(4) for b in range(4)) / 4
    B = [np.eye(4) * G[0, 0], sum(G[0, i] * g[0] @ g[i] for i in (1, 2, 3))]; X = np.stack([b.ravel() for b in B], 1); c, *_ = np.linalg.lstsq(X, L.ravel(), rcond=None); res = abs(X @ c - L.ravel()).max()
    print(f'witten: член кривизны = {c[0].real:.3f}*G00 {c[1].real:+.3f}*G0i g0 gi, остаток {res:.0e}, алгебра {ok:.0e}'); return res < 1e-10 and abs(abs(c[0]) - .5) < 1e-9 and abs(abs(c[1]) - .5) < 1e-9
def axes():
    rg = np.random.default_rng(5); w = 0
    for N in (2, 5, 8):                          # q = постоянная + sym(xi l) f(l.x), световая линия в направлении n: интеграл поперечной производной
        l = np.array([1., .6]); t = np.linspace(0, 1, 2**15 + 1); am = rg.normal(size=N) / N**.5; f = lambda z: sum(am[i] * np.sin(2 * np.pi * 3**i * z + i) for i in range(N)); df = lambda z: sum(am[i] * 2 * np.pi * 3**i * np.cos(2 * np.pi * 3**i * z + i) for i in range(N))
        y = l[0] * df(l[1] * t); I = np.sum((y[1:] + y[:-1]) / 2) * (t[1] - t[0]); e = l[0] / l[1] * (f(l[1]) - f(0.)); w = max(w, abs(I - e)); print(f'axes: N = {N}: интеграл вдоль линии {I:.4f}, через концы {e:.4f}')
    return w < 2e-2
if __name__ == '__main__':
    r = [cascade(), axes(), witten()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
