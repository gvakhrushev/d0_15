"""C8. A growing offset, exact tails on dyadic grids and the three-step filter."""
from itertools import product
from math import isqrt

import numpy as np

from check import BASE, ETA, site_rows
from interference import bracket, mu
from locked_phases import Record, b, d, shorts, u, I, Q

eps = 1/256
shift = BASE[0, :3]
blocks = np.einsum('ai,aj->aij', shorts, shorts)


def tail(m):
    return eps/np.sqrt(float(m))


def offset(m):
    return isqrt(isqrt(m))


def slow(p, j, r):
    if r >= j:
        return np.ones(p.shape, dtype=complex)
    if j-r > 52:
        return np.exp(2j*np.pi*np.ldexp(p.astype(float), r-j))
    den = 1 << (j-r)
    return np.exp((2j*np.pi/den)*(p % den))


def fast(p, j, m):
    if m >= j:
        return np.exp((1j*Q*(-1)**j)*(p % 3))
    if j-m > 52:
        return np.exp(1j*Q*(-1)**m*np.ldexp(p.astype(float), m-j))
    den = 3 << (j-m)
    return np.exp((2j*np.pi*(-1)**m/den)*(p % den))


def amplitudes(j, n, upto):
    """All U_s, including a single final constant after m >= j^4."""
    P = n@shorts.T
    m0 = max(j, 3)
    U = np.full(P.shape, tail(max(j**4, m0)), dtype=complex)
    for r in range(offset(m0), j):
        start, end = max(m0, r**4), (r+1)**4
        U += (tail(start)-tail(end))*slow(P, j, r)
    if upto:
        return U
    arr = {m0: U}
    for m in range(m0-1, 2, -1):
        arr[m] = arr[m+1]+(tail(m)-tail(m+1))*slow(P, j, offset(m))
    return arr


def group(U):
    return 3*np.sum(U*np.roll(U.conj(), 1, axis=-1), axis=-1)


def old_frame(j, n):
    z = (1-slow(n@u, j, 0).real)/64
    return np.eye(3)-2*tail(3)*blocks.sum(0)+z[..., None, None]*np.outer(b, u)


def new_frame(j, n):
    arr = amplitudes(j, n, False)
    M = old_frame(j, n)
    P = n@shorts.T
    df = n@d
    T = np.zeros(df.shape)
    for m in range(3, max(j, 3)+1):
        A = group(arr[m])/np.linalg.det(M)
        if m < j:
            add = ((arr[m]-arr[m+1])*fast(P, j, m)).real
            M += 2*np.einsum('...s,suv->...uv', add, blocks)
            A -= group(arr[m+1])/np.linalg.det(M)
        else:
            add = (arr[m]*fast(P, j, m)).real
            M += 2*np.einsum('...s,suv->...uv', add, blocks)
        T -= (A*fast(df, j, m)).real
    return M, T


def fields(j, n):
    F, T = new_frame(j, n[..., :3])
    assert np.max(abs(d@F-d)) < 1.e-13 and np.max(abs(T)) < 1.e-4
    E = np.zeros(T.shape+(4, 4))
    E[..., 1:, :3] = np.exp(T[..., None, None])*(BASE[1:, :3]@F)
    E[..., 0, :] = np.exp(-T[..., None])*BASE[0]
    return E, T/3


