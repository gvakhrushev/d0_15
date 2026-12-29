"""Independent component checks for the coframe and tidal-curvature route."""

from itertools import combinations, combinations_with_replacement, product
import sympy as sp


def orientation(t):
    if len(set(t)) != len(t):
        return 0
    return (-1)**sum(a > b for a, b in combinations(t, 2))


def einstein_form():
    # All symmetric bilinear forms on exterior 2-forms, before imposing
    # the first Bianchi identity. The 21 tests thus also cover Riemann.
    I = range(4)
    pairs = list(combinations(I, 2))
    sign = [-1, 1, 1, 1]
    eps = {t: orientation(t) for t in product(I, repeat=4)}
    n = 0
    for u, v in combinations_with_replacement(pairs, 2):
        R = {}
        for p, q in [(u, v), (v, u)]:
            for f, k in ((p, 1), (p[::-1], -1)):
                for g, l in ((q, 1), (q[::-1], -1)):
                    R[f+g] = k*l
        ric = [[sum(sign[i]*R.get((i, m, i, a), 0) for i in I)
                for a in I] for m in I]
        scalar = sum(sign[i]*ric[i][i] for i in I)
        for m, a in product(I, repeat=2):
            # Coefficient of i_(e_m) vol in -eta^ae eps_ebcd Omega^bc ^ theta^d / 2.
            got = -sign[a]*sum(sign[b]*sign[c]*eps[a, b, c, d]*r*eps[m, f, g, d]
                               for (b, c, f, g), r in R.items() for d in I)
            target = sign[m]*sign[a]*(4*ric[m][a]-2*int(m == a)*sign[m]*scalar)
            assert got == target, (u, v, m, a, got, target)
            n += 1
    print(f"Einstein 3-form: {n} exact component equalities on the 21-dimensional test space.")


def homotopy():
    # A gradient plus a transverse divergence-free field tangent to both
    # boundaries of a concentric annulus. The potential has zero spatial mean.
    x, y, z, t = sp.symbols("x y z t", real=True)
    coord = x, y, z
    grad = lambda f: sp.Matrix([sp.diff(f, q) for q in coord])
    phi = (1+t)*x+y*z*t**2
    a = grad(phi)+t*sp.Matrix([-y, x, 0])
    b = sp.diff(phi, t)+t
    tail = (a-grad(phi)).expand()
    assert tail.dot(sp.Matrix(coord)) == 0
    assert sum(tail[j].diff(q) for j, q in enumerate(coord)) == 0
    assert sp.diff(tail[1], x)-sp.diff(tail[0], y) == 2*t
    assert (a.diff(t)-grad(b)-tail.diff(t)).expand() == sp.zeros(3, 1)
    # Check d(theta_in + eta H + u d eta) - eta dH
    # against d eta wedge (H-du), including mixed time components.
    base = t, x, y, z
    u = phi-x-t*y
    cut = x**2+y*z
    de = sp.Matrix([sp.diff(cut, q) for q in base])
    du = sp.Matrix([sp.diff(u, q) for q in base])
    H = sp.Matrix([b-y, a[0]-1, a[1]-t, a[2]])
    def d(w):
        j = w.jacobian(base)
        return j.T-j
    right = de*(H-du).T-(H-du)*de.T
    assert (d(cut*H+u*de)-cut*d(H)-right).expand() == sp.zeros(4)
    assert (d(cut*H)-cut*d(H)-right).expand() != sp.zeros(4)
    print("Annulus: Neumann projection and all mixed interpolation signs agree. Dropping u*deta fails.")


