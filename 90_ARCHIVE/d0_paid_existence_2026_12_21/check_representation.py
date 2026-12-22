"""D0 #461. Origin-resolved versus equal-mass copies of the same response.

The integer pair (a,b) means a+b*p where p^2=1-p. No tolerance is used for
an equality of laws, prices, signed counts or threshold indices.
"""
from collections import defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction as F
from itertools import product
from math import comb, log

import numpy as np
from check_work_order import TwoIssues, c, original, single

if not __debug__:
    raise SystemExit("Run without -O")


def power(n):
    a, b = 1, 0
    for _ in range(n):
        a, b = b, a-b
    return a, b


def sign(x):
    a, b = x
    # sign of 2a-b + b sqrt(5)
    a = 2*a-b
    if b == 0:
        return (a > 0)-(a < 0)
    if b < 0:
        return -1 if a < 0 or a*a < 5*b*b else 1
    return 1 if a > 0 or a*a < 5*b*b else -1


def law2(row):
    return tuple(sum(x*y for x, y in zip(row, component))
                 for component in zip(power(2), power(3), power(3), power(4)))


def classify():
    # Every binary verdict, not only the illustrative trade.
    masses = defaultdict(list)
    for word in product((0, 1), repeat=4):
        masses[law2(word)].append(word)
    one = [(b, a-b) for a, b in product((0, 1), repeat=2)]
    assert len(set(one)) == 4
    assert power(3) == (-1, 2)
    for x, y in product(one, repeat=2):
        if x != y:
            a, b = x[0]-y[0], x[1]-y[1]
            if sign((a, b)) < 0:
                a, b = -a, -b
            assert sign((a+1, b-2)) >= 0
    changes = set()
    for fiber in masses.values():
        for x, y in product(fiber, repeat=2):
            d = tuple(a-b for a, b in zip(x, y))
            assert sum(d) == -d[0] == d[3] == d[1]+d[2]
            if sum(d):
                changes.add(d)
    assert len(changes) == 4 and max(map(abs, map(sum, changes))) == 1
    print("16 answer tables,", len(masses), "masses, count-changing differences", sorted(changes))
    print("One hidden bit: gap p^3 in the (1,p) basis", power(3))


def weighted(records, flag=False):
    # Conditional on all other old letters, for every fresh input.
    weights = np.array([power(i) for i in (2, 3, 3, 4)], dtype=np.int64)
    if flag:
        weights[2:] = 0
    return np.einsum("brw,rc->bwc", records.reshape(64, 4, 256).astype(np.int64),
                     weights)


