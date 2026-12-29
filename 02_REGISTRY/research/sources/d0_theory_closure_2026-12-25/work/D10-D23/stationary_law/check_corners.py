"""Д19. Вычисления для CORNERS_RU и граница скалярной леммы."""
from itertools import product

import sympy as sp

R = sp.Rational


def zero(expr):
    if isinstance(expr, sp.MatrixBase):
        for x in expr:
            zero(x)
    else:
        assert sp.cancel(expr) == 0, expr


def sym(n, name):
    return sp.Matrix(n, n, lambda i, j: sp.Symbol(f"{name}{min(i,j)}{max(i,j)}"))


def test_corner():
    # Ось 0. Прямая свёртка без подстановки неравенств.
    A, P = sym(3, "a"), sym(3, "p")
    a, M, m = A[0, 0], A[1:, 1:], A[1:, 0]
    L = M - m*m.T/a
    zero((A.inv())[1:, 1:] * L - sp.eye(2))
    zero(1 - 1/(a*A.inv()[0, 0]) - m.dot(M.inv()*m)/a)
    v = sp.Matrix(sp.symbols("v1:3"))
    w = sp.Matrix(sp.symbols("w1:3"))
    xi = sp.Symbol("xi")
    beta = sp.Matrix(sp.symbols("b0:3"))
    ai, eta = beta[0], beta[1:, 0]
    axis = beta.col_join(sp.ones(1, 1))
    W = sp.zeros(4)
    Z = sp.zeros(4)
    W[0, 1:3] = w.T
    W[0, 3] = ai*xi
    W[1:3, 3] = 2*ai*w + (a-ai**2)*v
    Z[0, 1:3] = v.T
    Z[0, 3] = xi
    Z[1:3, 3] = w
    mats = [W-W.T, sp.zeros(4), sp.zeros(4), Z-Z.T]

    def q2(D):
        return sp.expand(sum((mats[i]*D*mats[j]-mats[j]*D*mats[i])[i, j]
                             for i, j in product(range(4), repeat=2))/2)

    Y = w-ai*v
    b = mats[3][:3, :]*axis
    zero(b[0]-xi-eta.dot(v))
    zero(b[1:, 0]-Y)
    Wsp = mats[3][:3, :3]
    zero(-sp.trace(A*Wsp*A*Wsp)/2-a*v.dot(L*v))
    zero(q2(sp.diag(P, 0)) -
         (Y.dot(P[1:, 1:]*Y)-a*v.dot(P[1:, 1:]*v)+xi*Y.dot(P[1:, 0])))
    raw = eta.dot(Y)**2 - a*b[0]*eta.dot(v)
    zero(q2(axis*axis.T)-raw)
    # Вычитаем ровно строки на самом углу, без ограничения (3) Д4.
    zero(raw + a*v.dot(L*v)
         - (eta.dot(Y)+m.dot(v))*(eta.dot(Y)-m.dot(v))
         - a*v.dot(M*v-eta*b[0]))
    zero(b.dot(A*b)-Y.dot(L*Y)-(a*b[0]+m.dot(Y))**2/a)
    print("Q/2: all spatial probes, time probe, Schur complement, projected boosts")


def test_projection():
    # Ось e' выбрана первой, c0=(p,0), c1=(0,s).
    p, s, x, t, f, k, bstar = sp.symbols("p s x t f k bstar")
    d = 1-p**2
    u, c = sp.Matrix([-p*t, x]), sp.Matrix([p, s])
    rot = f*d*t*t
    perp2 = u.dot(u)-c.dot(u)**2
    para2 = (t+c.dot(u))**2
    base = u.dot(u)+(1-f)*t*c.dot(u)-f*t**2+(3+bstar)*rot
    total = base+k*para2+(perp2+(1+bstar)*rot)/3
    # T², Z'² и TZ' обходятся без выбора знака корня.
    tt, zz, tz = t*t*d, (s*x)**2/d, t*s*x
    alpha = k*d+(1-d)/3
    zero(base-(x*x+(1-f)*tz+(2+bstar)*f*tt))
    zero(para2-d*(tt+2*tz+zz))
    zero(perp2-x*x+zz-(1-d)*(tt+2*tz+zz))
    zero(total-(R(4, 3)*x*x-(R(1, 3)-alpha)*zz
                +(1-f+2*alpha)*tz+((7+4*bstar)*f/3+alpha)*tt))
    z = sp.Symbol("r2")
    gap = 4*(R(7, 3)*f+k)*(R(4, 3)-(R(1, 3)-k)*z)-(1-f+2*k)**2*z
    for weight, cut in [(R(1, 7), R(16, 37)), (R(1, 3), R(16, 25))]:
        line = gap.subs({f: 0, k: weight})
        zero(line.subs(z, cut))
        assert line.subs(z, 0) > 0 and line.subs(z, 1) < 0
    full = gap.subs({k: R(1, 7), z: 1})
    zero(full+f**2-R(278, 21)*f+1)
    assert min(full.subs(f, t0) for t0 in (R(2, 25), 13)) > 0
    # Вне порога отрицателен именно нижний барьер.
    assert total.subs({f: 0, bstar: 0, x: 1, p: 0, s: R(9, 10),
                       t: -4, k: R(1, 7)}) < 0
    print("Projection and determinant: r^2 = 16/37 or 16/25. Negative control outside")


def test_tree():
    # Один и тот же выпуск, общий частотный тор. Восемь ветвей и
    # поддерево с нулевой i-координатой. Проверка крайних поколений.
    d = 5
    period = 2**(d+1)
    used = set()
    for i in range(3):
        for m in range(1, d+1):
            n = 2**m
            step = period//(2*n)
            cnt = 0
            for key in product(range(n), repeat=3):
                q = tuple(step*(2*k+(j != i)) for j, k in enumerate(key))
                assert q not in used
                used.add(q)
                assert tuple(n*u % period for u in q) == tuple(
                    (period//2)*(j != i) for j in range(3))
                cnt += q[i] == 0
            assert cnt == 4**m
    for n in (4, 8):
        for r in range(1, 33):
            tail = R(1, n-1)-sum(R(1, n**m) for m in range(1, r))
            assert tail == R(1, n**(r-1)*(n-1))
            assert tail <= R(2, 4**r)
    print("Descendants: disjoint, 4^m vs 8^m checked to depth", d)
    print("Sums: 1/3 and 1/7, bounded end error")


def test_torus():
    dv, v, a, u, h = sp.symbols("dv v a u h", nonzero=True)
    zero(2*(v*u+a*dv/2)**2-(2*v**2*u**2+2*a*v*u*dv+a**2*dv**2/2))
    # На плоском торе для h=u^4 m после интегрирования по частям.
    zero(8*u**2*dv**2 + 8*h*(h*v**2+2*u*v*dv)-8*(u*dv+v*h)**2)
    zero(8*u**2*(-h/u**2)**2 + 8*h*(h/u**2+2*(-h/u**2)))
    print("Scalar curvature form: coefficient a^2/2 and equality at 8")


if __name__ == "__main__":
    test_corner()
    test_projection()
    test_tree()
    test_torus()
