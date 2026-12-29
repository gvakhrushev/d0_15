"""Независимая проверка C3. 1: уравнения Эйнштейна для смещённых сфер разностями с 60 знаками. 2: стык шара с пылью. 3: слои сходятся. 4: знак средней плотности."""
import mpmath as mp, numpy as np
mp.mp.dps = 60; M = mp.mpf; lam = M('0.4'); H = M(10)**-12
kf = lambda z: M('.3')-z*z/10; tb = lambda z: -2-z*z/5; q = lambda z: z+z**3/5
def a(t, z): k = kf(z); T = (t-tb(z))*k**M('1.5')/lam; e = mp.findroot(lambda x: x-mp.sin(x)-T, mp.cbrt(6*T)*(1+T/30)); return lam/k*(1-mp.cos(e))
R = lambda t, z: q(z)*a(t, z); dz = lambda f, z, h=H: (8*(f(z+h)-f(z-h))-(f(z+2*h)-f(z-2*h)))/(12*h)
be = [M('.2'), M('-.1'), M('.25')]; beta = lambda z: [b*z for b in be]
def metric(x):
    t, z, th, ph = x; n = [mp.sin(th)*mp.cos(ph), mp.sin(th)*mp.sin(ph), mp.cos(th)]; r = R(t, z); rp = dz(lambda s: R(t, s), z, M(10)**-10); b = beta(z); D = 1-kf(z)*q(z)**2
    v = [[r*b[i]+rp*n[i] for i in range(3)], [r*c for c in (mp.cos(th)*mp.cos(ph), mp.cos(th)*mp.sin(ph), -mp.sin(th))], [r*c for c in (-mp.sin(th)*mp.sin(ph), mp.sin(th)*mp.cos(ph), M(0))]]; g = mp.zeros(4); g[0, 0] = -1
    for i in range(3):
        for j in range(3): g[i+1, j+1] = sum(p*w for p, w in zip(v[i], v[j]))+(1/D-1)*sum(p*w for p, w in zip(v[i], n))*sum(p*w for p, w in zip(v[j], n))
    return g
def diff(f, x, c, h): y = list(x); w = list(x); y[c] += h; w[c] -= h; return (f(y)-f(w))/(2*h)
def gamma(x):
    g = metric(x)**-1; d = [diff(metric, x, c, M(10)**-9) for c in range(4)]; G = mp.zeros(16, 4)
    for i in range(4):
        for b in range(4):
            for c in range(4): G[4*i+b, c] = sum(g[i, l]*(d[b][l, c]+d[c][l, b]-d[l][b, c]) for l in range(4))/2
    return G
def einstein(x):
    G = gamma(x); d = [diff(gamma, x, c, M(10)**-8) for c in range(4)]; Y = mp.zeros(4); g = metric(x)
    for b in range(4):
        for c in range(4): Y[b, c] = sum(d[i][4*i+b, c]-d[c][4*i+b, i]+sum(G[4*i+i, l]*G[4*l+b, c]-G[4*i+c, l]*G[4*l+b, i] for l in range(4)) for i in range(4))
    gi = g**-1; s = sum(gi[i, j]*Y[i, j] for i in range(4) for j in range(4)); return Y-s*g/2
x = [M('.3'), M('.7'), M('1.1'), M('.4')]; t, z, th, ph = x; n = [mp.sin(th)*mp.cos(ph), mp.sin(th)*mp.sin(ph), mp.cos(th)]; xi = sum(p*w for p, w in zip(beta(z), n)); r = R(t, z); A = dz(lambda s: R(t, s), z)+r*xi; rho2 = 2*3*lam*q(z)**2*(dz(q, z)+q(z)*xi)/(r*r*A); E = einstein(x); T = mp.zeros(4); T[0, 0] = rho2
print('1. G - 8 pi rho u u, наибольшая компонента:', mp.nstr(max(abs(v) for v in E-T), 3), '; 8 pi rho =', mp.nstr(rho2, 6), '; смещение beta =', [mp.nstr(b, 3) for b in beta(z)])
b = M('.05'); z0 = M('.6'); k = kf(z0); S = lambda t: b*a(t, z0); w = mp.diff(S, t); Ek = mp.sqrt(1-k*b*b); m = lam*b**3; F = 1-2*m/S(t); print('2. стык: E^2 - F - w^2 =', mp.nstr(Ek**2-F-w*w, 3), '; S\'\' + m/S^2 =', mp.nstr(mp.diff(S, t, 2)+m/S(t)**2, 3)); vb = 1/(Ek-w); P = 1/(Ek*(Ek-w)); print('   входящая карта на трубке минус пыль: tt, ts, ss', *(mp.nstr(c, 2) for c in (-F/Ek**2-(-1+w*w/Ek**2), -F*P/Ek+1/Ek+w/Ek**2, -F*P*P+2*P-1/Ek**2)))
mp.mp.dps = 20; L = 1; ap = [dz(lambda s: a(tt, s), M('.5'), M(10)**-5) for tt in (M(0), M('.5'), M(1))]; print('4. a\' в начале, середине и конце при z = 0,5:', *(mp.nstr(c, 4) for c in ap), '(условие C3 на концах', bool(ap[0] >= 0 and ap[2] >= 0), ')')
print('3. слои: наибольшее расхождение радиусов сфер с одинаковой меткой массы и масс внутри одинакового радиуса, t = 0,5')
zz = np.linspace(0, 1, 1025); aa = np.array([float(a(M('.5'), M(float(s)))) for s in zz]); qq = zz+zz**3/5
for N in (8, 16, 32, 64, 128): i = np.minimum(np.ceil(zz*N), N).astype(int)*(1024//N); print(f'   N = {N}: {abs(qq*aa[i]-qq*aa).max():.2e}', end='')
print()
