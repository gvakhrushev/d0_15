"""К SHORT_WEIGHT_RU.md. Волны (Phi, связь, y) при постоянном косом репере, поля от трёх координат, строки сняты с петель rows.py. Связь и y исключены, остаётся одна функция S(k) для Phi.
cone: S = P2 + P4 + P6 + ... при малых k; на световом конусе P2 = 0, знак P4 вдоль конуса; chain: по (П) волна k уровня j есть волны (k + 2 pi n) / 2 уровня j + 1;
наименьшее по волнам значение max_i |S(k / 2^i)| / |k / 2^i| при |k| = d."""
import sys
import numpy as np
from rows import site_rows
from two_scales import Wave, unpack
from review_b9 import ETA, PR
np.seterr(all='ignore'); I = range(16, 45); m = np.arange(-2, 3)
def rowsM(E, k, d=1e-5):
    M = np.zeros((29, 29), complex); x = np.zeros((1, 4))
    for j in I:
        v = np.zeros(45); v[j] = 1; o = []
        for ph in (1, -1j): r = [site_rows(Wave(E, k, *unpack(ph * v), t), x, 1., ETA) for t in (d, -d)]; _, gK, gP, gy = [(a - b) / (2 * d) for a, b in zip(*r)]; o.append(np.r_[gP[0], [gK[0, 0, r_][a, b] for r_ in range(4) for a, b in PR], gy[0, 0]])
        M[:, j - 16] = o[0] + 1j * o[1]
    return M
def coeff(E): t = 4 * np.pi * np.arange(5) / 5; T = np.exp(-.5j * m[:, None] * t[None]) / 5; Q = np.array([[[rowsM(E, np.array([a, b, c, 0.])) for c in t] for b in t] for a in t]); return np.einsum('ia,jb,kc,abcxy->ijkxy', T, T, T, Q, optimize=True)
def S(k, C):
    p = [np.exp(.5j * m[None] * k[:, [r]]) for r in range(3)]; M = np.einsum('ni,nj,nk,ijkxy->nxy', *p, C, optimize=True); return M[:, 0, 0] - np.einsum('ni,ni->n', M[:, 0, 1:], np.linalg.solve(M[:, 1:, 1:], M[:, 1:, :1])[..., 0])
def metric(E, seed):
    C = coeff(E); gi = np.linalg.inv(E.T @ ETA @ E)[:3, :3]; k = np.random.default_rng(1).uniform(-2.5, 2.5, (200, 3)); v = S(k, C); im = abs(v.imag).max() / abs(v).max(); c = (S(.05 * k, C).real / np.einsum('ni,ij,nj->n', .05 * k, gi, .05 * k)); ok = im < 1e-6
    th = 2 * np.pi * np.arange(720) / 720; n = np.stack([np.cos(th), np.sin(th)], 1); a = gi[0, 0]; b = n @ gi[0, 1:]; q = np.einsum('ni,ij,nj->n', n, gi[1:, 1:], n); K = np.concatenate([np.c_[(-b + s * np.sqrt(b * b - a * q)) / a, n] for s in (1, -1)]); K /= np.linalg.norm(K, axis=1)[:, None]
    f = lambda t: S(t * K, C).real; P4 = (f(.1) / 1e-4 * 4 - f(.2) / 16e-4) / 3; print(f'метрика {seed}: мнимая часть S {im:.0e}, S / g(k, k) при малых k от {np.quantile(c, .1):.3f} до {np.quantile(c, .9):.3f}; P4 на конусе от {P4.min():.4f} до {P4.max():.4f}, перемен знака {int((np.sign(P4[:720]) != np.sign(np.roll(P4[:720], 1))).sum())}')
    out = []; base = np.repeat(K, 9, 0)
    for d in (2., 1., .5, .25):
        F = lambda z: np.where((np.linalg.norm(z, axis=1) >= d) & (np.linalg.norm(z, axis=1) < 1.5 * d), np.max([abs(S(z / 2**i, C)) / np.linalg.norm(z / 2**i, axis=1) for i in range(5)], 0), 9e9)
        w = np.random.default_rng(2); z = base * d * (1.02 + .1 * w.random((len(base), 1))) + d**3 * .1 * w.normal(size=base.shape); v = F(z); j = np.argsort(v)[:400]; z, v = z[j], v[j]; st = .05 * min(d, d**3)
        for _ in range(90): y = z + st * w.normal(size=z.shape); u = F(y); g = u < v; z[g] = y[g]; v[g] = u[g]; st *= .94
        out.append(v.min())
    r = np.log2(np.array(out[:-1]) / out[1:]); print('   запас цепи при |k| = 2, 1, 1/2, 1/4:', ' '.join(f'{q:.1e}' for q in out), '; показатели', np.round(r, 2)); return ok, P4, out
if __name__ == '__main__':
    ok = True
    for seed in (8, 3):
        E = np.eye(4); E[:3, :3] += .15 * np.random.default_rng(seed).normal(size=(3, 3)); a, P4, o = metric(E, seed); ok &= a and min(o) > 0
    print('все ожидания выполнены:', bool(ok)); sys.exit(0 if ok else 1)
