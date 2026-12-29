"""Exact controls for the two limiting multipoles, one-sided estimates and time jets."""

from fractions import Fraction as Q

import sympy as sp


def time_and_scales():
    t = sp.Symbol("t")
    v = 7-2*t+3*t**2-4*t**3
    ext = 3*v.subs(t, -t)-2*v.subs(t, -2*t)
    for j in (0, 1):
        assert ext.diff(t, j).subs(t, 0) == v.diff(t, j).subs(t, 0)
    assert v.subs(t, -t).diff(t).subs(t, 0) != v.diff(t).subs(t, 0)
    for j in range(1, 33):
        nu = 1+Q(1, 3*j)
        d = Q(1, j)
        p = 2-d/4
        assert 1 < nu < Q(3, 2)
        assert Q(3, 2) < p < 2
        assert (p+2+d)/2 == 2+3*d/8
        assert 2*p > 2+d > 2
        assert 1-p/2 == d/8
        assert Q(3, 2) >= 1+d/2
    # At the borderline for (3987) every geometric layer would cost one.
    assert sum(2**(k*(Q(3, 2)-Q(3, 2))) for k in range(20)) == 20
    # Likewise the volume term in the first moment would have no margin at 2.
    assert sum(Q(2)**(2*k)*Q(2)**(-2*k) for k in range(20)) == 20
    print("3986/4009: matching first jet, 32 weight pairs, both borderline layer sums 20")


def divergence():
    x = sp.Matrix(sp.symbols("x y z"))
    a = sp.Matrix([[3+x[0], 1, 0], [1, 5, 1], [0, 1, 3-x[2]]])
    a0 = a.subs(dict.fromkeys(x, 0))
    shift = sp.Matrix([x[1], x[2]**2, 1-x[0]])
    H, w = x[0]*x[1]**2+x[2]**2, x[1]*x[2]**2-x[0]**2
    q = sp.Matrix([H.diff(u) for u in x])
    J = a*q+2*shift*(w-7)

    def div(F):
        return sum(F[i].diff(y) for i, y in enumerate(x))

    for k in range(3):
        M = x[k]*J-a0[:, k]*(H-11)
        rhs = ((a-a0)*q)[k]+2*shift[k]*(w-7)
        assert sp.expand(div(M)-x[k]*div(J)-rhs) == 0
        assert sp.expand(div(M)-x[k]*div(J)-(a*q)[k]-2*shift[k]*(w-7)) != 0
    print("4007: 3 divergence identities with shift and variable matrix, omitted correction detected")


def multipoles():
    # Integrate the pullback on the unit sphere in Z. The six points are
    # exact for degrees <=2. Normal derivatives reduce to degree one first.
    P = sp.Matrix([[2, Q(1, 3), 0], [Q(1, 4), 1, Q(-2, 5)], [0, 0, Q(3, 2)]])
    A = P*P.T
    assert P.det() > 0 and A[0, 1]
    modes = sp.eye(4)
    matrix = sp.zeros(4)
    without = sp.zeros(4)
    directions = [sign*sp.eye(3)[:, j] for sign in (-1, 1) for j in range(3)]
    for j in range(4):
        mono = modes[0, j]
        dip = modes[1:4, j]
        for n in directions:
            X = P*n
            normal = P.det()*P.inv().T*n
            value = mono+dip.dot(n)
            grad = P.inv().T*(-mono*n+dip-3*dip.dot(n)*n)
            flux = normal.dot(A*grad)
            assert flux == P.det()*(-mono-2*dip.dot(n))
            matrix[0, j] += flux/6
            matrix[1:4, j] += (X*flux-A*normal*value)/6
            without[1:4, j] += X*flux/6
    assert matrix == -P.det()*sp.diag(1, P)
    assert matrix.rank() == 4 and matrix[0, 1:4] == sp.zeros(1, 3)
    assert 3*without[1:4, 1:4] == 2*matrix[1:4, 1:4]
    print("4005/4013: anisotropic monopole and dipole matrix / (4*pi) = -det(P)*diag(1,P), rank 4")
    print("4012: omitting the value term leaves 2/3 of the dipole coefficient")


def coordinate_start():
    # Independent differentiation of the pullback for a moving spacetime map.
    t, x, y = sp.symbols("t x y")
    Y = sp.Matrix([t, x, y])
    X = sp.Matrix([x, y])
    p = 2+x+y**2
    beta = sp.Matrix([x-1, 2*y+3*x])
    D1 = sp.Matrix([p, *beta])
    D2 = sp.Matrix([x*y, 1+x, y])
    G = sp.diag(-(1+x*x+y)**2, 2+x+y, 3+x*y)
    G[1, 2] = G[2, 1] = x/3
    F = sp.Matrix([0, x, y])+t*D1+t**2*D2/2
    J = F.jacobian(Y)
    pull = J.T*G.subs({x: F[1], y: F[2]}, simultaneous=True)*J
    dv = pull.diff(t).subs(t, 0)
    adv = beta[0]*G.diff(x)+beta[1]*G.diff(y)
    right = dv[0, 0]-(D1.T*adv*D1)[0]
    assert sp.expand(right-2*(D2.T*G*D1)[0]) == 0
    for j, a in enumerate(X, 1):
        rhs = dv[0, j]-(D1.T*adv)[j]
        assert sp.expand(rhs-(D1.T*G*D1.diff(a))[0]-(D2.T*G)[j]) == 0
        assert sp.expand(rhs-(D2.T*G)[j]) != 0
    for i in (0, 1, 2):
        for j in (0, 1, 2):
            assert sp.expand(dv[i, j]-dv[j, i]) == 0
    print("4021: direct metric pullback at launch, time and both mixed equations")


def early():
    a, d, loss = Q(33, 20), Q(1, 10), Q(1, 50)
    other = 3-a
    assert other > Q(4, 3)
    assert min(6, 5+other, 4+(3-Q(1, 8))*other) == 6
    assert 2+4*other > 5
    margins = [2*r-k-loss-(Q(9, 4)-r)*(2+d)
               for r, k in ((Q(3, 2), 1), (a, 2))]
    assert margins == [Q(81, 200), Q(1, 50)]
    assert Q(15, 4)-Q(1, 100)-Q(7, 4)-2 == Q(-1, 100)
    assert 2-Q(2, 2)-2 == -1
    print("4015/4024: outer and inner Morrey margins 81/200, 1/50 with the 1/50 loss paid")


if __name__ == "__main__":
    time_and_scales()
    divergence()
    multipoles()
    coordinate_start()
    early()
