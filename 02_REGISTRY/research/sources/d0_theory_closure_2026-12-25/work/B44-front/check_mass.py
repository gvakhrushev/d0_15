"""Two Boolean preparation rules on the identical D4 address blocks.

Only a bound on the ADM integral is checked here, independent of the
global evolution. Arithmetic is exact. Q is the integration cutoff, not
the resolution required by a physical register on a given mesh.
"""
from fractions import Fraction as F
from math import comb

R, K, Q = 8, 12, 16
s = F(R, 1 << (K+1))
b, d = R-2*s, R-s


def histogram():
    # D_q = 2*D_(q-1) + sum of the q-1 new bits.
    hist = [1]
    for q in range(2, Q+1):
        nxt = [0] * (2*(len(hist)-1)+q)
        multiplicities = [comb(q-1, j) for j in range(q)]
        for i, count in enumerate(hist):
            for j, ways in enumerate(multiplicities):
                nxt[2*i+j] += count * ways
        hist = nxt
    assert sum(hist) == 1 << (Q*(Q-1)//2)
    assert len(hist) == (1 << Q)-Q and hist == hist[::-1]
    return hist


def masses():
    hist = histogram()
    den = sum(hist)
    # On (i-1,i)/2^Q the successful single-address multiplicity is tail.
    # Shell volume on such a cell uses the difference of two integer cubes.
    base = b * (1 << Q) / s
    assert base.denominator == 1
    v = base.numerator
    both = either = 2 * v**3 * den**4  # core
    tail = den
    for count in hist[:-1]:
        tail -= count
        volume = (v+1)**3 - v**3
        p = tail * den
        overlap = tail**2
        union = 2*p-overlap
        both += volume * (p**2 + overlap**2)
        either += volume * (p**2 + union**2)
        v += 1
    weight = (s / (1 << Q))**3 / (4 * R**2 * den**4)
    return both*weight, either*weight


def bracket(x, y):
    scale = 10**9
    def show(a):
        return f"{a//scale}.{a % scale:09d}"
    return f"[{show((x*scale)//1)}, {show(-((-y*scale)//1))}]"


def main():
    if not __debug__:
        raise RuntimeError("Run without Python optimization")
    a, c = masses()
    # min and max are nonexpansive, and every cutoff error is one-sided.
    error = 3*s*(Q+1) / (2 << Q)
    analytic = 9*b*b*s / (256*R*R)
    assert b*b > R*R/2 and d < R
    assert 0 < a < a+error < c < c+error < d**3/(2*R**2)
    assert c-a-error > analytic > 0
    print(f"R={R} k={K} tau=1 Q={Q} bits/block={Q*(Q-1)//2}")
    print("AND ADM", bracket(a, a+error))
    print("OR  ADM", bracket(c, c+error))
    print("OR - AND", bracket(c-a-error, c-a+error))
    print("Analytic lower bound", analytic)


if __name__ == "__main__":
    main()
