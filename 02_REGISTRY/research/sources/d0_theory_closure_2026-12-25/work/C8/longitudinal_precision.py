"""Independent high-precision stencil (1058) for the nearly cancelled rows."""
from functools import lru_cache
from itertools import product

import mpmath as mp
import numpy as np

from longitudinal import index, pulse


def calculate(j, tune=True):
    mod = 1 << j
    Q = 2*mp.pi/3
    eps = mp.mpf(1)/8

    @lru_cache(None)
    def sincos(t):
        return mp.cospi(2*mp.mpf(t)/mod), mp.sinpi(2*mp.mpf(t)/mod)

    def phase(m, arg):
        return sincos((index(m)*arg) % mod)

    @lru_cache(None)
    def smooth(arg, limit):
        return sum((mp.mpf(7)/8)*mp.ldexp(1, -3*m)*(phase(m, arg)[0]-1)
                   for m in range(3, limit+1))

    def wave(k, arg, m):
        return phase(m*k, arg)[0]-phase(m*k-1, arg)[0]

    @lru_cache(None)
    def base(arg, freq):
        return (smooth(arg, j-1)+mp.ldexp(1, -3*j)*(phase(j, arg)[0]-1)
                +sum(mp.ldexp(wave(k, arg, freq), -k//(freq-1)) for k in pulse))

    @lru_cache(None)
    def vals(u, v):
        f, g = eps*base(u, 3), eps*base(v, 2)
        F = mp.matrix([[1+f, f, 0], [-f, 1-f, 0], [-g, g, 1-g]])
        inv = F**-1
        D = 1-g
        T = phi = mp.mpf(0)
        if tune:
            for k in pulse:
                q = (smooth(v, 2*k-2)
                     +sum(mp.ldexp(wave(l, v, 2), -l) for l in pulse if l < k))
                B = phase(2*k, v)[1]+phase(2*k-1, v)[1]/2
                fac = -mp.ldexp(eps**2*Q*B/(1-eps*q), -5*k//2)
                t0 = fac*mp.sqrt(3)*phase(3*k, u)[1]
                t1 = fac*phase(3*k-1, u)[1]/mp.sqrt(3)
                T += t0+t1
                phi -= t0/9+3*t1/11
        alpha, p = mp.exp(2*T), mp.exp(T+phi)
        return F, inv, D, alpha, p, D*alpha*inv.T, p/alpha, p*F

    def at(n):
        u, v = n[0]+n[1], n[0]-n[1]+n[2]
        a, b = (1, 1, 0), (1, -1, 1)

        def shift(i, di, k=0, dk=0):
            return vals(u+a[i]*di+a[k]*dk, v+b[i]*di+b[k]*dk)

        F, inv, D, alpha, p = vals(u, v)[:5]
        gamma = -F.T*sum((shift(i, 1)[5][:, i]-shift(i, -1)[5][:, i])/2
                         for i in range(3))/(alpha*D)

        def avg_diff(i, k):
            # C_k delta_i acting on the kth column of p F.
            return sum(w*(shift(i, 1, k, z)[7][:, k]-shift(i, -1, k, z)[7][:, k])
                       for z, w in [(-1, 1), (0, 2), (1, 1)])/8

        y = []
        for k in range(3):
            Y = -alpha*(shift(k, 1)[6]-shift(k, -1)[6])/2
            for i in range(3):
                if i != k:
                    Y += (inv[i, :]*(avg_diff(i, k)-avg_diff(k, i)))[0]
            y.append(Y/p)
        return list(gamma)+y
    return at


def trial(k, ell, count=10):
    j = 3*k+ell
    nodes = np.random.default_rng(1115).integers(-(1 << (j-1)), (1 << (j-1)), (count, 4))
    nodes = [[int(x) for x in row[:3]] for row in nodes]
    jumps = []
    with mp.workdps(45):
        for tune in (False, True):
            at = calculate(j, tune)
            jumps.append(max(abs(l-r) for n in nodes
                             for l, r in zip(at(n), at([n[0]+1, *n[1:]]))))
        return float(jumps[1]/jumps[0])


if __name__ == "__main__":
    print("45 decimal digits, Eq. (1058), tuned jump divided by unmodified jump")
    print(" k lift         ratio")
    for k, ell in product((4, 8, 16), (0, 1)):
        z = trial(k, ell)
        assert (0 < z < 1/6) if not ell else (z > 2)
        print(f"{k:2d} {ell:3d}  {z:13.9f}")
