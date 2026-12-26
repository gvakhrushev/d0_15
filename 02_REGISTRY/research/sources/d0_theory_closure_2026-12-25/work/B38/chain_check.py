"""К B38. Проверка леммы FOUR_GIVEN, раздел 2, своим способом. Неизвестны K, hy одной мерки при данных e, Phi; строк 29.
Вдоль цепи частот q, 2q, 4q, ... ищем наименьшее по q значение наибольшего из sigma_min на L+1 уровнях. Если оно положительно, буквы корня выражаются через невязки явно."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31')]; from lat import *
from margin_check import Full
def reduce(F): return F.X, F.M[:, 16:, 17:]
def sig(R, k): return np.linalg.svd(np.einsum('n,nij->ij', np.exp(-1j*R[0]@k), R[1]), compute_uv=False)[-1]
def many(R, q): return np.linalg.svd(np.tensordot(np.exp(-1j*q@R[0].T), R[1], 1), compute_uv=False)[:, -1]
def search(R, L, rng, n, top):
    """Старты: случайные; и с частью координат в двоичных точках pi*нечётное/2^m, m <= L, где компонента обращается в pi на одном из уровней."""
    q = rng.uniform(-np.pi, np.pi, (n, 4)); m = rng.integers(0, L+1, (n, 4)); dy = np.pi*(2*rng.integers(0, 64, (n, 4))+1)/2.**m; on = rng.random((n, 4)) < rng.choice([0, .3, .6, 1], (n, 1)); q = np.where(on, dy, q); val = lambda q: np.max([np.concatenate([many(R, 2**l*q[i:i+500]) for i in range(0, len(q), 500)]) for l in range(L+1)], 0)
    v = val(q); o = np.argsort(v)[:top]; x, fx, st, best = q[o], v[o], on[o], .3
    for sc in .3*.75**np.arange(70):   # случайный спуск: двигаем и все координаты, и только свободные
        d = sc*rng.normal(size=(top, 24, 4)); d[:, 12:] *= ~st[:, None]; c = (x[:, None]+d); w = val(c.reshape(-1, 4)).reshape(top, 24); j = w.argmin(1); p = w[np.arange(top), j]; u = p < fx; x[u] = c[np.arange(top), j][u]; fx[u] = p[u]
    i = fx.argmin(); return v.min(), (fx[i], tuple(np.round((x[i]+np.pi) % (2*np.pi)-np.pi, 3)))
if __name__ == '__main__':
    n, top = 8000, 16; ok = True
    fr = [(f'случайный {s}', I4+.2*np.random.default_rng(s).normal(size=(4, 4))) for s in (11, 12, 13)]+[('обычные оси', I4)]
    H = np.array(list(itertools.product((0, 1), repeat=4)))[1:]*np.pi
    for nm, E in fr:
        R = reduce(Full(E)); rng = np.random.default_rng(5); g = E.T@ETA@E; print(f'{nm}: в нуле {sig(R, np.zeros(4)):.4f}')
        N = []   # световые частоты: xi g^-1 xi = 0
        gi = np.linalg.inv(g)
        while len(N) < 300:
            a, b = rng.normal(size=(2, 4)); A, B, C = b@gi@b, 2*a@gi@b, a@gi@a; D = B*B-4*A*C
            if D > 0: x = a+(-B+D**.5)/2/A*b; N.append(x/np.linalg.norm(x))
        print('   световые направления, |k| = 0,05; 0,3; 1:', '; '.join(f'{many(R, s*np.array(N)).min():.4f}' for s in (.05, .3, 1.)))
        ax = [2*np.pi/3*np.eye(4)[r]+d*u for r in range(4) for d in (1e-1, 1e-2, 1e-3, 0) for u in rng.normal(size=(5, 4))]; print(f'   у осей 2pi/3: {many(R, np.array(ax)).min():.4f};  15 частот из 0 и pi: {many(R, H).min():.1e}')
        for L in (0, 1, 2, 3, 4, 5):
            a, (b, x) = search(R, L, rng, n, top); print(f'   уровней {L+1}: по {n} стартам {a:.4f}, найденный минимум {b:.1e} в q = {tuple(float(t) for t in x)}', flush=True)
        if nm != 'обычные оси': ok &= b > 1e-4
    print('у случайных реперов на шести уровнях минимум больше 1e-4:', ok)
