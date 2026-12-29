"""Лемма 2 из B4-09/LIMIT_L2_RU.md: старшие члены определителя 29 x 29 своим способом.
Матрица снята с петель (B14/lat.py), а не с формы B9. При E = diag(e_0..e_3) каждый её коэффициент есть двоичное число на одночлен от e_r, поэтому матрица восстанавливается точно."""
import os, sys, itertools, random
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31')]; from lat import *
from margin_check import Full
import mpmath as mp
mp.mp.dps = 120
def exact():
    A = Full(np.eye(4)); C = A.M[:, 16:, 16:]; X = A.X; P = np.zeros(C.shape+(4,), int); err = 0
    for r in range(4):
        E = np.eye(4); E[r, r] = 2.; B = Full(E); D = {tuple(x): m for x, m in zip(B.X, B.M[:, 16:, 16:])}
        for i, x in enumerate(X):
            m = D.pop(tuple(x)); on = abs(C[i]) > 1e-13; assert not (abs(m[~on]) > 1e-13).any(); P[i][on, r] = np.round(np.log2(m[on]/C[i][on])); err = max(err, abs(m-C[i]*2.**P[i][..., r]).max())
        assert all(abs(m).max() < 1e-13 for m in D.values())
    Q = np.round(C*2**12)/2**12; err = max(err, abs(C-Q).max())
    rng = np.random.default_rng(0); d = rng.uniform(.6, 1.7, 4); T_ = Full(np.diag(d)); D = {tuple(x): m for x, m in zip(T_.X, T_.M[:, 16:, 16:])}
    chk = max(abs(D[tuple(x)]-Q[i]*np.prod(d**P[i], -1)).max() for i, x in enumerate(X) if tuple(x) in D)
    return X, Q, P, err, chk
X, Q, P, err, chk = exact()
print('коэффициенты двоичные и одночленные, ошибка %.0e; сверка при случайном diag(e) %.0e' % (err, chk))
IDX = [(i, a, b) for i, a, b in zip(*np.nonzero(Q))]
def det(k, p, shift=0):   # p_r = 1/g_r, e_r^2 = eta_r/p_r; e комплексные допустимы: тождество алгебраическое
    e = [mp.sqrt(mp.mpf(ETA[r, r])/p[r]) for r in range(4)]; ph = [mp.expj(-sum(int(x[r])*k[r] for r in range(4))) for x in X]; M = mp.zeros(29)
    for i, a, b in IDX:
        t = mp.mpf(float(Q[i, a, b]))*ph[i]
        for r in range(4):
            if P[i, a, b, r]: t *= e[r]**int(P[i, a, b, r])
        M[a, b] += t
    return mp.det(M)/mp.fprod(e)**27      # нормировка: степень подобрана так, чтобы осталась целая степень p
N0 = {1: 6, 2: 7, 3: 7, 4: 9}   # степень по p_0
def L(k, m, p): return det(k, [mp.mpf(10)**40]+[mp.mpf(x) for x in p])/mp.mpf(10)**(40*N0[m])
def half(k): return [mp.cos(x/2)**2 for x in k]
def form3(c0, c1, c2): return 8*c0*(1-c1)*(4+c0+c2)+(4+c1+c2)*(15*c1**2-2*c1-1)
if __name__ == '__main__':
    rnd = random.Random(1); R = lambda: mp.mpf(rnd.uniform(.3, 2.8)); ok = err == 0 and chk < 1e-14
    for m in (1, 2, 4):
        q = []
        for _ in range(8):
            k = [R() if i < m else mp.mpf(0) for i in range(4)]; p = [mp.mpf(rnd.uniform(.4, 2.5))*rnd.choice((-1, 1)) for _ in range(3)]; C = half(k); s = mp.sin(k[0])
            f = s**2*(sum(C)-C[0])**2*s**(2*(m-1))*C[0]**6*mp.fprod(C[1:m])**4*mp.fprod(mp.sin(x) for x in k[1:m])**2*mp.fprod(p[i]**(4 if i < m-1 else 5) for i in range(3)); q.append(L(k, m, p)/f)
        d = float(max(abs(x/q[0]-1) for x in q)); ok &= d < 1e-30; print(f'm = {m}: старший член при p_0^{N0[m]} = {mp.nstr(q[0].real*2**60/2**60, 10)} * f_0^2 s_0^(2(m-1)) C_0^6 prod C_i^4 s_i^2 prod p, разброс постоянной по 8 точкам {d:.0e}', flush=True)
    q1, q2, z = [], [], []
    for _ in range(8):
        k = [R() if i < 3 else mp.mpf(0) for i in range(4)]; c = [mp.cos(x) for x in k]; C = half(k); s = mp.sin(k[0]); a, b, d_ = [L(k, 3, (x, y, 1))/(x**4*y**4) for x, y in ((1, 1), (2, 1), (1, 3))]
        A1, A2 = b-a, (d_-a)/2; z.append(float(abs(a-A1-A2)/abs(a))); w = lambda i, j: s**4*mp.sin(k[j])**2*(sum(C)-C[0])*C[0]**6*C[i]**6*C[j]**4; q1.append(A1/w(1, 2)/form3(c[0], c[1], c[2])); q2.append(A2/w(2, 1)/form3(c[0], c[2], c[1]))
        z.append(float(abs(L(k, 3, (2, 3, 5))-(2*3)**4*5**5*(2*A1+3*A2))/abs(a)))
    for nm, q in (('p_1', q1), ('p_2', q2)): print(f'm = 3, при {nm}: отношение к s_0^4 s_j^2 (kappa-C_0) C_0^6 C_i^6 C_j^4 * (формула LIMIT_L2):', [mp.nstr(x.real, 8) for x in q[:4]])
    d = float(max(abs(x/q1[0]-1) for x in q1+q2)); ok &= d < 1e-30 and max(z) < 1e-25; print(f'm = 3: линейность по p_1, p_2 {max(z):.0e}, разброс постоянной {d:.0e}')
    print('все тождества сошлись:', ok)
