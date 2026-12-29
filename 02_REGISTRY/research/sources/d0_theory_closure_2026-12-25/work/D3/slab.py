"""SLAB_RU. Leaf counts, time transfer, and bounds on the finite-mass example."""
from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
import sympy as s


def green(N):
    m = Q(8, N)
    a = 2+m*m
    g = [Q(0), Q(1)]
    for _ in range(N):
        g.append(a*g[-1]-g[-2])
    G = defaultdict(Q, {n: g[N-abs(n)] for n in range(1-N, N)})
    C = (g[N+1]-g[N-1])/2
    for n in range(-N, N+1):
        assert G[n-1]-a*G[n]+G[n+1] == (int(abs(n) == N)-2*C*int(n == 0))
        assert abs(G[n]-G[n-1]) <= C and m*G[n] < C
    # Arbitrary synthetic data. h=1; no equations assumed.
    p = {n: Q((n*n-37*n+576) % 103, 73) for n in range(-N, N+1)}
    q = {n: Q((n**3-11*n-345) % 37, 13) for n in range(-N, N+1)}
    b = {n: p[n]-p[n-1]-m*q[n] for n in range(-N+1, N+1)}
    c = {n: q[n+1]-q[n]-m*p[n] for n in range(-N, N)}
    left = p[N]+p[-N]-2*C*p[0]
    term = sum((G[n-1]-G[n])*v for n, v in b.items())
    assert left == term+m*sum(G[n]*v for n, v in c.items())
    assert left != term
    assert C > 1024
    print("time steps", N, "factor %.5f" % float(C))


def front(sign):
    # 1 space dimension only, a check of the inequality, no D0 lift.
    # H_n(x)=1[x<=n], J^0_n=delta_n+1, J^1_n=delta_n.
    N, k = 128, Q(1, 16)
    E = Q()
    for t in range(-N, N+1):
        for x in range(t-2, t+3):
            j, z = int(t+1 == x), int(t == x)
            d0, d1 = j, -z
            div = j-int(t == x)+int(t == x)-int(t == x-1)
            assert div == 0
            E += abs(div)+k*(abs(z-sign*d1)+abs(j-d0))+(z+abs(d0))*k*k/2
    L = 1-k*k/2
    S = 1
    gap = L-S*Q(1, 1024)-E/2
    assert (gap > 0) == (sign == -1)
    print("front, transverse sign", sign, "gap", gap)


def mass():
    # Divide L,S,E by 3*4*pi*alpha, throughout in the expanded units.
    delta = Q(35, 2**20)
    slope = Q(1, 1-delta)
    residual = delta+(slope-1)+slope*Q(4, 2**20)
    assert residual < Q(80, 2**20)
    assert 8**2*137**3 < (4300*3)**2
    assert 8-Q(8, 2**12) > Q(15, 2)
    L = Q(7, 8)*Q(15, 2)**3/12
    S = Q(4300)
    E = Q(2, 16)*258*S*Q(80, 2**20)
    gap = L-S/1024-E/2
    assert gap > 21
    print("mass: L >=", L, "S <=", S, "E <=", E, "gap >=", gap, "%.8f" % float(gap))


def cell(d, varying):
    # Exact dual-number variation, closed word including its affine column.
    axes = range(d)
    h = s.Rational(1, 64)
    eye = s.eye(d)
    anchor = (0,)*d

    def shift(v, r, a):
        w = list(v)
        w[r] += a
        return tuple(w)

    @lru_cache(None)
    def row(v):
        val = sum((j+1)*t for j, t in enumerate(v))
        e = eye.copy()
        if varying:
            for j in axes:
                e[j, j] += h*(v[j]+1)
                e[j, (j+1) % d] = h*val
        y = s.Matrix([h*(j+1+int(varying)*val) for j in axes])
        u = 1+h*val if varying else s.S.One
        psi = sum((i+5)*n for i, n in enumerate(v))+int(varying)*(val**2+2)
        return e, y, u, psi

    @lru_cache(None)
    def rotation(base, j):
        if not varying:
            return eye
        i, k = j, (j+1) % d
        a = h*(j+2+base[k])
        K = s.zeros(d)
        K[i, k], K[k, i] = a, a if j == 0 or k == 0 else -a
        return (eye-K/2).inv()*(eye+K/2)

    total = direct = s.S.Zero
    outgoing = s.zeros(d, 1)
    words = 0
    E, y, u0, p0 = row(anchor)
    inv = E.inv()
    for (r, t), (a, b) in product(permutations(axes, 2), product((-1, 1), repeat=2)):
        words += 1
        paths = [(r, a), (t, b), (r, -a), (t, -b)]
        pos = [anchor]
        R = eye
        # Exact forward derivative of affine product G_1 ... G_4.
        A, dA = eye, s.zeros(d)
        tau, dtau = s.zeros(d, 1), s.zeros(d, 1)
        weight = a*b*E.det()/32*((inv*y)[t]*inv[r, :]-(inv*y)[r]*inv[t, :])
        for m, (j, sig) in enumerate(paths):
            x = pos[-1]
            v = shift(x, j, sig)
            pos.append(v)
            W = rotation(x, j) if sig == 1 else rotation(v, j).inv()
            R = R*W
            ex, _, ux, px = row(x)
            ev, _, uv, pv = row(v)
            B = uv/ux*W
            dB = (pv-px)*B
            l = sig*h*(ex[:, j]+B*ev[:, j])/2
            dl = sig*h*dB*ev[:, j]/2
            dtau += dA*l+A*dl
            tau += A*l
            dA, A = dA*B+A*dB, A*B
            if m == 3:
                continue
            k, sign = paths[m+1]
            wi = uv/(2*u0)*R*(sig*ev[:, j]+sign*ev[:, k])
            raw = (weight*wi)[0]
            for i, (axis, direction) in enumerate(paths[:m+1]):
                low = pos[i if direction > 0 else i+1]
                high = shift(low, axis, 1)
                J = -raw*direction
                outgoing[axis] += J
                total -= J*(row(high)[3]-row(low)[3])/h
        assert pos[-1] == anchor and dA == s.zeros(d)
        direct += (weight*dtau)[0]/h**2
    assert direct == total != 0
    if not varying:
        assert outgoing == (d-1)*y/4
    print("d", d, "varying", varying, "oriented squares", words, "derivative: exact")


if __name__ == "__main__":
    for n in (128, 256):
        green(n)
    for sgn in (-1, 1):
        front(sgn)
    mass()
    cell(4, False)
    cell(4, True)
    cell(9, False)
