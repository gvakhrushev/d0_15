"""Direct exterior surface measurements on the initial, all-vacuum B19 slice."""

import numpy as np
from numpy.polynomial.legendre import leggauss
from common_sum import sample, vector_norm


def field(x, y, alpha):
    """Sum actual inverse distances and gradients, including the self pole."""
    values, grad = [], []
    step = max(1, 160000//len(y))
    for k in range(0, len(x), step):
        d = y[None, :, :]-x[k:k+step, None, :]
        r2 = np.einsum('ijk,ijk->ij', d, d)
        u = (alpha/2)/np.sqrt(r2)
        values.append(1+u.sum(axis=1))
        grad.append(np.einsum('ij,ijk->ik', u/r2, d))
    return np.concatenate(values), np.concatenate(grad)


def rays(order):
    # All integrands below are invariant under a quarter turn around the x axis.
    z, weights = leggauss(order)
    z = np.repeat(z, order)
    phi = np.tile((np.arange(order)+.5)*(np.pi/2)/order, order)
    s = np.sqrt(1-z*z)
    return np.stack([z, s*np.cos(phi), s*np.sin(phi)], axis=1), np.repeat(weights/(2*order), order)


def measure(n, order):
    h = 1/n
    k, y, alpha = sample(n)
    pole = np.all(k == [n//4, 0, 0], axis=1)
    m = alpha[pole].item()
    p = y[pole]
    a, b = field(p, y[~pole], alpha[~pole])
    a, b, p = a[0], b[0], p[0]
    normal, weights = rays(order)
    radius = .5*h**1.5
    x = p+radius*normal
    psi, grad = field(x, y, alpha)
    dn = (grad*normal).sum(axis=1)
    flux = 2*dn[:, None]*grad-normal*(grad*grad).sum(axis=1)[:, None]

    def scaled_integral(f):
        return 2*radius**2*(weights*f).sum()

    p0 = -scaled_integral(psi**7*dn)
    p1dot = -scaled_integral(flux[:, 0]/psi**2)
    a_field = 2*b[0]/a**9
    poisson = -scaled_integral(dn)
    dilation = -scaled_integral(psi*dn+(x*flux).sum(axis=1))
    w = m*(a+2*(p*b).sum())
    assert abs(poisson/m-1) < 2.e-10
    assert abs(dilation/w-1) < 2.e-10

    # Auxiliary bound for the spatial-gradient part of the annulus test.
    r = h**1.4
    _, g = field(p+r*normal, y, alpha)
    excess = 4*np.pi*r**2*(weights*vector_norm(g-b)**2).sum()/h**3
    return np.array([p0/(m*a**7)-1, p1dot/p0, a_field, p1dot/p0-a_field,
                     abs(dilation/w-1), excess])


def run():
    print("Initial B19 surface, p=(1/4,0,0), u=h^(3/2)/2. Full field.")
    print("n    relative-P0      P1dot/P0        2*b1/A^9       difference     grad-excess/h^3")
    out = []
    for n in [8, 12, 16, 24, 32]:
        z = measure(n, 15)
        if n in (8, 16):
            assert np.max(abs(z-measure(n, 20))) < 1.e-7
        out.append(z)
        print(f"{n:2d}  "+"  ".join(f"{a: .6e}" for a in z[[0, 1, 2, 3, 5]]))
    assert abs(out[-1][0]) < .16*abs(out[0][0])
    assert abs(out[-1][3]) < .2*abs(out[0][3])
    assert out[-1][5] < out[0][5]
    print("Gauss and dilation fluxes agree with both individual charges to <2e-10 (relative).")


if __name__ == "__main__":
    run()