def transfer():
    # Both the three-step and ordinary increments are retained on old nodes.
    rng = np.random.default_rng(1242)
    Z = rng.integers(-1000, 1000, size=(18, 18, 18))
    old = (slice(None, None, 2),)*3
    delta = lambda A, k, s: np.roll(A, -s, axis=k)-A
    for i, t in product(range(3), repeat=2):
        X = delta(delta(Z, i, 3), t, 1)
        B = X+np.roll(X, -1, axis=t)
        assert np.array_equal((B+np.roll(B, -3, axis=i))[old],
                              delta(delta(Z[old], i, 3), t, 1))
    for w in product(range(3), repeat=3):
        hits = [q for q in product(range(6), repeat=3)
                if all(y % 3 == x and y % 2 == 0 for x, y in zip(w, q))]
        assert len(hits) == 1
        assert all((2*hits[0][s]//2-w[s]) % 3 == 0 for s in range(3))
        for s, t in product(range(3), repeat=2):
            size = abs((1+np.exp(3j*Q*w[s]))*(1+np.exp(1j*Q*w[t])))
            assert abs(size-(4 if w[t] == 0 else 2)) < 1.e-13
    print("27 group angles: exactly one retained alias each. Factors 2 and 4.")
    n = rng.integers(-300, 300, size=(150, 4))
    for j in range(1, 18):
        for v, w in zip(fields(j, n), fields(j+1, 2*n)):
            assert np.max(abs(v-w)) < 1.e-13
        for i in (1, 3):
            x, p = n*2.**(-j), I[i]*2.**(-j-2)
            def R(l, k):
                K = Record(l).K(x+k*p, i, 0)
                return np.linalg.solve(I-K/2, I+K/2)
            assert np.max(abs(R(j, 2)-R(j+1, 1)@R(j+1, 3))) < 1.e-13
    print("Stored frame, both meters and rotation products through 17 refinements")


def numerical_limits():
    print("Growing offset with physical period three. Norms at a few vertices.")
    print(" j    |F(h)-F(0)|/t   |F(3h)-F(0)|/t   |N(h)|/t^2  |G_d(0)|/t^2")
    for j in (8, 16, 32, 48, 64, 96, 144, 216):
        E = np.eye(3, dtype=np.int64)
        sites = np.vstack([u, 3*u, u+E, u-E, 0*u])
        # Near the origin choose only the fast and slow phases needed at the stencil.
        F, _ = new_frame(j, sites)
        cof = np.cross(F[:, :, [1, 2, 0]], F[:, :, [2, 0, 1]], axis=1)
        N = np.einsum('isi->s', (cof[2:5]-cof[5:8])/2)
        t = tail(j)
        diffs = np.linalg.norm(F[:2]-F[-1], axis=(1, 2))/t
        g = group(amplitudes(j, 0*u, True))
        assert abs(g/t**2-9) < 1.e-11
        print(f"{j:3} {diffs[0]:15.7f} {diffs[1]:17.7f} {np.linalg.norm(N)/t**2:13.6f}"
              f" {abs(g)/t**2:12.5f}")
    assert abs(np.linalg.norm(N)/t**2-27*np.sqrt(3)/2) < .1
    assert abs(diffs[0]-3*np.sqrt(10)) < .02
    assert diffs[1] < .1


def full_rows(j):
    h, N = 2.**(-j), 3 << j
    n = np.indices((N, N, N, 1)).reshape(4, -1).T
    es, ps = fields(j, n)
    F, T = new_frame(j, n[:, :3])
    bi = np.linalg.inv(BASE)
    A = bi@bracket@bi.T
    B, z = A[:3, :3], A[:3, 3]
    inv = np.linalg.inv(F)
    v = z+B@shift-np.exp(-2*T[:, None])*((shift@inv)@B.T)
    lower = -np.exp(2*T)*np.linalg.det(F)*np.einsum("ni,ni->n", inv[:, 1], v)
    def index(x):
        k = np.rint(np.ldexp(x[..., :3], j)).astype(np.int64) % N
        return (k[..., 0]*N+k[..., 1])*N+k[..., 2]
    rec = Record(j)
    rec.e = lambda x: es[index(x)]
    rec.phi = lambda x, sector: ps[index(x)]
    out = []
    for block in np.array_split(n, (len(n)+127)//128):
        x = h*block
        E = rec.e(x)
        inv = np.linalg.inv(E)
        ge, gk, _, gy = site_rows(rec, x, h, ETA, (0, 15))
        de = (ge*E).sum((-1, -2))
        dk = np.zeros(len(x))
        for i in (1, 3):
            Ki = rec.K(x+I[i]*h/2, i, 0)
            dk -= (gk[:, :, i]*(ETA@Ki)).sum((0, 2, 3))
        H = -np.linalg.det(E)*(inv@bracket@inv.transpose(0, 2, 1))[:, 1, 3]
        assert np.min(H) > 0
        assert np.max(abs(H-lower[index(x)])) < 1.e-12
        pred = 2*H*(mu*np.cos(Q*((block[:, 2]-block[:, 0]) % 3)))**2
        out.append(np.stack([de, dk, pred, np.max(abs(gy), axis=(0, 2))]))
    result = np.hstack(out)
    de, dk, target, _ = result.mean(axis=1)
    assert abs(de+dk-target) < .02*h**2
    print(f"{j:3} {len(n):6} {de+dk:12.8f} {target:12.8f} {np.max(result[3]):12.6f}")


if __name__ == "__main__":
    transfer()
    numerical_limits()
    print("Complete period and 48 oriented loops, both meters")
    print("  j  sites       full C6        (981)       max|gy|")
    for j in (1, 2, 3):
        full_rows(j)
