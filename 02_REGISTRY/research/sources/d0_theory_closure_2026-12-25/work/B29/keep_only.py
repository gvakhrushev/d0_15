"""Одна сохранность не гасит поворот: U(x) -> (R g, g^-1 R), R^2 = U, g любой. Большая буква есть на каждом уровне."""
import numpy as np
from scipy.linalg import expm, logm
rng = np.random.default_rng(0); N = np.zeros((4, 4)); N[0, 1] = N[1, 0] = 1; M = np.zeros((4, 4)); M[1, 2], M[2, 1] = -1, 1
cay = lambda U: 2*np.linalg.solve(U+np.eye(4), U-np.eye(4)); lev = [expm(.8*N+.3*M)]*2; print('уровень 0, наибольшая буква', round(abs(cay(lev[0])).max(), 3))
for j in range(1, 7):
    new = []
    for U in lev: R = np.real(expm(logm(U)/2)); g = expm(.8*M*(-1)**j); new += [R@g, np.linalg.inv(g)@R]
    err = max(abs(new[2*i]@new[2*i+1]-lev[i]).max() for i in range(len(lev))); lev = new; print('уровень', j, 'наибольшая буква', round(max(abs(cay(U)).max() for U in lev), 3), 'сохранность', f'{err:.0e}')
