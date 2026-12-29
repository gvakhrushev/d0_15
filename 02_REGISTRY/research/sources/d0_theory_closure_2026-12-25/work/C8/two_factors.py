"""C8. Tensor test at 211, storage, drifting polarizations and a non-Dini perturbation."""
from itertools import product
from math import sqrt

import numpy as np

from birth import Trial
from check import BASE, ETA, site_rows
from helicity import a, b, c, d, v, normal, I, rot, bracket, square, mu, Q, cayley_value
from three_steps import fast, slow

eps = 1/256
axes = np.stack([a, b])
dA, dB, vA, vB = (np.outer(x[:3], y[:3]) for x, y in product([d, v], [a, b]))
cut = (slice(None, None, 2),)*2


def stencil():
    # All the equalities here are integer identities. Use 2B, 2N throughout.
    rng = np.random.default_rng(1264)
    f, g = rng.integers(-400, 401, size=(2, 36, 3))
    S = lambda x, r=1: np.roll(x, -r, axis=0)
    P = lambda x, r=1: np.roll(x, -r, axis=1)
    def data(f, g):
        f, g = f[:, None], g[None, :]
        A = S(f)+S(f, -1)-2*f
        B = P(g)-P(g, -1)
        N = np.cross(A, B)
        V = np.cross(f, g)
        test = sum(normal[r]*(S(P(V, b[r]), a[r])-S(P(V, -b[r]), -a[r]))
                   for r in range(3))
        assert np.array_equal(test, N)
        H = S(f, 3)-f
        assert np.array_equal(S(H)-H, S(A)+S(A, 2)+S(A, 3))
        return N, H[:, 0], (P(g, 3)-g)[0], B[0]
    N, H, J, B = data(f, g)
    n, h, j, _ = data(f[::2], g[::2])
    NN = P(N)+P(N, -1)
    assert np.array_equal(n, (2*NN+S(NN)+S(NN, -1))[cut])
    assert np.array_equal(h, (H+S(H, 3))[::2])
    assert np.array_equal(j, (J+S(J, 3))[::2])
    assert np.array_equal(j, (S(B)+S(B, 3)+S(B, 5))[::2])
    factors = {(p, q): (4 if p == 0 else 1)*(2 if q == 0 else -1)
               for p, q in product([-1, 0, 1], repeat=2)}
    assert all((abs(z) == 1) == (p*q != 0) for (p, q), z in factors.items())
    print("Exact shifts (1267), (1268), (1279), coarse factors:", sorted(factors.values()))


def ranks():
    # Both flattenings after fixing the invertible change of frame.
    x, y = np.indices((3, 3))
    phase = np.exp(1j*Q*np.stack([x+y, x-y]))
    e = np.array([[1, 0, 1], [-1, -1, 0]])
    for u, v1 in product((0, 1, 1j, 1-1j, -1+2j), repeat=2):
        if not (u or v1):
            continue
        D = np.einsum("kxy,k,kz->xyz", phase, [u, v1], e).real
        for M in D, D.swapaxes(0, 1):
            singular = np.linalg.svd(M.reshape(3, 9), compute_uv=False)
            assert singular[1] > 0.1*singular[0]
            assert singular[2] < 1.e-13
    print("Four active characters: both real flattenings have rank 2 on 24 trials.")


def tail(m):
    return eps/m**.25


