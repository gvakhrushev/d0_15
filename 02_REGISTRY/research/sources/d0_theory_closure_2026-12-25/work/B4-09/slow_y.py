"""К TO_EQUATIONS_RU.md, вторая часть (Об). Медленная волна k: v_n(k) есть сумма восьми волн p = k/2 + pi n уровня n + 1 с точностью сохранности.
Печатается наибольшее |y_n(k) - 2 y_{n+1}(k/2)| полусуммы, когда невязка всех строк и сохранности не больше 1 и |k| |y_n(k)| не больше 1. Рядом то же без ограничения |k| |y|. Запуск: slow_y.py FILE."""
import sys
import numpy as np, chain_gain as cg
from chain_gain import NN, mat, inv
def big(k, C, L, cap):
    n = len(k); p = (k[:, None] / 2 + np.pi * NN).reshape(-1, 3); F = cg.form(p, C, L - 1, 1e-13).reshape(n, 8, 45, 45); R = np.ones((n * 8, 45)); R[:, 17:35] = np.repeat(2 * np.cos(p / 2) * (-1.)**np.tile(NN, (n, 1)), 6, 1); R[:, 35:41] = 2; R = R.reshape(n, 8, 45)
    H = np.zeros((n, 405, 405), complex); M = mat(k, C); H[:, :45, :45] = M.conj().swapaxes(1, 2) @ M
    for i in range(8): j = 45 + 45 * i; H[:, j:j+45, j:j+45] = F[:, i]
    D = np.zeros((n, 41, 405)); D[:, :, :41] = np.eye(41)
    for i in range(8): D[:, np.arange(41), 45 + 45 * i + np.arange(41)] = -R[:, i, :41]
    H += D.swapaxes(1, 2) @ D
    if cap:
        for q in range(41, 45): H[:, q, q] += (k**2).sum(1)
    O = np.zeros((4, 405))
    for q in range(4): O[q, 41 + q] = 1; O[q, 45 + 41 + q] = -2
    return np.sqrt(np.linalg.eigvalsh(O @ inv(H, 1e-13) @ O.T)[:, -1])
if __name__ == '__main__':
    z = np.load(sys.argv[1]); C, E = z['C'], z['E']; rg = np.random.default_rng(3); gi = np.linalg.inv(E.T @ cg.ETA @ E)[:3, :3]; assert (NN[0] == 0).all()
    m = 16; d = rg.normal(size=(m, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; w = rg.normal(size=(m, 2)); a = gi[0, 0]; b = w @ gi[0, 1:]; q = np.einsum('ni,ij,nj->n', w, gi[1:, 1:], w); c = np.c_[(-b + np.sqrt(b * b - a * q)) / a, w]; c /= np.linalg.norm(c, axis=1)[:, None]
    for nm, u in (('любые направления', d), ('световые', c), ('оси', np.eye(3)), ('плоскости', d * [1, 1, 0] / np.linalg.norm(d * [1, 1, 0], axis=1)[:, None])):
        for r in (.4, .1, .025): print(nm, '|k| =', r, *('уровней %d: с ограничением %.1e, без %.1e;' % (L + 1, big(r * u, C, L, 1).max(), big(r * u, C, L, 0).max()) for L in (1, 2)), flush=True)
