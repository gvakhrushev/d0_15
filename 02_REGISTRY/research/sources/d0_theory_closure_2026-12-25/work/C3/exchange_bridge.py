"""Independent checks of the two-ended barrier and the four matching moments."""

import numpy as np
import sympy as sp


def barrier():
    r, a = sp.symbols("r a", positive=True)
    f = 1-2/r
    g = sp.Matrix([[-f, 1-f*a], [1-f*a, a*(2-f*a)]])
    assert sp.cancel(g.det()+1) == 0
    assert sp.cancel(g.inv()[1, 1]-f) == 0
    for speed in (-1/a, f/(2-f*a)):
        direction = sp.Matrix([1, speed])
        assert sp.cancel((direction.T*g*direction)[0]) == 0
    assert sp.cancel(sp.Rational(9, 8)-f*(1+4/r)-(r-8)**2/(8*r**2)) == 0
    # n = grad r / sqrt(-g^rr) in the future interior, so n^r < 0.
    h = sp.diff(-r*r*sp.sqrt(-f), r)/r**2
    assert sp.simplify(h*r*r*sp.sqrt(-f)-(2*r-3)) == 0
    h1, h2, h3 = [sp.simplify(h.subs(r, x)) for x in
                  (sp.Rational(5, 4), sp.Rational(3, 2), sp.Rational(7, 4))]
    assert h1 < 0 and h2 == 0 and h3 > 0
    print("1040,1042: det=-1, both radial null slopes exact,"
          f" H(5/4)={h1}, H(3/2)=0, H(7/4)={h3}")


def moments(mu, eps, inward, defect=0.):
    # Integrate the Laplacian of a cut between two harmonic functions.
    # The quintic cutoff suffices here, since its first two traces match.
    zz, wz = np.polynomial.legendre.leggauss(16)
    rr, wr = np.polynomial.legendre.leggauss(26)
    phi = np.arange(32)*2*np.pi/32
    r, z, p = np.meshgrid(1.5+.5*rr, zz, phi, indexing="ij")
    area = np.sqrt(1-z*z)
    n = np.stack((area*np.cos(p), area*np.sin(p), z), axis=-1)
    weights = wr[:, None, None]*.5*wz[None, :, None]*(2*np.pi/32)*r**2
    v = n[..., 0]*n[..., 1]+.25*(3*n[..., 2]**2-1)
    power = -3 if inward else 2
    quad = eps*v*r**power
    dip = defect*z/r**2
    vi = mu/(2*r)+quad+dip
    di = (-mu/(2*r)+power*quad-2*dip)/r
    q = mu*eps*np.array([.3, -.4, .27, -.37])
    center = q[1:]/(mu+q[0])
    distance = np.linalg.norm(r[..., None]*n-center, axis=-1)
    vo = (mu+q[0])/(2*distance)
    do = -vo*(r-np.sum(n*center, axis=-1))/distance**2
    t = r-1
    cut = t**3*(10-15*t+6*t*t)
    first = 30*t**2*(1-t)**2
    second = 60*t*(1-t)*(1-2*t)
    U = 1+vi+cut*(vo-vi)
    lap = (second+2*first/r)*(vo-vi)+2*first*(do-di)
    test = np.concatenate([np.ones_like(r)[..., None], n*r[..., None]], axis=-1)

    def integrate(x):
        return np.einsum("ijk,ijkl->l", weights*(-8*x), test)/(16*np.pi)

    target = q.copy()
    target[3] -= 2*defect
    linear = integrate(lap)
    nonlinear = integrate(lap/U**5)
    err = float(np.max(np.abs(linear-target)))
    residual = float(np.max(np.abs(nonlinear-q))/(mu*eps))
    assert err < 3.e-15
    bound = np.max(np.abs(U-1)*5*np.maximum(1, U**-6))
    majorant = np.max(np.einsum("ijk,ijkl->l", weights*8*np.abs(lap), np.abs(test)))
    assert np.max(np.abs(nonlinear-linear)) <= bound*majorant/(16*np.pi)
    if defect:
        assert abs(linear[3]-q[3]) > 1.99*abs(defect)
    return err, residual


if __name__ == "__main__":
    barrier()
    for inward in (False, True):
        checks = [moments(mu, mu**2, inward) for mu in (.08, .04, .02, .01)]
        e = [result[1] for result in checks]
        # The O(mu eps) estimate has a profile-dependent constant. Check
        # the observed convergence ratio separately on these probes.
        assert all(.45 < b/a < .55 for a, b in zip(e, e[1:]))
        print("1049:", "left" if inward else "right",
              "four linear moments / (16 pi) error < 3e-15,"
              " nonlinear max residual / (16 pi mu eps):", *(f"{x:.5f}" for x in e))
    moments(.04, .04**2, True, 1.e-3)
    print("1049: inserted Kelvin dipole 0.001 changes normalized z moment by -0.002")
    beta, delta = sp.Rational(1, 3), sp.Rational(1, 10)
    exponent = 2-beta*(5+delta)
    assert exponent == sp.Rational(3, 10)
    assert 2-sp.Rational(2, 5)*(5+delta) < 0
    print("1055: beta=1/3, delta=1/10 gives m^(3/10); beta=2/5 fails this bound")
    print("These tests do not simulate nonlinear stability or repeated exchanges.")
