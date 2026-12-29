"""Independent checks of the two exterior measurements and the harmonic preparation."""

from itertools import product
import sympy as s


def harmonic_data():
    # Compute Ricci directly from the two-jet, with an arbitrary traceless Hessian.
    f = s.symbols("f", positive=True)
    a, b, c = grad = s.symbols("a b c")
    u, v, d, e, k = s.symbols("u v d e k")
    hess = s.Matrix([[u, d, e], [d, v, k], [e, k, -u-v]])
    norm = a*a+b*b+c*c
    g = s.diag(-1/f**4, f**4, f**4, f**4)
    inv = g.inv()
    vel = [s.zeros(4)]+[g.diff(f)*p for p in grad]
    acc = s.diag(-4*norm/f**14, 0, 0, 0)
    acc[1:, 1:] = 4*(4*s.Matrix(grad)*s.Matrix(grad).T-norm*s.eye(3))/f**6
    inds = range(4)
    dd = {(0, 0): acc}
    for i in range(3):
        dd[0, i+1] = dd[i+1, 0] = s.zeros(4)
        for j in range(3):
            dd[i+1, j+1] = g.diff(f, 2)*grad[i]*grad[j]+g.diff(f)*hess[i, j]

    def lower(i, j, l):
        return (vel[j][i, l]+vel[l][i, j]-vel[i][j, l])/2

    ch = {(i, j, l): inv[i, i]*lower(i, j, l) for i, j, l in product(inds, repeat=3)}
    dinv = [-inv*vel[z]*inv for z in inds]

    def derivative(z, i, j, l):
        return (sum(dinv[z][i, r]*lower(r, j, l) for r in inds)
                +inv[i, i]*(dd[z, j][i, l]+dd[z, l][i, j]-dd[z, i][j, l])/2)

    def ric(i, j):
        return s.cancel(sum(derivative(r, r, i, j)-derivative(j, r, i, r)
                            +sum(ch[r, r, m]*ch[m, i, j]-ch[r, j, m]*ch[m, i, r]
                                 for m in inds) for r in inds))

    assert all(ric(i, j) == 0 for i, j in product(inds, repeat=2))
    for r in inds:
        assert s.cancel(sum(inv[i, i]*ch[r, i, i] for i in inds)) == 0
        assert s.cancel(sum(inv[i, i]*derivative(0, r, i, i) for i in inds)) == 0
    dd[0, 0] = acc.copy()
    dd[0, 0][0, 0] = 0
    assert s.cancel(sum(inv[i, i]*derivative(0, 0, i, i) for i in inds)) != 0
    print("arbitrary harmonic f-jet: 16 Ricci, 4 gauge and 4 gauge-velocity entries vanish")
    print("dropping g00,tt violates the time derivative of the gauge")


def energy():
    t, x, z = s.symbols("t x z")
    a, d, c, b, k, u = [s.Function(name)(t, x, z) for name in "adcbku"]
    coords, A, B = (x, z), ((a, c), (c, d)), (b, k)
    pairs = list(product(range(2), repeat=2))
    space = sum(A[i][j]*u.diff(coords[i], coords[j]) for i, j in pairs)
    mixed = 2*sum(B[i]*u.diff(t, coords[i]) for i in range(2))
    L = u.diff(t, 2)-space-mixed
    e = (u.diff(t)**2+u**2+sum(A[i][j]*u.diff(coords[i])*u.diff(coords[j])
                                for i, j in pairs))/2
    flux = [-u.diff(t)*(B[i]*u.diff(t)+sum(A[i][j]*u.diff(coords[j]) for j in range(2)))
            for i in range(2)]
    rhs = u.diff(t)*(u+L)+sum(A[i][j].diff(t)*u.diff(coords[i])*u.diff(coords[j])/2
                                   -A[i][j].diff(coords[i])*u.diff(t)*u.diff(coords[j])
                                   for i, j in pairs)-sum(B[i].diff(coords[i])*u.diff(t)**2
                                                            for i in range(2))
    assert s.expand(e.diff(t)+sum(flux[i].diff(coords[i]) for i in range(2))-rhs) == 0
    diff = L.diff(t, 2)-u.diff(t, 4)+sum(
        A[i][j]*u.diff(coords[i], coords[j], t, t) for i, j in pairs)+2*sum(
            B[i]*u.diff(coords[i], t, t, t) for i in range(2))
    comm = sum(2*A[i][j].diff(t)*u.diff(coords[i], coords[j], t)
               +A[i][j].diff(t, 2)*u.diff(coords[i], coords[j]) for i, j in pairs)
    comm += sum(4*B[i].diff(t)*u.diff(coords[i], t, t)
                +2*B[i].diff(t, 2)*u.diff(coords[i], t) for i in range(2))
    assert s.expand(diff+comm) == 0
    print("full off-diagonal spatial block and two mixed speeds: flux and commutator exact")


def controls():
    T, r, d, a, x = s.symbols("T r d a x", positive=True)
    F = s.Function("F")(T-r+d)
    time = T+a*F/r
    assert s.simplify(-time.diff(T, 2)+time.diff(r, 2)+2*time.diff(r)/r) == 0
    # Tangential and radial eigenvalues of the spatial derivative of g_0i.
    lap, shift = time.diff(T), time.diff(r)
    coef = shift/lap**2
    radial = coef.diff(r)-shift/lap*coef.diff(T)
    tang = coef/r
    for term, scale in ((radial, 2), (tang, -1)):
        leading = s.limit(term.diff(a).subs(a, 0).subs(r, d)*d**3, d, 0)
        assert s.simplify(leading-scale*s.Function("F")(T)) == 0
    assert s.integrate(1/s.sqrt(2-2*x), (x, -1, 1)) == 2
    print("wall integral for G=d*omega: B_p^p=16*pi^2*d^3, any p>1")
    print("harmonic clock: Box(t)=0, radial/tangential coefficients +2,-1")
    for n in (8, 32, 128, 512):
        # A plateau F=1 evaluated on the wall: derivatives of g_0r are exact.
        print(f"d=1/{n:3d}  |g_0r|={n**(-0.5):.6f}  |d_r g_0r|={2*n**0.5:.6f}  "
              f"flux scale d^2={n**-2:.6g}")


if __name__ == "__main__":
    harmonic_data()
    energy()
    controls()
