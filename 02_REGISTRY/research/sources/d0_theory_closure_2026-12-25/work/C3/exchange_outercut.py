"""Direct algebra and adverse tests for the enlarged excision, C3 (2904)–(2961)."""
from itertools import combinations_with_replacement
import sympy as s


def sym_entries(n):
    for i, j in combinations_with_replacement(range(n), 2):
        a = s.zeros(n)
        a[i, j] = a[j, i] = 1
        yield a


def gamma(inv, xi, a):
    # Matrices Gamma^p_{i q} of a perturbation with d_i g_{jk}=xi_i a_{jk}.
    return [inv*(xi[i]*a+a[:, i]*xi.T-xi*a[i, :])/2 for i in range(4)]


def cross(inv, g1, g2):
    # Mixed coefficient in the two separate terms of L/D in (2708).
    tr1 = s.Matrix([x.trace() for x in g1])
    tr2 = s.Matrix([x.trace() for x in g2])
    one = two = 0
    for i in range(4):
        for j in range(4):
            if inv[i, j] == 0:
                continue
            one += inv[i, j]*(g1[i]*g2[j]+g2[i]*g1[j]).trace()
            two += inv[i, j]*(tr2.dot(g1[i][:, j])+tr1.dot(g2[i][:, j]))
    return one, two


def pencil():
    count = failed_shortcut = 0
    transforms = [
        s.eye(4),
        s.Matrix([[2, 1, 0, 1], [0, 3, 1, 0], [0, 0, 2, 1], [0, 0, 0, 3]]),
        s.Matrix([[5, 1, 1, -1], [3, 4, -1, 0], [0, 1, 3, 1], [0, 0, 1, 4]]),
    ]
    for jac in transforms:
        g = jac.T*s.diag(-1, 1, 1, 1)*jac
        inv = g.inv()
        Q = inv[1:, 1:]
        N, D = s.sqrt(-g[0, 0]), abs(jac.det())
        assert N > 0 and inv[0, 0] < 0
        assert Q.is_positive_definite and D*s.sqrt(Q.det()) == N
        B = g[:, 0]*g[0, :] - g*g[0, 0]/2
        assert inv*B*inv - inv*(inv*B).trace()/2 == s.diag(1, 0, 0, 0)
        for i, j in combinations_with_replacement(range(1, 4), 2):
            xi = s.zeros(4, 1)
            xi[i] = xi[j] = 1
            a = gamma(inv, xi, B)
            for k in sym_entries(4):
                one, two = cross(inv, a, gamma(inv, xi, k))
                target = -xi.dot(inv*xi)*k[0, 0]/2
                assert one-two == target
                failed_shortcut += int(one != target)
                count += 1
        # Complementary minor in U^{0a0}, even with a nonzero shift.
        cofactor = g[1:, 1:].cofactor_matrix()
        H = D**2*(inv[0, 0]*Q - inv[1:, 0]*inv[0, 1:])
        assert H == -cofactor
        charge = s.Symbol("q")
        lam = 4*charge/N**3
        flux = (-D/2)*(-4*s.pi*s.sqrt(Q.det()))*lam
        assert s.simplify(flux-8*s.pi*charge/N**2) == 0
    assert count == 180 and failed_shortcut > 0
    print("Gamma Gamma pencil for 3 backgrounds, 6 directions and 10 entries:", count,
          "exact. Omitting the second term fails on", failed_shortcut)
    print("complementary minor with shift and integrated 8*pi*q/N^2 verified")


def transport():
    u, a, L, p0, p1, vt, vx, m0, m1, N, q, dN = s.symbols(
        "u a L P0 P1 vt vx m0 m1 N q dN", real=True)
    ident = s.eye(2)
    X = s.Matrix([1, u])
    P, dv = s.Matrix([p0, p1]), s.Matrix([vt, vx])
    current = P*dv.T-L*ident  # 16 pi times the vacuum current
    normal = s.Matrix([-u, 1])
    flux = (normal.T*current*X)[0]
    assert s.expand(flux-(p1-u*p0)*(vt+u*vx)) == 0
    assert s.expand((normal.T*current[:, 0])[0]).coeff(L) == u
    dm = -current.T*normal
    dQ = X.dot(dm)+a*m1
    assert s.expand(dQ+flux-a*m1) == 0
    assert s.expand(dQ+flux) != 0
    d00 = -2*N*dN
    rhs = -8*s.pi*q*d00/(16*s.pi*N**3)
    assert s.cancel(rhs-q*dN/N**2) == 0
    assert s.cancel(rhs+q*dN/N**2) != 0
    print("moving flux, acceleration and normalized derivative agree. Static current leaves u*L")


def powers():
    # tau=5/2. gamma=7/8 works when alpha=1/2.
    tau, gamma_, p, alpha = s.Rational(5, 2), s.Rational(7, 8), s.Rational(9, 5), s.Rational(1, 2)
    mu = 3/(1+gamma_)
    nu = (p*tau-3)/(p-1)
    lam = s.Rational(7, 4)
    assert s.Rational(3, 2) < mu < lam < nu < tau < 3
    assert min(alpha-3*(1-gamma_), lam*(1+gamma_)-3, 2*lam-3,
               lam-mu, 3-lam, (p-1)*(nu-lam)) > 0
    assert s.simplify(p*(tau-nu)-(3-nu)) == 0
    assert s.Rational(9, 4)*2-3 == s.Rational(3, 2)
    print("sample tau, mu, observation exponent, nu:", tau, mu, lam, nu,
          "gain in the moving transition", alpha-3*(1-gamma_))
    # Large temporal spikes at small scales. Using the unweighted
    # time bound instead of the good-time estimate would now fail.
    assert 3*lam/2-3 < 0
    print("unweighted rescaled time power", 3*lam/2-3,
          "good-time power", lam*(1+gamma_)-3)


def dipole():
    x = s.symbols("x:3", real=True)
    R = s.sqrt(sum(t*t for t in x))
    d = x[2]/R**3
    assert s.simplify(sum(s.diff(d, t, 2) for t in x)) == 0
    assert s.simplify(sum(t*s.diff(d, t) for t in x)+2*d) == 0
    assert s.simplify(d.subs(x[2], -x[2])+d) == 0
    # Test monopole sign and scale under the initial cofactor formula.
    r, A, mass = s.symbols("r A mass", positive=True)
    psi = A+mass/(2*r)
    value = -s.diff(psi**8, r)*r**2/(4*A**6)
    assert s.limit(value/mass, mass, 0) == A
    print("p=2 allows an odd harmonic dipole. Initial monopole coefficient is +A*alpha")


if __name__ == "__main__":
    pencil()
    transport()
    powers()
    dipole()
