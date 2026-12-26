#!/usr/bin/env python3
"""Короткие волны на случайных реперах: какие частоты выдерживают удвоение, какая у них энергия, что запрещает одна более мелкая запись.
Нужны numpy, scipy. Запуск: python3 -B generic.py"""
import itertools, os, sys
import numpy as np
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(D0, '..', 'B9')); sys.path.insert(0, D0)
import check as C, tree as T
from jitter import exact
wrap = lambda k: (k+np.pi) % (2*np.pi)-np.pi
equal = lambda a: len({abs(x) for x in a if x}) <= 1
def use(e, m):
    """Подставить репер e и строку репера m (изменение e*(1 + d*m))."""
    C.H = T.H = exact(e); T.Hp, T.Hm = exact(e@(np.eye(4)+C.d*m)), exact(e@(np.eye(4)-C.d*m)); C.sv = lambda k: np.linalg.svd(C.H(k), compute_uv=False)[::-1]
rng = np.random.default_rng(11); print('репер | порядок: точек нечётного порядка с лишними решениями, из них вне линий |k_r| = 0 или a, и наоборот пропусков | энергия на линиях')
for i in range(6):
    e = np.eye(4)+.3*rng.normal(size=(4, 4)); use(e, rng.normal(size=(4, 4))); line = []; txt = []
    for q in (3, 5):
        n = out = miss = 0
        for a in itertools.product(range(-(q//2), q//2+1), repeat=4):
            if not any(a) or next(x for x in a if x) < 0: continue
            ex = (C.sv(2*np.pi*np.array(a)/q) < 1e-9).sum() > C.FREE; n += ex; out += ex and not equal(a); miss += equal(a) and not ex
        txt.append(f'{q}: {n}, {out}, {miss}')
    for _ in range(6):
        a = rng.integers(-1, 2, 4)
        if any(a): r = T.bounds(rng.uniform(.3, 2.9)*a, 0); line.append(max(-r[1], r[2]))
    neg = []
    for _ in range(12):
        ks = rng.uniform(-3, 3, 3)
        for w in C.modes(ks):
            k = np.r_[w, ks]; r = T.bounds(k, 0)
            if max(-r[1], r[2]) > 1e-3: s = T.bounds(k, 1); neg.append((max(-r[1], r[2]), max(-s[1], s[2])))
        if len(neg) >= 4: break
    print(i+1, '|', '; '.join(txt), '| %.0e' % max(line), '| волн с энергией %d, наибольшая %.3f, после одного измельчения %.0e' % (len(neg), max(x[0] for x in neg), max(x[1] for x in neg)) if neg else '| волн с энергией не найдено', flush=True)
