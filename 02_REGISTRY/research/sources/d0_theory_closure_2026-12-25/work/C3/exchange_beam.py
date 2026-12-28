"""Finite identities for (4632)-(4667). No evolution of B19 is simulated."""

from fractions import Fraction as F

import sympy as sp


def focus():
    # A real transverse focus followed by two coupled real symplectic shears.
    I = sp.eye(3)
    O = sp.zeros(3)
    J = O.row_join(I).col_join((-I).row_join(O))
    D = sp.diag(0, 1, 0)
    R = (I-D).row_join(D).col_join((-D).row_join(I-D))
    C = sp.Matrix([[2, 1, -2], [1, 0, 5], [-2, 5, 1]])
    E = sp.Matrix([[1, 0, 1], [0, 2, -3], [1, -3, 4]])
    shear1 = I.row_join(C).col_join(O.row_join(I))
    shear2 = I.row_join(O).col_join(E.row_join(I))
    assert R[:3, :3].det() == 0
    for S in [R, shear1*R, shear2*shear1*R]:
        assert S.T*J*S == J
        Y, P = S[:3, :3]+sp.I*S[:3, 3:], S[3:, :3]+sp.I*S[3:, 3:]
        assert (Y.T*P-P.T*Y).applyfunc(sp.expand) == O
        assert (Y.H*P-P.H*Y).applyfunc(sp.expand) == 2*sp.I*I
        assert sp.expand(Y.det()) != 0
        M = (P*Y.inv()).applyfunc(sp.simplify)
        assert M == M.T
        assert (M.applyfunc(sp.im) - Y.inv().H*Y.inv()).applyfunc(sp.simplify) == O
    print("4644: real transverse rank 2 at focus; complex rank 3, both conserved forms and Im(M) checked on 3 flows")


def phase():
    # H=beta(z) q + c(z) sqrt(p^2+q^2); z is transverse.
    # y1=t, z=0, (p,q)=(1,0). Use the full null symbol separately.
    z, m, b, a, d, u, v = sp.symbols("z m b a d u v")
    beta = u*z+v*z**2
    speed = 1+a*z**2+d*z**3
    q = m*z+b*z**2/2
    md = -(2*a+2*u*m+m*m)
    bd = -(6*d+6*v*m+3*b*(u+m))
    kt = -1+md*z**2/2+bd*z**3/6
    symbol = (speed**2*(1+q*q)-(kt+beta*q)**2).expand()
    assert all(symbol.coeff(z, j) == 0 for j in range(4))
    assert symbol.coeff(z, 4) != 0
    # Omitting the cubic transport term leaves a real error for generic data.
    bad = (speed**2*(1+q*q)-(kt+b*(u+m)*z**3/2+beta*q)**2).expand()
    assert sp.factor(bad.coeff(z, 3)) == b*(u+m)
    # In this model L=-D_tt-2 beta D_tz+c^2 D_11+(c^2-beta^2)D_zz.
    # Compute both coefficients of 2 g(dphi,dA)+(g:d2phi) A along the ray.
    w, w1 = sp.symbols("w w1")
    wt0 = -m*w/2
    wt1 = -(b*w+(2*u+3*m)*w1)/2
    wt = wt0+z*wt1
    # Any second time derivatives of m and b enter at order >= 2.
    tensor = -kt*wt-beta*(kt*w1+q*wt)+(speed**2-beta**2)*q*w1
    trace = -2*beta*kt.diff(z)+(speed**2-beta**2)*q.diff(z)
    tr = (2*tensor+trace*(w+w1*z)).expand()
    assert all(tr.coeff(z, j) == 0 for j in range(2))
    print("4643-4647: null symbol zero through degree 3, transport through 1; dropped term leaves b*(m + u)")


