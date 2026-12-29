"""Exact tests for recovering the mean and the two angular work terms in C3."""

from fractions import Fraction as Q

import sympy as sp


def time_and_mean():
    t, x, d, a, b, r = sp.symbols("t x d a b r", positive=True)
    f = (3+x)**5-x**3
    back = (f.subs(x, t)-f.subs(x, t-d))/d
    rem = sp.integrate((x-t+d)*f.diff(x, 2), (x, t-d, t))/d
    assert sp.expand(back+rem-f.diff(x).subs(x, t)) == 0
    assert sp.expand(back-rem-f.diff(x).subs(x, t)) != 0
    mean = a+b/r
    assert sp.diff(r**2*mean.diff(r), r) == 0
    assert sp.simplify(mean-(1-1/r)*mean.diff(r).subs(r, 1)-mean.subs(r, 1)) == 0
    lapse, mass, c = (sp.Function(k)(t) for k in ("N", "Q", "C"))
    g = -lapse**2
    lhs = (mass/lapse).diff(t).subs(mass.diff(t), -mass*c.diff(t)/(2*lapse**2))
    rhs = -mass*(c-g).diff(t)/(2*lapse**3)
    assert sp.simplify(lhs-rhs) == 0
    assert sp.simplify(lhs+rhs) != 0
    print("3938/3956/3974: backward remainder, harmonic mean and mass sign including lapse")


def einstein_flux():
    # Direct polarization of the Gamma-Gamma expression (2708). Divide by D.
    M = sp.Matrix([[1, 0, 0, 0], [Q(1, 3), 1, 0, Q(1, 4)],
                   [-Q(1, 5), 0, 2, Q(1, 5)], [Q(1, 7), Q(1, 3), 0, 1]])
    G = M.T*sp.diag(-1, 1, 1, 1)*M
    A = G.inv()
    assert G[0, 0] < 0 and A[0, 0] < 0 and A[0, 1] and A[1, 3]
    I = range(4)
    basis = []
    for i in I:
        for j in range(i, 4):
            H = sp.zeros(4)
            H[i, j] = H[j, i] = 1
            basis.append(H)

    def symbols(H, k):
        # C[u][i,j] = Gamma^i_{uj} for derivative k tensor H.
        C = [A*(k[u]*H+H[:, u]*k.T-k*H[u, :])/2 for u in I]
        F = sp.Matrix([sum(C[u][i, j]*A[u, j] for u in I for j in I) for i in I])
        return C, F, sp.Matrix([c.trace() for c in C])

    N = bad = 0
    for v in ([1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0], [1, 0, 1], [0, 1, 1]):
        k = sp.Matrix([0]+v)
        sigma = (k.T*A*k)[0]
        sym = [symbols(H, k) for H in basis]
        for m, H in enumerate(basis):
            Ch, Fh, th = sym[m]
            for n in range(m, len(basis)):
                Ck, Fk, tk = sym[n]
                K = basis[n]
                P = 2*sum(A[u, j]*(Ch[u]*Ck[j]).trace() for u in I for j in I)
                P -= Fh.dot(tk)+Fk.dot(th)
                fix = (Fh.T*G*Fk)[0]
                wave = -sigma*((A*H*A*K).trace()-(A*H).trace()*(A*K).trace()/2)/2
                assert P-fix == wave
                bad += int(P+fix != wave)
                N += 1
    assert N == 330 and bad
    print(f"3963/3965: {N} exact symbol entries with shift, opposite gauge sign fails in {bad}")


def rellich_and_work():
    x, y, z, t, r = sp.symbols("x y z t r", positive=True)
    X = sp.Matrix([x, y, z])
    A = sp.Matrix([[3, 1, 1], [1, 5, 2], [1, 2, 4]])
    V = sp.Function("v")(x, y, z)
    p = sp.Matrix([V.diff(a) for a in X])
    J = 2*X.dot(p)*A*p-X*p.dot(A*p)

    def div(F):
        return sum(F[j].diff(a) for j, a in enumerate(X))

    assert sp.expand(div(J)+p.dot(A*p)-2*X.dot(p)*div(A*p)) == 0
    n = sp.Matrix([1, 2, 2])/3
    tangent = p-n*n.dot(p)
    normal_form = n.dot(A*n)*n.dot(p)**2-tangent.dot(A*tangent)
    assert sp.expand(2*n.dot(p)*n.dot(A*p)-p.dot(A*p)-normal_form) == 0
    amp, mat = t**2+3*t+1, 4+t+t**3
    for l in range(13):
        h = amp*r**(-l-1)
        work = r**2*mat*h.diff(r)*h.diff(t)
        energy = (l+1)*amp**2*r**(-2*l-1)
        assert sp.simplify(2*work+(mat*energy).diff(t)-mat.diff(t)*energy) == 0
        assert sp.simplify(2*work+(mat*energy).diff(t)) != 0
    print("3968/3970: anisotropic Rellich identity, 13 degrees, coefficient derivative required")


def scales():
    m, alpha = Q(15, 4), Q(1, 5)
    assert 1-3/m == alpha and 2+3/alpha == 17
    assert Q(1, 2)-Q(5, 34) == Q(1, 17)+Q(5, 17) == Q(6, 17)
    for j in range(1, 26):
        h = Q(1, 2**(2*j))
        for k in (2, Q(5, 2), 3):
            s = k*Q(1, 2**(3*j))
            assert h**2+h**3/s <= 2*s
            assert s**2 <= 9*h**3
    print("3969/3979: 75 exact cell and radius pairs, max exponents 1/17 and 6/17")


if __name__ == "__main__":
    time_and_mean()
    einstein_flux()
    rellich_and_work()
    scales()
