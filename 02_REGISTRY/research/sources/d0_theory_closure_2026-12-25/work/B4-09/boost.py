"""Плоский пример для LIGHT_LINES_RU.md: u = m*rho^k, v = p*rho^(-k), rho^2 = m^2+p^2.
Метрика du dv близка к dm dp, а растяжение световых имён в нуле не ограничено."""
import numpy as np

def data(m, p, k):
    r2 = m*m + p*p
    um, up = 1 + k*m*m/r2, k*m*p/r2              # множитель rho^k вынесен
    vm, vp = -k*m*p/r2, 1 - k*p*p/r2             # множитель rho^-k вынесен
    return um, up, vm, vp, r2**(k/2)

ok = True
print("k | наиб. отклонение метрики /k | разброс третей на световых линиях /k | (A2-1)/k | растяжение при rho=1e-12")
rng = np.random.default_rng(0)
for k in (0.2, 0.1, 0.05, 0.025):
    a = np.linspace(0, 2*np.pi, 20001)
    um, up, vm, vp, _ = data(np.cos(a), np.sin(a), k)
    dev = max(np.abs(um*vp + up*vm - 1).max(), np.abs(2*um*vm).max(), np.abs(2*up*vp).max())
    third = 0; a2 = 0
    for t in range(400):
        L = 10**rng.uniform(-9, 0); c = L*rng.uniform(-2, 2, 2)
        # линия u = const через c: m(p) методом деления
        p = c[1] + L*np.linspace(-1.5, 1.5, 4)
        U = c[0]*(c @ c)**(k/2)
        lo, hi = np.full(4, -9*L), np.full(4, 9*L)
        for _ in range(80):
            mid = (lo + hi)/2; big = mid*(mid**2 + p**2)**(k/2) > U
            hi = np.where(big, mid, hi); lo = np.where(big, lo, mid)
        v = p*(lo**2 + p**2)**(-k/2); d = np.diff(v)
        third = max(third, d.max()/d.min() - 1)
        g = (np.arange(200) + .5)/200*2 - 1
        M, P = np.meshgrid(c[0] + L*g, c[1] + L*g)
        um, up, vm, vp, b = data(M, P, k)
        f = vp/b                                  # dv/dp
        a2 = max(a2, f.mean()*(1/f).mean() - 1)
    st = 1e-12**(-k)
    print(f"{k} | {dev/k:.3f} | {third/k:.3f} | {a2/k:.4f} | {st:.3g}")
    ok &= dev/k < 2.5 and third/k < 5 and a2/k < 1
print("все отклонения порядка k:", bool(ok))
raise SystemExit(0 if ok else 1)
