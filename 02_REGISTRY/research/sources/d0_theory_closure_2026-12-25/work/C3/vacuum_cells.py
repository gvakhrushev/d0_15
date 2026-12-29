"""Independent edge, diagonal and face tests for individual BL cells at rest."""

from itertools import combinations, product

import numpy as np
from numpy.polynomial.legendre import leggauss

from vacuum_spheres import field, sites, reference


DIRECTIONS = np.r_[np.eye(3), np.array([[1., 1., 0.], [1., 0., 1.], [0., 1., 1.]])]
SIGNS = np.array(list(product((-1., 1.), repeat=3)))


def sampled(points, alpha, obs):
    # Full sum. Bound the size of each temporary array.
    step = max(1, 90000//len(points))
    for start in range(0, len(obs), step):
        ix = slice(start, start+step)
        psi, grad, hess = field(points, alpha, obs[ix])
        yield ix, psi, grad, hess


def metric2(psi, grad, hess):
    # Spatial indices in the original Cartesian chart.
    vec = grad/psi[:, None]
    return (4*hess/psi[:, None, None]-12*vec[:, :, None]*vec[:, None, :] +
            4*(vec**2).sum(axis=1)[:, None, None]*np.eye(3))


def proper_mass(points, alpha, p):
    r = np.linalg.norm(points-p, axis=1)
    if (r == 0).sum() != 1:
        raise AssertionError("one point per cell")
    a = alpha[r == 0].item()
    return a, 1+(alpha[r > 0]/(2*r[r > 0])).sum()


def polar(values):
    mat = np.diag(values[:3])
    for index, (i, j) in enumerate(combinations(range(3), 2)):
        mat[i, j] = mat[j, i] = (values[3+index]-values[i]-values[j])/2
    if not np.allclose(values, (DIRECTIONS*(DIRECTIONS@mat)).sum(axis=1)):
        raise AssertionError("polarization")
    return mat


def rods(points, alpha, x, h, order=20):
    u, w = leggauss(order)
    vv = np.repeat(DIRECTIONS, order, axis=0)
    obs = x+h*vv*np.tile((1+u)/2, len(DIRECTIONS))[:, None]
    val = np.empty((len(obs), 2))
    for ix, psi, grad, hess in sampled(points, alpha, obs):
        mat = metric2(psi, grad, hess)
        if np.max(abs(mat.trace(axis1=1, axis2=2))) > 2e-10:
            raise AssertionError("nonzero vacuum trace at a point")
        v = vv[ix]
        length = psi**2*np.linalg.norm(v, axis=1)
        val[ix, 0] = length
        val[ix, 1] = np.einsum("ni,nij,nj->n", v, mat, v)/(2*length)
    length, second = np.einsum("vna,n->av", val.reshape(6, order, 2), w/2)
    return polar(length**2), polar(2*length*second)


def tangential(g, g2, x):
    n = x/np.linalg.norm(x)
    e = np.cross([0., 1., 0.], n)
    e /= np.linalg.norm(e)
    frame = np.stack([e, np.cross(n, e)])
    k = frame@g@frame.T
    scale = np.linalg.det(k)**0.25
    return scale, scale*np.trace(np.linalg.solve(k, frame@g2@frame.T))/4


def faces(points, alpha, p, h, order=16):
    # Hessian integral against the two independent tangent directions.
    # Cross-check the same trace using just the edge flux and the normal gradient.
    u, w = leggauss(order)
    grid = np.stack(np.meshgrid(u/2, u/2), axis=-1).reshape(-1, 2)
    weights = np.outer(w, w).ravel()/4
    area, second, by_flux = 0., 0., 0.
    for i, sign in product(range(3), (-1., 1.)):
        j, k = (i+1) % 3, (i+2) % 3
        center = p+np.eye(3)[i]*(sign*h/2)
        paths = center+grid@np.eye(3)[[j, k]]*h
        for ix, psi, grad, hess in sampled(points, alpha, paths):
            mat = metric2(psi, grad, hess)
            area += weights[ix] @ psi**4
            second += weights[ix] @ ((mat[:, j, j]+mat[:, k, k])/2)
            by_flux += weights[ix] @ (4*(grad[:, i]/psi)**2)
        for a, b in ((j, k), (k, j)):
            for side in (-1., 1.):
                edge = center+h/2*(side*np.eye(3)[a]+u[:, None]*np.eye(3)[b])
                for ix, psi, grad, _ in sampled(points, alpha, edge):
                    by_flux += side/h*np.dot(w[ix], grad[:, a]/psi)
    if abs(second-by_flux) > 5e-8:
        raise AssertionError(("area", second, by_flux))
    # Return V'' / h^3.
    return np.sqrt(area/6)*second/4


def dust2(x):
    # Analytic dust target for the decreasing-density ball, no vacuum sums.
    r = np.linalg.norm(x)
    radius, acc, _, psi = reference(r)
    grad = -0.5*x/(1+r*r)**1.5
    hess = 1.5*np.outer(x, x)/(1+r*r)**2.5 - 0.5*np.eye(3)/(1+r*r)**1.5
    m = (4*hess/psi-12*np.outer(grad, grad)/psi**2 +
         4*np.dot(grad, grad)/psi**2*np.eye(3))
    b, b2 = tangential(psi**4*np.eye(3), m, x)
    if max(abs(b*r-radius), abs(b2*r-acc)) > 1e-12:
        raise AssertionError("spherical reference")
    return m


def one(n, order=16):
    sites_xyz, alpha, _ = sites(n)
    p = np.array([0.25, 0.25, 0.5])
    h = 1/n
    a, reg = proper_mass(sites_xyz, alpha, p)
    end = a*reg
    g, g2 = rods(sites_xyz, alpha, p-h/2, h, order)
    err = np.max(np.abs(g2-dust2(p-h/2)))
    v2 = np.sqrt(np.linalg.det(g))*np.trace(np.linalg.solve(g, g2))/2
    fac = faces(sites_xyz, alpha, p, h, order)
    ratio = -h**3/(4*np.pi*end)
    return np.array([end/h**3, err, v2*ratio, fac*ratio])


def run():
    print("One cell p=(1,1,2)/4, all punctures. Ratios to -4*pi*m_end.")
    print(" n   m_end/h^3     max |G''-T|    det ratio     area ratio")
    series = []
    for n in (4, 8, 12, 16, 24):
        x = one(n)
        print("%2d   %.8f      %.3e     %.8f    %.8f" % (n, *x), flush=True)
        series.append(x)
        if n == 8 and max(abs(x-one(n, 22))) > 1e-8:
            raise AssertionError("rod and face quadrature")
    if (series[-1][1] >= series[0][1] or
            max(abs(series[-1][2:]-1)) >= max(abs(series[0][2:]-1))):
        raise AssertionError("refinement check")
    print("Pointwise vacuum trace < 2e-10. Face flux vs Hessian < 5e-8.")
    print("n=8 orders 16/22: max difference < 1e-8.")


if __name__ == "__main__":
    run()