def bel_flux():
    # Orthonormal frame n=e0. Build R_{i0j0}=E_{ij} and (*R)_{i0j0}=H_{ij}
    # independently and then compute both terms of Q_{i000}.
    def stf(prefix):
        a, b, c, d, e = sp.symbols(prefix+":5")
        return sp.Matrix([[a, b, c], [b, d, e], [c, e, -a-d]])
    E, H = stf("E"), stf("H")
    I, S = range(4), range(1, 4)
    sig = [-1, 1, 1, 1]
    eps = {t: orientation(t) for t in product(I, repeat=4)}
    def alt(i, j, k):
        return eps[0, i, j, k]
    def R(i, j, k, l):
        if i == j or k == l:
            return 0
        if i == 0:
            return -R(j, i, k, l)
        if k == 0:
            return -R(i, j, l, k)
        if j == 0 and l == 0:
            return E[i-1, k-1]
        if j == 0:
            return R(k, l, i, j)
        if l == 0:
            return -sum(alt(i, j, x)*H[x-1, k-1] for x in S)
        return -sum(alt(i, j, x)*alt(k, l, y)*E[x-1, y-1]
                    for x, y in product(S, repeat=2))
    def dual(i, j, k, l):
        return sum(eps[i, j, x, y]*sig[x]*sig[y]*R(x, y, k, l)
                   for x, y in combinations(I, 2))
    for i, j in product(I, repeat=2):
        assert sp.expand(sum(sig[m]*R(m, i, m, j) for m in I)) == 0
        if i*j:
            assert dual(i, 0, j, 0) == H[i-1, j-1]
    for i, j, k, l in product(I, repeat=4):
        assert sp.expand(R(i, j, k, l)+R(i, k, l, j)+R(i, l, j, k)) == 0
    def Q(i):
        return sp.expand(sum(R(i, k, 0, l)*R(0, k, 0, l)
                             +dual(i, k, 0, l)*dual(0, k, 0, l)
                             for k, l in product(S, repeat=2)))
    assert sp.expand(Q(0)-(E*E+H*H).trace()) == 0
    def flux(i, A, B):
        return 2*sum(alt(i, j, k)*A[j-1, l-1]*B[k-1, l-1]
                     for j, k, l in product(S, repeat=3))
    for i in S:
        assert sp.expand(Q(i)-flux(i, E, H)) == 0
    e, k = sp.symbols("e k")
    radial = sp.diag(2, -1, -1)
    for i in S:
        gap = sp.expand(flux(i, E+e*radial, H+k*radial)-flux(i, E, H))
        assert (gap == 0) == (i == 1)
    print("Bel-Robinson current: 10 Weyl components. Both radial cross terms vanish, transverse ones need not.")


