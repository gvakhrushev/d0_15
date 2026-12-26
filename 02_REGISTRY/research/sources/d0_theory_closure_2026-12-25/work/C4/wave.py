"""C4. Строка из LINE_GROWTH_TASK_RU. Два знака фазы и контроль направления."""
import numpy as np
import sympy as sp


def principal():
    # Собственные вычисления над Q(sqrt(5)), sin k = c P.
    c = -1/sp.sqrt(5)
    P, Q = sp.Matrix([-1, -2]), sp.Matrix([-sp.Rational(1, 4), 1])
    s = c*P
    C = sp.Matrix([2, -1])/sp.sqrt(5)
    W = sp.Matrix([P[1]*C[0], -P[0]*C[1]])
    assert all(r*r+t*t == 1 for r, t in zip(s, C))
    assert Q.dot(W) == 0
    assert Q[0]*P[1]-Q[1]*P[0] == sp.Rational(3, 2)
    assert all(Q.dot(d)*P.dot(d) != 0 for d in (sp.Matrix([1, 0]), sp.Matrix([0, 1]),
                                                  sp.Matrix([1, 1]), sp.Matrix([1, -1])))
    x, y = sp.symbols('x y')
    b = sp.Function('b')(x, y)
    a = sp.Function('a')(x, y)
    q = sp.symbols('q0 q1')
    p = b*P
    J = q[0]*p[1]-q[1]*p[0]
    conv = lambda f: C[0]*f[1].diff(x)-C[1]*f[0].diff(y)
    xm = -sp.I*(s[0]*q[1]-s[1]*q[0])*a/J
    xp = sp.I*(s[0]*p[1]-s[1]*p[0])*a/J
    assert xp == 0 and sp.cancel(xm-sp.I*c*a/b) == 0
    xp1 = conv(p*a)/J
    rho1 = sp.I*(q[1]*s[0]-q[0]*s[1])*xp1 - (p[1]*C[0]*xm.diff(x)-p[0]*C[1]*xm.diff(y))
    target = -2*sp.I*c*W.dot(sp.Matrix([a.diff(x), a.diff(y)]))
    assert sp.cancel(rho1-target) == 0
    print('sin k =', s.T.tolist()[0], 'cos k =', C.T.tolist()[0])
    print('W =', W.T.tolist()[0], 'W.Q = 0, det(Q,P) = 3/2')
    print('leading X+ = 0, X- = i c a/b, rho/h^2 = -2 i c W.grad(a) + O(h)')


def sample(h, wrong):
    # Прямые сдвиги на бесконечной сетке. Рабочие точки не зависят от h.
    # У имён есть ненулевая смешанная производная, q меняется и вдоль полосы.
    xx, yy = np.meshgrid(np.arange(-8, 9)/32, np.arange(-8, 9)/32, indexing='ij')
    yy = xx/4 + yy/4
    p = (2+1j)/np.sqrt(5)
    q = ((1 if wrong else -1)+2j)/np.sqrt(5)
    origin = (0, 0)

    def at(site):
        return xx+h*site[0], yy+h*site[1]

    def u(site):
        x, y = at(site)
        t = -x-2*y
        return t+.07*np.sin(5*t)

    def v(site):
        x, y = at(site)
        z = y-x/4
        return z/(1+.35*np.cos(7.5*x))+.04*z*z*np.sin(4*x)

    def beta(site):
        x, y = at(site)
        return h*np.cos(9*(y-x/4))*p**site[0]*q**site[1]

    def move(site, r, step):
        return (site[0]+step*(r == 0), site[1]+step*(r == 1))

    def D(f, site, r):
        return (f(move(site, r, 1))-f(move(site, r, -1)))/2

    def C(f, site):
        return D(lambda s: D(f, s, 1)*beta(s), site, 0)-D(lambda s: D(f, s, 0)*beta(s), site, 1)

    def vol(site):
        return D(v, site, 0)*D(u, site, 1)-D(v, site, 1)*D(u, site, 0)

    def minus(site):
        return -C(v, site)/vol(site)

    def plus(site):
        return C(u, site)/vol(site)

    def wedge(f, g):
        return D(f, origin, 1)*D(g, origin, 0)-D(f, origin, 0)*D(g, origin, 1)

    rho = wedge(v, plus)-wedge(u, minus)
    t = -xx-2*yy
    a = np.cos(9*(yy-xx/4))
    lead = -1j*a/(np.sqrt(5)*(1+.35*np.cos(5*t)))
    assert vol(origin).min() > h*h/3
    return max(abs(rho/h**2).flat), max(abs(plus(origin)).flat), max(abs(minus(origin)-lead).flat)


def main():
    principal()
    print('direct stencil, maxima at 289 sites. Last column flips only cos(k1)')
    print(' j    |rho|/h^2        |X+|      |X--lead|       control')
    previous = None
    for j in [7, 9, 11, 13, 15, 17]:
        a = sample(2.**-j, False)
        b = sample(2.**-j, True)
        print(f'{j:2}', '  '.join(f'{v:12.6g}' for v in (*a, b[0])))
        if previous is not None:
            assert all(3.7 < p/q < 4.3 for p, q in zip(previous, a))
        previous = a
    assert a[0] < .002 and b[0] > 1


if __name__ == '__main__':
    main()
