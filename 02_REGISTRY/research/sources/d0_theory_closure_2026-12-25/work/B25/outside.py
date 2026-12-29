"""Шесть записей, которые class_check.py не поместил в класс (К): уточнение, строение и попытки поставить третий уровень."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B23')); from saw_lift import *
np.set_printoptions(precision=3, suppress=True, linewidth=150)
def newton(s, v, n=30):
    for _ in range(n):
        r = s.res(v[None])[0]; d = np.linalg.lstsq(s.jac(v), -r, rcond=1e-7)[0]; q = min(1, .5/max(abs(d).max(), 1e-30)); v = v+q*d
    return v, np.linalg.norm(s.res(v[None])[0])
def third(a):
    fr, c, sd, k = a; e, v, f = two(fr, c, sd); U = rots(v[16:].reshape(4, 4, 6)); rng = np.random.default_rng([sd, k, 25]); w = np.zeros((8, 4, 6)); s = Sys((1, 1, 1, 8), e, c, 3)
    for x in range(4):
        for r in range(4):
            H = np.real(sqrtm(U[x, r]))
            if r < 3: w[2*x, r] = kval(H); w[2*x+1, r] = .3*k*rng.normal(size=6)
            else: g = rots(.4*k*rng.normal(size=6)); w[2*x, 3] = kval(H@g); w[2*x+1, 3] = kval(np.linalg.inv(g)@H)
    z, f = solve(s, np.concatenate([np.zeros(32), w.ravel()]), 60); return a, np.sqrt(f), float(abs(z).max())
if __name__ == '__main__':
    for a in ((0, .1, 5), (0, .1, 9), (0, .1, 23), (2, .1, 13), (1, .3, 7), (1, 1., 14)):
        fr, c, sd = a; e, v, f = two(*a); v, res = newton(Sys((1, 1, 1, 4), e, c, 2), v); U = rots(v[16:].reshape(4, 4, 6)); b = np.linalg.inv(e); L = v[16:].reshape(4, 4, 6); NN = []
        for x in (1, 3): NN.append(np.einsum('p,pab->ab', np.linalg.svd(L[x, :3])[2][0], GEN))
        sv = np.linalg.svd(np.concatenate([L[1, :3], L[3, :3]]))[1]; com = lambda A, B: abs(A@B-B@A).max(); N0, N2 = U[0, 3]@NN[0]@np.linalg.inv(U[0, 3]), U[2, 3]@NN[1]@np.linalg.inv(U[2, 3])
        print(a, f'после уточнения {res:.1e}, буква {abs(v).max():.2f}', '| ранг поперечных', sv[:3], '| [U,N]', [round(com(U[x, 3], NN[0]), 6) for x in range(4)], '| собств. N', np.round(np.linalg.eigvals(NN[0]), 3), '| b3 N', np.round(b[3]@NN[0], 3), '| b3 (U0 N U0^-1)', np.round(b[3]@N0, 3), '| b3 (U2 N U2^-1)', np.round(b[3]@N2, 3), '| U0U3-1, U1U2-1', round(abs(U[3, 3]@U[0, 3]-I4).max(), 6), round(abs(U[1, 3]@U[2, 3]-I4).max(), 6), flush=True)
    print('третий уровень над записями вне класса')
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(third, [(1, .3, 7, k) for k in range(3)]+[(1, 1., 14, k) for k in range(3)]): print(r[0], f'остаток {r[1]:.2e}, буква {r[2]:.2f}', flush=True)