def power():
    # Keep exactly the powers of lambda. Logarithms are counted separately.
    width = F(-1, 2)
    vol = 3*width/2
    assert 2+4*width == 1+2*width == 0
    assert 2+3*width == 1+width == F(1, 2)
    escale = [-2+j+vol for j in range(4)]
    nscale = [(-2+1)+(-2+1+j+vol) for j in range(4)]
    assert escale == nscale
    point = [(escalo+escalhi)/2 for escalo, escalhi in zip(escale, escale[1:])]
    assert point == [F(-9, 4), F(-5, 4), F(-1, 4)]
    assert point[2]+F(1, 2) > 0
    for p in [2, 5, 1000, 10**8]:
        assert 3*width/p < 2*width/p < 0
    print("4655-4656: pointwise powers", ", ".join(map(str, point))+
          "; degree-2 phase alone gives +1/4 in this bound")


def read():
    # Positive L0, nonzero shift. Check the dual ellipsoid and its light cone.
    gamma = sp.diag(4, 9, 16)
    U = sp.diag(1, sp.Rational(2, 3), sp.Rational(1, 2))
    shift = sp.Matrix([sp.Rational(1, 7), -sp.Rational(1, 9), 0])
    G = sp.diag(-4, 0, 0, 0)
    X = shift.row_join(sp.eye(3))
    G += X.T*gamma*X
    p = sp.Matrix([2, 3, 2])
    a = sp.sqrt((U.T*p).dot(U.T*p))
    k = sp.Matrix([shift.dot(p)-a, *p])
    tangent = G.inv()*k
    assert tangent.dot(k) == 0 and k[0] != 0
    assert tangent[1:, :]/tangent[0] == -shift+U*(U.T*p)/a
    # Differentiate the metric of X = Id + A cos(k.x) through its Hessian
    # at the origin. The map A -> the time derivative is injective.
    blocks = []
    t = sp.Symbol("t", real=True)
    for j in range(4):
        e = sp.eye(4)[:, j]
        jac = sp.eye(4)-e*k.T*sp.sin(k[0]*t)
        deriv = (jac.T*G*jac).diff(t).subs(t, 0)
        assert deriv == -k[0]*(k*(G*e).T+G*e*k.T)
        blocks.append(deriv.reshape(16, 1))
    B = sp.Matrix.hstack(*blocks)
    assert B.rank() == 4
    z = B*sp.Matrix([1, sp.I, 1-sp.I, 2])
    assert (z.H*z)[0].expand() == sp.re(z).dot(sp.re(z))+sp.im(z).dot(sp.im(z))
    print("4636, 4662: shifted null ray; response rank 4; sum of two phase squares equals full squared norm")


def windows():
    # The exact minimum of an interval intersection occurs at an endpoint
    # of linearity of the overlap function. Compute those endpoints.
    lo, hi, kappa = F(4, 5), F(3, 2), F(1, 15)
    L, c = 10*kappa/lo, kappa/(10*hi)
    assert F(49, 50)*F(5, 2)*kappa-F(51, 50)*hi*c >= F(9, 4)*kappa
    assert F(51, 50)*F(5, 2)*kappa < min(F(11, 4)*kappa, F(1, 3))
    assert L/2 > 5*kappa/(2*lo) and 5*kappa/(2*hi) > c
    end = L*F(46, 5)
    intervals = [(L*(i+F(1, 2))-c, L*(i+F(1, 2))) for i in range(9)]
    pts = {F(0), end}
    for a, b in intervals:
        pts.update([a, b])
    cases = [(x, y) for x in pts for y in pts if y-x >= 4*L]
    cases += [(x, x+4*L) for x in pts if x+4*L <= end]
    cases += [(y-4*L, y) for y in pts if y >= 4*L]
    def frac(x, y):
        return sum(max(0, min(y, b)-max(x, a)) for a, b in intervals)/(y-x)
    assert min(frac(x, y) for x, y in cases) >= c/(2*L) > 0
    assert frac(0, L/4) == 0
    print("4641, 4666: ring margins and", len(cases),
          "interval vertices; certified fraction in this test", c/(2*L))


if __name__ == "__main__":
    focus()
    phase()
    power()
    read()
    windows()
