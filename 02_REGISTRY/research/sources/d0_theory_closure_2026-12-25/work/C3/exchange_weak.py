"""Independent sign and scale checks for (769)–(787). No spacetime solver."""

from itertools import permutations, product

import sympy as s


def nester_at_infinity():
    # Spatial axes are 1, 2, 3. All spatial k derivatives and K independent.
    I, A = range(1, 4), range(4)

    def d(j, a, b):
        return s.Symbol(f"d{j}{min(a,b)}{max(a,b)}")

    def K(a, b):
        return s.Symbol(f"K{min(a,b)}{max(a,b)}")

    def omega(j, b, c):
        if b == 0:
            return K(j, c)
        if c == 0:
            return -K(j, b)
        return (d(c, b, j)-d(b, c, j))/2

    for j, a in product(I, A):
        # 16 pi U^{ja} as an exterior product, (128)
        u = 0
        for b, c, d0 in permutations(i for i in A if i != a):
            if d0 == 0:
                continue
            for l in I:
                u -= ((-1 if a == 0 else 1)*s.LeviCivita(a,b,c,d0)
                      * s.LeviCivita(j,l,d0)*omega(l,b,c))
        if a == 0:
            expected = sum(d(l,l,j)-d(j,l,l) for l in I)
        else:
            expected = 2*((1 if j == a else 0)*sum(K(l,l) for l in I)-K(j,a))
        assert s.expand(u-expected) == 0
    print("784: 12 surface coefficients exact, (energy, -ADM momentum)")


def test_bent_slice():
    # Analytic non-Euclidean graph in Minkowski space. Verify the boost
    # contribution to K and both compatibility equations with zero connection.
    u, v, c = s.symbols("u v c", real=True)
    coords = (u, v)
    g = s.diag(-1, 1, 1)
    F = s.Matrix([c*(u*u+2*u*v-v*v)/2, u, v])
    B = F.jacobian(coords)
    gamma = B.T*g*B
    N = s.Matrix([1]+[F[0].diff(x) for x in coords])/s.sqrt(1-2*c**2*(u*u+v*v))
    assert s.simplify((N.T*g*N)[0]+1) == 0
    assert s.simplify(N.T*g*B) == s.zeros(1, 2)
    K = N.jacobian(coords).T*g*B
    for j in range(2):
        assert s.simplify(N.diff(coords[j])-B*gamma.inv()*K[j,:].T) == s.zeros(3,1)
        for k in range(2):
            vec = B[:,k].diff(coords[j])
            christoffel = gamma.inv()*B.T*g*vec
            assert s.simplify(vec-B*christoffel-K[j,k]*N) == s.zeros(3,1)
    assert s.simplify(K.det()) != 0
    print("779-783: exact flat graph, nonzero K, zero ambient connection")


def rosen():
    # Exact vacuum test: a=A exp(f), b=A exp(-f), A''=-(f')^2 A.
    u = s.symbols("u")
    A, f = [s.Function(name)(u) for name in ("A", "f")]

    def sub(expr):
        return s.simplify(expr.subs(A.diff(u,2), -f.diff(u)**2*A))

    a, b = A*s.exp(f), A*s.exp(-f)
    e = sub(a.diff(u,2)/a)
    assert sub(e+b.diff(u,2)/b) == 0
    assert s.simplify(e-f.diff(u,2)-2*A.diff(u)*f.diff(u)/A) == 0
    # Harmonic coordinate v/A in the Rosen chart.
    lam = 1/A
    assert s.simplify(2*lam.diff(u)+(a*b).diff(u)*lam/(a*b)) == 0
    print("788: vacuum and harmonic coordinate exact")
    for beta in (0, s.Rational(1,4)):
        powers = (2*beta-1, 2*beta, 2*beta)
        print("beta", beta, "h-powers for old L2 / new L2 / scaled H^-1 squared", *powers)
        assert powers[0] < 0
        assert bool(powers[2] > 0) == (beta != 0)
    # Coercivity for the negative norm. Separate sine/cosine by two
    # exact moments of an even test on a small box in the annulus.
    z = s.symbols("z")
    t = s.Rational(1,16)
    m = s.integrate(s.sin(z)**2, (z,-t,t))
    assert s.simplify(m - (t-s.sin(2*t)/2)) == 0
    assert s.integrate(s.sin(z)*s.cos(z), (z,-t,t)) == 0
    print("two phase probes, smaller Gram entry", m)


if __name__ == "__main__":
    nester_at_infinity()
    test_bent_slice()
    rosen()
