"""К FOUR_GIVEN_RU.md. Строки связи, y и Phi одной мерки при заданных e и Phi, четыре активные координаты.
Неизвестны K (24) и hy (4). Цепь уровней 0..L: волна k есть сумма 16 волн k/2 + pi n; старый поворот есть сумма двух новых, старое hy удвоенное новое.
Печатается наименьшее число mu_L: |u|^2 <= (сумма квадратов невязок цепи) / mu_L^2. Минимум ищется спуском от худших случайных частот и у осей 2pi/3.
Запуск: given_e.py"""
import itertools, sys
import numpy as np
from scipy.optimize import minimize
from four_chain import Lin, REP, NN, PI
g = np.random.default_rng(11); ok = True
def form(A, k, L):
    M = A.mat(k)[:, 16:, 17:]; Q = M.conj().swapaxes(1, 2) @ M
    if L:
        p = (k[:, None] / 2 + PI * NN).reshape(-1, 4); w, V = np.linalg.eigh(form(A, p, L - 1)); P = (V / np.maximum(w, 1e-14)[:, None]) @ V.conj().swapaxes(1, 2)
        R = np.full((len(p), 28), 2.); R[:, :24] = np.repeat(2 * np.cos(p / 2) * (-1.)**np.tile(NN, (len(k), 1)), 6, 1); P = (R[:, :, None] * P * R[:, None]).reshape(len(k), 16, 28, 28).sum(1)
        w, V = np.linalg.eigh(P); Q = Q + (V / np.maximum(w, 1e-14)[:, None]) @ V.conj().swapaxes(1, 2)
    return Q
mu = lambda A, k, L: np.sqrt(np.maximum(np.linalg.eigvalsh(form(A, np.atleast_2d(k), L))[:, 0], 0))
if __name__ == '__main__':
    for r in (0, 1, 2):
        A = Lin(REP[r]()); k = g.uniform(-PI, PI, (6000, 4)); ax = np.array([[2 * PI / 3 * (i == j) for i in range(4)] for j in range(4)]); near = np.concatenate([ax + d * g.normal(size=(4, 4)) for d in (.1, .01, .001)]); sp = PI * np.array([m for m in itertools.product((0, 1), repeat=4) if any(m)]); out = []
        for L, n, it in ((0, 12, 400), (1, 6, 120)):
            m = np.concatenate([mu(A, c, L) for c in np.array_split(k[:6000 if L == 0 else 600], 30)]); s = k[np.argsort(m)[:n]]; b = [minimize(lambda x: mu(A, x, L)[0], x, method='Nelder-Mead', options=dict(maxfev=it, xatol=1e-7, fatol=1e-12)) for x in s]; b = min(b, key=lambda z: z.fun); worst = b.x if L == 0 else worst
            out.append('L=%d: случайные %.1e, спуск %.1e, у осей %.1e, точки 0/pi %.1e, в худшей точке L=0 %.1e' % (L, m.min(), b.fun, mu(A, near, L).min(), mu(A, sp, L).min(), mu(A, worst, L)[0]))
        print('репер %d. ' % r + '; '.join(out), flush=True)
        print('   L=2: у осей %.1e, точки 0/pi %.1e, в худших точках %.1e, %.1e' % (min(mu(A, q, 2)[0] for q in near), min(mu(A, q, 2)[0] for q in sp), mu(A, worst, 2)[0], mu(A, b.x, 2)[0]), flush=True)
