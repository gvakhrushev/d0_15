"""C8. Stored logarithmic peaks and a displacement along the common normal."""
import numpy as np

from birth import a, b, kappa, BASE, ETA, PAIRS, SKEW, site_rows, Trial, I

n = np.array([1, -1, -1, 0])


def profile(j, t):
    return sum(abs((2**m)*t-np.rint((2**m)*t))/(1+m)**2 for m in range(j))


def harmonics(m):
    N = 2**m
    p = np.arange(N)
    f = np.fft.fft(profile(m, p/N))/N
    assert np.max(abs(f.imag)) < 1.e-14
    q = (N//2-2*p) % N
    c = f.real*f.real[q]
    c[::N//4] = 0
    return c


def spikes(j, x):
    r = np.zeros(x.shape[:-1])
    for m in range(3, j+1):
        N = 2**m
        l = np.rint(N*x[..., :3]).astype(np.int64)
        i, u, v = l[..., 0], l[..., 1], l[..., 2]
        z = np.fft.ifft(harmonics(m))*N
        assert np.max(abs(z.imag)) < 1.e-14
        height = 2*kappa**2*(i % 2)*(1-2*((i+v) % 2))*z.real[(-i+u-2*v) % N]
        dist = abs(x[..., :3]-l/N)
        r += height*np.prod(np.maximum(0., 1.-dist*2**(2*m+2)), axis=-1)
    return r


class Record(Trial):
    def e(self, x):
        f = profile(self.j, x@a)
        g = profile(self.j, x@b)
        return (BASE+kappa*f[..., None, None]*np.outer(BASE[:, 0], a)
                +kappa*g[..., None, None]*np.outer(BASE[:, 1], b)
                +spikes(self.j, x)[..., None, None]*np.outer(BASE[:, 1], a))


def mixed(j, x):
    f = lambda s: profile(j, s)
    h = 2.**(-j)
    u, v = x@a, x@b
    return ((f(u+h)-f(u))*(f(v+h)-f(v))-(f(u)-f(u-h))*(f(v)-f(v-h)))/(2*h)


def columns(j, x):
    h = 2.**(-j)
    d = [(spikes(j, x+h*I[i])-spikes(j, x-h*I[i]))/(2*h) for i in range(3)]
    return kappa**2*mixed(j, x)+d[2], d[0]-d[1]


def grid(j):
    N = 2**j
    o = np.indices((N, N, N)).reshape(3, -1).T
    x = np.column_stack([o, np.zeros(len(o))])/N
    r = spikes(j, x)
    assert np.array_equal(spikes(j+1, x), r)
    t = np.arange(N)
    t = t[t % (N//4) != 0]
    q = (N//2-2*t) % N
    angles = ((t+q) % N, t, q)

    def read(vals):
        return (np.fft.fftn(vals.reshape((N,)*3))/N**3)[angles]

    assert min(abs(read(kappa**2*mixed(j, x)))) > 1.e-10
    assert max(abs(read(r)-harmonics(j)[t]*kappa**2)) < 1.e-14
    P, Q = columns(j, x)
    assert max(abs(read(P))) < 1.e-14 and max(abs(read(Q))) < 1.e-14
    assert max(abs(P)) > 1.e-6 and max(abs(Q)) > 1.e-6
    print("j =", j, "old sites preserved, cancelled modes", len(t), "other modes nonzero")


def loops():
    assert BASE[:, 1]@ETA@BASE[:, 3] != 0
    tests = np.stack([ETA@BASE@np.array(B, float)@BASE.T@ETA for B in SKEW])
    for j in (4, 6, 8, 9, 12):
        N = 2**j
        v = np.array([[.125, .125, 0., 0.]])
        x = np.vstack([np.random.default_rng(2600+j).integers(N, size=(6, 4))/N,
                       v, v+I[:3]/N, v-I[:3]/N, n/N, -n/N, np.zeros(4)])
        E, K, phi, y = site_rows(Record(j), x, 1/N, ETA, (0, 15))
        P, Q = columns(j, x)
        for r, pair in enumerate(PAIRS):
            val = np.einsum('sxab,ab->sx', K[:, :, 3]/N, tests[r])/np.linalg.det(BASE)
            target = -P if pair == (2, 3) else (-Q if pair == (0, 3) else 0.)
            assert np.max(abs(val-target)) < 1.e-9
        assert np.max(abs(K[:, :, :3]/N)) > 1.e-6 and np.max(abs(y)) > 1.e-6
        assert all(np.isfinite(z).all() for z in (E, K, phi, y))
        dr = spikes(j, x+n/N)-spikes(j, x)
        de = Record(j).e(x+n/N)-Record(j).e(x)
        assert np.max(abs(de-dr[:, None, None]*np.outer(BASE[:, 1], a))) < 1.e-14
    print("both sectors: all 6 passive loop projections and displacement of E, j=4,6,8,9,12")


def frequencies():
    def allowed(N):
        x, y, z = np.ogrid[:N, :N, :N]
        section = (x == N//2) | (y == N//2) | (z == N//2)
        return section | ((z == 0) & ((x == y) | ((x+y) % N == N//2)))

    T = 40
    line = {(t, t, 0) for t in range(T)}
    counts = []
    for depth in range(4):
        N = T*2**depth
        good = allowed(N)
        while N > T:
            N //= 2
            # Fold all eight distinct children over each parent.
            good = allowed(N) & good.reshape(2, N, 2, N, 2, N).any(axis=(0, 2, 4))
        remaining = set(map(tuple, np.argwhere(good)))
        assert remaining >= line
        counts.append(len(remaining))
        if depth <= 1:
            assert (3*T//8, T//8, 0) in remaining
        else:
            assert (3*T//8, T//8, 0) not in remaining
        if depth == 2:
            assert remaining-line == {(0, 0, T//2), (0, T//2, 0), (T//2, 0, 0)}
    assert remaining == line and counts == [4756, 309, 43, 40]
    print("40^3 roots, all children, retaining pi: necessary support after 0..3 transfers =", counts)


def bounds():
    for j in range(3, 18):
        h = 2.**(-j)
        m = harmonics(j)
        predicted = 2**(-10)/(np.sin(np.pi/8)**2 * np.sin(np.pi/4)**2*(j-2)**2*(j-1)**2)
        np.testing.assert_allclose(m[2**(j-3)], predicted, atol=1.e-14)
        assert .01 < (1+j)**4 * m.sum() < 20.
        x = np.stack([h*n, -h*n, 0*n])
        r = spikes(j, x)
        assert r[2] == 0
        np.testing.assert_allclose(r[0]+r[1], 4*kappa**2*m.sum(), atol=1.e-17)
        x = h*I[2]
        u = profile(j, h)
        v = profile(j, 2*h)
        np.testing.assert_allclose(2*u-v, 1/j**2, atol=1.e-14)
        np.testing.assert_allclose(h*mixed(j, x), u*v/2, atol=1.e-14)
    print("j=3..17: depth-3 coefficient, normal second difference, non-negligible frozen row")



def neighbours():
    # Normal second difference at an old centre. Include nonzero future neighbours.
    for m in range(3, 9):
        j = 2*m+2
        x = np.array([1., 1., 0., 0.])/2**m
        points = x + np.arange(-1, 2)[:, None]*n/2**j
        z = spikes(j, points)
        peak = -2*kappa**2*harmonics(m).sum()
        neighbour = 2*kappa**2*harmonics(j).sum()
        np.testing.assert_allclose(z, [neighbour, peak, neighbour], atol=1.e-18)
        assert z[0] > 0 and z[0] < abs(peak)
    # A centre by itself is invisible if the next two heights are reset to match it.
    assert np.diff(np.full(3, peak), n=2).item() == 0
    print("m=3..8: two nonzero younger neighbours at the width, equal replacements would hide this test")


def weights():
    # A global choice must control all later widths, not just the next one.
    rng = np.random.default_rng(391)
    tests = 0
    for epsilon, beta in ((.25, .75), (.5, .3), (1., .6)):
        sizes = np.arange(401)
        f = (1+sizes)**(-epsilon-.1) * rng.uniform(.01, 1., size=sizes.size)
        f[:6] = 0
        scores = f*2.**(beta*sizes)
        for t in np.where((scores > 0) & (scores == np.maximum.accumulate(scores)))[0]:
            J = t+np.argmax((1+sizes[t:])**epsilon*f[t:])
            factor = np.where(sizes < t, 2.**(beta*(t-sizes)), 1.)
            cap = factor*((1.+J)/(1.+np.maximum(t, sizes)))**epsilon
            assert np.all(f/f[J] <= cap*(1+1.e-13))
            if 2*J <= sizes[-1]:
                assert max(f[2*J:]) < f[J]
                tests += 1
    assert tests > 0
    print("weighted records (409):", tests, "cases with at least one later width >= 2J")


if __name__ == "__main__":
    for level in range(3, 7):
        grid(level)
    loops()
    frequencies()
    bounds()
    neighbours()
    weights()
