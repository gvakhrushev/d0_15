#!/usr/bin/env python3
"""Знак энергии у коротких волн записи на плоском репере, по точным петлям. Нужны numpy, scipy. Запуск: python3 -B check.py"""
import os, sys
import numpy as np
from scipy.optimize import minimize_scalar
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B9'))
from jitter import exact
np.set_printoptions(precision=4, suppress=True, linewidth=150)
E = np.eye(4); d = 1e-4; D = np.zeros((4, 4)); D[0, 0] = d
H, Hp, Hm = exact(E), exact(E+D), exact(E-D)
sv = lambda k: np.linalg.svd(H(k), compute_uv=False)[::-1]
FREE = 9                                                    # столько нулей у H при любой частоте
def energy(k):
    """Среднее строки репера (0,0) на решениях линейных строк: производная квадратичной формы по постоянному реперу. Возвращает числа вне свободы."""
    s, vh = np.linalg.svd(H(k))[1:]; n = (s < 1e-6).sum(); N = vh[-n:].conj().T; Q = N.conj().T@((Hp(k)-Hm(k))/(2*d))@N; v = np.linalg.eigvalsh((Q+Q.conj().T)/2)
    return n-FREE, v[abs(v) > 1e-6]
def modes(ks):
    g = np.linspace(-.013, np.pi-.013, 121); f = lambda w: sv(np.r_[w, ks])[FREE]; v = [f(w) for w in g]; out = []
    for i in range(1, 120):
        if v[i] < v[i-1] and v[i] < v[i+1]:
            r = minimize_scalar(f, bounds=(g[i-1], g[i+1]), method='bounded', options=dict(xatol=1e-12))
            if r.fun < 1e-7: out.append(r.x)
    return out
if __name__ == '__main__':
    rng = np.random.default_rng(2); print('1) нули H при случайных частотах:', sorted({int((sv(rng.uniform(-3, 3, 4)) < 1e-9).sum()) for _ in range(20)}))
    pair, one, ex = [], [], None
    for _ in range(40):
        ks = rng.uniform(-3, 3, 3)
        for w in modes(ks):
            n, v = energy(np.r_[w, ks])
            if n == 2: pair += list(v)
            elif n == 1 and len(v):
                one.append(v[0])
                if ex is None or v[0] < ex[0]: ex = (v[0], np.r_[w, ks])
    one = np.array(one); print(f'2) 40 пространственных частот: парных волн {len(pair)//2}, энергия от {min(pair):.4f} до {max(pair):.4f}')
    print(f'   одиночных волн {len(one)}: с плюсом {(one > 0).sum()}, с минусом {(one < 0).sum()}, наименьшая {ex[0]:.4f} при k = {ex[1]}')
    k = ex[1]; v = [sv(k/2**j)[FREE] for j in range(4)]; print('3) она же на более мелких записях, k/2^j: первое ненулевое число', ' '.join(f'{x:.1e}' for x in v))
    print('4) целые световые направления l, частоты t*l: число волн сверх свободы и их энергия')
    for l in ((1, 1, 0, 0), (3, 2, 2, 1), (3, 1, 2, 2), (5, 3, 4, 0)):
        for t in (.1, .25, .5): k = (t*np.array(l, float)+np.pi) % (2*np.pi)-np.pi; print('  ', l, t, *energy(k), 'первое число %.1e' % sv(k)[FREE])
