"""Matched surfaces. Independent finite quadrature; no fit to a dust target."""

from functools import lru_cache

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.optimize import root
from scipy.special import expit
import sympy as sy

from vacuum_spheres import field, sites, surface_points


def exact():
    r = sy.Symbol("r", positive=True)
    g = (1+r*r)**sy.Rational(-3, 2)
    lap = g.diff(r, 2)+g.diff(r)/r
    densities = [g*g, g*lap, (g.diff(r, 2)-g.diff(r)/r)**2/2]
    values = [sy.integrate(sy.factor(2*sy.pi*r*f), (r, 0, sy.oo)) for f in densities]
    if values != [sy.pi/2, -3*sy.pi/4, 15*sy.pi/8]:
        raise AssertionError(values)
    print("Narrow cap integrals:", *values)


def cutoff(v, width):
    # One at 0..width/2 and zero after width, with derivatives in v.
    x = 2*v/width-1
    a = np.zeros((3, len(v)))
    a[0, x <= 0] = 1.
    mid = (0 < x) & (x < 1)
    y = x[mid]
    p = expit(1/y - 1/(1-y))
    u = (-1/y**2-1/(1-y)**2)*2/width
    up = (2/y**3-2/(1-y)**3)*(2/width)**2
    a[:, mid] = [p, p*(1-p)*u, p*(1-p)*(up+(1-2*p)*u**2)]
    return a


def polar_grid(h, s, d, order, width):
    # One of six axis caps, eight equal azimuthal sectors per cap.
    w, z = h*width, d*h**(-0.25)
    if z >= w/2:
        raise ValueError("narrow correction outside the plateau")
    knots = np.unique(np.r_[0., np.linspace(z/2, z, 7), np.linspace(w/2, w, 7),
                            np.geomspace(z, w/2, 4)])
    nodes, weights = leggauss(order)
    v = ((knots[1:]+knots[:-1])[:, None]/2 +
         np.diff(knots)[:, None]*nodes/2).ravel()
    weights = (np.diff(knots)[:, None]*weights/2).ravel()
    ph, weight = leggauss(5 if order < 20 else 9)
    angle = np.tile((1+ph)*(np.pi/8), len(v))
    theta = np.repeat(v/s, len(ph))
    da = np.outer(weights/s, weight*np.pi/8).ravel()*np.sin(theta)*48
    n = np.column_stack([np.cos(theta), np.sin(theta)*np.cos(angle),
                         np.sin(theta)*np.sin(angle)])
    e = np.column_stack([-np.sin(theta), np.cos(theta)*np.cos(angle),
                         np.cos(theta)*np.sin(angle)])
    v = np.repeat(v, len(ph))
    wide = cutoff(v, w)
    f, df, ddf = cutoff(v, z)
    y = v/d
    g = (1+y*y)**(-1.5)
    gp = -3*y*(1+y*y)**(-2.5)/d
    gpp = (12*y*y-3)*(1+y*y)**(-3.5)/d**2
    narrow = np.array([f*g, f*gp+df*g, f*gpp+2*df*gp+ddf*g])
    return n, e, da, theta, wide, narrow


