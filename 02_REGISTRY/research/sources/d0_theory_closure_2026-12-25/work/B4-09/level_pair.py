"""К LEVEL_PAIR_RU.md. lift: пара спиноров переносится с уровня на уровень, перенос на старых рёбрах сохраняется точно. Запас цепи считает chain_gain.py."""
import sys
import numpy as np
np.seterr(all='ignore')
def rot(t, b):                                                          # поворот на t, потом растяжение exp(b)
    c, s = np.cos(t), np.sin(t); return np.stack([np.stack([c * np.exp(b), -s * np.exp(b)], -1), np.stack([s * np.exp(-b), c * np.exp(-b)], -1)], -2)
def field(x, y, th, ph): return sum(2.**(-th * n) * np.cos(2**n * (.7 * x + 1.1 * y) + ph * n) for n in range(14))
def frames(n, th):
    q = np.arange(2**n + 1) / 2**n; x, y = np.meshgrid(q, q, indexing='ij'); g = rot(.5 * field(x, y, th, 1.), .5 * field(y, -x, th, 2.)); return x, y, g
def edges(n, th, B):
    x, y, g = frames(n, th); h = 2.**-n; gi = np.linalg.inv(g); a = B * x[:, :-1] * h; P = np.zeros(a.shape + (2, 2)); P[..., 0, 0] = np.exp(a); P[..., 1, 1] = np.exp(-a)   # связь B x dy, кривизна B
    return gi[:-1] @ g[1:], gi[:, :-1] @ P @ g[:, 1:]
def lift():
    ok = True
    for th in (.6, .3):
        n0 = 3; rows = []; Psi = np.broadcast_to(np.eye(2), (2**n0 + 1,) * 2 + (2, 2)).copy()
        for n in range(n0, 10):
            X, Y = edges(n, th, 1.5); h = 2.**-n
            if n > n0:
                N = np.zeros((2**n + 1,) * 2 + (2, 2)); N[::2, ::2] = Psi; Xi, Yi = np.linalg.inv(X), np.linalg.inv(Y)
                N[1::2, ::2] = (Xi[::2, ::2] @ N[:-1:2, ::2] + X[1::2, ::2] @ N[2::2, ::2]) / 2; N[::2, 1::2] = (Yi[::2, ::2] @ N[::2, :-1:2] + Y[::2, 1::2] @ N[::2, 2::2]) / 2
                N[1::2, 1::2] = (Xi[::2, 1::2] @ N[:-1:2, 1::2] + X[1::2, 1::2] @ N[2::2, 1::2] + Yi[1::2, ::2] @ N[1::2, :-1:2] + Y[1::2, 1::2] @ N[1::2, 2::2]) / 4; Psi = N
            d1 = X @ Psi[1:] - Psi[:-1]; d2 = Y @ Psi[:, 1:] - Psi[:, :-1]; E = (d1**2).sum() + (d2**2).sum(); w = np.linalg.det(Psi); A = (Psi**2).sum((-1, -2)) / abs(w); K = max(abs(X - np.eye(2)).max(), abs(Y - np.eye(2)).max()); rows.append((E, A.max(), w.min(), w.max(), K, ((X - np.eye(2))**2).sum() + ((Y - np.eye(2))**2).sum()))
        print(f'показатель букв {th}: уровень, |grad Psi|^2, наибольшее A, w от и до, max|K|, |связь|^2'); [print('  ', n0 + i, ' '.join(f'{v:.3f}' for v in r)) for i, r in enumerate(rows)]
        inc = np.diff([r[0] for r in rows]); ok &= rows[-1][1] < 4 * rows[0][1] and rows[-1][2] > .5 and abs(inc[-1]) < .05 * abs(inc).max() and rows[-1][5] > 20 * rows[0][5]
    return ok
if __name__ == '__main__': r = lift(); print('все ожидания выполнены:', bool(r)); sys.exit(0 if r else 1)
