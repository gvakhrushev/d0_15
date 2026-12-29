"""Numerical checks on two LTB solutions and two limiting B19 initial slices."""

import numpy as np
from numpy.polynomial.legendre import leggauss

LAM = 2/9


def require(value, label):
    if not value:
        raise AssertionError(label)


def profile(kind, t, z):
    """Return a, its time derivative, its label derivative, and k."""
    if kind == "flat":
        tau = t - 0.35*(1-z*z)**4
        a = tau**(2/3)
        v = 2/(3*np.cbrt(tau))
        return a, v, 2.8*z*(1-z*z)**3*v, 0*z
    if kind != "turn":
        raise ValueError(kind)
    a0 = 1 + 0.4*z*z
    phase = t*np.sqrt(8*LAM/a0**3)
    require(np.max(np.abs(phase)) < np.pi, "focusing")
    eta = phase/2
    for _ in range(9):
        eta = eta - (eta + np.sin(eta) - phase)/(1 + np.cos(eta))
    require(np.max(np.abs(eta + np.sin(eta) - phase)) < 2e-14, "time inversion")
    a = a0*(1+np.cos(eta))/2
    v = -np.sqrt(2*LAM/a0)*np.tan(eta/2)
    az = 0.8*z*(a - 1.5*t*v)/a0
    return a, v, az, 2*LAM/a0


def nodes(n):
    x, w = leggauss(10)
    i = np.arange(n)[:, None]
    return ((i+(x+1)/2)/n).ravel(), np.tile(w/(2*n), n)


def block(q, a, v, k):
    d = 1-k*q*q
    require(float(d.min()) > 0, "D")
    speed = q*v
    return np.array([-1+speed**2/d, -speed/d, 1/d])


def compare(kind, t, n):
    # Work at equal areal radius in both zones. The reference is sampled
    # on an independent fine grid. No continuum bound is inferred from it.
    fine = np.linspace(0, 1, 65537)
    a, v, az, k = profile(kind, t, fine)
    require(np.all(a+fine*az > 0), "shell crossing")
    ref = block(fine, a, v, k)
    radii = fine*a
    q, wt = nodes(n)
    right = np.ceil(q*n)/n
    mid = np.floor(q*n)/n
    layer = profile(kind, t, right)
    exact = profile(kind, t, q)
    errors = []
    for label, data in ((q, layer), (mid, exact)):
        radius = label*data[0]
        estimated = block(label, data[0], data[1], data[3])
        target = np.array([np.interp(radius, radii, row) for row in ref])
        errors.append(np.max(np.abs(estimated-target)))

    def weights(k):
        return wt*3*LAM*q*q/np.sqrt(1-k*q*q)

    mass, mass_n = weights(exact[3]), weights(layer[3])
    path_error = max(np.max(np.abs(q*(layer[0]-exact[0]))),
                     np.max(np.abs(q*(layer[1]-exact[1]))),
                     np.max(LAM*q*np.abs(layer[0]**-2-exact[0]**-2)))
    # V / (4*pi). For a gap p varies at q=floor(Np)/N, including q=0.
    a, _, az, k = exact
    total = np.sum(wt*q*q*a*a*(a+q*az)/np.sqrt(1-k*q*q))
    gap = np.sum(wt*q**3*a*a*az/np.sqrt(1-k*q*q))
    gap_n = np.sum(wt*mid**3*a*a*az/np.sqrt(1-k*mid*mid))
    layer_n = np.sum(wt*q*q*layer[0]**3/np.sqrt(1-layer[3]*q*q))
    return np.array([*errors, path_error, abs(mass.sum()-mass_n.sum()),
                     abs(gap_n/(gap_n+layer_n)-gap/total), gap/total])


