"""Exact finite checks of (4591)-(4631); no spacetime evolution."""

from fractions import Fraction as F

import sympy as sp


def neumann():
    # In three dimensions an exact radial solution of div(F)=f-mean(f)
    # in B_H with zero normal component. All volume integrals omit 4*pi.
    H, p, r = sp.symbols("H p r", positive=True)
    f = p/H**3*(1+(r/H)**2)
    avg = 3*sp.integrate(r*r*f, (r, 0, H))/H**3
    normal = sp.factor(sp.integrate(r*r*(f-avg), (r, 0, r))/r**2)
    assert normal.subs(r, H) == 0
    assert sp.simplify((r*r*normal).diff(r)/r**2-f+avg) == 0
    assert sp.integrate(r*r*f, (r, 0, H)) != 0
    e = sp.integrate(r*r*normal**2, (r, 0, H))
    norm = sp.integrate(r*r*(f-avg)**2, (r, 0, H))
    assert sp.simplify(e*H/p**2).is_Rational
    assert sp.factor(e/(H**2*norm)) == sp.Rational(2, 45)
    print("4604: zero Neumann trace after removing the mean; squared norm ratio",
          sp.factor(e/(H**2*norm)))


def freud():
    # Evaluate the first variation of H^{0a nu b} directly, without
    # assuming the vector of fluxes. Integrate over y=sqrt(Q)*z, |z|=1.
    # The angular second moment on the z-sphere is 4*pi/3 times I.
    e = sp.eye(4)[:, 0]
    tri = sp.Matrix([[2, 1, 0], [0, 3, -1], [0, 0, 1]])
    C = tri.T*tri
    tested = 0
    for w in ([1, 2, 2], [-2, 1, 2], [2, 2, -1], [-1, -2, -2]):
        beta = tri.inv()*sp.Matrix(w)
        for sign in (1, -1):
            b = sign*beta
            N = sp.Integer(4)
            L = sp.sqrt(N**2+b.dot(C*b))
            assert L == 5
            G = sp.Matrix.vstack(sp.Matrix([[-N**2]]).row_join((C*b).T), (C*b).row_join(C))
            D = sp.sqrt(-G.det())
            inv = G.inv()
            Q = inv[1:, 1:]
            T = Q.inv()
            assert D*sp.sqrt(Q.det()) == N
            m = sp.Rational(7, 13)
            k = 4*m/N**2*(G*e*e.T*G+N**2*G/2)
            tr = (inv*k).trace()
            d = -inv*k*inv

            def dH(i, j, n, l):
                return D**2*(tr*(inv[i, n]*inv[j, l]-inv[i, l]*inv[j, n])
                             +d[i, n]*inv[j, l]+inv[i, n]*d[j, l]
                             -d[i, l]*inv[j, n]-inv[i, l]*d[j, n])

            moment = sp.Matrix([sum(dH(0, a+1, n, c+1)*T[a, c]
                                    for a in range(3) for c in range(3))
                                for n in range(4)])
            flux = G*moment*sp.sqrt(Q.det())/(12*D)
            assert flux == -m*G*e/N
            X = sp.Matrix([1, *(-b)])/L
            assert X.dot(G*X) == -1 and X.dot(flux) == L*m/N
            assert X[0]*flux[0] != X.dot(flux)
            assert sp.Matrix([1, *b]).dot(flux)/L != X.dot(flux)
            tested += 1
    print("4627/4631:", 4*tested, "Freud components on shifted metrics, normal factor 5/4")


def estimates():
    # Exact affine exponents. Strict margins for positive nu follow from
    # the endpoints; powers of log are paid only out of strict margins.
    for nu in (F(0), F(1, 500), F(1, 4096)):
        ell, H, r = F(3), 1+nu, F(3, 2)+8*nu
        S = 1+5*nu
        gamma = 1-nu
        assert -nu-2*H+3*(1-H)+2*gamma == -8*nu
        assert 14*nu-4*nu == 10*nu
        assert 3*r-ell-8*nu == F(3, 2)+16*nu
        assert 2*r-ell-4*nu == 12*nu
        assert nu/2-3*(nu/4)/2 == nu/8
        assert 3*S-ell-8*nu == 7*nu
        assert 4*r-ell-3*S == 17*nu
        assert min(ell-S, S-4*nu, 2*r-2*S, r-S) >= 7*nu
        assert 2*(nu/8) == nu/4
        if nu:
            assert 3*H-ell-8*nu < 0  # the old radius loses this estimate
            assert 3*F(3, 2)-ell-8*nu > 0
    print("4612/4620/4622: feedback powers 10nu and 3/2+16nu, mass margins 12nu,7nu,17nu")


def maxima():
    # Moving concentrations give a hostile control for the order of the norms.
    for n in (2, 5, 31):
        a = [[F(i == j) for j in range(n)] for i in range(n)]
        per_node = max(sum(row)/n for row in a)
        integrated_max = sum(map(max, zip(*a)))/n
        assert per_node == F(1, n) and integrated_max == 1
    print("4613/4595: separated single-cell time spikes give max of means 1/n vs mean of maxima 1")


if __name__ == "__main__":
    neumann()
    freud()
    estimates()
    maxima()
