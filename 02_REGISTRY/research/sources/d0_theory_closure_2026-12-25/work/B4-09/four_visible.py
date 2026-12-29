"""К FOUR_LIST_RU.md. Один уровень, постоянный репер, волны от трёх и от четырёх координат. Сколько невидимых волн у полусуммы двух мерок и видят ли они обход клеток.
Печатается размерность ядра 45 строк, наибольшие обход и y на ядре (должны быть нулём) и медиана усиления обхода."""
import numpy as np
from two_scales import matrix
from chain_gain import reper
rg = np.random.default_rng(3); ok = True
def loops(k):
    s = 2j * np.sin(k / 2); O = np.zeros((36, 45), complex); i = 0
    for r in range(4):
        for t in range(r):
            for p in range(6): O[i, 17 + 6 * t + p] = s[r]; O[i, 17 + 6 * r + p] = -s[t]; i += 1
    return O
for E in (reper(8), reper(8) + .15 * np.random.default_rng(9).normal(size=(4, 4))):
    for four in (0, 1):
        D, H, Y, G = [], [], [], []
        for _ in range(8):
            k = rg.uniform(-2.8, 2.8, 4); k[3] *= four; u, s, v = np.linalg.svd(matrix(E, k)); z = s < 1e-8; N = v[z].conj().T; D.append(z.sum()); H.append(abs(loops(k) @ N).max()); Y.append(abs(N[41:]).max()); G.append(np.linalg.norm(loops(k) @ (v[~z].conj().T / s[~z]), 2))
        ok &= max(H) < 1e-7 and max(Y) < 1e-7; print('репер', 'общий' if abs(E[3, 0]) else 'без сдвига', 'координат', 3 + four, 'размерность ядра', sorted(set(D)), 'обход на ядре %.0e, y на ядре %.0e' % (max(H), max(Y)), 'усиление обхода: медиана %.0f, наибольшее %.0f' % (np.median(G), max(G)), flush=True)
print('все ожидания выполнены:', ok)