def layers():
    for kind, times in [("flat", [0.8, 1.0, 1.4, 2.0]),
                        ("turn", [-1.6, -0.8, 0, 0.8, 1.6])]:
        print(kind, "t =", times)
        print("  N     g_layer       g_gap        path      mass_abs   gap_frac_err")
        previous = None
        for n in (8, 16, 32, 64, 128):
            rows = np.asarray([compare(kind, t, n) for t in times])
            maximum = rows[:, :-1].max(axis=0)
            print("%3d" % n, *("%12.5e" % v for v in maximum))
            require(np.isfinite(rows).all(), "nonfinite estimate")
            if previous is not None:
                require(np.all(maximum <= 0.80*previous+1e-13), (kind, n, maximum))
            previous = maximum
        print("limiting gap fraction at those times:", *("%.6f" % x for x in rows[:, -1]))


def initial_slices():
    x, w = nodes(64)
    c = 1-1/(4*np.sqrt(2))
    for name, psi, slope, sigma, exterior, sense in [
        ("decreasing", c+0.5/np.sqrt(1+x*x), -0.5*x/(1+x*x)**1.5,
         3/(4*np.pi*(1+x*x)**2.5), 1/(2*np.sqrt(2)), 1),
        ("uniform_sigma", 1+0.25*(1-x*x/3), -x/6,
         0*x+1/(4*np.pi), 1/3, -1),
    ]:
        radius = x*psi**2
        gamma = 1+2*x*slope/psi
        local_mass = radius*(1-gamma**2)/2
        rho = sigma*psi**-5
        mean = 3*local_mass/(4*np.pi*radius**3)
        require(np.all(gamma > 0) and np.all(sense*(mean-rho) > 0), name)
        direct = np.sum(w*4*np.pi*x*x*psi*sigma)
        measure = np.sum(w*4*np.pi*rho*radius**2*(psi**2+2*x*psi*slope)/gamma)
        far = np.sum(w*4*np.pi*x*x*sigma)
        require(abs(direct-measure) < 1e-13 and abs(far-exterior) < 1e-13, "mass")
        print("B19 %-14s M=%.9f  proper=%.9f  difference=%.9f  C=%s" %
              (name, far, measure, measure-far, "yes" if sense > 0 else "no"))
    # A smooth flat counterexample. At t=1, q=z, B=0.3*z^2.
    z = np.array([0.25, 1.0])
    tau = 1-0.3*z*z
    rise = np.diff(LAM/tau**2)[0]
    require(1-0.7*z[-1]**2 > 0 and rise > 0, "obstruction")
    print("Increasing M/R^3 at z=1/4,1: uniform error >= %.9f" % (rise/2))


def displaced():
    # Angular averages with X1=C+R*n1, density factor 1+z*beta*n1.
    # For D=1 the full first moment has to vanish at all times.
    x = np.linspace(0., 1., 65537)
    z = (x[1:]+x[:-1])/2
    step = x[1]
    beta = 0.5*np.maximum(1-((z-0.5)/0.25)**2, 0)**4
    require(np.all(z*beta < 1), "intersecting displaced spheres")

    def moments(t, n):
        p = np.ceil(z*n)/n if n else z
        rad = z*profile("flat", t, p)[0]
        inc = step*rad*beta
        centre = -np.cumsum(inc[::-1])[::-1]+inc/2
        weight = 3*step*z**2
        first = np.sum(weight*(centre+rad*z*beta/3))
        wrong = np.sum(weight*centre)
        third = np.sum(weight*(centre**3+centre*rad**2 +
                               z*beta*(centre**2*rad+rad**3/5)))
        return first, wrong, third

    print("displaced flat cloud: t, first moment, without angular weight, third, errors at N=8,128")
    for t in (0.8, 1., 2.):
        first, wrong, third = moments(t, 0)
        err = []
        for n in (8, 128):
            i, _, j = moments(t, n)
            require(abs(i) < 1e-10, "layer dipole")
            err.append(abs(j-third))
        require(abs(first) < 1e-10 and abs(wrong) > 1e-4, "angular mass")
        require(abs(third) > 1e-6 and err[-1] < 0.2*err[0], "third moment")
        print("%3.1f   <1e-10  %+.6f  %+.6e  %.4e  %.4e" %
              (t, wrong, third, *err))


if __name__ == "__main__":
    layers()
    initial_slices()
    displaced()
