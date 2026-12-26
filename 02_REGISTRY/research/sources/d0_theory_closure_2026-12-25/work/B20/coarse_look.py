"""Старшая запись у четырёх точных решений на двух уровнях: чередует ли поворот знак и что остаётся ещё уровнем старше."""
from two import *
def look(a):
    a, r, nul, f, c, ym, v = go(a)
    if nul is None: return a, r, None
    e = random_e(np.random.default_rng(100+a[1]), .25); s = Sys(a[0], e, a[2], 2); T1 = s.tor(a[0], 1)
    y, w = v[:4*s.N].reshape(1, -1, 4), v[4*s.N:].reshape(1, -1, 4, 6); sh, yc, wc = coarse(T1.X, T1.nb, a[0], y, w); T2 = s.tor(sh, 1); r_ = int(abs(wc[0]).max((0, 2)).argmax())
    alt = abs(wc[0]+wc[0][T2.nb[r_, 1]]).max(); up = coarse(T2.X, T2.nb, sh, yc, wc)[2]; return a, r, (sh, r_, round(float(abs(wc).max()), 3), float(alt), float(abs(up).max()))
if __name__ == '__main__':
    print('ячейка, репер, размах, старт | остаток | старшая ячейка, направление, наибольшая буква, K(x)+K(x+r), буква ещё уровнем старше', flush=True)
    with ProcessPoolExecutor(4) as ex:
        for x in ex.map(look, [((1, 1, 4, 4), 1, 1., 0), ((1, 1, 4, 4), 2, 1., 1), ((1, 1, 4, 4), 1, .3, 1), ((1, 1, 8, 4), 2, .3, 1)]): print(*x, flush=True)
