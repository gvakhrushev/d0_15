"""Calibrate multiplicities per signed word with the original cut.

Each prepared star carries one edit. Compare the direct local calculation
on rationals to the integer recorder on selected stars in both orientations.
"""
from fractions import Fraction as Q
from itertools import combinations, product
from math import isqrt

from check_gain import recorder

AXES = tuple(range(4))
ETA = (1, -1, -1, -1)
PAIRS = tuple(combinations(AXES, 2))
SIGNS = (-1, 1)
ORIGIN = (0,)*4
FACES = tuple((a, i, j, s, t)
              for a, (r, u), s, t in product((0, 1), PAIRS, SIGNS, SIGNS)
              for i, j in [(r, u) if r else (u, r)])
ROOT = (0, 1, 2, 1, 1)
BRIDGE = (0, 1, 0, 1, 1)
TREE = tuple((d, BRIDGE if set(d[1:3]).isdisjoint(ROOT[1:3]) else ROOT)
             for d in FACES if d != ROOT)
assert len(FACES) == len(set(FACES)) == 48 and (BRIDGE, ROOT) in TREE


def near(x):
    return (2*x.numerator+x.denominator)//(2*x.denominator)


def cayley(k, plane):
    d = -ETA[plane[0]]*ETA[plane[1]]
    u = d*k*k/4
    return k/(1-u), (1+u)/(1-u)


def tune(target, plane, m):
    """Largest positive coefficient with off-diagonal at most target."""
    lo, hi = 0, 9*m//8
    assert 0 < target < cayley(Q(hi, m), plane)[0]
    while hi-lo > 1:
        mid = (hi+lo)//2
        if cayley(Q(mid, m), plane)[0] <= target:
            lo = mid
        else:
            hi = mid
    s, c = cayley(Q(lo, m), plane)
    assert 0 <= target-s < Q(3, m)
    return lo, s, c


def spike(d, plane, q):
    """Midpoint in half-steps, old generator, signed register value."""
    a, i, j, s, t = d
    mid = tuple(2*s*int(r == i)+t*int(r == j) for r in AXES)
    idx = 16+24*a+6*j+PAIRS.index(tuple(sorted(plane)))
    return mid, idx, q


def sums(d, other, eps, n, aim):
    """Two opposite signed rotations or boosts. Read transverse e_pp."""
    p = min(set(AXES)-set(d[1:3])-set(other[1:3]))
    m, scale = n**6, n**12*isqrt(n)
    data, answer = [], {}
    for face, orient in ((d, 1), (other, -1)):
        a, i, j, s, t = face
        b, amp, _ = tune(Q(4, 5)+orient*eps*4*aim/(n*n), (i, j), m)
        data.append(spike(face, (i, j), s*orient*b))
        val = Q(orient*n*n*near(amp*scale), 16*scale)
        for order in SIGNS:
            answer[face, order] = val
    assert len({x[:2] for x in data}) == 2
    return data, 5*p, answer


def skew(d, eps, n, aim, side):
    """Orthogonal rotation and a small calibration bias. Read y_j."""
    a, i, j, s, t = d
    other = (a, i, j, -s, t)
    k = min({1, 2, 3}-{i, j})
    m, scale = n**6, n**12*isqrt(n)
    data, answer = [spike(d, (i, k), m)], {}
    for order in SIGNS:
        answer[d, order] = Q(order*t*n*n*m*near(Q(2*scale, 5*n*m)), 32*scale)
    b, amp, c = tune(32*aim/n, (i, j), m)
    sg = eps*s*t*ETA[j]
    data.append(spike(other, (i, j), sg*b))
    for order in SIGNS:
        start = order*t*sg*amp
        shift = ((1-c)*(-s)-order*sg*ETA[j]*amp/2)/n
        diff = near((start+side*shift/m)*scale)-near(start*scale)
        answer[other, order] = Q(-s*t*order*side*n*n*m*diff, 32*scale)
    return data, 66+4*a+j, answer


def reference(n, limit):
    """One failure anchors the scale even if the total is unknown."""
    m, scale = n**6, n**12*isqrt(n)
    _, i, j, s, _ = ROOT
    b, amp, _ = tune(8*(limit+Q(8, n**4))/n**2, (i, j), m)
    val = Q(n*n*near(amp*scale), 16*scale)
    assert 7 < (2*val-limit)*n**4 < 9
    return [spike(ROOT, (i, j), s*b)], 0, {(ROOT, r): val for r in SIGNS}


def old_test(test, n, side, markers):
    data, idx, table = test
    m, scale = n**6, n**12*isqrt(n)

    def base(x):
        z = [0]*74
        for k in (0, 5, 10, 15, 64, 65):
            z[k] = m
        for v, key, value in data:
            if x == v:
                z[key] = value
        return z
    edit = [0]*74
    edit[idx] = side
    result = recorder.issued_differences(n, base, markers, {ORIGIN: edit},
                                         widths=(m, scale))
    value = Q(side*result, 32*(2*scale)**4//n**8)
    assert value == sum(table.values()), (data, idx, side, value, table)


def main():
    markers = recorder.late_marker_table()
    for n in (64, 256, 1024):
        limit = Q(9, 8*isqrt(n))
        aim = limit-Q(8, n**4)
        assert aim > 0
        seen = {ROOT}
        verified = 0
        ref = reference(n, limit)
        assert sum(ref[-1].values()) > limit
        if n == 64:
            for side in SIGNS:
                old_test(ref, n, side, markers)
                verified += 1
        margins = []
        meter, asym, small = False, False, False
        for mode, (d, other) in ([(0, edge) for edge in TREE]
                                  + [(1, (d, d)) for d in FACES]):
            if not mode:
                seen.update((d, other))
            for eps, side in product(SIGNS, repeat=2):
                test = (skew(d, eps, n, aim, side) if mode
                        else sums(d, other, eps, n, aim))
                ans = test[-1]
                slope = sum(ans.values())
                margin = n**4*(limit-eps*slope)
                margins.append(margin)
                assert 7 < margin < 9
                # No change of the total weight. Redistribution between
                # meters, between orders, and below the naive zero cut.
                def weighted(func):
                    return sum(x*func(*key) for key, x in ans.items())
                meter |= abs(weighted(lambda f, r: Q((14, 4)[f[0]], 9))) > limit
                asym |= abs(weighted(lambda f, r: 1 + Q(r*(f == ROOT), 8))) > limit
                tiny = Q(1, n**2)
                tilted = weighted(lambda f, r: 1+r*tiny*(f == ROOT))
                small |= abs(tilted) > limit
                if mode and d == ROOT:
                    assert abs(sum(v*(1+r*tiny) for (z, r), v in ans.items()
                                   if z == ROOT)) < limit
                if n == 64:
                    old_test(test, n, side, markers)
                    verified += 1
        assert seen == set(FACES)
        assert meter and asym and small and len(margins) == 380
        print(f"n={n}, 47 пар и 48 проверок порядка, два смещения, два знака. "
              f"Запас всех {len(margins)} ответов и превышение эталона между 7h⁴ и 9h⁴. "
              "Отклонены 7:2, 1±1/8 и 1±h².")
        if verified:
            print(f"Сверка с исходными целыми разностями. Совпали все ответы ({verified}).")


if __name__ == "__main__":
    main()
