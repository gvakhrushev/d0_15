"""Test all the signs in harmonic-field transport on moving maximal bridges."""

import numpy as np
from numpy.polynomial import Polynomial
from scipy.integrate import solve_ivp


def bridge(r0, w):
    # Unit mass, right lapse 1, left lapse 0. Use the signed coordinate
    # w for solving the spatial problems, not as a comoving label.
    beta = 2/r0-1
    z = Polynomial([0., 1.])
    y = z*(2-z)
    b = 1-beta*y*(1+y+y*y)
    # Left regular solution L of (B L')' = 8 L/(B y^2), B^2=b.
    # Select L ~ (w+1)^2. Coefficient of the new term is 4n(n-1)-8.
    def ode_value(l):
        return (b*l.deriv(2)+.5*b.deriv()*l.deriv())*y**2-8*l

    l = z*z
    for n in range(3, 12):
        l -= z**n*(ode_value(l).coef[n]/(4*n*(n-1)-8))

    def rhs(t, data):
        y = 1-t*t
        B = np.sqrt(1-beta*y*(1+y+y*y))
        return [data[1]/B, 8*data[0]/(B*y*y)]

    start = .001
    opts = dict(method="DOP853", rtol=5.e-13, atol=2.e-15, dense_output=True)
    run = solve_ivp(rhs, (start-1., .95),
                    [l(start), np.sqrt(b(start))*l.deriv()(start)], **opts)
    assert run.success
    v, flux = run.sol(0.)
    # Wronskian with the reflected regular solution L(-w) at zero
    # gives 2*v*flux. The desired coefficient of 1/(1-w) is r0/2.
    factor = 3*r0/(4*v*flux)
    p, dp = run.sol(np.maximum(w, start-1.))
    B = np.sqrt(b(w+1))
    p = np.where(w < start-1., l(w+1), p)*factor
    dp = np.where(w < start-1., l.deriv()(w+1), dp/B)*factor
    assert np.all(dp > 0.) and p[-1] > 1.25
    return p, dp, B


def gauge(r0, w):
    beta = 2/r0-1
    def rhs(t, a):
        y = 1-t*t
        B = np.sqrt(1-beta*y*(1+y+y*y))
        return [a[1]/B, 24*beta*y*y*a[0]/B]

    run = solve_ivp(rhs, (-1., 1.), [0., 1.], method="DOP853",
                    rtol=5.e-13, atol=2.e-15, dense_output=True)
    assert run.success
    return run.sol(w)[0]/run.y[0, -1], run.sol(0.)[0]/run.y[0, -1]


def trace(r0, n):
    s, weight = np.polynomial.legendre.leggauss(n)
    w = .97*s-.03
    weight *= .97
    y = 1-w*w
    C = -r0*r0*np.sqrt(2/r0-1)
    N, N0 = gauge(r0, w)
    rdot = N0*C/r0**2
    wdot = C*y*(N*y**3-N0)/(2*r0**3*w)

    def get(a):
        r = a/y
        p, dp, B = bridge(a, w)
        dl = 2*r*r/(a*B)
        radial, angular = (dp/dl)**2, (p/r)**2
        z = np.maximum(0., 1-(p/1.25)**2)
        phi, grad = z**6, -12*p*z**5/(1.25**2)
        vol = r*r*dl*weight
        val = np.sum(vol*phi*(radial+2*angular))
        return val, p, dp, radial, angular, phi, grad, vol

    e = .00015
    base = get(r0)
    samples = [get(r0+k*e) for k in (-2, -1, 1, 2)]
    def deriv(idx):
        a, b, c, d = [row[idx] for row in samples]
        return (a-8*b+8*c-d)/(12*e)

    value, _, dp, radial, angular, phi, grad, vol = base
    rate = rdot*deriv(0)
    W = rdot*deriv(1)+wdot*dp
    k = C*(y/r0)**3
    drift = np.sum(vol*grad*W*(2*angular-radial))
    source = np.sum(vol*phi*4*N*k*(radial-angular))
    frozen = np.sum(vol*grad*rdot*deriv(1)*(2*angular-radial))
    return np.array([value, rate, drift, source, frozen])


if __name__ == "__main__":
    print("1097: tr(P)[phi] / (4*pi); d/dt vs transport + K, independent lapse and Wronskian")
    for r in (1.94, 1.8, 1.66, 1.56):
        low = trace(r, 192)
        high = trace(r, 320)
        value, exact, drift, change, wrong = high
        assert abs(exact-drift-change) < 3.e-9
        assert max(abs(high-low)) < 5.e-8
        assert abs(exact-change-wrong) > .0005
        assert abs(exact-drift) > .02
        print(f"r0={r:.2f} value={value:.7f} derivative={exact:.7f}"
              f" transport={drift:.7f} K={change:.7f}")
    print("error < 3e-9; quadrature difference < 5e-8; freezing w fails by > 5e-4")
    print("This tests the identity, not the many-hole evolution.")
