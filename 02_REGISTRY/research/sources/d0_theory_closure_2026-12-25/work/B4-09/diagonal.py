"""К DIAGONAL_RU.md. response: первый порядок по дрожанию имён J на фоне волны с наклоном b, строки из явного действия (REDUCED_RU);
chain: старые места хранят репер, beta и x; допустимое направление дрожания и множитель от уровня к уровню; norm: произведение множителей в замкнутом виде."""
import sys
import numpy as np
rg = np.random.default_rng(5); br = lambda a, b: a[0] * b[1] - a[1] * b[0]
def response(E, b, k, J):
    """J[a, r]: дрожание репера exp(ikx); имена zeta = J_r/(i s_r). Возвращает (psi, x1): добавка к beta и к связи x (верхний значок рамки, фон x = b)."""
    s, c = np.sin(k), np.cos(k); vol = br(E[:, 0], E[:, 1]); B = b @ E; M = np.column_stack([(E[:, 1] * (e @ E)[0] - E[:, 0] * (e @ E)[1]) / vol for e in np.eye(2)])
    dv = br(J[:, 0], E[:, 1]) + br(E[:, 0], J[:, 1]); C = J[:, 1] * c[0] * B[0] - J[:, 0] * c[1] * B[1]; Cpsi = 1j * (E[:, 1] * s[0] - E[:, 0] * s[1]); Mi = np.linalg.inv(M); g = np.array([1, -1])   # x с верхним значком: g * ковектор
    x0, xp = Mi @ (C / vol - M @ b * dv / vol), Mi @ (Cpsi / vol); up = lambda x: g * x
    div = lambda x: s[0] * br(up(x), E[:, 1]) - s[1] * br(up(x), E[:, 0])
    psi = -div(x0) / div(xp); return psi, x0 + psi * xp
def test_response():
    ok = True
    for l in ((1, 0), (0, 1), (1, 1), (1, -1)):
        E = np.array([[1., .62], [.8, -.35]]) + .1 * rg.normal(size=(2, 2)); b = rg.normal(size=2); z = rg.normal(size=2); R, D = [], []
        for t in (.3, .9, 1.7, 2.6):
            k = t * np.array(l); J = np.outer(z, np.sin(k)) / np.sin(t); psi, x = response(E, b, k, J); R.append(x / (1 - np.cos(t))); D.append((psi - b @ z / (1j * np.sin(t))) * 1j * np.sin(t) / (1 - np.cos(t)))
        R, D = np.array(R), np.array(D); a = abs(R - R[0]).max(), abs(D - D[0]).max(); print(f'response, ось {l}: x/(1 - cos k): {np.round(R[0].real, 6)}, разброс по k {a[0]:.0e}; добавка к beta/(1 - cos k): {D[0].real:.6f}, разброс {a[1]:.0e}; фон b = {np.round(b, 3)}'); ok &= max(a) < 1e-10 and (0 in l) == (abs(R).max() < 1e-12)
    return ok
def functionals(E, b, l):
    """alpha = b.zeta; mu, rho: добавки к beta и x, делённые на 1 - cos k; zeta -> число."""
    t = .7; P = [response(E, b, t * l, np.outer(e, l)) for e in np.eye(2)]; mu = np.array([((p - b @ e / (1j * np.sin(t))) * 1j * np.sin(t) / (1 - np.cos(t))).real for (p, x), e in zip(P, np.eye(2))])
    X = np.array([x.real / (1 - np.cos(t)) for p, x in P]); n = X[np.argmax(np.linalg.norm(X, axis=1))]; n = n / np.linalg.norm(n); return b, mu, X @ n
def chain():
    """Дано J(kappa) = zeta l на диагонали, ищем J на p = kappa/2 и kappa/2 + pi. Уравнения: репер (2), beta (1), x (2, одно направление)."""
    ok = True
    for l in (np.array([1, 1]), np.array([1, -1])):
        E = np.array([[1., .62], [.8, -.35]]) + .1 * rg.normal(size=(2, 2)); b = rg.normal(size=2); al, mu, rho = functionals(E, b, l); u = 2 * al + 3 * mu; zs = np.array([u[1], -u[0]]); zs = zs / np.linalg.norm(zs); f = lambda t, z: response(E, b, t * l, np.outer(z, l))
        print(f'chain, ось {tuple(l)}: alpha + mu пропорционально rho: определитель {br(al + mu, rho):.0e}'); ok &= abs(br(al + mu, rho)) < 1e-12
        for K in (.4, 1.1, 2.0, 2.9):
            A = np.zeros((5, 4), complex); c = np.cos(K / 2)
            for i, t in enumerate((K / 2, K / 2 + np.pi)):
                for q in range(2): e = np.eye(2)[q]; p, x = f(t, e); A[:, 2 * i + q] = [e[0], e[1], p / 2, x[0], x[1]]
            sol = lambda z: np.array([z[0], z[1], f(K, z)[0], *f(K, z)[1]]); res = lambda z: np.linalg.norm(A @ np.linalg.lstsq(A, sol(z), rcond=1e-10)[0] - sol(z)); m = (1 + c) * (2 * c - 1) / (2 * c), (1 - c) * (1 + 2 * c) / (2 * c); y = np.r_[m[0] * zs, m[1] * zs]; bad = res(np.array([-zs[1], zs[0]]))
            print(f'   kappa = {K}: невязка на допустимом направлении {res(zs):.0e}, на поперечном {bad:.2f}; решение с множителями {m[0]:.4f}, {m[1]:.4f}: невязка {np.linalg.norm(A @ y - sol(zs)):.0e}; ранг {np.linalg.matrix_rank(A, 1e-9)}'); ok &= res(zs) < 1e-10 and np.linalg.norm(A @ y - sol(zs)) < 1e-10 and bad > 1e-3
    return ok
def norm():
    m = lambda p: (1 + np.cos(p)) * (2 * np.cos(p) - 1) / (2 * np.cos(p)); p = .3; P = 1; ok = True
    for n in range(1, 9): P = P * m(2.**(n - 1) * p); F = np.tan(2.**(n - 1) * p) / (2.**n * np.tan(p / 2)) * (1 + 2 * np.cos(2.**n * p)) / (1 + 2 * np.cos(p)); ok &= abs(P - F) < 1e-9 * max(1, abs(P))
    print('norm: произведение множителей по уровням совпадает с замкнутой формулой:', ok, '; множитель при p = 2 pi/3:', round(m(2 * np.pi / 3), 12)); return ok
if __name__ == '__main__': r = [test_response(), chain(), norm()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
