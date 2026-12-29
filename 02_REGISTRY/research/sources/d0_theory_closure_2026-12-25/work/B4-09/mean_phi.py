"""К TO_EQUATIONS_RU.md. Среднее Phi двух мерок несёт волна имён, один уровень её не видит. Строки точны на всех L + 1 уровнях, старые e, Phi и поворот ребра сохранены.
rho_L(k) = наибольшее |Phi(k)| при sum |Phi(p)|^2 <= 1 по частотам последнего уровня, |p| >= 1/2 (более длинные части не ограничены ничем). Нужно rho < 1. Запуск: mean_phi.py FILE (файл из chain_gain.py make)."""
import sys, time
import numpy as np
from chain_gain import mat, NN
np.seterr(all='ignore'); T = lambda A: A.conj().swapaxes(-1, -2)
def ker(k, C): return T(np.linalg.svd(mat(k, C))[2])[:, :, -9:]
def inv(Q, f): w, V = np.linalg.eigh((Q + T(Q)) / 2); return (V / np.maximum(w, f)[:, None]) @ T(V)
def form(k, C, L, eta):
    N = ker(k, C)
    if L == 0: f = N[:, 16] * (np.linalg.norm((k + np.pi) % (2 * np.pi) - np.pi, axis=1) >= .5)[:, None]; return N, f[:, :, None].conj() * f[:, None] + eta * np.eye(9)
    p = (k[:, None] / 2 + np.pi * NN).reshape(-1, 3); Np, Q = form(p, C, L - 1, eta); P = Np @ inv(Q, 1e-13) @ T(Np); R = np.ones((len(p), 41)); R[:, 17:35] = np.repeat(2 * np.cos(p / 2) * (-1.)**np.tile(NN, (len(k), 1)), 6, 1); R[:, 35:] = 2
    S = (R[:, :, None] * P[:, :41, :41] * R[:, None]).reshape(len(k), 8, 41, 41).sum(1); w, V = np.linalg.eigh(S); A = T(V) @ N[:, :41]; return N, T(A) @ (A / np.maximum(w, 1e-9)[:, :, None])
def rho(k, C, L, eta=1e-5): N, Q = form(k, C, L, eta); f = N[:, 16]; return np.sqrt(np.einsum('ni,nij,nj->n', f, inv(Q, 1e-12), f.conj()).real)
if __name__ == '__main__':
    C = np.load(sys.argv[1])['C']; rg = np.random.default_rng(3); t0 = time.time(); k = rg.uniform(-np.pi, np.pi, (160, 3)); k = k[np.linalg.norm(k, axis=1) > .5]; ax = k[:40].copy(); ax[:, 1:] *= .02; ax = ax[abs(ax[:, 0]) > .5]; pl = k[:40].copy(); pl[:, 2] *= .02; dg = k[:40].copy(); dg[:, 1] = dg[:, 0] + .02
    for name, q in {'любые': k, 'около оси': ax, 'около плоскости': pl, 'около k0 = k1': dg}.items():
        for L in (1, 2, 3):
            if L == 3: q = q[:25]
            r = rho(q, C, L); print(f'{name}, уровней дальше {L}: медиана {np.median(r):.3f}, наибольшее {r.max():.3f} при k = {np.round(q[r.argmax()], 2)}', f'[{time.time() - t0:.0f} с]', flush=True)
