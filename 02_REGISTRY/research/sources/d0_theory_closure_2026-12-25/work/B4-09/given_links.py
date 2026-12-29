"""К FOUR_FULL_RU.md, лемма 1. Разность двух мерок при данных связях: неизвестны Phi_- и hy_-, пять чисел, четыре активные координаты.
1) строки связи не содержат Phi; строка y_i содержит Phi с множителем s_i (C_i - сумма C), s = sin k, C = cos^2(k/2) (C2, SYMBOL);
2) символ не вырождается при малых k ни в каком направлении, в том числе на световом конусе (Phi делится на |k|);
3) worst(k, L): наибольшее по уровням цепи k, k/2 + pi n, ... наименьшее сингулярное число, для худшей цепи; случайные частоты, частоты из 0 и pi, частоты рядом с ними. Это выборка, не доказательство.
Запуск: given_links.py"""
import sys
import numpy as np
from four_chain import Lin, REP, NN, PI
rng = np.random.default_rng(5); ok = True
def five(A, k):
    M = np.concatenate([A.mat(k[c:c + 256])[:, 16:][:, :, np.r_[16, 41:45]] for c in range(0, len(k), 256)]); n = np.linalg.norm(2 * np.sin(k / 2), axis=1); M[:, :, 0] /= n[:, None]; return M
def worst(A, k, L):
    s = np.linalg.svd(five(A, k), compute_uv=False)[:, -1]
    if L:
        q = (k[:, None] / 2 + PI * NN).reshape(-1, 4); q = (q + PI) % (2 * PI) - PI; s = np.maximum(s, worst(A, q, L - 1).reshape(len(k), 16).min(1))
    return s
for i in (0, 1, 2):
    E = REP[i](); A = Lin(E); G = np.linalg.inv(E.T @ np.diag([1., -1, -1, -1]) @ E); k = rng.uniform(-PI, PI, (400, 4)); M = A.mat(k); s, C = np.sin(k), np.cos(k / 2)**2; f = s * (C - C.sum(1)[:, None]); y = M[:, 41:45, 16]
    w = abs(M[:, 17:41, 16]).max(); z = np.einsum('ai,na->ni', E, y); c = (z * f.conj()).sum() / (f**2).sum(); d = abs(z - c * f).max() / abs(c)
    v = rng.normal(size=(3000, 4)); v /= np.linalg.norm(v, axis=1)[:, None]; u = np.linalg.svd(five(A, .01 * v), compute_uv=False)[:, -1]; q = abs(np.einsum('ni,ij,nj->n', v, G, v)); cone = q < .03
    X = np.concatenate([PI * NN[1:], PI * NN[1:] + rng.normal(size=(15, 4)) * .02, rng.uniform(-PI, PI, (90, 4))]); r = [worst(A, X, L) for L in (0, 1, 2)]
    print('репер %d: Phi в строках связи %.0e; отличие строки y от формулы %.0e; |k| = 0,01: наименьшее число %.3f, на световом конусе %.3f (%d направлений)' % (i, w, d, u.min(), u[cone].min(), cone.sum()))
    print('   худшая цепь: один уровень %.1e, два %.1e, три %.1e' % tuple(a.min() for a in r)); ok &= w < 1e-9 and d < 1e-8 and u[cone].min() > .01 and r[2].min() > 1e-3
print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
