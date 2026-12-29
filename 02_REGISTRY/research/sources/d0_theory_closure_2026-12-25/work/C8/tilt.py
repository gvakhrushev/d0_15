"""C8: inclined frame (257), actual rows, dyadic aliases and one-level failure."""
from collections import defaultdict
from math import isqrt, pi

import numpy as np
from mpmath import zeta
import sympy as sp

from check import BASE, ETA, G, PAIRS, SKEW, encode, site_rows, symbol

KAPPA = .25
EPS = 1/64
TAIL = 48


def direct_symbol():
    # With 02 and 12 passive inputs only, a single grid does not imply (250).
    v = sp.Matrix([sp.Rational(1, 2), 0, 0, 1])
    g = sp.diag(-1, -1, -1, 0)+v*v.T
    assert g.inv()[:3, :3] == -sp.eye(3)
    W = sp.Matrix([[0, -4, 0, 6, 0, -17], [0, 0, 0, 2, 0, 12],
                   [0, 0, 12, 0, -12, 0], [0, -12, 0, 12, 0, -8]])/8
    solution = sp.Matrix([0, *W, 0, 0, 1, 0])
    rhs = sp.zeros(45, 1)
    rhs[36], rhs[38] = -sp.Rational(13, 2), 6
    assert symbol(g, [1, 1, 0, 0])*solution == rhs
    assert W[3, 1] != rhs[36]/4
    print("45 rows exact on one grid: J02 = -3/2, predicted -13/8 if (250) were automatic")

    # Independent substitution of (123) into the unfactored C2 matrix.
    t = sp.Matrix([1, 2, 3, 0])
    d = sp.diag(*[(1-r*r)/(1+r*r) for r in t])
    s = sp.Matrix([2*r/(1+r*r) for r in t])
    a, b, c = sp.symbols("a b c")
    V = [b*s[1]+c*s[2], -b*s[0], -c*s[0]]
    for mat in [G, g]:
        z = encode(mat, 0, list(s[:3]), V, a)
        X = sum((z[19+i]*B for i, B in enumerate(SKEW)), sp.zeros(4))
        assert X*s == sp.zeros(4, 1)
        raw = symbol(mat, t)*z
        assert raw[:35, :].applyfunc(sp.expand).is_zero_matrix
        M = 2*mat*X*mat/mat[3, 3]+a*(mat*d-d*mat)/2
        assert (raw[35:41, :]-2*sp.Matrix([M[i, j] for i, j in PAIRS])).applyfunc(sp.expand).is_zero_matrix
    print("Equation (251): both terms and all six entries exact on two metrics")


