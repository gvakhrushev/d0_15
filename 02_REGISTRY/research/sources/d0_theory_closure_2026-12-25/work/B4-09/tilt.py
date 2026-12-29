"""К TILT_RU.md. Плоские имена phi(x) = L(k log|x|) x в 2+1, L поворот со скоростью в плоскости (t, x1).
Метрика отличается от плоской на O(k) всюду, растяжение в центре не ограничено, среднее cosh и его степеней по шару ограничено;
normal: среднее cosh относительно масштаба rho близко к 1 на каждом масштабе."""
import sys
import numpy as np
eta = np.diag([-1., 1, 1]); rg = np.random.default_rng(5)
def dphi(x, k):
    r2 = (x**2).sum(-1); s = k * np.log(r2) / 2; c, h = np.cosh(s), np.sinh(s); J = np.zeros(x.shape + (3,)); J[..., 0, 0] = J[..., 1, 1] = c; J[..., 0, 1] = J[..., 1, 0] = h; J[..., 2, 2] = 1
    v = np.stack([h * x[..., 0] + c * x[..., 1], c * x[..., 0] + h * x[..., 1], 0 * s], -1); return J + v[..., :, None] * (k * x / r2[..., None])[..., None, :]
def ball(n, r): x = rg.normal(size=(n, 3)); return x / np.linalg.norm(x, axis=1)[:, None] * r * rg.random(n)[:, None]**(1 / 3)
def main():
    ok = True; print('k: отличие метрики/k; cosh на расстоянии 1e-12; среднее cosh^4 по шару; среднее cosh относительно масштаба 1, 1e-3, 1e-6, минус 1, делённое на k')
    for k in (.2, .1, .05):
        x = ball(400000, 1.); J = dphi(x, k); g = np.einsum('nai,ab,nbj->nij', J, eta, J); dm = abs(g - eta).max() / k; T = lambda J: J[:, 0, 0] / np.sqrt(-np.einsum('na,ab,nb->n', J[:, :, 0], eta, J[:, :, 0])); far = T(dphi(ball(1000, 1e-12), k)).max(); m4 = np.mean(T(J)**4); out = []
        for r in (1., 1e-3, 1e-6):
            n = dphi(ball(400000, r), k)[:, :, 0]; n /= np.sqrt(-np.einsum('na,ab,nb->n', n, eta, n))[:, None]; m = n.mean(0); out.append((np.sqrt(-m @ eta @ m) - 1) / k)
        print(f'   {k}: {dm:.2f}; {far:.2f}; {m4:.4f}; ' + ' '.join(f'{q:.4f}' for q in out)); ok &= dm < 4 and m4 < 2 and max(out) < .5 and max(out) / min(out) < 1.2
    print('все ожидания выполнены:', bool(ok)); return ok
if __name__ == '__main__': sys.exit(0 if main() else 1)
