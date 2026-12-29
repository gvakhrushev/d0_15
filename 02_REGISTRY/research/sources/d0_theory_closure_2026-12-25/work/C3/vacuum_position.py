"""Local acceleration, measured from the vertex network and eight radial paths."""

from functools import lru_cache

import numpy as np
from numpy.polynomial.legendre import Legendre, leggauss
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import expit

from vacuum_cells import SIGNS, metric2, proper_mass, rods, sampled, tangential
from vacuum_spheres import reference, sites


def ramp(y):
    """Unit transition. Return q and d q/d y."""
    y = np.asarray(y)
    z = np.stack(((y >= 1).astype(float), np.zeros_like(y)))
    mid = (0 < y) & (y < 1)
    a = y[mid]
    q = expit(1/(1-a)-1/a)
    z[0, mid] = q
    z[1, mid] = q*(1-q)*(1/a**2+1/(1-a)**2)
    return z


@lru_cache(None)
def nodes(order):
    return leggauss(order)


def restrict(points, alpha, p, e, s):
    obs = p+np.array(s)[:, None]*e
    val = np.empty((len(obs), 2))
    for ix, psi, grad, hess in sampled(points, alpha, obs):
        mat = metric2(psi, grad, hess)
        val[ix, 0] = psi**2
        val[ix, 1] = np.einsum("i,nij,j->n", e, mat, e)/(2*psi**2)
    return val


def shift_radius(points, alpha, p, a, reg):
    # Test with the transported comparison sphere F_beta(|y|=1/2).
    select = (points != p).any(axis=1)
    obs = p[None, :]
    _, _, grad, _ = next(sampled(points[select], alpha[select], obs))
    b = a/reg
    beta = -b*grad[0]/reg
    den = 1-beta@beta/4
    return b*beta/(4*den), b/(2*den)


def ray(points, alpha, p, h, m, start, e, order, skew):
    # Integrate length and its second derivative with mutually fixed endpoints.
    # First segment in log(radius); the clock is m/h here.
    roots, w = nodes(order)
    knots = np.linspace(np.log(start), np.log(h/8), 4)
    log_s = ((knots[1:]+knots[:-1])[:, None] + np.diff(knots)[:, None]*roots)/2
    s = np.exp(log_s.ravel())
    wt = (np.diff(knots)[:, None]*w/2).ravel()*s
    inside = wt@restrict(points, alpha, p, e, s)
    inside[1] *= (m/h)**2

    # Outer part at full clock rate.
    upper = np.sqrt(3)*h/2
    s = (upper+h/4)/2+roots*((upper-h/4)/2)
    outside = ((upper-h/4)/2*w)@restrict(points, alpha, p, e, s)

    # Interpolate the two smooth metric factors on the clock transition.
    z = (3+roots)/16
    smooth = restrict(points, alpha, p, e, h*z)
    polys = [Legendre.fit(z, a, order-1, domain=(1/8, 1/4)) for a in smooth.T]
    u = polys[0].integ(lbnd=1/8)
    length = h*u(1/4)
    out = []
    for factor in (1., 1+h*(e@skew)):
        end = brentq(lambda x: u(x)-factor/32, 1/8, 1/4, xtol=1e-15)
        qroots, qw = nodes(72)
        r = (end+1/8)/2+(end-1/8)*qroots/2
        f, df = ramp(32*u(r)/factor)
        clock = m/h+(1-m/h)*f
        ds = (end-1/8)*qw/2
        # du/ds is the initial metric length element divided by h.
        proj = h*(ds@(clock**2*polys[1](r))+polys[1].integ(lbnd=end)(1/4))
        tilt = -(ds@((df*32/factor*(1-m/h))**2*polys[0](r)))/h
        out.append((proj+inside[1]+outside[1], tilt))
    return inside[0]+length+outside[0], np.array(out)


def measure(n, cq, order=18):
    h = 1/n
    p = np.array([0.25, 0.25, 0.5])
    r = np.linalg.norm(p)
    direct = p/r
    skew = direct*0.002
    points, alpha, _ = sites(n)
    own, reg = proper_mass(points, alpha, p)
    m = own*reg
    shift, radius = shift_radius(points, alpha, p, own, reg)
    lengths, d2, verts, verts2 = [], [], [], []
    for sigma in SIGNS:
        x = p+h*sigma/2
        scale, scale2 = tangential(*rods(points, alpha, x, h, order), x)
        verts.append(scale*x)
        verts2.append(scale2*x)
        e = sigma/np.sqrt(3)
        start = e@shift+np.sqrt(radius**2-shift@shift+(e@shift)**2)
        t, v = ray(points, alpha, p, h, m, start, e, order, skew)
        lengths.append(t)
        d2.append(v)
    lengths = np.array(lengths)
    proj, tilt = np.moveaxis(np.array(d2), -1, 0)
    target = -(1-m/h)**2*cq/h
    expected = np.c_[np.full(8, target), target/(1+h*(SIGNS@skew)/np.sqrt(3))]
    if np.max(abs(tilt-expected)) > 5e-7:
        raise AssertionError(("tilt integral", tilt-expected))
    a0 = 2*lengths.mean()/(np.sqrt(3)*h)
    constant = -np.sqrt(3)/(4*a0*h)
    weights = 1/8+constant*(lengths-lengths.mean())
    if min(weights) < 0 or abs(weights.sum()-1) > 1e-12:
        raise AssertionError("invalid weights")

    def acceleration(der):
        return weights@verts2 + constant*(der-der.mean())@verts

    acc = acceleration(proj[:, 0])
    same = acceleration(proj[:, 0]+tilt[:, 0])
    varied = acceleration(proj[:, 1]+tilt[:, 1])
    varied_proj = acceleration(proj[:, 1])
    _, ref, _, psi = reference(r)
    gamma = 1-r*r/(psi*(1+r*r)**1.5)
    if np.linalg.norm(same-acc) > 2e-7:
        raise AssertionError("common tilt failed to cancel")
    return np.array([acc@direct, ref, np.linalg.norm(acc-ref*direct),
                     (varied-same)@direct, -cq*gamma*(skew@direct),
                     np.linalg.norm(varied_proj-acc)])


def run():
    # The transition derivative is evaluated independently on a unit interval.
    cq = 32*quad(lambda y: ramp(np.array([y]))[1, 0]**2, 0., 1.,
                 epsabs=1e-12, epsrel=1e-12)[0]
    print("Transported reference sphere. C_q=%.7f." % cq)
    print(" n     Z'' radial    target     vector err   skew delta    limit      proj delta")
    rows = []
    for n in (4, 8, 12, 16, 24):
        row = measure(n, cq)
        rows.append(row)
        print("%2d   %+.8f   %+.8f   %.3e   %+.8f   %+.8f   %.3e" %
              (n, *row), flush=True)
        if n == 8 and max(abs(row-measure(n, cq, 26))) > 2e-7:
            raise AssertionError("quadrature order")
    if rows[-1][2] >= rows[0][2] or abs(rows[-1][3]-rows[-1][4]) > 0.01:
        raise AssertionError("acceleration refinement")
    print("Common tilt cancels within 2e-7. n=8 orders 18/26 agree within 2e-7.")


if __name__ == "__main__":
    run()
