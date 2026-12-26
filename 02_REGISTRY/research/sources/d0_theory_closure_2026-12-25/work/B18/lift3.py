"""То же на трёх уровнях, но старт взят от точного решения на двух уровнях: каждое старое ребро делится на два половинных поворота."""
from tower3 import *
def lift(y, w):
    """(16 узлов ячейки 1,1,4,4) -> (64 узла ячейки 1,1,8,8)."""
    K = np.einsum('nrp,pab->nrab', w, GEN); R = np.linalg.solve(I4-K/2, I4+K/2); H = np.empty_like(R)
    for n in np.ndindex(R.shape[:2]):
        ev, V = np.linalg.eig(R[n]); q = (V*np.sqrt(ev.astype(complex)))@np.linalg.inv(V); H[n] = q.real
    k = 2*np.linalg.solve(H+I4, H-I4); k = np.stack([k[..., a, b] for a, b in PAIRS], -1)@PI.T
    k = np.repeat(np.repeat(k.reshape(4, 4, 4, 6), 2, 0), 2, 1); return np.concatenate([np.repeat(np.repeat(y.reshape(4, 4, 4)/2, 2, 0), 2, 1).ravel(), k.ravel()])
def go(a):
    fr, c, seed = a; rng = np.random.default_rng([seed, fr, int(100*c), 7]); e = I4.copy() if fr == 0 else random_e(np.random.default_rng(100+fr), .25); t = time.time()
    s2 = Sys((1, 1, 4, 4), e, c, 2); v = np.concatenate([.1*rng.normal(size=64), .25*c*rng.normal(size=384)]); v, f2 = solve(s2, v, 100)
    s3 = Sys((1, 1, 8, 8), e, c, 3); u = lift(v[:64], v[64:].reshape(16, 4, 6)); u = np.nan_to_num(u)+.03*c*rng.normal(size=len(u)); u, f3 = solve(s3, u, 45); s3.res(u[None]); y, w = u[:256], u[256:]
    return fr, c, seed, np.sqrt(f2), np.sqrt(f3), np.sqrt(f3)/c, float(s3.top[0]), float(abs(u).max()), time.time()-t
if __name__ == '__main__':
    print('репер | размах | старт | остаток на двух уровнях | на трёх | он же / размах | поворот старшего уровня | наибольшая буква | с', flush=True)
    with ProcessPoolExecutor(8) as ex:
        for r in ex.map(go, [(fr, c, s) for c in (1., .3, .1, 2.) for fr in (1, 0) for s in range(3)]): print(*[f'{x:.3g}' if isinstance(x, float) else x for x in r], sep=' | ', flush=True)
