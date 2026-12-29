"""Проверка контрпримера C2 (AXIS_RU, раздел 4) своей матрицей строк и поиск такой же волны при четырёх координатах.
Главная ветвь: k_n около (+-2pi/3, 0, 0, 0), 2 k_(n+1) = k_n. Остальные 15 частей каждого уровня берутся только из невидимых волн одного уровня (у них строки нулевые).
Старые e, Phi и поворот старого ребра сохранены точно. Усиление = наибольший обход корня при невязке всех строк ветви не больше 1, это нижняя граница для полной цепи.
Отброшены только сингулярные числа меньше 1e-11 наибольшего: это ошибка округления. При пороге 1e-13 она даёт ложный рост у Phi0 = 0 без сдвига.
Запуск: axis_check.py ФАЙЛ_МАССИВА ЧИСЛО_КООРДИНАТ (3: поля не зависят от x3) [phi0: среднее Phi равно нулю на всех уровнях]."""
import sys, itertools, warnings
import numpy as np, scipy.linalg as sl
from four_chain import ETA
from smooth_inverse import PI, jets, visible
from smooth_chain import bond, NN
warnings.filterwarnings('ignore'); z = (0, 0, 0, 0); np.set_printoptions(precision=2, linewidth=180)
def ker(M, p0):
    M = np.r_[M, np.eye(45)[16:17]] if p0 else M; u, s, w = np.linalg.svd(M); m = max(8 if p0 else 9, int((s < 1e-10).sum())); return w[45 - m:].conj().T
def branch(J, ax, d, L, dim=4, p0=False):
    """Матрица строк ветви и обходы корня на всех волнах, сохраняющих старые буквы."""
    ks = [np.array(d, float)]; ks[0][ax] += 2 * PI / 3
    for i in range(L): n = np.zeros(4); n[ax] = 1; k = ks[-1] / 2 + PI * n; k[ax] -= 2 * PI * (k[ax] > PI); ks.append(k)
    N = 45 * (L + 1); C = []
    for i in range(L):
        k = ks[i]; sp = []; mn = None
        for n in NN[NN[:, 3] <= dim - 3]:
            p = k / 2 + PI * n; R = bond(p, n, 0)[z][:41, :41]
            if abs((p - ks[i + 1] + PI) % (2 * PI) - PI).max() < 1e-9:
                s = np.rint((p - ks[i + 1]) / 2 / PI); mn = R @ np.diag(np.r_[np.ones(17), np.repeat(np.exp(1j * PI * s), 6)]); continue
            sp.append(R @ ker(jets(J, p, 0)[z], p0)[:41])
        P = np.concatenate(sp, 1); P = P / np.maximum(np.linalg.norm(P, axis=0), 1e-300); u, s, _ = np.linalg.svd(P); r = int((s > 1e-9).sum()); Q = u[:, r:].conj().T
        c = np.zeros((Q.shape[0], N), complex); c[:, 45 * i:45 * i + 41] = -Q; c[:, 45 * i + 45:45 * i + 86] = Q @ mn; C.append(c)
    if p0: C.append(np.eye(N)[16::45])
    X = sl.null_space(np.concatenate(C), rcond=1e-11) if C else np.eye(45); T = sl.block_diag(*[jets(J, k, 0)[z] for k in ks]); return T @ X, visible(ks[0], 0, 'H')[z] @ X[:45], [c.shape[0] for c in C]
def gain(J, ax, d, L, dim=4, p0=False):
    T, V, q = branch(J, ax, d, L, dim, p0); u, s, w = sl.svd(T, lapack_driver='gesvd'); s = np.r_[s, np.zeros(w.shape[0] - len(s))]; o = np.linalg.norm(V @ w.conj().T, axis=0); m = (s > 1e-11 * s[0]) ; g = np.linalg.norm((V @ w[m].conj().T) / s[m], 2)
    return g, s[-14:], o[-14:], q
if __name__ == '__main__':
    D = np.load(sys.argv[1]); E, J = D['E'], D['J']; dim = int(sys.argv[2]); p0 = 'phi0' in sys.argv; g = E.T @ ETA @ E; print('координат', dim, 'среднее Phi', 'нуль' if p0 else 'свободно', 'g ='); print(g.round(4)); rg = np.random.default_rng(0)
    for ax in range(dim):
        a = np.arange(4); x = np.where((a == ax) | (a >= dim), 0, rg.normal(size=4)); x /= np.linalg.norm(x)
        for nm, x in (('случайное', x),) + ((('C2', (lambda v: v / np.linalg.norm(v))(np.r_[0, (g @ np.array([0, g[0, 2], -g[0, 1], 0]))[1:3], 0])),) if ax == 0 and dim == 3 and abs(g[:3, 3]).max() < 1e-12 else ()):
            print('ось', ax, nm, 'усиление при d = 0,1 0,01 0,001:', '; '.join('уровней %d: ' % (L + 1) + ' '.join('%.3g' % gain(J, ax, d * x, L, dim, p0)[0] for d in (1e-1, 1e-2, 1e-3)) for L in ((0, 1, 3) if ax == 0 else (0, 1))), flush=True)
