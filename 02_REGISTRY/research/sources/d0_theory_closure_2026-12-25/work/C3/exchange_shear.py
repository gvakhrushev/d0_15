"""Exact polynomial and initial-data tests for the obstruction (721)."""

from itertools import combinations

import sympy as s

x, y, z = axes = s.symbols("x y z")
u, v = s.symbols("u v")
r2 = x*x+y*y+z*z


def lap(q):
    return sum(q.diff(t, 2) for t in axes)


def elliptic(q):
    # After orthogonal diagonalization, subtract the third eigenvalue.
    return u*q.diff(x, 2)+v*q.diff(y, 2)


def harmonics(l):
    # Free traces H(x,y,0) and H_z(x,y,0).
    polys = []
    for j in (0, 1):
        for k in range(l-j+1):
            a = x**k*y**(l-j-k)*z**j
            p = a
            for i in range(j+2, l+1, 2):
                a = -z**2*(a.diff(x, 2)+a.diff(y, 2))/(i*(i-1))
                p += a
            p = p.expand()
            assert lap(p).expand() == 0
            polys.append(p)
    return polys


def shear():
    h4 = harmonics(4)
    h2 = harmonics(2)

    def project(p):
        a = s.Poly(p, x, y, z)
        ans = s.Matrix([a.coeff_monomial(b.subs(z, 0) or b) for b in h2])
        assert s.expand(p-s.Matrix(h2).dot(ans)) == 0
        return ans

    B = s.Matrix.hstack(*(project(elliptic(q)) for q in h4))
    assert B.shape == (5, 9)
    minors = [s.factor(B[:, ix].det()) for ix in combinations(range(9), 5)]
    nonzero = [m for m in minors if m != 0]
    # Homogeneous polynomials of two variables: common projective roots
    # require a nonconstant factor. Check both axes separately as well.
    g = s.gcd_list(nonzero)
    assert s.sympify(g).is_number
    assert B.subs({u: 1, v: 0}).rank() == B.subs({u: 0, v: 1}).rank() == 5
    assert B.subs({u: 0, v: 0}).rank() == 0
    print("H4 -> H2 after rotation: shape", B.shape,
          "nonzero 5-minors", len(nonzero), "gcd degree", s.Poly(g, u, v).total_degree())
    print("isotropic control rank 0; either nonzero single gap gives rank 5")

    # Independent off-diagonal example, with a nonradial cutoff jet.
    def L(q):
        return 2*q.diff(x, 2)+q.diff(y, 2)+3*q.diff(z, 2)+q.diff(x, y)

    C = s.Matrix.hstack(*(project(L(q)) for q in h4))
    left = C.T*(C*C.T).inv()
    eta = x**2*y+z*x*y+x*y*z**2+1
    for q in h2:
        H = s.Matrix(h4).dot(left*project(q)).expand()
        assert (L(H)-q).expand() == 0
        first = lap((eta*H).expand()).expand()
        comm = (L(eta*H)-eta*L(H)).expand()
        assert (lap(eta*q)-L(first)+lap(comm)).expand() == 0
        assert lap(comm).expand() != 0
    print("non-diagonal test: 5 exact identities (734); dropping the commutator fails all 5")


def mass():
    # Check the tensor decomposition with an arbitrary radial cutoff.
    R = s.sqrt(r2)
    f = s.Function("eta")
    t = s.Symbol("t", positive=True)
    chi = (f(t)+t*f(t).diff(t)/5).subs(t, R)
    for i, a in enumerate(axes):
        for j, b in enumerate(axes):
            q = a*b-int(i == j)*r2/3
            trace = int(i == j)*sum(c*chi.diff(c) for c in axes)/3
            assert s.simplify(b*chi.diff(a)-lap(f(R)*q)/5-trace) == 0
    # For a locally Euclidean static monopole T^0_{jk} equals E_{jk}/(8*pi).
    # Along a radial ray E_nn=-2*m/r^3. Integrating (729) gives mass m.
    m = s.Symbol("m")
    weight = s.cancel(4*s.pi*t**2/(8*s.pi)*(-2*m/t**3)*t)
    assert -weight == m
    print("all nine cutoff components exact; unit jump for the Coulomb tensor returns +m")


def dust():
    R0 = s.Function("R0")(x)
    M = s.Function("M")(x)
    T, gamma = s.symbols("tau Gamma", positive=True)
    R = R0-T**2*M/(2*R0**2)
    shear_rate = (x*R.diff(x)/(gamma*R)).diff(T, 2).subs(T, 0)
    assert s.cancel(shear_rate+x/gamma*(M/R0**3).diff(x)) == 0
    assert s.simplify(shear_rate.subs(M, 4*R0**3).doit()) == 0
    assert s.simplify(shear_rate.subs(M, (4-x**2)*R0**3).doit()-2*x**2/gamma) == 0
    print("radial shear: homogeneous rate 0; M/R0^3=4-r^2 gives 2 r^2/Gamma")


if __name__ == "__main__":
    shear()
    mass()
    dust()
