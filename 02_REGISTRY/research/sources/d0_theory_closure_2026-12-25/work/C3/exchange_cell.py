"""Compare torus correctors against direct all-pole sums in B19, at rest."""

from math import pi

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import erfc

from common_sum import sample
from common_surface import field


def grid(n):
    j = np.arange(-n, n+1)
    return np.stack(np.meshgrid(j, j, j, indexing="ij"), axis=-1).reshape(-1, 3)


def torus(y, cut, size):
    # P = integral (heat-1), P1 = -integral s*(heat-1).
    # Direct heat images for 0<s<cut. Integrate analytically.
    r = y+grid(size)
    rr = (r*r).sum(axis=1)
    z = rr/(4*cut)
    J0 = erfc(np.sqrt(z))/(4*pi*np.sqrt(rr))
    J1 = (J0/2+np.sqrt(z)*np.exp(-z)/(4*pi*np.sqrt(pi*rr)))*4/rr
    p = J0.sum()-cut
    dp = -np.einsum("i,ij->j", J1, r)/2
    d1 = np.einsum("i,ij->j", J0, r)/2
    dd1 = np.eye(3)*J0.sum()/2-np.einsum("i,ij,ik->jk", J1, r, r)/4
    # Fourier heat sum for s>=cut.
    k = 2*pi*grid(size)
    k = k[(k*k).sum(axis=1) > 0]
    lam = (k*k).sum(axis=1)
    a = np.exp(-lam*cut)/lam
    b = a*(cut+1/lam)
    phase = np.einsum("ij,j->i", k, y)
    c, s = np.cos(phase), np.sin(phase)
    p += (c*a).sum()
    dp -= np.einsum("i,ij->j", s*a, k)
    d1 += np.einsum("i,ij->j", s*b, k)
    dd1 += np.einsum("i,ij,ik->jk", c*b, k, k)
    assert abs(dd1.trace()-p) < 1.e-13
    return np.r_[p, dp, d1, dd1.ravel()]


def reference(x):
    z = (x*x).sum()
    t, w = leggauss(10)
    q = (1+t)/2
    a = 2*pi*np.dot(w/2, q*q*(1-q*q*z)**8)
    psi = 1+a*z+pi*(1-z)**9/9
    sigma = (1-z)**8
    ds = -16*(1-z)**7*x
    dds = -16*(1-z)**7*np.eye(3)+224*(1-z)**6*np.outer(x, x)
    return psi, -a*x, sigma, ds, dds


def check():
    ys = np.array([[.21, .29, .11], [-.04, .04, .025], [.47, -.31, -.17]])
    cell = [torus(y, .04, 7) for y in ys]
    err = max(np.max(np.abs(torus(y, .065, 9)-u)) for y, u in zip(ys, cell))
    assert err < 2.e-12
    print("two heat splits agree within 2e-12, trace Hess(P1)=P within 1e-13")
    print("n poles |df-dpsi| after_W0 after_W1 err1/h^3 err_value/h^4 (max over three points)")
    rows = []
    for n in (8, 12, 16, 24, 32, 48):
        h = 1/n
        points = np.array([.25, 0, 0])+h*ys
        _, nodes, alpha = sample(n)
        value, grad = field(points, nodes, alpha)
        metrics = []
        for p, f, df, c in zip(points, value, grad, cell):
            psi, dpsi, sigma, ds, dds = reference(p)
            P, dP, d1, dd1 = c[0], c[1:4], c[4:7], c[7:].reshape(3, 3)
            raw = df-dpsi
            step = raw-2*pi*h*(sigma*dP+h*ds*P)
            new = step+4*pi*h*h*(np.einsum("ij,j->i", dd1, ds)+h*np.einsum("ij,j->i", dds, d1))
            val = f-psi-2*pi*h*h*(sigma*P-2*h*((ds*d1).sum()))
            metrics.append([*(np.linalg.norm(v) for v in (raw, step, new)),
                            np.linalg.norm(new)/h**3, abs(val)/h**4])
        m = np.max(metrics, axis=0)
        rows.append(m)
        print(n, len(nodes), *(f"{a:.5e}" for a in m))
    a = np.array(rows)
    assert (a[:, 0] > a[:, 1]).all() and (a[:, 1] > a[:, 2]).all()
    rates = np.log(a[0, :3]/a[-1, :3])/np.log(6)
    print("endpoint powers, n=8 to 48:", *(f"{x:.3f}" for x in rates))
    assert np.max(abs(rates-[1, 2, 3])) < .35


if __name__ == "__main__":
    check()
