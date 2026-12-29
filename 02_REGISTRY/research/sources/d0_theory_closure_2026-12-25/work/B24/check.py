#!/usr/bin/env python3
"""B24. Что меняет число имён s в вопросе. Нужен numpy."""
import itertools, numpy as np
def form(s):
    ax = [(a, b) for a in range(s) for b in range(s)]; return np.array([[float(a == d and b == c) for c, d in ax] for a, b in ax])
def ricci(g, t, h=1e-3):
    """метрика зависит только от t (координата 0); разности четвёртого порядка"""
    n = len(g(t)); c = {-2: 1/12, -1: -8/12, 1: 8/12, 2: -1/12}
    def Gam(t):
        d = np.zeros((n, n, n)); d[0] = sum(w*g(t+k*h) for k, w in c.items())/h; return .5*np.einsum('ad,bdc->abc', np.linalg.inv(g(t)), d+d.transpose(2, 1, 0)-d.transpose(1, 0, 2))
    G = Gam(t); dG = sum(w*Gam(t+k*h) for k, w in c.items())/h; tr = np.einsum('aab->b', G); dtr = np.einsum('aab->b', dG); R = dG[0].copy(); R[0] -= dtr
    return R+np.einsum('d,dbc->bc', tr, G)-np.einsum('abd,dac->bc', G, G)
if __name__ == '__main__':
    print('1) s | направлений | знаки + и - | из формул s(s+1)/2, s(s-1)/2')
    for s in range(1, 7): w = np.linalg.eigvalsh(form(s)); print('  ', s, '|', s*s, '|', int((w > .5).sum()), int((w < -.5).sum()), '|', s*(s+1)//2, s*(s-1)//2)
    print('2) s = 3: вакуумное решение от одной координаты и его сечение по паре имён')
    s = 3; ax = list(itertools.product(range(s), repeat=2)); sq = .5**.5
    # базис: E_aa; (E_ab+E_ba)/sqrt2 знак +; (E_ab-E_ba)/sqrt2 знак -; время T = (E_01-E_10)/sqrt2
    nam = [('d', a, a) for a in range(s)]+[(q, a, b) for a in range(s) for b in range(a+1, s) for q in 'pm']; sg = np.array([-1. if n[0] == 'm' else 1. for n in nam]); T = nam.index(('m', 0, 1)); order = [T]+[i for i in range(9) if i != T]; nam = [nam[i] for i in order]; sg = sg[order]
    last = nam.index(('d', 2, 2)); p = np.full(9, .25); p[last] = -.75; p[0] = 0
    g = lambda t: np.diag(sg*t**(2*p)); print('   сумма показателей', p.sum(), 'сумма квадратов', (p**2).sum(), '| Риччи в 9 направлениях', f'{max(abs(ricci(g, t)).max() for t in (1., 1.7)):.1e}')
    S = [i for i, n in enumerate(nam) if n[1] in (0, 1) and n[2] in (0, 1)]; gs = lambda t: g(t)[np.ix_(S, S)]; R = ricci(gs, 1.); m = gs(1.); print('   пара имён 0, 1: направления', [nam[i] for i in S], 'знаки', sg[S]); print('   Риччи сечения при t = 1:', np.round(np.diag(R), 6), '| для полей мерок от t пространственные компоненты были бы нулём')
    print('3) можно ли непрерывно повернуть время T в -T, не выходя из направлений с тем же знаком')
    for s in (2, 3, 4):
        k = s*(s-1)//2; print('   s =', s, ': направлений этого знака', k, '->', 'нет: знак проекции на T не меняется' if k == 1 else 'да: T cos a + T2 sin a, длина всё время -1')
