"""Три уровня в скалярном классе: все повороты вдоль одного N, буквы k_m(x)·N. N сохраняет b^r, b^s; от x_s ничего не зависит.
Мелкая ячейка 8 x 4 x 4 по r, a, b (512 неизвестных); для сравнения два уровня на 4 x 2 x 2 и 4 x 4 x 4."""
from outside_exact import *
import time
def go(q):
    fr, (r, s_, a, b), cell, lev, c, sd = q; t0 = time.time(); e = random_e(np.random.default_rng(100+fr), .25); N = gen(e, a, b); nv = np.array([N[i, j] for i, j in PAIRS])@PI.T; shape = [1]*4; shape[r], shape[a], shape[b] = cell; S = Sys(tuple(shape), e, c, lev); n = S.N; E = np.zeros((28*n, 4*n))
    for i in range(n):
        for m in range(4): E[4*n+24*i+6*m:4*n+24*i+6*m+6, 4*i+m] = nv
    rng = np.random.default_rng([sd, fr, r, int(100*c), *cell, 32]); X = Torus(tuple(shape)).X; u = c*rng.uniform(.2, 1.5)*rng.normal(size=4*n)
    if sd % 2:   # старт от явной записи: sigma растянута, знак по a и b взят на вдвое редкой сетке
        g = np.where(X[:, r] % cell[0] < cell[0]//2, 1., -1.)*(-1.)**((X[:, a]+X[:, b])//(cell[1]//2)); u = .3*u; u.reshape(n, 4)[:, r] += c*rng.uniform(.3, 1)*g
    f_ = lambda V: S.res(V@E.T); r0 = f_(u[None])[0]; F = r0@r0; mu = 1e-2
    for k in range(150 if lev == 2 else 45):
        J = []
        for i in range(0, 4*n, 64): m = min(64, 4*n-i); V = np.repeat(u[None], m, 0).astype(complex); V[np.arange(m), i+np.arange(m)] += 1e-30j; J.append(f_(V).imag/1e-30)
        J = np.concatenate(J).T; A = J.T@J; g_ = J.T@r0; ok = False
        for _ in range(8):
            d = np.linalg.solve(A+mu*np.eye(4*n), -g_); r2 = f_((u+d)[None])[0]; F2 = r2@r2
            if np.isfinite(F2) and F2 < F: ok = True; break
            mu *= 5
        if not ok: break
        st = (F-F2) < 1e-6*F; u, r0, F = u+d, r2, F2; mu = max(mu/5, 1e-12)
        if F < 1e-22 or (st and k > 25): break
    ev = np.linalg.eigvals(N); return q, 'растяжение' if abs(ev.real).max() > .1 else 'вращение', k+1, np.sqrt(F), abs(u).max(), time.time()-t0
if __name__ == '__main__':
    ax = ((2, 3, 0, 1), (3, 0, 1, 2)); J = [(1, x, cell, lev, c, sd) for cell, lev, m in ((((4, 2, 2), 2, 4), ((4, 4, 4), 2, 1)) if 'two' in sys.argv else (((8, 4, 4), 3, 3),)) for sd in range(m) for x in ax for c in (.3, 1.)]
    with ProcessPoolExecutor(6) as ex:
        for f in [ex.submit(go, j) for j in J]:
            r = f.result(); print(*r[0][2:], 'оси', r[0][1], r[1], f'шагов {r[2]} остаток {r[3]:.1e} на размах {r[3]/r[0][4]:.2f} буква {r[4]:.1f} {r[5]:.0f} с', flush=True)
