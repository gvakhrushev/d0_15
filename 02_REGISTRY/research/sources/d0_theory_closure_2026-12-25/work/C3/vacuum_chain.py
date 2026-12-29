"""Axial chains of neighbouring holes. No exterior-vertex reconstruction here."""

from functools import lru_cache

import numpy as np
from numpy.polynomial.legendre import Legendre, leggauss
from scipy.integrate import quad
from scipy.optimize import brentq

from vacuum_cells import metric2, sampled
from vacuum_position import ramp
from vacuum_spheres import sites, reference


def grouped(n):
    # All punctures with identical longitudinal and transverse distances
    # contribute identically on the axis. There is no multipole truncation.
    xyz, alpha, _ = sites(n)
    grid = np.rint(xyz*n).astype(int)
    key = (grid[:, 0]+n)*(n*n+1)+(grid[:, 1:]**2).sum(axis=1)
    active, ids = np.unique(key, return_inverse=True)
    j, k = np.divmod(active, n*n+1)
    return (j-n)/n, k/n**2, np.bincount(ids.ravel(), weights=alpha)


def fields(source, x):
    axis, transverse, alpha = source
    out = np.empty((len(x), 4))
    step = max(1, 96000//len(axis))
    for i in range(0, len(x), step):
        ix = slice(i, i+step)
        d = x[ix, None]-axis
        r2 = 1/(d*d+transverse)
        c = (alpha/2)*np.sqrt(r2)
        psi = 1+c.sum(axis=1)
        c *= r2
        first = -(c*d).sum(axis=1)
        second = (c*(3*d*d*r2-1)).sum(axis=1)
        # Along the symmetry axis the transverse components of grad psi vanish.
        j2 = 2*second/psi**3-4*first**2/psi**4
        out[ix] = np.column_stack((psi**2, j2, first, second))
    return out


@lru_cache(None)
def grid(order):
    return leggauss(order)


def half(source, p, direction, h, order):
    axis, transverse, alpha = source
    s2 = (axis-p)**2+transverse
    here = s2 < h**2/10
    own = alpha[here].item()
    reg = 1+(alpha[~here]/(2*np.sqrt(s2[~here]))).sum()
    m = own*reg
    r0 = own/(2*reg)
    u, w = grid(order)
    # The starting sphere has initial isotropic radius b/2.
    knots = np.linspace(np.log(r0), np.log(h/8), 4)
    z = np.exp(((knots[1:]+knots[:-1])[:, None]+np.diff(knots)[:, None]*u)/2).ravel()
    wt = (np.diff(knots)[:, None]*w/2).ravel()*z
    obs = fields(source, p+direction*z)
    inner = wt@obs[:, :2]
    # Read the transition in initial proper radial length.
    y = (u+3)/16
    obs1 = fields(source, p+direction*h*y)
    poly = [Legendre.fit(y, f, order-1, domain=(1/8, 1/4)) for f in obs1[:, :2].T]
    proper = poly[0].integ(lbnd=1/8)
    end = brentq(lambda t: proper(t)-1/32, 1/8, 1/4, xtol=1e-15)
    nodes, weights = grid(80)
    z1 = (end+1/8+(end-1/8)*nodes)/2
    q, dq = ramp(32*proper(z1))
    weights = weights*(end-1/8)/2
    # Middle of the gap: clocks all at full rate, s between h/4 and h/2.
    middle = fields(source, p+direction*h*(u+3)/8)
    length, middle2 = h/8*w@middle[:, :2]
    initial = inner[0]+h*proper(1/4)+length
    min_j = min(obs[:, 1].min(), obs1[:, 1].min(), middle[:, 1].min())
    vals = []
    for k in (1., 2.):
        rate = k*m/h
        proj = (inner[1]*rate**2+middle2+h*poly[1].integ(lbnd=end)(1/4) +
                h*(weights@((rate+(1-rate)*q)**2*poly[1](z1))))
        slope = weights@(((1-rate)*32*dq)**2*poly[0](z1))/h
        vals.extend([proj, proj-slope])
    return np.array([initial, 2*middle2, *vals]), min_j


def chain(n, order=22):
    points = grouped(n)
    sumv, least = np.zeros(6), np.inf
    for j in range(n//4, n//2):
        for p, direction in ((j/n, 1), ((j+1)/n, -1)):
            row, low = half(points, p, direction, 1/n, order)
            sumv += row
            least = min(least, low)
    length, mid, proj, raw, other, _ = sumv
    return np.array([length, mid, proj, other-proj, raw/n**2, least])


def shifted(n, order=18):
    # A contiguous line at transverse offset h/2. No symmetry simplification.
    p, alpha, _ = sites(n)
    u, w = grid(order)
    x = (np.arange(n//4, n//2)[:, None]+(u+1)/2).ravel()/n
    xyz = np.column_stack((x, np.full_like(x, 0.5/n), np.zeros_like(x)))
    weights = np.tile(w, n//4)/(2*n)
    length, accel, flux = 0., 0., 0.
    for ix, psi, grad, hess in sampled(p, alpha, xyz):
        length += weights[ix]@psi**2
        accel += weights[ix]@(metric2(psi, grad, hess)[:, 0, 0]/(2*psi**2))
        flux += weights[ix]@(2*(grad**2).sum(axis=1)/psi**4)
    # Integrate 2*d_x(psi_x / psi^3) across all cells exactly.
    for value, sign in [(0.25, -1), (0.5, 1)]:
        z = np.array([[value, 0.5/n, 0.]])
        _, psi, grad, _ = next(sampled(p, alpha, z))
        flux += sign*2*grad[0, 0]/psi[0]**3
    if not np.isfinite(accel+flux+length) or abs(flux-accel) > 5e-9:
        raise AssertionError(("shifted", flux, accel))
    return length, accel


def shell_series(t, bound=64):
    # Independent evaluation of the infinite lattice coefficient.
    # Truncate the central plane, sum all vertical images of 2D Fourier modes.
    def norms(size):
        axis = np.arange(-size, size+1)
        k, count = np.unique(np.add.outer(axis**2, axis**2), return_counts=True)
        return k[1:], count[1:]
    k, count = norms(bound)
    v = t[:, None]
    plane = np.sum(((2*v**2-k)/(2*(v**2+k)**2.5)+0.5/k**1.5)*count, axis=1)
    k, count = norms(12)
    r = np.sqrt(k)
    a = 2*np.pi*r
    terms = (np.exp(-a*(1-v))+np.exp(-a*(1+v))-2*np.exp(-a))/(1-np.exp(-a))
    other = np.sum(terms*(2*np.pi**2*r*count), axis=1)
    return 1/t**3+plane+other


def dust(r):
    psi = reference(r)[-1]
    one = -r/(2*(1+r*r)**1.5)
    two = (2*r*r-1)/(2*(1+r*r)**2.5)
    return 2*two/psi**3-4*one**2/psi**4


def analytic():
    target = quad(dust, 0.25, 0.5)[0]
    shift = 4*quad(lambda r: 3*reference(r)[-1]/(4*np.pi*(1+r*r)**2.5), 0.25, 0.5)[0]
    tilt = -16*quad(lambda y: ramp(np.array([y]))[1, 0]**2, 0., 1.)[0]
    t, w = grid(48)
    coef = (w@shell_series((3+t)/8))/2
    check = (w@shell_series((3+t)/8, 120))/2
    if not np.isfinite(coef+check) or abs(coef-check) > 1e-5:
        raise AssertionError("lattice series truncation")

    def middle(r):
        psi = reference(r)[-1]
        sigma = 3/(4*np.pi*(1+r*r)**2.5)
        return dust(r)+2*sigma/psi**3*(2*np.pi/3+coef)

    # Compute the full projected limit independently of the point cloud.
    z, wz = grid(16)
    x = (3+z)/8
    psi = reference(x)[-1]
    sigma = 3/(4*np.pi*(1+x*x)**2.5)
    edge = 0.125+1/(32*psi**2)
    u, wu = grid(56)
    first = 0.125+(edge-0.125)[:, None]*(1+u)/2
    second = edge[:, None]+(0.5-edge)[:, None]*(1+u)/2
    centers = np.column_stack([first, second])
    w1 = ((edge-0.125)[:, None]*wu/2)*ramp((1+u)/2)[0]**2
    w2 = (0.5-edge)[:, None]*wu/2
    weights = np.column_stack([w1, w2])
    micro = shell_series(centers.ravel()).reshape(centers.shape)
    accel = dust(x)[:, None]+(2*sigma/psi**3)[:, None]*(2*np.pi/3+micro)
    projected = wz@(4/3*sigma*psi+2*(weights*accel).sum(axis=1))/8
    return np.array([quad(lambda r: reference(r)[-1]**2, 0.25, 0.5)[0], target,
                     quad(middle, 0.25, 0.5)[0], projected, shift, tilt])


def run():
    ref = analytic()
    print("Axis x=1/4..1/2, transported comparison spheres.")
    print("Dust L=%.8f, L''=%+.8f; middle limit=%+.8f, projected limit=%+.8f, rate delta=%+.8f, h^2 raw limit=%+.8f" %
          tuple(ref))
    print(" n       L           2*middle''    projected''   delta 2-1     h^2 raw''   least sampled J1''")
    for n in (8, 12, 16, 24, 32):
        result = chain(n)
        print("%2d    %.8f    %+.8f    %+.8f    %+.8f    %+.8f   %+.6f" %
              (n, *result), flush=True)
        if not np.isfinite(result).all() or min(result[1:4]) <= 0 or result[4] >= 0 or result[5] <= 0:
            raise AssertionError("sign check")
        if n == 12 and max(abs(result[:5]-chain(n, 30)[:5])) > 2e-7:
            raise AssertionError("quadrature order")
    if not np.isfinite(ref).all() or max(abs(result[:5]-ref[[0, 2, 3, 4, 5]])) > 0.02:
        raise AssertionError("limit check")

    print("Contiguous offset h/2. Two acceleration formulas agree within 5e-9.")
    print(" n    length       shifted''    dust''")
    for n in (8, 12, 16, 24, 32):
        length, acc = shifted(n)
        print("%2d   %.8f   %+.8f  %+.8f" % (n, length, acc, ref[1]))
    if abs(acc-ref[1]) > 0.01:
        raise AssertionError("shifted limit")


if __name__ == "__main__":
    run()
