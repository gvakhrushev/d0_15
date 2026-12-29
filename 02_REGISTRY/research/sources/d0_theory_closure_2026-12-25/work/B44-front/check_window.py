"""Four saturated entries, separate exact control of both sides of all 74 edits.

Output conventions follow (Ск19), (Ск21–24), (Ск35) and (Ск43ч).
Two receivers read the same four-edge products. Nothing in the canonical
receiver is patched. All threshold decisions are on integers.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, permutations, product
from math import gcd, isqrt

import numpy as np
from sympy import integer_nthroot

I = np.eye(4, dtype=object)
ETA = np.diag([1, -1, -1, -1]).astype(object)
AXES = range(4)
PAIRS = list(combinations(AXES, 2))
O = (0,)*4
BLOCK = {(r, t) for r in range(2) for t in range(2)}


def rounded(coef, t, power):
    """Nearest integer to coef*t**power, sign only after strict comparison."""
    b = power.denominator
    a = abs(coef)**b * t**power.numerator
    d = int(integer_nthroot(a.numerator // a.denominator, b)[0])
    cmp = (2*d+1)**b * a.denominator - 2**b * a.numerator
    return d + (cmp <= 0) if coef >= 0 else -d - (cmp < 0)


def sample(n, power, rate, b):
    m = n**6

    @lru_cache(None)
    def read(j):
        t = 1 + rate*F(j, n)
        f, g = (rounded(m*scale, t, power) for scale in (F(1, 2*b), F(1)))
        e = np.array([[f, f, 0, 0], [f, -f, 0, 0],
                      [0, 0, g, 0], [0, 0, 0, -g]], dtype=object)
        ell = rounded(m, t, -power)
        y = rounded(-4*m*b*power*rate, t, -1-power)
        return e, ell, np.array([y, -y, 0, 0], dtype=object)

    return read


def move(x, r, s):
    return x[:r] + (x[r]+s,) + x[r+1:]


def stencils():
    """Every ordered orientation at each possible location of the edit."""
    for r, t in permutations(AXES, 2):
        for s, u, a, b in product((-1, 1), (-1, 1), (0, 1), (0, 1)):
            x = move(move(O, r, -a*s), t, -b*u)
            z, edges = x, []
            for i, sign in ((r, s), (t, u), (r, -s), (t, -u)):
                w = move(z, i, sign)
                edges.append((z, i, sign, w))
                z = w
            assert z == x
            yield x, r, t, s*u, tuple(edges)


ALL = tuple(stencils())
CENTRE = [p for p in ALL if p[0] == O]
LINK = [[p for p in ALL if any(i == j and (x if a == 1 else w) == O
                               for x, i, a, w in p[-1])] for j in AXES]
assert len(ALL) == len(set(ALL)) == 192
assert len(CENTRE) == 48 and all(len(paths) == 48 for paths in LINK)


def reduce_pair(z, d):
    assert d > 0
    g = gcd(d, *z.flat)
    return z//g, d//g


def cofactor(e):
    a = I
    for i in range(1, 5):
        u = e @ a
        v, rem = divmod(np.trace(u), i)
        assert rem == 0
        if i == 4:
            assert v > 0 and np.array_equal(u, v*I)
            return a, v
        a = v*I-u


def star(n, power, rate, b, centre=0):
    m, T = n**6, n**12 * isqrt(n)
    assert isqrt(n)**2 == n and n % 16 == 0
    read = sample(n, power, rate, b)
    want = BLOCK if b == 16 else set()
    none = (-1, 0)

    @lru_cache(None)
    def node(x, edit):
        if x != O and edit != none:
            return node(x, none)
        p, l, y = read(centre+x[0])
        k, a = edit
        p, y = p.copy(), y.copy()
        if 0 <= k < 16:
            p.flat[k] += a
        elif k == 40:
            l += a
        elif k > 40:
            y[k-41] += a
        assert 0 < l < 8*m and max(max(abs(p).flat), max(abs(y))) < 8*m
        adj, d = cofactor(p)
        z = np.vstack((m*ETA, y)) @ adj.T
        return p, l, adj, reduce_pair(z, d)

    @lru_cache(None)
    def edge(line, edit):
        x, i, s, w = line
        k, a = edit
        spin = 16 <= k < 40 and (k-16)//6 == i and (x if s == 1 else w) == O
        if edit != none and not spin and not ((k < 16 or k == 40) and O in (x, w)):
            return edge(line, none)
        if spin:
            u, v = PAIRS[(k-16) % 6]
            c = -ETA[u, u]*ETA[v, v]
            d = 4*m*m-c
            R = d*I
            R[u, u] = R[v, v] = 4*m*m+c
            R[u, v] = 4*m*a*s*ETA[u, u]  # same sign basis as check_gr_execution
            R[v, u] = c*R[u, v]
        else:
            R, d = I, 1
        p, ell = node(x, edit)[:2]
        q, other = node(w, edit)[:2]
        g = np.zeros((5, 5), dtype=object)
        g[:4, :4] = 2*n*m*other*R
        g[:4, 4] = s*(ell*d*p[:, i]+other*(R @ q[:, i]))
        g[4, 4] = 2*n*m*ell*d
        return reduce_pair(g, g[4, 4])

    @lru_cache(None)
    def score(path, edit):
        x, r, t, orient, nodes = path
        _, _, adj, (z, den) = node(x, edit)
        for side in reversed(nodes):
            g, d = edge(side, edit)
            z, den = g @ z, den*d
        # Count before clipping. Divide a doubled integer by a doubled
        # denominator to retain the convention on exact half thresholds.
        nums = z[:4]*T
        real = (2*nums+den)//(2*den)
        clipped = np.clip(real, -8*T, 8*T)
        mask = abs(real) > 8*T
        assert set(zip(*np.where(mask))) == want
        # One extreme threshold after moving one position inward.
        missed = ((clipped == 8*T) & (2*(nums-den) >= (16*T-1)*den)
                  | (clipped == -8*T) & (2*(nums+den) < (1-16*T)*den))
        assert np.array_equal(missed, mask)
        if not mask.any():
            assert np.all(abs(real) < 8*T)
        return tuple(orient*(adj[r] @ cols[:, t]-adj[t] @ cols[:, r])
                     for cols in (real, clipped))

    out = ({}, {})
    for k, a in product(range(45), (-1, 1)):
        paths = LINK[(k-16)//6] if 16 <= k < 40 else CENTRE if k > 40 else ALL
        changes = [(score(p, (k, a)), score(p, none)) for p in paths]
        for mode in range(2):
            diff = sum(v[mode]-v0[mode] for v, v0 in changes)
            # e is common. The two meters have identical central data
            # but all their other edits are applied independently.
            columns = [k] if k < 16 else [k, k+24] if k < 40 else (
                [64, 65] if k == 40 else [k+25, k+29])
            if k < 16:
                diff *= 2
            raw = 16*(T//m)**3*diff
            cap = 16*192*3*(16*T)**3*(n//16)**4
            slope = F(a*n*n*diff, 32*m*m*T)
            assert (abs(raw) <= cap) == (abs(slope) <= F(9, 8*isqrt(n)))
            for j in columns:
                assert (j, a) not in out[mode]
                out[mode][j, a] = slope
    assert all(len(rows) == 148 for rows in out)
    return out


def transfer(n, power, rate, b, j):
    """All M are diagonal, including after registration. R is identically I."""
    m = n**6
    read = sample(n, power, rate, b)

    def columns(k):
        e, ell, _ = read(k)
        return e[0, 0]*ell, e[2, 2]*ell

    # A pair of distinct signed directions displaces u by -h, 0 or h.
    # The zero displacement gives I exactly.
    peak = 0
    for c, left, right in zip(columns(j), columns(j-1), columns(j+1)):
        peak = max(peak, abs(F(left+right, c)-2))
    assert peak*m < 256 and peak*n*isqrt(n) < 1
    return peak


def extreme():
    # Threshold j has value [j-8T+1/2 <= T v]. Test both boundary ties.
    t = 16
    for i in range(-40*t, 40*t+1):
        u = F(i, 4)
        value = (u + F(1, 2)) // 1
        issued = max(-8*t, min(8*t, value))
        if issued == 8*t:
            ok = (u-1 < 8*t-F(1, 2))
        elif issued == -8*t:
            ok = (u+1 >= -8*t+F(1, 2))
        else:
            ok = True
        assert ok == (issued == value)
    print("Границы, включая обе половины. Проверка крайнего адреса точна.")


def owner_test(n, power, rate, b, reference):
    # Use the unchanged in-repo program to check all raw edits, including
    # the choices of sign and basis. It must refuse an out-of-range start.
    from check_gain import recorder
    m, t = n**6, n**12*isqrt(n)
    read = sample(n, power, rate, b)

    def old(x):
        e, ell, y = read(x[0]//2)
        return (*e.flat, *([0]*48), ell, ell, *y, *y)

    markers = recorder.late_marker_table()
    try:
        counts = recorder.issued_differences(n, old, markers, widths=(m, t))
    except (ValueError, AssertionError, RuntimeError) as err:
        if b != 16 or 'threshold reserve' not in str(err):
            raise
        return
    assert b != 16
    den = 32*(2*t)**4//n**8
    for (k, sign), slope in reference.items():
        assert F(sign*counts[k][(sign+1)//2], den) == slope


def main():
    extreme()
    for n in (64, 256, 1024):
        for power, rate, b in ((F(-1, 10), F(1), 16),
                               (F(-1), F(1, 16), 16),
                               (F(1, 2), F(1, 8), 16),
                               (F(-1, 10), F(1), 2)):
            kappa = (1+power)/(3*power)
            real, clipped = star(n, power, rate, b)
            bound = F(9, 8*isqrt(n))
            rejected = {key for key, val in real.items() if abs(val) > bound}
            assert rejected == (set() if kappa == 1 else set(product((1, 5), (-1, 1))))
            limit = -b*(2*power-4*power*power)*rate**2
            for key in product((1, 5), (-1, 1)):
                assert abs(real[key]-limit)*n**2 < 8
            if b == 16:
                assert max(map(abs, clipped.values()))*n < 1
            else:
                assert real == clipped
            for j in (0, n//32, -n//32):
                transfer(n, power, rate, b, j)
            if n == 64 and power == F(-1, 10):
                owner_test(n, power, rate, b, real)
            print(f"n={n}, b={b}, κ={kappa}, S<256/M, предел e01=e11={limit}. "
                  f"Отказы до отсечения {len(rejected)}, после "
                  f"{sum(abs(v) > bound for v in clipped.values())} из 148.")
    print("Сверка с (Ск35) при n=64. b=2 все разности совпали, b=16 штатный отказ шкалы.")

    n = 4**9
    rate, power, b = F(1, 32), F(-1, 10), 16
    real, saturated = star(n, power, rate, b)
    cap = F(9, 8*isqrt(n))
    owner_test(n, power, rate, b, real)
    assert max(map(abs, saturated.values())) < cap < F(3, 800)
    assert {k for k, v in real.items() if abs(v) > cap} == set(product((1, 5), (-1, 1)))
    read = sample(n, power, rate, b)
    for j in range(-2, 3):
        e, ell, y = read(j)
        adj, d = cofactor(e)
        assert max(abs(y @ adj.T)) < 7*d
        transfer(n, power, rate, b, j)
    print(f"n={n}, κ=-3, наклон 1/32, нижняя строка Z внутри 7.")
    print("Предел e01=e11=3/800. После отсечения отказов нет, штатная шкала отклоняет.")


if __name__ == "__main__":
    main()
