"""К B49. Девять направлений (три имени): вакуумная метрика = Шварцшильд на направлениях пары 0, 1 и плоские остальные пять. Вопрос о паре до и после сдвига шага на плоское направление."""
import numpy as np
import sys
def metric(z, lam):   # z = (t, x, y, w); lam: шаг x заменён на x + n * плоское направление, знак eps
    r = np.sqrt(z[1]**2+z[2]**2+z[3]**2); q = 1/(2*r); g = np.diag([-((1-q)/(1+q))**2]+[(1+q)**4]*3).astype(complex if np.iscomplexobj(z) else float); g[1, 1] += lam; return g
def ricci(gf, z, d=2e-3):
    n = len(z); E = np.eye(n)*d; g0 = gf(z); gi = np.linalg.inv(g0); c = [(-1/12, 2), (2/3, 1), (-2/3, -1), (1/12, -2)]
    def G(p): D = np.array([sum(a*gf(p+k*E[i]) for a, k in c)/d for i in range(n)]); return .5*np.einsum('ae,bce->abc', np.linalg.inv(gf(p)), D.transpose(1, 0, 2)*0+np.einsum('bec->bce', D)+np.einsum('cbe->bce', D)-np.einsum('ebc->bce', D))
    C = G(z); dC = np.array([sum(a*G(z+k*E[i]) for a, k in c)/d for i in range(n)])
    return np.einsum('aabc->bc', dC)-np.einsum('caba->bc', dC.transpose(0, 1, 2, 3))+np.einsum('aad,dbc->bc', C, C)-np.einsum('acd,dba->bc', C, C)
if __name__ == '__main__':
    z = np.array([0., 2., 1., 1.5]); full = lambda n: (lambda p: np.block([[metric(p[:4], n*n), n*np.eye(4)[:, [1]]], [n*np.eye(4)[[1]], np.eye(1)]])); ok = True
    for n in (0, 1, 2):
        a = abs(ricci(lambda p: metric(p, n*n), z)).max(); b = abs(ricci(full(n), np.append(z, .3))).max(); print(f'шаг x -> x + {n} s: Риччи всей метрики {b:.0e}; Риччи на направлениях пары {a:.1e}'); ok &= b < 1e-7 and (a < 1e-7 if n == 0 else a > 1e-3)
    print('все ожидания выполнены:', bool(ok))
