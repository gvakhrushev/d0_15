"""К TIME_ROW_RU.md, раздел 5. Волна y_- из проверки C7: на одном уровне её не видят строки связи, Phi и y, хотя все cos^2(k/2) = 2/3.
Матрица one-level 29 строк взята из four_chain.Lin, волна подставлена в столбцы y. Для сравнения та же волна с другой частотой.
Запуск: c7_wave.py"""
import sys
import numpy as np
from four_chain import Lin
from review_b9 import ETA
v = np.ones(4); z = np.array([1, -1/3, -1/3, -1/3]); lam = .25; r3 = 3**.5
E = np.diag([1, r3, r3, r3]) @ (np.eye(4) + lam / 2 * np.outer(z, v)); g = E.T @ ETA @ E
print('метрика: отличие от D + v v^t / 4: %.0e; определитель %.6f' % (abs(g - np.diag([1, -3, -3, -3]) - lam * np.outer(v, v)).max(), np.linalg.det(g)))
A = Lin(E); r = []
for q in (np.arccos(1/3), np.arccos(.5)):
    k = (q * v)[None]; M = A.mat(k)[0, 16:, 41:]; best = min(np.linalg.norm(M @ w) / np.linalg.norm(w) for w in (E @ z, z)); r.append(best); print('cos q = %.3f: невязка 29 строк на волне %.1e, наименьшее число по всем y %.1e, cos^2(q/2) = %.3f' % (np.cos(q), best, np.linalg.svd(M, compute_uv=False)[-1], np.cos(q / 2)**2))
ok = r[0] < 1e-8 and r[1] > 1e-3; print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
