#!/usr/bin/env python3
"""B13. Независимая проверка NAMES_CHOICE_RU.md. Нужен numpy. Запуск: python3 -B check.py"""
import numpy as np
rng = np.random.default_rng(13)
def ricci(g, u, h=1e-3):
    """Риччи метрики g(u), координата 0 есть u. Производные разностями четвёртого порядка."""
    d = lambda f: (f(u-2*h)-8*f(u-h)+8*f(u+h)-f(u+2*h))/(12*h)
    def gam(v):
        q = lambda s: g(v+s*h); D = np.zeros((4, 4, 4)); D[0] = (q(-2)-8*q(-1)+8*q(1)-q(2))/(12*h)
        return .5*np.einsum('ad,dbc->abc', np.linalg.inv(g(v)), np.einsum('bdc->dbc', D)+np.einsum('cdb->dbc', D)-D)
    G = gam(u); dG = np.zeros((4,)*4); dG[0] = d(gam)
    return np.einsum('aabc->bc', dG)-np.einsum('caba->bc', dG)+np.einsum('aad,dbc->bc', G, G)-np.einsum('acd,dba->bc', G, G)
def expm(m):
    w, v = np.linalg.eig(m); return (v@np.diag(np.exp(w))@np.linalg.inv(v)).real
def one():
    print('решения одной координаты строятся по формулам пунктов 3 и 4, уравнения проверяются полным тензором Риччи')
    bad = ctl = 0.
    for _ in range(40):                      # w = w0 + a u, h = h0 exp(c s), ds = du/w, h0 c симметрична, tr c = a
        while True:
            h0 = np.diag([-1., 1, 1])+.2*(lambda m: m+m.T)(rng.normal(size=(3, 3))); w0 = -np.linalg.det(h0); q = .3*rng.normal(size=(3, 3)); c = np.linalg.solve(h0, q+q.T); a = np.trace(c)
            f2 = (a*a-np.trace(c@c))/12      # (wPhi')^2, сумма по мерным полям
            if w0 > .5 and .05 < abs(a) < 1 and f2 > .01 and abs(np.linalg.eigvals(c)).max() < 3: break
        def g(u): m = np.zeros((4, 4)); h = h0@expm(c*np.log((w0+a*u)/w0)/a); m[1:, 1:] = (h+h.T)/2; m[0, 0] = -1/np.linalg.det(h); return m
        u = .1; R = ricci(g, u); T = np.zeros((4, 4)); T[0, 0] = 3*f2/(w0+a*u)**2; z = abs(T).max(); bad = max(bad, abs(R-T).max()/z); ctl = max(ctl, abs(R-1.1*T).max()/z)
    print(f'   w без нуля, 40 решений с полем: наибольшая относительная ошибка {bad:.0e}, при источнике на 10% больше {ctl:.0e}')
    bad = 0.
    for _ in range(40):                      # w = u: световая координата в нуле, h линейна; линейная смена имён берётся случайной
        A = np.eye(3)+.2*rng.normal(size=(3, 3)); A /= np.cbrt(np.linalg.det(A))
        def g(u): m = np.zeros((4, 4)); m[1:, 1:] = A.T@np.diag([-u, 1., 1.])@A; m[0, 1:] = A.T@np.array([1, 0, 0.]); m[1:, 0] = m[0, 1:]; return m
        bad = max(bad, abs(ricci(g, 0.)).max(), abs(ricci(g, .3)).max())
    print(f'   w = u с нулём внутри окна, h линейна: наибольшая ошибка {bad:.0e}')
if __name__ == '__main__': one()
