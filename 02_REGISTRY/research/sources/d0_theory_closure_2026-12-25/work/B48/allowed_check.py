"""К B48. 1: добавка к счёту от смены пути на второй доставке, одинаковой для всех мест, на записи Шварцшильда: одна и симметричная пара. 2: обратимость смены шагов на переносах."""
import os, sys, itertools
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31', 'B41', 'B42')]; from recode_check import *
inv = np.linalg.inv; A0, A1, A2, A3 = np.eye(4, dtype=int); t = A2; w = A0+A1+A2; BAS = np.array([w, t, A0, A3]).T; assert abs(round(np.linalg.det(BAS))) == 1
def extra(h, pair, bump=0.):
    """Производная добавки по буквам в центре: e (16), y (4), K четырёх рёбер (24). Пачка из 44 возмущений."""
    ef, Kf, _ = schw(round(-np.log2(h))); ce = {}; ck = {}; d = 1e-30j; n = 44
    def e(q):
        q = tuple(int(v) for v in q)
        if q not in ce:
            m = np.repeat(ef(np.array([q], float)).astype(complex), n, 0)
            if not any(q[:3]) : 
                for i in range(16): m[i].reshape(-1)[i] += d
            ce[q] = m
        return ce[q]
    def U(q, r):
        q = tuple(int(v) for v in q)
        if (q, r) not in ck:
            K = np.repeat(Kf(np.array([q], float)+I4[r]/2, r).astype(complex), n, 0)
            if not any(q[:3]):
                for i in range(6): K[20+6*r+i] += d*GEN[i]
            ck[q, r] = inv(I4-K/2)@(I4+K/2)
        return ck[q, r]
    def path(q, ax):
        q = np.array(q); R = np.broadcast_to(I4+0j, (n, 4, 4))
        for r in ax: R = R@U(q, r); q = q+I4[r].astype(int)
        return R
    out_ = np.zeros(n)
    for x in itertools.product(range(-3, 1), range(-3, 1), range(-3, 1)):
        x = np.array(x+(0,)); p, r, q = x+t, x+w, x+w+t; ex = e(x); b = inv(ex@BAS); Om = np.linalg.det(ex)[:, None, None]*(b[:, 0, :, None]*b[:, 1, None, :]-b[:, 1, :, None]*b[:, 0, None, :]); y = np.zeros((n, 4), complex)
        if not x[:3].any(): y[16:20] = d*np.eye(4)
        for h1, h2 in ([((0, 1), (1, 0)), ((1, 0), (0, 1))] if pair else [((0, 1), (1, 0))]):
            P = path(x, (2,)+h1); Ut = path(r, (2,)); Ux = path(x, (2,)); M = lambda A, v: A@v; ends = lambda R, a, b_, s: (M(e(a), s)+np.einsum('nab,nb->na', R, M(e(b_), s)))/2
            pp = ends(P, x, r, w)+np.einsum('nab,nb->na', P, ends(Ut, r, q, t)); v = []
            for wd in (h2, h1): Pp = path(p, wd+(2,)); Q_ = Ux@Pp; qq = ends(Ux, x, p, t)+np.einsum('nab,nb->na', Ux, ends(Pp, p, q, w)); A = P@Ut@inv(Q_); v.append(A@ETA+out(pp-np.einsum('nab,nb->na', A, qq), y))
            out_ += np.einsum('nab,nab->n', Om, v[0]-v[1]).imag/1e-30
    return abs(out_[:16]).max()/h**2, abs(out_[16:20]).max()/h, abs(out_[20:]).max()/h
if __name__ == '__main__':
    ok = True; T_ = {}
    for pair, nm in ((False, 'одна смена пути'), (True, 'симметричная пара')):
        T_[pair] = a = np.array([extra(2.**-j, pair) for j in (3, 5, 7)])
        for j, v in zip((3, 5, 7), a): print(f'{nm}, шаг 2^-{j}: добавка к строкам e {v[0]:.1e}, y {v[1]:.1e}, связи {v[2]:.1e}', flush=True)
    ok &= T_[False][-1, 0] > .5*T_[False][1, 0] and T_[True].max() < 1e-4
    # 2. число путей: сдвиг v1 -> v1 + n v2 обратим, общая замена бывает вырожденной (пример C11)
    X = np.exp(2j*np.pi/3); Z = -1; M = np.array([[1+X+X**2, X**3*(1+Z)], [1+X, X**2]]); print(f'замена (3,2),(2,1) из C11: наименьшее число матрицы путей {np.linalg.svd(M, compute_uv=False)[-1]:.0e}, у сдвига определитель есть одночлен'); ok &= np.linalg.svd(M, compute_uv=False)[-1] < 1e-12
    print('все ожидания выполнены:', bool(ok))
