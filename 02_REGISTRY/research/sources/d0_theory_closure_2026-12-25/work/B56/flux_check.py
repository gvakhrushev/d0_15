"""К B56. Свой счёт потока J_r из B4-09/HIDDEN_RU.md: J(A) = sum_rt int d_r chi c_A^rt(omega_t), A = const, phi = 1.
Метрика задана 1-формами репера theta(x) в каких угодно именах; берётся рамка E(g): временная ось вдоль нормали к слоям, пространственный корень из h.
Связь считается заново из формулы Кошуля. Предел r -> 0. Единица: на единицу времени и длины вдоль места."""
import itertools, numpy as np
np.seterr(all='ignore')                                    # ложные предупреждения умножения матриц на macOS, конечность проверяется
eta = np.diag([1., -1, -1, -1]); I4 = np.eye(4)
def Eg(th):
    """метрика g = th^T eta th, рамка: e^0 = N dt, e^i = корень(h)(dx + b dt)"""
    g = np.einsum('...ai,ab,...bj->...ij', th, eta, th); h = -g[..., 1:, 1:]; w, V = np.linalg.eigh(h); assert (w > 0).all(), 'слой не пространственный'
    s = np.einsum('...ik,...k,...jk->...ij', V, np.sqrt(w), V); b = -np.linalg.solve(h, g[..., 0, 1:][..., None])[..., 0]; N2 = g[..., 0, 0]+np.einsum('...i,...ij,...j->...', b, h, b)
    e = np.zeros_like(g); e[..., 0, 0] = np.sqrt(N2); e[..., 1:, 1:] = s; e[..., 1:, 0] = np.einsum('...ij,...j->...i', s, b); return e
def omega(e, x, d):
    D = np.stack([(-e(x+2*d*I4[m])+8*e(x+d*I4[m])-8*e(x-d*I4[m])+e(x-2*d*I4[m]))/(12*d) for m in range(4)], -3)   # D[m, a, n] = d_m e^a_n
    E = e(x); b = np.linalg.inv(E); F = np.einsum('...man->...amn', D)-np.einsum('...nam->...amn', D)
    f = np.einsum('aq,...qmn,...mb,...nc->...abc', eta, F, b, b)                                            # f_{a bc} = (de_a)(b, c)
    w = -.5*(np.einsum('...cab->...abc', f)-np.einsum('...abc->...abc', f)+np.einsum('...bac->...abc', f))    # w_{ab c}: проверяется ниже
    W = np.einsum('ap,...pbc,...cm->...mab', eta, w, E)
    R = np.einsum('...man->...amn', D)+np.einsum('...mab,...bn->...amn', W, E); err = abs(R-np.swapaxes(R, -1, -2)).max(); return W, err/abs(D).max()
def cval(e, W):
    """c^rt(omega_t) = det e b^r omega_t eta b^t"""
    b = np.linalg.inv(e); M = (W@eta@np.swapaxes(b, -1, -2)[..., None, :, :])                               # M[t, a, t']
    return np.linalg.det(e)[..., None, None]*(b@np.swapaxes(np.einsum('...tat->...ta', M), -1, -2))
def flux(e, codim, r, shape=None, prof=0):
    q, wq = np.polynomial.legendre.leggauss(20); q = 1.5+q/2; wq = wq/2
    dchi = -30*(q-1)**2*(2-q)**2 if prof == 0 else -1.+0*q                          # два разных профиля срезки
    if codim == 3: c, wc = np.polynomial.legendre.leggauss(20); f = (np.arange(40)+.5)*np.pi/20; n = np.array([(0, np.sqrt(1-a*a)*np.cos(t), np.sqrt(1-a*a)*np.sin(t), a) for a in c for t in f]); wn = np.repeat(wc, 40)*np.pi/20
    if codim == 2: f = (np.arange(120)+.5)*np.pi/60; n = np.stack([0*f, np.cos(f), np.sin(f), 0*f], 1); wn = 0*f+np.pi/60
    if codim == 1: n = np.array([[0, 1., 0, 0], [0, -1., 0, 0]]); wn = np.ones(2)
    P = np.eye(4) if shape is None else shape                                                               # оболочка |P^-1 x| = r q
    x = r*q[:, None, None]*(n@P.T); nr = n@np.linalg.inv(P); w = r**(codim-1)*q[:, None]**(codim-1)*(wq*dchi)[:, None]*wn*np.linalg.det(P)
    E = e(x); W, err = omega(e, x, r*1e-3); J = np.zeros((4, 4)); eps = 1e-5
    for i, k in itertools.product(range(4), repeat=2):
        A = np.zeros((4, 4)); A[i, k] = eps; dc = (cval(E+A@E, W)-cval(E-A@E, W))/(2*eps); J[i, k] = (np.einsum('...r,...rt->...', np.broadcast_to(nr, x.shape), dc)*w).sum()
    return J, err