def observations(points, alpha, xyz, normal, da, mean, traceless):
    # Integrate area, A'', I, A'''', and squared physical mean curvature.
    # Compute A'' from tangential variation via integration by parts.
    total = np.zeros(5)
    step = max(1, 64000//len(points))
    for start in range(0, len(normal), step):
        ix = slice(start, start+step)
        psi, grad, hess = field(points, alpha, xyz[ix])
        n = normal[ix]
        dn = (n*grad).sum(axis=1)/psi
        mat = (-2*psi[:, None, None]*hess + 6*grad[:, :, None]*grad[:, None, :] -
               2*(grad**2).sum(axis=1)[:, None, None]*np.eye(3))/psi[:, None, None]**6
        sn = (mat*n[:, None, :]).sum(axis=2)
        j4 = 5*(sn*sn).sum(axis=1)-(mat*mat).sum(axis=(1, 2))-3*(sn*n).sum(axis=1)**2
        total += np.array([psi**4, 2*mean[ix]*dn+4*dn*dn, traceless[ix],
                           psi**4*j4, (mean[ix]+4*dn)**2]) @ da[ix]
    return total


def surfaces(n, order, spherical_order, width, lam, scale):
    h, s, d = 1/n, 0.5, scale/n**2.5
    p, m, ids = sites(n)
    active = (ids == int((s*n)**2))
    if active.sum() != 6:
        raise AssertionError(active.sum())
    alpha = m[active][0]
    angular, e, da, th, broad, fine = polar_grid(h, s, d, order, width)
    base_radius = s+d
    grids = list(surface_points(p, base_radius, spherical_order))
    directions = np.vstack([pair[0] for pair in grids])
    dw = np.concatenate([pair[1] for pair in grids])/base_radius**2

    @lru_cache(None)
    def round_data(mu):
        r = base_radius+mu
        return observations(p, m, directions*r, directions, dw*r*r, 2/r+0*dw, 0*dw)

    def caps(mu, amp, wide):
        q, qp, qpp = amp*alpha*fine+wide*lam*h*h*broad
        q = q+base_radius+mu
        qp, qpp = s*qp, s*s*qpp
        speed = np.sqrt(q*q+qp*qp)
        normal = (q[:, None]*angular - qp[:, None]*e)/speed[:, None]
        meridian = (q*q+2*qp**2-q*qpp)/speed**3
        parallel = (q-qp/np.tan(th))/(q*speed)
        return observations(p, m, angular*q[:, None], normal, da*q*speed,
                            meridian+parallel, (meridian-parallel)**2/2)

    @lru_cache(None)
    def background(mu):
        return round_data(mu)-caps(mu, 0., False)

    def pair(params):
        shift, a, b = params
        mu = shift*d
        return (background(mu)+caps(mu, a, True), background(0.)+caps(0., b, False))

    return pair


def as_physical(values):
    area, second, norm, fourth, willmore = values
    r = np.sqrt(area/(4*np.pi))
    acc = second/(8*np.pi*r)
    mass = r/2*(1-willmore/(16*np.pi))
    if abs(second+8*np.pi*mass/r+norm/2) > 2e-7:
        raise AssertionError(("mass", second, mass, norm))
    return np.array([r, acc, mass, (fourth-24*np.pi*acc**2)/(8*np.pi*r)])


def trial(n, width=0.32, lam=0.025, scale=0.18, report_only=False):
    settings = (width, lam, scale)
    d = scale/n**2.5
    pair = surfaces(n, 16, 9, *settings)

    def mismatch(x):
        a, b = pair(x)
        return (a[:3]-b[:3])/[d*30, 1., 1.]

    answer = root(mismatch, [-0.01, 0.4, 0.4], tol=2e-10)
    ok = answer.success and max(abs(answer.fun)) < 1e-8
    print("n=%d width=%.4f lambda=%.3f scale=%.2f matched=%s" %
          (n, width, lam, scale, ok), flush=True)
    if report_only:
        # Preserve this diagnostic even if a different numerical solver
        # happens to find another root. Failure is not a nonexistence proof.
        return
    if not ok:
        raise AssertionError(answer)
    shift, a, b = answer.x
    if not (abs(shift) < 0.25 and 0 <= a <= 2 and 0 <= b <= 1 and
            d*(1+abs(shift))+lam/n**2+2*3/(4*np.pi*n**3) <
            np.sqrt(0.25+1/n**2)-0.5):
        raise AssertionError(("outside level", answer.x))
    print("  mu/d=%+.8f  a=%.8f  b=%.8f" % (shift, a, b), flush=True)
    # Evaluate the same parameters on a finer grid without any refit.
    refined = surfaces(n, 26, 13, *settings)
    left, right = [as_physical(x) for x in refined(answer.x)]
    gap = max(abs(left[:3]-right[:3]))
    print("  A  R=%.9f  R''=%+.9f  m_H=%+.9f  R4=%+.6e" % tuple(left))
    print("  B  R=%.9f  R''=%+.9f  m_H=%+.9f  R4=%+.6e" % tuple(right))
    print("  max difference in first three readings < 1e-7:", gap < 1e-7)
    if gap > 1e-7 or right[3] < 1.25*left[3] or left[3] <= 0:
        raise AssertionError((gap, left, right))


if __name__ == "__main__":
    exact()
    trial(4, width=1/16, lam=0.08, scale=0.1, report_only=True)
    trial(4)
    trial(8)