def packet(k):
    M = 1 << k
    return M, 2*k+3, (1 << (M//2))//(2*k+3)


def extra(k, j, n):
    M, _, p = packet(k)
    r = j-M//2
    if r <= 0:
        return np.zeros_like(n, dtype=float)
    den = 1 << r
    # Reduce before casting, including on grids with j > 64.
    phase = np.asarray([int(x)*p % den / den for x in n.flat]).reshape(n.shape)
    return tail(M)**2*(np.cos(2*np.pi*phase)-1)


def new_frame(j, n):
    # Inputs are arrays of integral lattice sites in four coordinates.
    X, Y = (n@axes.T).T
    F = np.eye(3)+(1-slow(n[:, 0], j, 3).real)[:, None, None]*np.outer(v[:3], I[0, :3])/64
    T = np.zeros_like(X, dtype=float)
    for m in range(3, j+1):
        D = np.linalg.det(F)
        fx, fy = fast(X, j, m), fast(Y, j, m)
        t, z = tail(m), (tail(m+1) if m < j else 0)
        F += (t-z)*((fx.real-1)[:, None, None]*dA+(fy.real-1)[:, None, None]*dB)
        F += (t*t-z*z)*(fx.imag[:, None, None]*vA-fy.imag[:, None, None]*vB)
        if (m & (m-1)) == 0 and m >= 8:
            F += extra(m.bit_length()-1, j, X)[:, None, None]*dA
        T -= 1.5*(t**3/D-z**3/np.linalg.det(F))*(fx*fy).imag
    if j >= 5:
        k = j.bit_length()
        F += extra(k, j, X)[:, None, None]*dA
    return F, T


def fields(j, n):
    F, T = new_frame(j, n)
    assert np.max(abs(c[:3]@F-c[:3])) < 1.e-13
    assert np.max(abs(T)) < 1.e-4
    E = np.zeros(T.shape+(4, 4))
    E[:, 1:, :3] = np.exp(T[:, None, None])*(BASE[1:, :3]@F)
    E[:, 0, :] = np.exp(-T[:, None])*BASE[0]
    return E, -T/9


class Record(Trial):
    def K(self, x, r, sector):
        angle = Q*(np.rint(np.ldexp(x@c, self.j)) % 3)
        value = np.ldexp(mu*np.cos(angle), -self.j)
        return cayley_value(value, np.where(square[r] == 0, 1., square[r]))[..., None, None]*rot[r]


def stored():
    rng = np.random.default_rng(1282)
    n = rng.integers(-1000, 1000, size=(119, 4))
    for i in range(3, 26):
        for f1, f2 in zip(fields(i, n), fields(i+1, 2*n)):
            assert np.max(abs(f1-f2)) < 1.e-13
        for axis in (1, 3):
            u = I[axis]*2.**(-i-2)
            def R(j, m):
                K = Record(j).K(n*2.**(-i)+m*u, axis, 15)
                return np.linalg.solve(I-K/2, I+K/2)
            assert np.max(abs(R(i, 2)-R(i+1, 1)@R(i+1, 3))) < 1.e-13
    print("Exact-tail storage tests through grid 26 including two half-turn products.")


def irregular():
    # Uniform distance from zero in the long interval, use integer arithmetic.
    count = 0
    for k in range(6, 14):
        M, divisor, p = packet(k)
        for step in (1, 3, 6, 9, 15):
            if step >= divisor:
                continue
            for i in range(3*M//4, M+1):
                den = 1 << (i-M//2)
                res = p*step % den
                assert min(res, den-res)*(2*divisor) >= den
                count += 1
    print(f"Packets, rational lower bounds for {count} step/grid combinations.")
    for k in (6, 7, 8):
        M, divisor, p = packet(k)
        step = 3
        i = 3*M//4
        shift = np.array([[0, 0, 0, 0], [0, step, 0, 0]])
        F = new_frame(i, shift)[0]
        amp = (d[:3]@(F[1]-F[0]))[1]/2
        assert amp <= -2*tail(M)**2/divisor**2


def limits():
    print("27 classes near zero, |N|/t^3 RMS, max error in the leading vector.")
    n = np.indices((3, 3, 3, 1)).reshape(4, -1).T
    e = np.eye(4, dtype=int)[:3]
    for j in (8, 16, 24, 32, 48, 64, 96, 128, 192, 255, 256):
        sites = np.concatenate([n+x for x in np.vstack([e, -e])])
        F = new_frame(j, sites)[0]
        # Use deviations from I since the linear central row vanishes.
        D = F-np.eye(3)
        cof = np.cross(D[:, :, [1, 2, 0]], D[:, :, [2, 0, 1]], axis=1)
        cof = cof.reshape(6, 27, 3, 3)
        N = np.einsum("insi->ns", cof[:3]-cof[3:])/2/tail(j)**3
        target = (3*(-1)**j*np.sin(Q)*np.cos(Q*((n@c) % 3)))[:, None]*c[:3]
        rms = np.linalg.norm(N)/sqrt(27)
        err = np.max(abs(N-target))
        print(f"{j:4}  {rms:.7f}  {err:.7f}")
    assert abs(rms-3*sqrt(3)/2) < .04 and err < .06


def total(i, *, field_fn=fields, record=Record, commutator=bracket, phase=c):
    L = 3 << (i-3)
    h = 2.**(-i)
    sites = np.indices((L, L, L, 1)).reshape(4, -1).T
    r = record(i)
    E, phi = field_fn(i, sites)
    def ix(p):
        w = np.rint(np.ldexp(p[..., :3], i)).astype(np.int64) % L
        return (L*w[..., 0]+w[..., 1])*L+w[..., 2]
    r.e = lambda p: E[ix(p)]
    r.phi = lambda p, sector: phi[ix(p)]
    X = np.linalg.inv(E)
    H = -np.linalg.det(E)*(X@commutator@X.transpose(0, 2, 1))[:, 1, 3]
    assert min(H) > 0
    target = 2*np.mean(H*(mu*np.cos(Q*((sites@phase) % 3)))**2)
    data, penalty = [], []
    for n in np.array_split(sites, (len(sites)+127)//128):
        x = h*n
        ge, gk, gp, gy = site_rows(r, x, h, ETA, (0, 15))
        full = (ge*r.e(x)).sum((-1, -2))
        for s in (1, 3):
            K = r.K(x+h*I[s]/2, s, 0)
            full -= (gk[:, :, s]*(ETA@K)).sum((0, 2, 3))
        penalty.append([np.max(abs(g)) for g in [ge, gk, gp, gy]])
        data.extend(full)
    mean = np.mean(data)
    assert abs(mean-target) < .02*h**2
    print(f"{i:3} {len(sites):6} {mean:11.8f} {target:11.8f} "
          + " ".join(f"{a:.6f}" for a in np.max(penalty, axis=0)))


if __name__ == "__main__":
    stencil()
    ranks()
    stored()
    irregular()
    limits()
    print("One whole torus per grid, 48 oriented loops and both meters.")
    print("  i  sites     full C6       (981)     e        K        Phi      y   (maxima)")
    for i in (3, 4, 5):
        total(i)
