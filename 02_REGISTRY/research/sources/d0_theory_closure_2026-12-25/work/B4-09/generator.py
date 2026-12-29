"""К FOUR_THEOREM_RU.md, лемма 5. M(E, k) матрица линейных строк при постоянном репере, M' её производная по реперу.
Ищется Z с M' = Z* M + M Z. Если |Z| ограничена, то <u, M' w> <= |Zu| |Mw| + |Mu| |Zw| <= C kappa^3 для всех букв размаха kappa со строками порядка kappa^2.
Строки приводятся к градиенту одного действия (sym): строка связи берётся в середине ребра, у бустов меняется знак. В собственном базисе наименьшая Z_ij = M'_ij s_i / (s_i^2 + s_j^2). Около светового конуса |Z| растёт, там работает (Об); световые множества не входят.
Запуск: generator.py [номер репера] [папка для промежуточных массивов]."""
import sys, os, time, itertools
import numpy as np
from four_chain import Lin, REP, PI
r0 = int(sys.argv[1]) if len(sys.argv) > 1 else 0; t0 = time.time(); rg = np.random.default_rng(4); E = REP[r0](); F = E @ rg.normal(size=(4, 4)); F /= np.linalg.norm(F, 2); SG = np.ones(45); SG[17:41] = np.tile([-1., -1, -1, 1, 1, 1], 4); DIR = sys.argv[2] if len(sys.argv) > 2 else None
def lin(i, d):
    f = DIR and f'{DIR}/J{r0}{i}.npz'; a = Lin.__new__(Lin); a.E = E + d * F; a.S = np.array(list(itertools.product((-1, 0, 1), repeat=4)), float)
    if f and os.path.exists(f): z = np.load(f); assert abs(z['E'] - a.E).max() < 1e-14; a.J = z['J']; return a
    a = Lin(a.E)
    if f: np.savez(f, E=a.E, J=a.J)
    return a
def sym(a, k): M = a.mat(k); M[:, 17:41] *= np.repeat(np.exp(-.5j * k), 6, 1)[:, :, None]; return M * SG[:, None]
A = lin(0, 0.); B = {d: (lin(i, d), lin(i + 1, -d)) for i, d in ((1, 4e-3), (3, 2e-3))}
def der(k): a, b = [(sym(B[d][0], k) - sym(B[d][1], k)) / 2 / d for d in (4e-3, 2e-3)]; return (4 * b - a) / 3
def Z(k):
    M, D = sym(A, k), der(k); s, u = np.linalg.eigh((M + M.conj().swapaxes(1, 2)) / 2); D = u.conj().swapaxes(1, 2) @ D @ u; q = abs(s) < 1e-9; kk = q[:, :, None] & q[:, None]; h = s[:, :, None]**2 + s[:, None]**2; z = np.where(kk, 0, D * s[:, :, None] / np.where(kk, 1, h))
    return np.linalg.norm(z, 2, axis=(1, 2)), abs(np.where(kk, D, 0)).max((1, 2)), q.sum(1)
M = sym(A, rg.uniform(-PI, PI, (1, 4)))[0]; print('репер', r0, 'несимметрия строк %.0e' % abs(M - M.conj().T).max(), '%.0f с' % (time.time() - t0), flush=True); ok = abs(M - M.conj().T).max() < 1e-8
z, w, q = Z(rg.uniform(-PI, PI, (400, 4))); print('общие частоты: |Z| медиана %.1f, 90%% %.1f, наибольшее %.0f; <v, M\'v> на ядре %.0e' % (np.median(z), np.quantile(z, .9), z.max(), w.max()), flush=True); ok &= w.max() < 1e-6; bad = []; top = 0
for c in itertools.product('0px', repeat=4):
    if c == tuple('xxxx') or 'p' not in c: continue
    u = rg.uniform(.4, 2.7, (12, 4)) * rg.choice([-1, 1], (12, 4)); k = np.where(np.array(c) == 'p', PI, np.where(np.array(c) == '0', 0, u)); d = rg.normal(size=(12, 4)); d /= np.linalg.norm(d, axis=1)[:, None]; R = [Z(k + x * d) for x in (.1, .03, .01)]; e = Z(k); m = [np.median(x[0]) for x in R]; g = [x[0].max() for x in R]
    v = max(e[1].max(), max(x[1].max() for x in R)); top = max(top, max(m)); grow = m[2] > 3 * m[0] + 10; bad += [''.join(c)] if grow or v > 1e-5 else []
    print(''.join(c), 'ядро', sorted(set(e[2])), '|Z| в самом множестве %.1f' % np.median(e[0]), 'рядом (0,1 0,03 0,01) медиана', np.round(m, 1), 'наибольшее', np.round(g), "<v, M'v> на ядре %.0e" % v, flush=True)
print('наибольшая медиана рядом %.1f; множества с ростом или ненулём:' % top, bad, '%.0f с' % (time.time() - t0)); print('все ожидания выполнены:', bool(ok and not bad)); sys.exit(not (ok and not bad))
