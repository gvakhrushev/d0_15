"""Одна координата. Точная запись на двух уровнях -> старты на трёх: корни поворотов на мелком уровне со случайной добавкой."""
from saw_form import *
from scipy.linalg import sqrtm
def kval(U): K = 2*np.linalg.solve(U+I4, U-I4); return np.array([K[a, b] for a, b in PAIRS])@PI.T
def two(fr, c, sd):
    e = random_e(np.random.default_rng(100+fr), .25) if fr else I4.copy(); rng = np.random.default_rng([sd, fr, int(100*c), 2, 23]); s = Sys((1, 1, 1, 4), e, c, 2); amp = rng.uniform(.1, 1.2); v = np.concatenate([.1*rng.normal(size=16), amp*c*rng.normal(size=96)]); v, f = solve(s, v, 150); return e, v, f
def go3(a):
    fr, c, sd, k = a; e, v, f = two(fr, c, sd)
    if f > 1e-14 or abs(v).max() > 6: return a, None
    U = rots(v[16:].reshape(4, 4, 6)); rng = np.random.default_rng([sd, k, 7]); w = np.zeros((8, 4, 6)); s = Sys((1, 1, 1, 8), e, c, 3)
    for x in range(4):
        for r in range(4):
            H = np.real(sqrtm(U[x, r]))
            if r < 3: w[2*x, r] = kval(H); w[2*x+1, r] = .4*k*rng.normal(size=6)
            else: g = rots(.6*k*rng.normal(size=6)); w[2*x, 3] = kval(H@g); w[2*x+1, 3] = kval(np.linalg.inv(g)@H)
    z = np.concatenate([.05*k*rng.normal(size=32), w.ravel()]); z, f = solve(s, z, 80); return a, np.sqrt(f), float(abs(z).max())
if __name__ == '__main__':
    J = [(fr, c, sd, k) for sd in range(24) for fr in (1, 2) for c in (.3, 1.) for k in (0, 1)]; R = {}
    with ProcessPoolExecutor(8) as ex:
        for r in ex.map(go3, J):
            if r[1] is not None: R.setdefault(r[0][:2], []).append(r[1:]); print(r[0], f'остаток {r[1]:.2e} буква {r[2]:.2f}', flush=True)
    print('репер, размах | стартов на трёх уровнях | наименьшие остатки на размах | точных')
    for k, q in sorted(R.items()): q = sorted(q); print(k, '|', len(q), '|', [f'{x[0]/k[1]:.3g}' for x in q[:4]], '|', sum(x[0] < 1e-7 for x in q), flush=True)
