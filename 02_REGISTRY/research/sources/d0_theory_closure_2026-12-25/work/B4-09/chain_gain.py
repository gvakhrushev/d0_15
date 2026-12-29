"""К LEVEL_PAIR_RU.md. Полная система 45 чисел, поля от трёх координат. Цепь: волна k есть сумма восьми волн k/2 + pi n следующего уровня, сохраняются репер, Phi и поворот старого ребра, y свободно.
Две мерки: полусумма решает все 45 строк, полуразность 29 строк при неизменном репере.
G(k) = наибольшее |O v| при невязке всех строк L + 1 уровней не больше 1. O полусуммы: |s| d alpha и линейный обход трёх клеток; O полуразности: |s| d Phi и обход. Имена и рамки O не видит.
Запуск: chain_gain.py make SEED FILE (около минуты), chain_gain.py gain FILE."""
import sys, itertools, time
import numpy as np
from review_b9 import ETA, GEN, PR
np.seterr(all='ignore'); NN = np.array(list(itertools.product((0, 1), repeat=3))); m = np.arange(-2, 3)
def reper(seed): E = np.eye(4); E[:3, :3] += .15 * np.random.default_rng(seed).normal(size=(3, 3)); return E
def make(seed, path):
    from two_scales import matrix
    E = reper(seed); t = 4 * np.pi * np.arange(5) / 5; T = np.exp(-.5j * m[:, None] * t[None]) / 5
    Q = np.zeros((5, 5, 5, 45, 45), complex)
    for j in itertools.product(range(5), repeat=3):
        i = tuple(-q % 5 for q in j)
        if j <= i: Q[j] = matrix(E, np.array([*t[list(j)], 0.])); Q[i] = Q[j].conj()      # строки вещественны
    C = np.einsum('ia,jb,kc,abcxy->ijkxy', T, T, T, Q, optimize=True); np.savez(path, C=C, E=E)
    k = np.array([.7, -1.1, 2.3, 0.]); print(f'репер {seed}: многочлен строк точен до {abs(mat(k[None, :3], C)[0] - matrix(E, k)).max():.0e}')
def mat(k, C): p = [np.exp(.5j * m[None] * k[:, [r]]) for r in range(3)]; return np.einsum('ni,nj,nk,ijkxy->nxy', *p, C, optimize=True)
def seen(k, E):
    n = len(k); s = 2 * np.sin(k / 2); a = np.linalg.norm(s, axis=1); O = np.zeros((n, 20, 45), complex); g33 = E[:, 3] @ ETA @ E[:, 3]
    for i in range(4): O[:, 0, 4 * i + 3] = a * (E[:, 3] @ ETA @ E)[i] / g33
    O[:, 1, 16] = a
    for q, (r, t) in enumerate(((0, 1), (0, 2), (1, 2))):
        for j in range(6): O[:, 2 + 6 * q + j, 17 + 6 * t + j] = 1j * s[:, r]; O[:, 2 + 6 * q + j, 17 + 6 * r + j] = -1j * s[:, t]
    return O
def inv(Q, eta): w, V = np.linalg.eigh(Q); return (V / np.maximum(w, eta)[:, None]) @ V.conj().swapaxes(1, 2)
def form(k, C, L, eta, half=0):
    M = mat(k, C)
    if half: M[:, :16] = 0; M[:, :, :16] = 0
    Q = M.conj().swapaxes(1, 2) @ M
    if L:
        p = (k[:, None] / 2 + np.pi * NN).reshape(-1, 3); P = inv(form(p, C, L - 1, eta, half), eta)[:, :41]; R = np.ones((len(p), 41)); R[:, 17:35] = np.repeat(2 * np.cos(p / 2) * (-1.)**np.tile(NN, (len(k), 1)), 6, 1); R[:, 35:] = 2      # вдоль оси 3 частота нуль, туда входит только n = 0
        P = R[:, :, None] * P[:, :, :41] * R[:, None]; S = inv(P.reshape(len(k), 8, 41, 41).sum(1), 1e-14); Q[:, :41, :41] += S
    return Q
def gain(k, C, E, L, half, eta=1e-13):
    O = seen(k, E)
    if half: O[:, 0] = 0; O[:, :, :16] = 0
    else: O[:, 1] = 0
    return np.sqrt(np.linalg.eigvalsh(O @ inv(form(k, C, L, eta, half), eta) @ O.conj().swapaxes(1, 2))[:, -1])
def run(path):
    z = np.load(path); C, E = z['C'], z['E']; rg = np.random.default_rng(1); gi = np.linalg.inv(E.T @ ETA @ E)[:3, :3]; t0 = time.time(); K = {}; top = 0
    k = rg.uniform(-np.pi, np.pi, (150, 3)); K['любые'] = k[np.linalg.norm(k, axis=1) > .5]
    n = rg.normal(size=(100, 2)); a = gi[0, 0]; b = n @ gi[0, 1:]; q = np.einsum('ni,ij,nj->n', n, gi[1:, 1:], n); c = np.c_[(-b + np.where(rg.random(100) < .5, 1, -1) * np.sqrt(b * b - a * q)) / a, n]; K['световые, длина 0,5-1'] = c / np.linalg.norm(c, axis=1)[:, None] * rg.uniform(.5, 1, (100, 1))
    v = rg.uniform(-np.pi, np.pi, (40, 3)); u = v.copy(); u[:, 0] = 0; K['k0 = 0'] = u.copy(); u[:, 0] = np.pi; K['k0 = pi'] = u.copy(); u = v.copy(); u[:, 1] = u[:, 2]; K['k1 = k2'] = u.copy(); u = v.copy(); u[:, :2] = 0; K['одна ось'] = u[abs(u[:, 2]) > .5]
    K['около pi, 0,01'] = np.c_[0 * v[:, 0] + np.pi - .01, v[:, 1:]]; K['около 0, 0,01'] = np.c_[0 * v[:, 0] + .01, v[:, 1:]]
    for half in (0, 1):
      print('полуразность двух мерок, 29 чисел' if half else 'полусумма, 45 чисел')
      for name, k in K.items():
        G = [gain(k, C, E, L, half) for L in range(3)]; print(f'   {name}: ' + '; '.join(f'уровней {L + 1}: медиана {np.median(g):.1e}, наибольшее {g.max():.1e}' for L, g in enumerate(G)), flush=True); top = max(top, G[2].max())
    print(f'наибольшее на трёх уровнях {top:.1e}, {time.time() - t0:.0f} с; все ожидания выполнены:', bool(top < 1e5)); sys.exit(0 if top < 1e5 else 1)
if __name__ == '__main__': make(int(sys.argv[2]), sys.argv[3]) if sys.argv[1] == 'make' else run(sys.argv[2])