def full(x, B): E = np.zeros(x.shape+(4,)); E[...] = I4; B(E); return E
def R(x, k): return np.sqrt((x[..., 1:1+k]**2).sum(-1))
def schw(dT=lambda r: 0*r, sp=0):
    """масса 1, падающие наблюдатели; время T = t' + H(r), dT = H'; sp: r-имена X = |p|^sp p"""
    def th(x):
        rho = R(x, 3); n = x[..., 1:]/rho[..., None]; r = rho**(1+sp); v = np.sqrt(2/r); t = np.zeros(x.shape+(4,))
        Tr = np.zeros(x.shape+(4,)); Tr[..., 0, 0] = 1; Tr[..., 1:, 1:] = (rho**sp)[..., None, None]*(np.eye(3)+sp*n[..., None]*n[..., None, :]); Tr[..., 0, 1:] = (dT(r)*(1+sp)*rho**sp)[..., None]*n
        L = np.zeros_like(Tr); L[...] = I4; L[..., 1:, 0] = n*v[..., None]; return L@Tr
    return lambda x: Eg(th(x))
def flat_time(H): return lambda x: Eg(full(x, lambda E: E.__setitem__((Ellipsis, 0, slice(1, 4)), H(R(x, 3))[..., None]*x[..., 1:]/R(x, 3)[..., None])))
def cone(al, names=None):
    """угол 2 pi al около оси; names: время t = t' + dt(x, y), сдвиг z = z' + dz(x, y), однородные первой степени"""
    def th(x):
        z = x[..., 1:3]; r = R(x, 2); n = z/r[..., None]; m = np.stack([-n[..., 1], n[..., 0]], -1); E = np.zeros(x.shape+(4,)); E[...] = I4
        E[..., 1:3, 1:3] = n[..., None]*n[..., None, :]+al*m[..., None]*m[..., None, :]
        if names:
            f = np.arctan2(z[..., 1], z[..., 0]); (a, da), (c, dc) = names(f); E[..., 0, 1:3] = a[..., None]*n+da[..., None]*m; E[..., 3, 1:3] = c[..., None]*n+dc[..., None]*m
        return E
    return lambda x: Eg(th(x))
def wall(k, c, y0=0.):
    """ds^2 + (1 + k|s|)^2 dy^2, стена s = 0; имена y = y' + f(y')|s|, f = 2 tg(c y'/2)"""
    def th(x):
        s, yp = x[..., 1], x[..., 2]+y0; f, df = 2*np.tan(c*yp/2), c/np.cos(c*yp/2)**2; E = np.zeros(x.shape+(4,)); E[...] = I4; F = 1+k*abs(s)
        E[..., 2, 2] = F*(1+df*abs(s)); E[..., 2, 1] = F*f*np.sign(s); return E
    return lambda x: Eg(th(x))
if __name__ == '__main__':
    ok = True; RR = (.1, .01, .001); far = np.diag([1, 1.5, .8, .6])
    def show(name, e, cod, test, scale=1, **kw):
        global ok
        v = [flux(e, cod, r, **kw) for r in RR]; m = [abs(a[0]).max()*scale for a in v]; bad = max(a[1] for a in v); g = test(m) and bad < 1e-5 and np.isfinite(m).all(); ok &= g
        print('  %-58s %9.3g %9.3g %9.3g  ошибка связи %.0e%s' % (name, *m, bad, '' if g else '  <-- не то')); return v[-1][0]
    big = lambda x: lambda m: abs(m[-1]/x-1) < .02
    zero = lambda m: m[-1] < 2e-2*max(1, m[0]) and m[-1] < .2*m[0]+1e-6
    print('Наибольшая составляющая потока, r = 0,1; 0,01; 0,001'); print('Масса 1, 8 pi = %.2f' % (8*np.pi))
    show('падающие наблюдатели', schw(), 3, big(8*np.pi)); show('то же, вытянутая оболочка', schw(), 3, big(8*np.pi), shape=far); show('то же, другой профиль срезки', schw(), 3, big(8*np.pi), prof=1)
    show('имена r = rho^2', schw(sp=1), 3, lambda m: True)
    show('время T = t + r/2', schw(lambda r: .5+0*r), 3, lambda m: True); show('время Керра-Шилда', schw(lambda r: -np.sqrt(2/r)/(1+np.sqrt(2/r))*-1), 3, lambda m: True)
    print('Плоская область, источника нет')
    show('линия, время T = t + r/2, буквы ограничены', flat_time(lambda r: .5+0*r), 3, zero)
    show('линия, время T = t + r - r^3/3, буст растёт', flat_time(lambda r: 1-r**2), 3, lambda m: m[-1] > 1)
    nm = lambda f: ((.3*np.cos(2*f), -.6*np.sin(2*f)), (.3*np.sin(2*f), .6*np.cos(2*f)))
    show('поверхность, T и z сдвинуты на r cos2f, r sin2f', cone(1., nm), 2, lambda m: m[-1] > .01); show('нить, угол 0,8', cone(.8), 2, big(.4*np.pi))
    show('стена, имена со сдвигом f(y)|s|', wall(0., .5), 1, lambda m: m[-1] > .1)
    print('Стена с источником, наклон 1/2'); show('хорошие имена', wall(.5, 0.), 1, lambda m: m[-1] > .1)
    for c in (.5, -.5, 1.): show('имена со сдвигом, c = %.1f' % c, wall(.5, c), 1, lambda m: m[-1] > .1)
    for y in (0., .4, .8): show('имена со сдвигом, c = -1, место y = %.1f' % y, wall(.5, -1., y), 1, zero)
    print('все ожидания выполнены:', bool(ok))