def actual():
    clock = TwoIssues(0)
    assert clock.D == 460315
    # Origins in the frame after the actual exchange. Preserve the first
    # quartet, including the owner's replay on slot 0. All other 63 move.
    def issue(pattern):
        program = np.tile(np.array(pattern, dtype=bool), 64)
        program[:4] = False
        n1, yes = clock.measure(program)
        K = int(yes.sum())
        assert n1 == 392+256*392+2*(256*4-K)
        # Equation (4) for a potential following challenge. Evaluate
        # the reduced count only. We do not allocate a third clock.
        m = 256*31+(K-256*4)//2
        assert K+256*62*4-2*m == 256*190
        print("settings", pattern, "n1", n1, "K sum", K, "next m", m)
        return n1, yes, K, m
    x, y, z = [issue(row) for row in ((1, 0, 0, 0), (0, 1, 0, 1), (0, 0, 1, 1))]
    assert x[0] == 100996 and y[0] == z[0] == 101248
    assert x[3]-y[3] == 63 and y[3] == z[3]
    X, Y, Z = x[1], y[1], z[1]
    assert np.array_equal(weighted(X), weighted(Y))
    assert np.array_equal(weighted(Y), weighted(Z))
    assert np.array_equal(Y[5], Z[6]) and not np.array_equal(Y[5], Z[5])
    assert not np.array_equal(weighted(X, True), weighted(Y, True))
    # Each list is a 2-letter word over 0..3, so 11 encodes the
    # integer 5. Check the entire difference as well as one named pair.
    diff = np.flatnonzero(Y[4] & ~X[4])
    assert [divmod(int(i), 16) for i in diff] == [(5, 5), (10, 10)]
    j = 16*5+5
    assert not X[4, j] and Y[4, j]
    gap = weighted(Y, True)[1, j]-weighted(X, True)[1, j]
    assert tuple(gap) == power(4)
    print("Old 4, fresh (5,5):", int(X[4, j]), int(Y[4, j]),
          "joint gap with one old flag (1,p)", gap.tolist())
    # The published counts already determine every disjoint mix. Each
    # old quartet contributes exactly the observed two possible tables.
    groups = [X.reshape(64, 4, 256), Y.reshape(64, 4, 256)]
    law = weighted(X)
    answers = []
    for i in range(64):
        mix = np.concatenate((groups[1][:i+1], groups[0][i+1:])).reshape(256, 256)
        assert np.array_equal(weighted(mix), law)
        # Divide the absolute conditional sum by p^2 via 1/p^2 = 2+p.
        v, w = (int(t) for t in law.sum(axis=(0, 1)))
        aa = int(mix[::4].sum())
        recovered = 2*(2*v+w)+(v+w)-aa
        assert recovered == mix.sum() == 898-2*i
        answers.append(256*31+(recovered-256*4)//2)
    assert answers == list(range(7873, 7809, -1))
    print("One weighted table,", len(set(answers)), "distinct inferred future thresholds")


def tail(d):
    # At least 7/16 B in the remaining d old letters. Arithmetic is exact;
    # Decimal is used only to display a very small probability.
    t = (7*d+15)//16
    a, b = power(d+t)
    x = y = cardinal = 0
    multiplicity = comb(d, t)
    for k in range(t, d+1):
        x += multiplicity*a
        y += multiplicity*b
        cardinal += multiplicity
        a, b = b, a-b
        multiplicity = multiplicity*(d-k)//(k+1)
    assert sign((x, y)) == 1 and sign((1-x, -y)) == 1
    # (7/16 - p^2)^2 = (p - 9/16)^2 = (337 - 544 p)/256.
    u, v = 337*x-544*y, 337*y-544*x+544*y
    assert sign((64-d*u, -d*v)) >= 0
    q = F(cardinal, 2**d)
    assert 1-q <= F(64, d)
    with localcontext() as ctx:
        ctx.prec = 2*d+60
        prob = x+y*(Decimal(5).sqrt()-1)/2
        assert 0 < prob < 1
        print(d, "omitted fraction of quartets %.9g" % float(1-q),
              "golden probability", format(prob, ".9E"))


def field():
    markers = c.literal_retention()
    for n in (8, 16, 32, 64):
        # Two real mixed corrections at the same node and on its four
        # outgoing links. Together they touch all 74 independent types.
        raw = []
        for orientation in (-1, 1):
            z = np.zeros(74, dtype=int)
            z[:16] = orientation
            z[64:] = orientation
            w = {(0,)*4: z}
            for r in range(4):
                u = np.zeros(74, dtype=int)
                for sector in range(2):
                    first = 16+24*sector+6*r
                    u[first:first+6] = -orientation
                w[tuple(int(j == r) for j in range(4))] = u
            assert sum(np.count_nonzero(v) for v in w.values()) == 74
            raw.append(original(n, "stress", markers, w))
        spacing = 96*n**40
        assert spacing == single(n, 0)
        # Reduced integers: divide K by q D2 after subtracting K0.
        saving = n**3*sum(single(n, i) for i in range(-n//2, n//2))
        scale = 512*n**44
        assert F(saving, scale) > F(1, 7)
        for u, v in (tuple(raw), (saving, -saving)):
            # AA vs AB+BB, BA remains unchanged.
            for g in (1, 64, 2**30):
                copies = 4*g
                for c0 in (-spacing-1, -1, 0, spacing-1):
                    A, B = c0-g*(u+2*v), c0-g*(2*u+v)
                    assert A-B == g*(u-v)
                    m = abs(A//spacing-B//spacing)
                    target = F(abs(u-v), 2*scale)
                    assert abs(target-F(3*m, 8*copies*n**4)) < F(3, 8*copies*n**4)
        assert 2*saving >= spacing
        print(n, "74 inputs joint / spacing", *(round(float(F(t, spacing)), 9) for t in raw),
              "cube %.11f" % float(F(saving, scale)),
              "quartet m gap per changed volume %.11f" % float(F(saving, 2*spacing*n**4)))
    print("Cube limits %.12f %.12f" % (.75*log(9/7), 2*log(9/7)))


if __name__ == "__main__":
    classify()
    actual()
    for d in (6, 62, 254, 1022, 4094):
        tail(d)
    field()
    print("Full profiles and weighted reports differ. GR_closed=false.")
