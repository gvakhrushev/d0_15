"""К THREE_TIME_RU.md. Поля от x0, x1, x2, длина четвёртого направления f, имена для репера fE, phi = f^-2.
V_a = sum_r D_r(cof(E)^r_a phi): вихрь, который видит связь. action: точное равенство с кубическим остатком; axes: для осевых имён погрешности нет;
linear: формула первого порядка; ranks: сколько дрожаний запрещает строка репера."""
import sys
import numpy as np
rg = np.random.default_rng(12); S = lambda q, r, d: np.roll(q, -d, r); D = lambda q, r: (S(q, r, 1) - S(q, r, -1)) / 2; eta = np.array([-1., 1, 1])
cof = lambda E: np.stack([np.cross(E[..., 1], E[..., 2]), np.cross(E[..., 2], E[..., 0]), np.cross(E[..., 0], E[..., 1])], -1)     # E[..., a, r]; cof[..., a, r]
det = lambda E: (E[..., 0] * np.cross(E[..., 1], E[..., 2])).sum(-1)
grad = lambda z: np.stack([D(z, r) for r in range(3)], -1); V = lambda E, ph: sum(D(cof(E)[..., r] * ph[..., None], r) for r in range(3))
E0 = np.array([[1., .2, -.1], [.15, 1.1, .3], [-.2, .1, .9]]); b = np.array([.5, -.3, .9]); B = b @ E0
BS = {'пространственный': b, 'временной': np.array([1.1, .3, -.4]), 'световой': np.array([.5, -.3, .4])}
def action():
    ok = True; n = 13; X = np.stack(np.meshgrid(*[np.arange(n) - n // 2] * 3, indexing='ij'), -1); m = np.zeros((n,) * 3); m[3:-3, 3:-3, 3:-3] = 1; I = (slice(1, -1),) * 3; v0 = np.linalg.det(E0)
    for t in (.05, .2):
        z = t * rg.normal(size=(n, n, n, 3)) * m[..., None]; J = grad(z); E = E0 + J; ph = X @ B + t * rg.normal(size=(n,) * 3) * m; v = det(E)[I]; W = V(E, ph)[I]; s = W / v[..., None] - b
        full = (W**2 @ eta / v).sum(); sq = (v * (s**2 @ eta)).sum(); c3 = det(J).sum(); bb = b**2 @ eta; d = full - bb * v0 * v.size - sq; print(f'action: размах {t}: остаток {d:.3e}, минус |b|^2 на сумму det(D zeta) {-bb * c3:.3e}, разность {abs(d + bb * c3):.0e}'); ok &= abs(d + bb * c3) < 1e-9 and abs(bb * c3) > 1e-6
    return ok
def axes():
    n = 10; z = sum(rg.normal(size=tuple(n if q == r else 1 for q in range(3)) + (3,)) for r in range(3)); E = grad(z); ph = rg.normal(size=(n,) * 3); e = abs(V(E, ph) - sum(cof(E)[..., r] * D(ph, r)[..., None] for r in range(3))).max(); print(f'axes: погрешность {e:.0e}'); return e < 1e-12
c0 = cof(E0)
def s1(k, z, B=B):
    """Первый порядок: s = -sum (1 - cos k_r) B_r dcof^r, ψ исключено проекцией поперёк k."""
    J = np.outer(z, np.sin(k)); dc = (cof(E0 + 1e-6 * J) - cof(E0 - 1e-6 * J)) / 2e-6; return -(dc * ((1 - np.cos(k)) * B)).sum(1)
def linear():
    n = 24; k = 2 * np.pi / n * np.array([5, 3, 8]); X = np.stack(np.meshgrid(*[np.arange(n)] * 3, indexing='ij'), -1); z = rg.normal(size=3); ph = np.exp(1j * (X @ k)); t = 1e-5; out = []
    for w in (1, -1):
        ze = w * t * z * np.sin(X @ k)[..., None]; E = E0 + grad(ze); f = X @ B + ze @ b; out.append(V(E, f) - det(E)[..., None] * b)
    c = (3 + np.arange(n - 6),); I = (slice(3, -3),) * 3; got = ((out[0] - out[1]) / (2 * t))[I]; want = (np.cos(X @ k)[..., None] * s1(k, z))[I]; e = abs(got - want).max(); print(f'linear: отличие от формулы {e:.0e} при размере {abs(want).max():.2f}'); return e < 1e-6
def ranks():
    ok = True
    for bn, bb in BS.items():
        for nm, ks in (('ось', [(1, 0, 0), (0, 1, 0), (0, 0, 1)]), ('диагональ плоскости', [(1, 1, 0), (1, -1, 0), (1, 0, 1), (0, 1, 1), (0, 1, -1)]), ('диагональ куба', [(1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)]), ('общая', [(1, .6, -.35), (.4, 1, .75), (.3, -.6, 1.2)])):
            res = []
            for l in ks:
                for t in (.9, 2.):
                    k = t * np.array(l, float); q = c0 @ np.sin(k); P = np.eye(3) - np.outer(q, q * eta) / (q**2 @ eta); A = P @ np.stack([s1(k, e, bb @ E0) for e in np.eye(3)], 1); M = A.T @ np.diag(eta) @ A; sv = np.linalg.svd(A, compute_uv=False); sm = np.linalg.svd(M, compute_uv=False); res.append((int((sv > 1e-6).sum()), int((sm > 1e-9).sum()), round(float(sv[1]), 4), round(float(sm[0] / max(sv[0], 1e-9)**2), 3)))
            print(f'ranks: b {bn}, {nm}: (ранг поправки, ранг строки репера) {sorted(set(x[:2] for x in res))}; наименьшая доля строки {min(x[3] for x in res)}'); ok &= all(x[0] == x[1] for x in res)
    return ok
if __name__ == '__main__': r = [action(), axes(), linear(), ranks()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
