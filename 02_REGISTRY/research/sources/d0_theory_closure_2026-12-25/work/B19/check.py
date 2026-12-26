#!/usr/bin/env python3
"""B19. Тела с массой в пределе D0. 1) решётка чёрных дыр против пыли, 2) сжатие поля Phi, 3) энергия связи двух дыр. Нужен numpy, около минуты."""
import numpy as np
from math import pi
def ball(n, R=1.):
    a = 2*R/n; g = (np.arange(n)+.5)*a-R; X = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3); return X[(X**2).sum(1) < R*R], a
M = .3; print('1) шар радиуса 1 из дыр общей голой массы 0,3; сравнение psi и grad psi с пылью на расстоянии >= 0,3 шага от дыр\n   дыр | шаг a | max|psi_N - psi| | max|grad| | радиус горизонта / a')
rng = np.random.default_rng(19); P = rng.normal(size=(400, 3)); P *= (rng.uniform(0, 1, 400)**(1/3)*.8/np.linalg.norm(P, axis=1))[:, None]
for n in (8, 16, 32, 64):
    X, a = ball(n); m = M/len(X); ep = eg = 0
    for x in P:
        d = x-X; r = np.linalg.norm(d, axis=1)
        if r.min() < .3*a: continue
        s = np.linalg.norm(x); psi = 1+(m/2/r).sum(); g = -(m/2*d/r[:, None]**3).sum(0); ps0 = 1+M/4*(3-s*s); ep = max(ep, abs(psi-ps0)); eg = max(eg, np.linalg.norm(g+M/2*x))
    print(f'   {len(X):6d} | {a:.4f} | {ep:.2e} | {eg:.2e} | {m/2/a:.1e}')
def collapse(A, N=1600, rmax=20., lam=1., T=16.):
    """G = c(dPhi dPhi - g|dPhi|^2/2), c = 3. Полярные координаты, Phi = X, Pi = Y. Возвращает max 2m/r и массу."""
    c = 3.; dr = rmax/N; r = (np.arange(N)+.5)*dr; p = A*np.exp(-((r-6)/1.)**2); F = np.gradient(p, dr); Pi = F+p/r   # сходящийся импульс
    def geo(F, Pi):  # a'/a = (1-a^2)/2r + c r (F^2+Pi^2)/4; m' = c r^2 (F^2+Pi^2)/(4 a^2)
        s = c/4*r*(F*F+Pi*Pi); I = np.cumsum(s)*dr*2-s*dr; E = np.exp(I); q = np.cumsum(E)*dr-E*dr/2; m2 = r-q/E  # (r/a^2)' + 2s (r/a^2) = 1
        ia2 = np.clip(1-m2/r, 1e-9, None); a = ia2**-.5; w = (a*a-1)/r+0*s; w = (a*a-1)/2/r+s; L = np.cumsum(w)*dr-w*dr/2; al = np.exp(L-L[-1])/a[-1]; return m2/r, a, al
    def rhs(F, Pi):
        x, a, al = geo(F, Pi); u, v = al/a*Pi, al/a*F; ue = np.concatenate([[u[0]], u, [u[-1]]]); dF = (ue[2:]-ue[:-2])/2/dr; ve = np.concatenate([[-v[0]], v, [v[-1]*r[-1]**2/(r[-1]+dr)**2]]); re = np.concatenate([[-r[0]], r, [r[-1]+dr]])
        dP = 3*(re[2:]**2*ve[2:]-re[:-2]**2*ve[:-2])/(re[2:]**3-re[:-2]**3); return dF, dP, x
    def ko(f, s): e = np.concatenate([s*f[1::-1], f, [f[-1]]*2]); return -.02/dr*(e[4:]-4*e[3:-1]+6*e[2:-2]-4*e[1:-3]+e[:-4])
    dt = .4*dr; best = (0, 0); t = 0; m0 = geo(F, Pi)[0][-1]*r[-1]/2
    while t < T:
        k1 = rhs(F, Pi); x = k1[2]; i = x.argmax()
        if x[i] > best[0]: best = (x[i], x[i]*r[i]/2)
        if x[i] > .97: break
        k2 = rhs(F+dt/2*k1[0], Pi+dt/2*k1[1]); k3 = rhs(F+dt/2*k2[0], Pi+dt/2*k2[1]); k4 = rhs(F+dt*k3[0], Pi+dt*k3[1])
        F, Pi = F+dt*((k1[0]+2*k2[0]+2*k3[0]+k4[0])/6+ko(F, -1)), Pi+dt*((k1[1]+2*k2[1]+2*k3[1]+k4[1])/6+ko(Pi, 1)); t += dt
    return best[0], best[1], m0, t
if __name__ == '__main__':
    print('3) две дыры: энергия связи (M - m1 - m2)*D/(m1*m2), по Ньютону при G = 1 должно быть -1')
    for D in (10., 100., 1000.):
        a1, a2 = 1., .3; m1, m2 = a1*(1+a2/2/D), a2*(1+a1/2/D); print(f'   D = {D:6.0f}: {(a1+a2-m1-m2)*D/(m1*m2):.5f}')
    print('2) сжатие одного поля Phi, G = 3(dPhi dPhi - g|dPhi|^2/2)\n   размах | N | наибольшее 2m/r | масса там | полная масса | время')
    for N in (800, 1600):
        for A in (.02, .05, .08, .1, .12, .15): print('  ', A, '|', N, '|', ' | '.join(f'{v:.4f}' for v in collapse(A, N)), flush=True)