def initial_energy():
    # Free harmonic three-jet, including all seven cubic coefficients.
    x, y, z = v = sp.symbols("x y z")
    at_zero = dict.fromkeys(v, 0)
    A, alpha, r = sp.symbols("A alpha r", positive=True)
    u = sp.symbols("a:15")
    f0 = A+sum(c*x**(d-j)*y**j for c, (d, j) in zip(
        u[:9], ((d, j) for d in range(1, 4) for j in range(d+1))))
    f1 = sum(c*x**(d-j)*y**j for c, (d, j) in zip(
        u[9:], ((d, j) for d in range(3) for j in range(d+1))))
    g = f0+z*f1
    f = g-z*z*(f0.diff(x, 2)+f0.diff(y, 2))/2-z**3*(f1.diff(x, 2)+f1.diff(y, 2))/6
    grad = sp.Matrix([f.diff(b) for b in v])
    H = grad.jacobian(v)
    assert H.trace().expand() == 0
    q = grad.dot(grad)
    J = 4*H*grad/f**4-4*q*grad/f**5
    div = sum(J[i].diff(b).subs(at_zero) for i, b in enumerate(v))
    e = (-2*H/f**5+(6*grad*grad.T-2*q*sp.eye(3))/f**6).subs(at_zero)
    energy = A**6*(e*e).trace()
    remainder = sp.factor(energy-div)
    assert sp.expand(remainder-4*q.subs(at_zero)**2/A**6) == 0
    assert remainder.subs({u[0]: 1, u[1]: 0, u[9]: 0, A: 1}) == 4
    # Surface pointing out of the exterior. Cross terms with constant b
    # or constant traceless H have exactly zero mean on a spherical shell.
    eigen = sp.diag(2, -1, -1)
    radial = sp.Matrix([1, 0, 0])
    value = -4*sp.pi*r**2*radial.dot(4*(alpha*eigen/(2*r**3))*(-alpha*radial/(2*r**2))/A**4)
    assert sp.simplify(value-8*sp.pi*alpha**2/(A**4*r**3)) == 0
    print("Initial J^0: all harmonic 3-jets. Remainder 4 |grad f|^4 / f^6, coefficient 8*pi.")
    # Compute every regular part on a grid by non-cyclic convolution.
    import numpy as np
    from scipy.signal import fftconvolve
    from common_sum import sample
    from common_surface import field
    pts, w = np.polynomial.legendre.leggauss(40)
    s = (1+pts)*.5
    sigma = (1-s*s)**8
    inner = sum((-1)**j*int(sp.binomial(8, j))*s**(3+2*j)/(3+2*j) for j in range(9))
    psi = 1+2*np.pi*(inner/s+(1-s*s)**9/18)
    exact = 16*np.pi**2*w.dot(s*s*sigma**2/psi**4)
    errors = []
    print("8*pi*integral(sigma^2/psi^4) = %.9f. Actual regular parts, all poles." % exact)
    for n in (4, 8, 16, 32):
        k, p, mass = sample(n)
        m = n-1
        idx = tuple((k+m).T)
        mesh = np.zeros((2*m+1,)*3)
        mesh[idx] = mass
        t = np.arange(-2*m, 2*m+1)**2
        d = np.sqrt(t[:, None, None]+t[None, :, None]+t[None, None, :])
        d[2*m, 2*m, 2*m] = np.inf
        regular = 1+fftconvolve(mesh, n/(2*d), mode="same")[idx]
        test = np.flatnonzero(np.all(k == [n//2, 0, 0], axis=1)).item()
        keep = np.arange(len(p)) != test
        direct = field(p[test:test+1], p[keep], mass[keep])[0].item()
        assert abs(regular[test]-direct) < 2.e-14
        approx = 8*np.pi*n**3*sum(mass**2/regular**4)
        errors.append(abs(approx-exact))
        print("n=%2d  sites=%6d  coefficient=%.9f  error=%.3e" % (n, len(p), approx, errors[-1]))
    assert all(e < prev for e, prev in zip(errors[1:], errors))


def pure_coordinate():
    # Flat metric pulled back by x^1=y^1+h^2*F(t/h,y/h), t unchanged.
    # Connection at a point where dF=0, d_11 F=1, hence d_1 g_11=2.
    t, x, h = sp.symbols("t x h", positive=True)
    # Treat the composite perturbation as an arbitrary smooth function so
    # the test includes all h and does not rely on nested Subs nodes.
    X = x+sp.Function("G")(t, x)
    d = [t, x]
    f = X.diff(x)
    gam = [sp.Matrix([[0, 0], [X.diff(i, t)/f, X.diff(i, x)/f]]) for i in d]
    curv = gam[1].diff(t)-gam[0].diff(x)+gam[0]*gam[1]-gam[1]*gam[0]
    assert curv.applyfunc(sp.simplify) == sp.zeros(2)
    assert sp.simplify((f*f).diff(x)-2*f*X.diff(x, 2)) == 0
    # Positive change in ordinary derivative, zero Riemann tensor.
    pulse = x+h**2*(x/h)**2/2
    assert ((pulse.diff(x)**2).diff(x)).subs(x, 0) == 2
    # Omitting the connection product does not give the same identity.
    assert (gam[1].diff(t)-gam[0].diff(x)).applyfunc(sp.simplify) != sp.zeros(2)
    print("An arbitrary 1+1 coordinate pulse has identically zero curvature.")


if __name__ == "__main__":
    einstein_form()
    homotopy()
    bel_flux()
    initial_energy()
    pure_coordinate()
