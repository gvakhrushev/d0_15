"""C8. Two separately admissible frames and the retained profile (238)."""

import numpy as np

from check import BASE, ETA, site_rows

KAPPA = 0.25
EPS = 1/32


def primitive(v):
    t = v % 1
    s = np.minimum(t, 1-t)
    return np.where(t < .5, 1., -1.)*s*(1-2*s)


def stretch(t, j, kappa=KAPPA):
    # Only evaluated at old nodes. The whole tail contributes b_j to a,
    # and nothing to its primitive at those nodes.
    b = np.cumsum(1./np.arange(1, j+1))**(-.5)
    Y = t.copy()
    a = np.full_like(t, 1+kappa*b[-1], dtype=float)
    for n in range(1, j):
        amp = kappa*(b[n-1]-b[n])
        z = (2**n*t) % 1
        Y += amp*primitive(z)/2**n
        a += amp*(1-4*np.minimum(z, 1-z))
    return Y, a


def vprofile(x, j):
    return sum(2.**(-((m+2)//3))*abs((2**m*x+.5) % 1-.5) for m in range(j))


def retained_r(x, j, kappa, eps):
    Y, a = stretch(x[..., 0], j, kappa)
    r = np.zeros(x.shape)
    r[..., 2] = vprofile(x[..., 2], j)/64 if eps else 0.
    for m in range(1, j+33):
        i = 1+m % 2
        term = eps*np.cos(2*np.pi*((2.**m*(Y+x[..., i])) % 1))/(2.**m*np.sqrt(m))
        r[..., 0] += term
        r[..., i] += term
    r[..., 0] *= a
    return r, a


def possible_defect(j):
    N = 2**j
    t = np.arange(N)/N
    Y, a = stretch(t, j)
    Y1, a1 = stretch(t, j+1)
    assert np.max(abs(a-a1))+np.max(abs(Y-Y1)) < 1.e-13
    yp, ym = np.roll(Y, -1), np.roll(Y, 1)
    yp[-1] += 1
    ym[0] -= 1
    bias = a-N*(yp-ym)/2
    H = np.cumsum(1./np.arange(1, j+1))
    target = KAPPA/np.sqrt(H[-1])
    assert np.max(abs(bias-target)) <= 5*KAPPA/(j*H[-1]**1.5)

    # Exact orthogonality over the transverse variable at fixed x0.
    # The Nyquist component and all aliases of zero are evaluated as real.
    sq, err = np.zeros(N), np.zeros(N)
    tail = np.zeros((2, N))
    for m in range(1, j+33):
        D = 2.**m
        w = np.exp(2j*np.pi*((D*Y) % 1))
        delta = N*(np.roll(w, -1)-np.roll(w, 1))/2
        if m >= j:
            tail[m % 2] += delta.real/(D*np.sqrt(m))
        elif m == j-1:
            nyq = delta.real/(D*np.sqrt(m))
            sq += nyq**2
            err += nyq**2
        else:
            coeff = (delta-1j*N*np.sin(2*np.pi*D/N)*a*w)/(D*np.sqrt(m))
            lead = -2j*np.pi*bias*w/np.sqrt(m)
            sq += abs(coeff)**2/2
            err += abs(coeff-lead)**2/2
    sq += np.sum(tail**2, axis=0)
    err += np.sum(tail**2, axis=0)
    assert np.max(err)*j < 200
    assert abs(np.sqrt(np.mean(sq))-np.pi*np.sqrt(2*H[-3]*np.mean(bias**2))) <= np.max(err)**.5
    if j <= 7:
        i0, t1 = np.indices((N, N))
        x = np.stack([i0, t1, t1, np.zeros_like(i0)], axis=-1)/N
        r = retained_r(x, j, KAPPA, 1)[0]
        direct = np.zeros(N)
        for i in (1, 2):
            v = r[..., i]
            xi = N*(np.roll(v, -1, 0)-np.roll(v, 1, 0))/2
            once = x.copy()
            once[..., 3-i] = 0.
            v = retained_r(once, j, KAPPA, 1)[0][..., 0]
            xi -= N*(np.roll(v, -1, 1)-np.roll(v, 1, 1))/2
            direct += np.mean(xi**2, axis=1)
        assert np.max(abs(sq-direct)) < 1.e-7
    return np.mean(bias)/target, np.mean(sq), np.mean(err)**.5


def both_sectors(j):
    N = 2**j
    samples = np.random.default_rng(22652+j).integers(N, size=(8, 4))/N
    eye = np.eye(4)

    class Candidate:
        def e(self, p):
            r, scale = retained_r(p, j, kappa, eps)
            e = np.broadcast_to(BASE, p.shape[:-1]+(4, 4)).copy()
            e[..., :, 0] *= scale[..., None]
            e[..., 0, :] += r
            return e

        def K(self, p, i, t):
            return np.zeros(p.shape[:-1]+(4, 4))

        def y(self, p, t):
            return np.zeros(p.shape)

        def phi(self, p, t):
            return np.zeros(p.shape[:-1])

    for kappa, eps in [(0., EPS), (KAPPA, 0.), (KAPPA, EPS)]:
        e = Candidate().e(samples)
        r, a = retained_r(samples, j, kappa, eps)
        r_new = retained_r(samples, j+1, kappa, eps)[0]
        assert np.max(abs(r-r_new))*N < 1.e-9
        ge, gk, gp, gy = site_rows(Candidate(), samples, 1/N, ETA, (0, 15))
        assert max(np.max(abs(q)) for q in (ge, gp, gy, gk[:, :, :3]/N)) < 1.e-8
        if not kappa or not eps:
            assert np.max(abs(gk))/N < 1.e-8
            continue
        # Full e has a nonzero shift as well as the extra first-column factor.
        # Test its six frozen generators, not the coefficient r in isolation.
        curl = np.stack([(retained_r(samples+v/N, j, kappa, eps)[0]
                          -retained_r(samples-v/N, j, kappa, eps)[0])*N/2
                         for v in eye], axis=1)
        curl -= np.swapaxes(curl.copy(), -1, -2)
        assert np.max(abs(curl)) > 1.e-3
        raw = gk[:, :, 3]/N
        for i in range(4):
            for l in range(i+1, 4):
                B = np.outer(eye[i], eye[l])-np.outer(eye[l], eye[i])
                form = ETA@e@B@np.swapaxes(e, -1, -2)@ETA
                actual = .5*np.einsum("knab,nab->kn", raw, form)
                expected = np.linalg.det(e)*curl[:, i, l]/2
                assert np.max(abs(actual-expected)) < 1.e-8


if __name__ == "__main__":
    print("kappa=1/4; divide the square by eps^2; limit %.9f" % (2*np.pi**2*KAPPA**2))
    print(" j  bias/target  measured square   rms error in (240)")
    for j in (5, 7, 9, 12, 14, 16):
        ratio, square, err = possible_defect(j)
        assert abs(ratio-1) < 1.e-10
        print("%2d  %.8f    %.9f       %.9f" % (j, ratio, square, err))
    print("Direct grid check N=32,128 vs transverse Fourier reduction, including the zero aliases")
    for j in (5, 8, 11):
        both_sectors(j)
    print("Two sectors: each separate change passes the differential rows; combined passive row detected")
