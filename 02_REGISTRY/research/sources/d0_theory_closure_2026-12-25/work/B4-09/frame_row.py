"""К FRAME_ROW_RU.md. Строка репера на волне с наклоном b при дрожании имён zeta exp(ikx), первый порядок по zeta, второй по b.
Действие нечётной части: S = 8 sum(vol <x,x> - [x, C(E beta)]) (REDUCED_RU). Строку сворачиваем с D zeta' (вариация имён), она не выражается через связь."""
import sys
import numpy as np
from diagonal import response, br, functionals
n = 161; g = np.array([1., -1]); X = np.stack(np.meshgrid(*[np.arange(n) - n // 2] * 2, indexing='ij'), -1); env = np.exp(-(X**2).sum(-1) / 2 / 18.**2)
S = lambda q, r, d: np.roll(q, -d, r); D = lambda q, r: (S(q, r, 1) - S(q, r, -1)) / 2
B2 = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
def C(E, be): return D(E[..., 1] * be[..., None], 0) - D(E[..., 0] * be[..., None], 1)
def quad(E0, b, k, z, zt):
    """Коэффициент при t: sum dS/dE (D zeta')*, zeta' = env zt exp(ikx); поля вещественные через части cos и sin."""
    out = 0; s = np.sin(k); sc = np.linalg.norm(s); Js = np.outer(z, s) / sc
    psi, x1 = response(E0, b, k, Js.astype(complex)); ph = np.exp(1j * (X @ k)); ze = (X @ E0.T)
    def grad(t):
        J = (Js * ph[..., None, None]).real; E = E0 + t * J; be = ze @ b + t * (psi * ph).real; x = b + t * (x1 * ph[..., None]).real; r = 0
        for q, w in ((0, 1.), (1, 1j)):
            zz = env[..., None] * zt * ((ph if q == 0 else 1j * ph).real)[..., None]; dE = np.stack([D(zz, 0), D(zz, 1)], -1); dv = B2(dE[..., 0], E[..., 1]) + B2(E[..., 0], dE[..., 1]); c = C(dE, be)
            up = g * x; r = r + w * (dv * (x * up).sum(-1) - 2 * B2(up, c)).sum()
        return r
    return (grad(1e-3) - grad(-1e-3)) / 2e-3 / env.sum()
def matrix(E0, b, k): return np.array([[quad(E0, b, k, z, zt) for z in np.eye(2)] for zt in np.eye(2)])
def main():
    rg = np.random.default_rng(8); ok = True; q0 = None
    for i in range(3):
        E0 = np.array([[1., .62], [.8, -.35]]) + .12 * rg.normal(size=(2, 2)); b = rg.normal(size=2) if i else np.array([.6, .6]); lam = [1., 1., 3.][i]
        if i == 2: B = np.array([[lam + 1 / lam, lam - 1 / lam], [lam - 1 / lam, lam + 1 / lam]]) / 2; E0 = B @ E0
        for l in ((1, 0), (0, 1)): m = abs(matrix(E0, b, 1.3 * np.array(l))).max(); print(f'ось {l}: строка {m:.0e}'); ok &= m < 1e-9
        for l in ((1, 1), (1, -1)):
            for t in (.5, 1.1, 2 * np.pi / 3, 2.7):
                k = t * np.array(l); M = matrix(E0, b, k); sc = np.sqrt(2) ; Mi = M.imag; X1 = np.array([response(E0, b, k, np.outer(e, np.sin(k)) / np.linalg.norm(np.sin(k)))[1] for e in np.eye(2)]).real; n0 = X1[np.argmax(np.linalg.norm(X1, axis=1))]; n0 = n0 / np.linalg.norm(n0); r = X1 @ n0
                vol = br(E0[:, 0], E0[:, 1]); q = np.trace(Mi) / (r @ r) / (n0 @ (g * n0)) / vol; form = q * (n0 @ (g * n0)) * vol * np.outer(r, r); d = abs(Mi - form).max() / abs(Mi).max(); u = q / np.linalg.norm(np.sin(k)); print(f'ось {l}, k = {t:.3f}: ранг 1 и вид s(z) s(z\'): отклонение {d:.0e}; коэффициент q/|sin k| = {u:.6f}'); ok &= d < 1e-3; q0 = u if q0 is None else q0; ok &= abs(u / q0 - 1) < 1e-2
    return bool(ok)
def shear():
    """Точный сдвиг вдоль диагонали конечного размаха: zeta вдоль E0(1, -1), beta = B.x + delta * среднее f. Вихрь C(E beta) остаётся фоновым."""
    rg = np.random.default_rng(3); E0 = np.array([[1., .62], [.8, -.35]]); b = np.array([.7, -.4]); B = b @ E0; m = 12; f = .7 * rg.normal(size=4 * m + 8); L = X[n // 2 - m:n // 2 + m, n // 2 - m:n // 2 + m]; u = L.sum(-1) + 2 * m + 3
    ph = (f[u + 1] - f[u - 1]) / 2; fa = (f[u + 1] + f[u - 1]) / 2; e = E0 @ np.array([1., -1.]); E = E0 + ph[..., None, None] * np.outer(e, [1., 1.]); be = L @ B + (B[0] - B[1]) * fa
    c = C(E, be)[1:-1, 1:-1]; v = br(E0[:, 0], E0[:, 1]); d = abs(c - v * np.array([-b[1], b[0]])).max(); print(f'shear: размах репера {abs(ph).max():.2f}, отличие вихря от фонового {d:.0e}'); return d < 1e-12
if __name__ == '__main__': r = [main(), shear()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