def offset(m):
    return isqrt((1 << (2*m))//m**3)


def nodes(j, x):
    """Evaluate (257) on the grid, retaining the constant f tail and the tilted u,p tails."""
    N = 1 << j
    p = np.zeros(x.shape[:-1])
    u = np.zeros_like(p)
    f = np.full_like(p, float(zeta(1.5, j)))
    for m in range(1, j+TAIL+1):
        d, D = offset(m), 1 << m
        angle = (((d+D) % N)*x[..., 0]+(D % N)*x[..., 2]) % N
        val = m/D*np.cos((2*pi/N)*angle)
        u += val
        p += val*(1+d/D)
        if m < j:
            t = (D*(x[..., 0]+x[..., 1])) % N
            f += (1-4*np.minimum(t, N-t)/N)*m**(-1.5)
    return p, u, KAPPA*f


def derived(j, x):
    n = 2**j
    e0, _, e2, _ = np.eye(4, dtype=np.int64)
    _, u, f = nodes(j, x)
    _, ur, fr = nodes(j, x+e0)
    _, ul, fl = nodes(j, x-e0)
    pr = nodes(j, x+e2)[0]
    pl = nodes(j, x-e2)[0]
    curl = n/2*(ur-ul-pr+pl)
    mixed = n*((fr-f)*(ur-u)-(fl-f)*(ul-u))/2
    return curl, mixed, (1+f)*curl+mixed


def actual_rows(j):
    N = 2**j
    x = np.random.default_rng(257+j).integers(N, size=(10, 4))

    class Candidate:
        def e(self, grid):
            p, u, f = nodes(j, np.rint(grid*N).astype(np.int64))
            E = np.broadcast_to(BASE, p.shape+(4, 4)).copy()
            E[..., 1:, :2] += f[..., None, None]*BASE[1:, 1, None]
            E[..., 0, 0] += EPS*p
            E[..., 0, 2] += EPS*u
            return E

        def K(self, grid, i, sector):
            return np.zeros(grid.shape[:-1]+(4, 4))

        def y(self, grid, sector):
            return np.zeros_like(grid)

        def phi(self, grid, sector):
            return np.zeros(grid.shape[:-1])

    for q0, q1 in zip(nodes(j, x), nodes(j+1, 2*x)):
        assert np.max(abs(q0-q1)) < 1.e-12
    obj = Candidate()
    E = obj.e(x/N)
    assert np.min(np.linalg.det(E)) > 0
    ge, gk, gp, gy = site_rows(obj, x/N, 1/N, ETA, (0, 15))
    for a in (ge, gp, gy, gk[:, :, :3]/N):
        assert np.max(abs(a)) < 1.e-8
    curl, mixed, weighted = derived(j, x)
    assert np.max(abs(mixed)) > 1.e-4
    for B, (i, l) in zip(SKEW, PAIRS):
        form = ETA@E@np.asarray(B, dtype=float)@np.swapaxes(E, -1, -2)@ETA
        actual = .5*np.einsum("knab,nab->kn", gk[:, :, 3]/N, form)
        expected = np.linalg.det(BASE)*weighted*EPS/2 if (i, l) == (0, 2) else 0.
        assert np.max(abs(actual-expected)) < 1.e-8
    if j <= 6:
        # Direct three-dimensional grid vs two independent moment calculations.
        cube = np.indices((N, N, N)).reshape(3, -1).T
        at = np.column_stack([cube, np.zeros(len(cube), dtype=int)])
        original = [np.mean(q*q) for q in derived(j, at)]
        reduced = grid_squares(j)
        assert np.allclose(original, [reduced[0], *(KAPPA**2*reduced[1:])],
                           atol=1.e-8, rtol=1.e-10)


def root_fibers():
    total = sp.S(0)
    for l in range(1, 13):
        period = 1 << l
        a = np.zeros(period)
        a[0], a[period//2] = -4/period, 4/period
        assert np.array_equal(np.fft.fft(a)/period, -8/period**2*(np.arange(period) % 2))
        s = l-1
        count = 1 << s
        coefficient = sp.Rational(-8, period**2)
        assert count*abs(coefficient) == sp.Rational(2, 1 << s)
        total += count*coefficient**2
        # Count precursor angles modulo the old root (pi,pi,0).
        assert all((i*count) % period == period//2 for i in range(1, period, 2))
    assert total == sp.Rational(32, 7)*(1-sp.Rational(1, 8)**12)
    assert sp.Rational(32, 7)*sp.Rational(2, 3) == sp.Rational(64, 21)
    print("Depths 0..11: 2^s active angles, absolute sum 2^(1-s), squared sum -> 32/7")


def grid_squares(j):
    """Mean squares of ordinary curl and of mixed/total inputs divided by kappa."""
    n = np.arange(1, j)
    t = 4.**(n-j)
    A = np.sum(t/n**3)
    B = np.sum(8.**(n-j)/n**3)
    V = (1/KAPPA+float(zeta(1.5, j)))**2+np.sum((1+8*t)/(3*n**3))
    # Gram matrix of ((1+f)/kappa, (f_+-f)/(2*kappa), -(f_--f)/(2*kappa)).
    F = np.array([[V, -4*A, 4*A], [-4*A, 4*A, 4*A-16*B], [4*A, 4*A-16*B, 4*A]])
    # Gram matrix of the ordinary curl and the two uncentred u differences.
    N = 1 << j
    freq = defaultdict(lambda: np.zeros(3, dtype=complex))
    low = 0.
    for m in range(1, j+TAIL+1):
        D = 1 << m
        d = offset(m)
        r = 1+d/D
        if m < j-38:
            # These modes have no collisions. At this accuracy the squares
            # use the linear sine term and the curl is zero.
            low += (m*r)**2
            continue
        k, l = (D+d) % N, D % N
        a = 2*pi*(k/N if k <= N//2 else (k-N)/N)
        b = 2*pi*(l/N)
        if l == 0 or l == N//2:
            sb = 0.
        else:
            sb = np.sin(b)
        sa = 0. if k == 0 or k == N//2 else np.sin(a)
        val = (m*2.**(j-m))*np.array([1j*(sa-r*sb),
                                      -2*np.sin(a/2)**2+1j*sa, -2*np.sin(a/2)**2-1j*sa])
        freq[k, l] += val/2
        freq[(-k) % N, (-l) % N] += val.conj()/2
    arr = np.array(list(freq.values()))
    S = (arr.conj().T@arr).real+2*pi**2*low*np.outer([0, 1, -1], [0, 1, -1])
    assert np.isfinite(S).all()
    result = np.array([S[0, 0], np.sum(F[1:, 1:]*S[1:, 1:]), np.sum(F*S)])
    assert np.all(result >= 0)
    return result


if __name__ == "__main__":
    direct_symbol()
    root_fibers()
    for depth in (5, 6, 10):
        actual_rows(depth)
    print("Old vertices, both sectors on the original 48 loops, all 6 passive projections")
    print("Direct cubes with 32^3 and 64^3 nodes agree with the reduced formula")
    print("j    curl^2      mixed^2/kappa^2    total^2/kappa^2 (eps removed)")
    for depth in (5, 6, 12, 16, 32, 64, 128, 256, 512, 1024, 4096):
        result = grid_squares(depth)
        print("%4d   %.8f   %.8f       %.8f" % (depth, *result))
    target = 64*pi**2/21
    print("limits 0           %.8f       %.8f" % (target, target))
    assert result[0] < .2 and np.max(abs(result[1:]-target)) < 4
