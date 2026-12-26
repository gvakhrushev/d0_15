"""Волны из одного y: J^T Y = 0. Прямоугольная метрика и точки нечётного порядка; угол (pi,pi,pi,pi)."""
import sys, os, itertools, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B9')); from jitter import base, symbol
rng = np.random.default_rng(2); mn = 9
for m in (3, 5, 7, 9):
    pts = [p for p in itertools.product(range(m), repeat=4) if any(p)]
    for e in (np.diag([1.3, .7, 1.1, .9]), np.eye(4)+.25*rng.normal(size=(4, 4))):
        B = base(e); s = min(np.linalg.svd(symbol(B, 2*np.pi*np.array(p)/m, False)[:24, 24:], compute_uv=False)[-1] for p in pts); print(f'порядок {m}: наименьшее сингулярное число {s:.3f}, точек {len(pts)}'); mn = min(mn, s)
print('угол (pi,pi,pi,pi):', np.abs(symbol(base(np.eye(4)), np.full(4, np.pi), False)[:, 24:]).max(), ' k=0, 28x28, наименьшее:', np.linalg.svd(symbol(base(np.eye(4)), np.zeros(4), False), compute_uv=False)[-1])
e = np.diag([1.3, .7, 1.1, .9]); et = np.array([1., -1, -1, -1]); g = et*np.diag(e)**2; pr = list(itertools.combinations(range(4), 2)); mx = 0
for _ in range(50):                                       # строки связи при волне из одного y против формулы раздела 2
    k = rng.uniform(-3, 3, 4); Y = rng.normal(size=4); z = g*Y; v = (symbol(base(e), k, False)[:24, 24:]@(e@Y)).reshape(4, 6)
    for r, b in itertools.permutations(range(4), 2):
        f = np.linalg.det(e)*np.cos(k[r]/2)/(4*e[r, r]*e[b, b])*(z[b]*np.cos(k[b])-.5*np.sin(k[b])*np.tan(k[r]/2)*z[r])*(1 if r < b else -1); mx = max(mx, abs(f-v[r, pr.index((min(r, b), max(r, b)))]))
print(f'формула раздела 2 для волн из одного y: наибольшее расхождение {mx:.0e}')
