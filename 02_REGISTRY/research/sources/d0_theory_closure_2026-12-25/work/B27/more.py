"""Неясная запись (2, 0.1, 13): долгое уточнение. Запись вне класса (1, 0.3, 7): 24 старта на трёх уровнях."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B25')); from outside import *
def seen(e, v):
    U = rots(v[16:].reshape(4, 4, 6)); L = v[16:].reshape(4, 4, 6); s = np.linalg.svd(L[:, :3].reshape(12, 6)); N = np.einsum('p,pab->ab', s[2][0], GEN); b = np.linalg.inv(e)
    return f'второе/первое {s[1][1]/s[1][0]:.1e}, [U,N] {max(abs(X@N-N@X).max() for X in U[:, 3]):.1e}, b3N {abs(b[3]@N).max():.1e}, |N| {np.round(np.linalg.eigvals(N), 3)}'
def lift(sd):
    e, v, f = two(1, .3, 7); v, _ = newton(Sys((1, 1, 1, 4), e, .3, 2), v); U = rots(v[16:].reshape(4, 4, 6)); rng = np.random.default_rng([sd, 27]); w = np.zeros((8, 4, 6)); s = Sys((1, 1, 1, 8), e, .3, 3); q = rng.uniform(0, 1)
    for x in range(4):
        for r in range(4):
            H = np.real(sqrtm(U[x, r]))
            if r < 3: w[2*x, r] = kval(H); w[2*x+1, r] = .6*q*rng.normal(size=6)
            else: g = rots(q*rng.normal(size=6)); w[2*x, 3] = kval(H@g); w[2*x+1, 3] = kval(np.linalg.inv(g)@H)
    z, f = solve(s, np.concatenate([np.zeros(32), w.ravel()]), 60); return sd, np.sqrt(f), float(abs(z).max())
if __name__ == '__main__':
    e, v, f = two(2, .1, 13); s = Sys((1, 1, 1, 4), e, .1, 2); print('до', f'{np.sqrt(f):.1e}', seen(e, v)); r = s.res(v[None])[0]; f = r@r; mu = 1e-10
    for k in range(3000):
        J = s.jac(v); d = np.linalg.solve(J.T@J+mu*np.eye(len(v)), -J.T@r); r2 = s.res((v+d)[None])[0]
        if r2@r2 < f: v, r, f = v+d, r2, r2@r2; mu = max(mu/4, 1e-22)
        else: mu *= 6
        if k in (30, 300, 1000) or f < 1e-26 or mu > 1e3: print('шаг', k, f'{np.sqrt(f):.1e}', seen(e, v), flush=True)
        if f < 1e-26 or mu > 1e3: break
    with ProcessPoolExecutor(6) as ex: R = sorted(ex.map(lift, range(24)), key=lambda r: r[1])
    print('третий уровень над (1, 0.3, 7):', len(R), 'стартов, точных', sum(r[1] < 1e-7 for r in R), '| наименьшие', [f'{r[1]:.1e} (буква {r[2]:.1f})' for r in R[:6]])
