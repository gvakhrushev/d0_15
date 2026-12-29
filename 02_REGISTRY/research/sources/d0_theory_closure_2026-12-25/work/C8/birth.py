"""C8. Peaks repairing an entire Fourier line when each new level is read."""
import numpy as np
import sympy as sp

from check import BASE, ETA, PAIRS, SKEW, site_rows

I = np.eye(4)
a = np.array([1, 1, 0, 0])
b = np.array([1, 0, 1, 0])
kappa = 1/16


def profile(j, u):
    return sum(2**(-m/4)*abs((2**m)*u-np.rint((2**m)*u)) for m in range(j))


def harmonics(j):
    N = 1 << j
    t = np.arange(N)
    L = np.fft.fft(profile(j, t/N))/N
    assert np.max(abs(L.imag)) < 1.e-15
    q = (N//2-2*t) % N
    c = L.real*L.real[q]
    c[::(N//4)] = 0
    return c


def amplitude(m, n):
    # n has only the three active coordinates. The mask selects old-grid gaps.
    N = 1 << m
    z = np.fft.ifft(harmonics(m))*N
    assert np.max(abs(z.imag)) < 1.e-13
    i, j, k = n[..., 0], n[..., 1], n[..., 2]
    return (2*kappa**2*(i % 2)*(1-2*((i+k) % 2))*z.real[(-i+j-2*k) % N])


def spikes(j, x, stop=None):
    result = np.zeros(x.shape[:-1])
    for m in range(3, min(j, stop or j)+1):
        n = np.rint((1 << m)*x[..., :3]).astype(np.int64)
        if not np.any(n[..., 0] % 2):
            continue
        v = n/(1 << m)
        # The fine-grid tent has unit value at its centre, zero on the boundary.
        dist = abs(x[..., :3]-v)
        small = 2**(-m*m-2)
        tent = np.maximum(0., 1.-dist/small).prod(-1)
        result += amplitude(m, n)*tent
    return result


class Trial:
    def __init__(self, j):
        self.j = j

    def e(self, x):
        F = profile(self.j, x@a)
        H = profile(self.j, x@b)
        r = spikes(self.j, x)
        return (BASE+kappa*F[..., None, None]*np.outer(BASE[:, 0], a)
                +kappa*H[..., None, None]*np.outer(BASE[:, 1], b)
                +r[..., None, None]*np.outer(BASE[:, 1], a))

    def phi(self, x, sector):
        return np.zeros(x.shape[:-1])

    def K(self, x, r, sector):
        return np.zeros(x.shape[:-1]+(4, 4))

    def y(self, x, sector):
        return np.zeros_like(x)


def mixed(j, x):
    h = 2.**(-j)
    f = lambda q: profile(j, q)
    u, v = x@a, x@b
    return (((f(u+h)-f(u))*(f(v+h)-f(v))-(f(u)-f(u-h))*(f(v)-f(v-h)))/(2*h))


def columns(j, x):
    h = 2.**(-j)
    d = [(spikes(j, x+h*I[i])-spikes(j, x-h*I[i]))/(2*h) for i in range(3)]
    return kappa**2*mixed(j, x)+d[2], d[0]-d[1]


def full_grid(j):
    N = 1 << j
    o = np.indices((N, N, N)).reshape(3, -1).T
    x = np.column_stack([o, np.zeros(len(o))])/N
    r = spikes(j, x)
    err = np.max(abs(spikes(j+1, x)-r))
    assert err == 0
    t = np.arange(N)
    t = t[t % (N//4) != 0]
    q = (N//2-2*t) % N
    angles = ((t+q) % N, t, q)

    def read(vals):
        return (np.fft.fftn(vals.reshape((N,)*3))/N**3)[angles]

    B = kappa**2*mixed(j, x)
    guard = np.min(abs(read(B)))
    assert guard > 1.e-10
    assert max(abs(read(r)-harmonics(j)[t]*kappa**2)) < 1.e-14
    assert max(abs(read(spikes(j, x, j-1)))) < 1.e-14
    A, D = columns(j, x)
    assert max(abs(read(A))) < 1.e-14 and max(abs(read(D))) < 1.e-14
    assert max(abs(A)) > 1.e-6 and max(abs(D)) > 1.e-6
    print("N", N, "old vertices fixed, exactly", len(t), "target modes cancelled, other modes remain")


def compare():
    tests = np.stack([ETA@BASE@np.array(B, float)@BASE.T@ETA for B in SKEW])
    for j in (4, 6, 10, 12):
        N = 1 << j
        v = np.array([[.125, .125, 0., 0.]])
        x = np.vstack([np.random.default_rng(628+j).integers(N, size=(12, 4))/N,
                       v, v+I[:3]/N, v-I[:3]/N])
        e, K, phi, y = site_rows(Trial(j), x, 1/N, ETA, (0, 15))
        P, Q = columns(j, x)
        for n, pair in enumerate(PAIRS):
            vals = np.einsum('sxab,ab->sx', K[:, :, 3]/N, tests[n])/np.linalg.det(BASE)
            target = -P if pair == (2, 3) else (-Q if pair == (0, 3) else 0.)
            assert np.max(abs(vals-target)) < 1.e-9
        for r in (e, K, phi, y):
            assert np.isfinite(r).all()
        assert max(abs(K[:, :, :3]/N).ravel()) > 1.e-6
        assert np.max(abs(y)) > 1.e-6
    print("j=4,6,10,12, two sectors: 6 passive projections from the loops, active K and y detected")


def resolved():
    # m=3, width 2^-11: on j=12 all 27 lattice offsets are sampled.
    m, j = 3, 12
    N = 2**j
    grid = np.indices((8,)*3).reshape(3, -1).T
    a0 = amplitude(m, grid)
    old = np.fft.fftn(a0.reshape((8,)*3))
    u = np.arange(N)
    u = u[u % (N//4) != 0]
    idx = tuple(z % 8 for z in (N//2-u, u, N//2-2*u))
    assert np.max(abs(old[idx])) < 1.e-13
    assert np.max(abs(old)) > .01
    offsets = np.indices((3,)*3).reshape(3, -1).T-1
    weight = np.prod(1-abs(offsets)/2, axis=1)
    k = np.array([3, 1, 2])
    phase = np.exp(-2j*np.pi*np.arange(8)/8)
    np.testing.assert_allclose(np.dot(weight, phase[(offsets@k) % 8]), .5, atol=1.e-13)
    x = (N//8)*grid[:, None, :]+offsets[None, :, :]
    terms = a0[:, None]*weight[None, :]*phase[(x@k) % 8]
    assert abs(terms.sum()) < 1.e-13 and abs(terms).sum() > 1.e-3
    print("m=3 on j=12: all 4092 old projections zero; 27-point tent factor at pi/4 = 1/2")


def isolation():
    d = 2**(5/4)/(512*np.sin(np.pi/8)**2)
    for m in range(3, 21):
        N = 1 << m
        vals = harmonics(m)*np.sqrt(N)
        np.testing.assert_allclose(vals[N//8], d, atol=1.e-14)
        assert d < sum(vals) < .5
    for m in (3, 4, 5):
        h = 2.**(-m)
        width = 2.**(-m*m-2)
        x = np.array([[h, h, 0., 0.], [h, h, width, 0.]])
        z = spikes(m*m+2, x)
        assert z[0] < -kappa**2*d*np.sqrt(h) and z[1] == 0
    print("bounded harmonic sum through j=20; peak at (h,h,0), zero at its edge")

    # At generic angles, s spans an open subset. Three independent directions suffice.
    u = sp.symbols("d:10")
    D = sp.Matrix([[u[0], u[1], u[2], u[3]], [u[1], u[4], u[5], u[6]],
                   [u[2], u[5], u[7], u[8]], [u[3], u[6], u[8], u[9]]])
    eqs = []
    for i, n in enumerate(([1, 1, 1, 0], [1, 1, -1, 0], [1, -1, 1, 0])):
        T = sp.Matrix.hstack(*sp.Matrix([n]).nullspace())
        eqs.extend(list(T.T*D*T))
        assert sp.Matrix(eqs).jacobian(u).rank() == (6, 9, 10)[i]
    print("constant metric impulse: ranks 6,9,10 for 1,2,3 independent sine directions")


if __name__ == "__main__":
    for level in (3, 4, 5, 6):
        full_grid(level)
    compare()
    resolved()
    isolation()
