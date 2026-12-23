"""Two binary questions on one precommitted pool of paid positions.

Count agreements by multiplying actual sign multiplicities. Check against
the independent expression via means, variances and inner products.
The window diagnostic at the end uses exact continuum correlations,
not a claim to have executed a clock of astronomical size.
"""
from fractions import Fraction as Q
from itertools import product
import json

from check_access import add, need, power, scale
from tail import address, block
from waves import prepared, mp


def reprint():
    # A genuine old answer has all ranks with a given address equal.
    cases = 0
    for a, b in ((1, 9), (5, 37), (9, 63), (15, 78), (22, 126), (33, 250)):
        m = a.bit_length()
        bits = b.bit_length()
        law = (0, 0)
        mean = (0, 0)
        for w in range(1 << bits):
            old = [(w >> address(a, r)) & 1 for r in range(a)]
            saved = {address(a, r): x for r, x in enumerate(old)}
            letters = [(w >> address(b, r)) & 1 for r in range(b)]
            new = [saved.get(address(b, r), 0) for r in range(b)]
            bad = sum(x != y for x, y in zip(letters, new))
            need(bad * (1 << m) <= b, "prefix reprint")
            wt = power(bits + bin(w).count("1"))
            law = add(law, wt)
            mean = add(mean, scale(bad, wt))
            cases += 1
        need(law == power(0) and mean == scale(b >> m, power(2)), "exact old mismatch")
        # One orientation suffices. Every blind position counts only once.
        for j in range(bits // 3 + 1):
            gap = block(b, 3*j) + block(b, 3*j+1)
            if 3*j >= m:
                need(gap <= (b >> m), "exchange behind finite reprint")
    return cases


def sides(b, x):
    need(abs(x) <= b, "integer envelope")
    return (b+x, b-x)


def yes(x, y):
    return x[0]*y[0]+x[1]*y[1]


def counted(rows, miss):
    # row contains two lists of signed counts (one per copy), in one unit.
    repeat = cross = pairs = norms = 0
    x2 = y2 = var = span = 0
    length = 0
    for base, left, right in rows:
        count = len(left)*len(right)
        # The total probability of a tuple before applying its envelope is
        # the same at every coordinate. base and copy counts are constant.
        need(length == 0 or shape == (base, len(left), len(right)), "balanced pool")
        shape = base, len(left), len(right)
        length += count
        mean_x, mean_y = Q(sum(left), len(left)), Q(sum(right), len(right))
        for x, y in product(left, right):
            b = max(base, abs(x), abs(y))
            u, v = sides(b, x), sides(b, y)
            repeat += yes(u, u) + yes(v, v)
            cross += 2*yes(u, v)
            pairs += 2*(2*b)**2
            norms += b*b
            x2 += x*x
            y2 += y*y
            var += (x-mean_x)**2+(y-mean_y)**2
            span += (mean_x-mean_y)**2
    unit = length*base**2
    old = (1+Q(repeat, pairs))/2
    new = (1-miss+Q(cross, pairs))/2
    m = Q(norms, unit)
    a, c = Q(x2, unit), Q(y2, unit)
    d = (var+span)/unit
    need(1 <= m <= 1+a+c and max(a, c) <= m, "same pool prepared before assignment")
    need(c <= 2*(a+d), "energy control")
    need(8*(old-new) == 4*miss+d/m, "operational mixed comparison")
    if old-new <= Q(1, 32):
        need(c <= 1+5*a, "one fixed old anchor")
    return (old, new, m, d, var/unit, span/unit)


def paid(kind, n, coarse=False):
    """Half-open old cells, sampling the base point or the positive edge."""
    read = prepared(kind, n)
    base = n**6

    def query(t, z):
        node = (2*t, 0, 0, 2*z)
        fields = read(node)
        slots = [*fields[:16], *fields[64:66]]
        for a, r in product(range(2), range(4)):
            mid = tuple(c+int(i == r) for i, c in enumerate(node))
            begin = 16+24*a+6*r
            slots.extend(x if coarse else n*x for x in read(mid)[begin:begin+6])
        need(len(slots) == 66, "all frame, scale and connection readings")
        return tuple(slots)
    return query, base


def compare(n, l, coarse=False):
    # Two different copies sampled independently at each of the resolutions.
    old = [paid(k, n, coarse)[0] for k in ("scalar", "vacuum")]
    late = [paid(k, l, coarse)[0] for k in ("mix", "vacuum", "scalar")]
    rows = []
    factor = (l//n)**6
    for t, z in product(range(-l//16, l//16), repeat=2):
        u = [q(t*n//l, z*n//l) for q in old]
        v = [q(t, z) for q in late]
        for i in range(66):
            rows.append((l**6, [factor*w[i] for w in u], [w[i] for w in v]))
    return list(map(float, counted(rows, Q(1, 4096))))


def checks():
    cases = 0
    for x, y, z in product(range(-4, 5), repeat=3):
        counted([(2, [x, -z], [z, y])], Q((x+z) % 13, 13))
        cases += 1
    # Redrawing the copy is essential. Redrawing it already on a repeat
    # would give agreement 1/2 in both settings for this coordinate.
    need(counted([(1, [-1, 1], [-1, 1])], Q(0))[3:] == (2, 2, 0),
         "identical means hide the entire variation")
    # An unbounded L2 contribution on a vanishing part of the volume.
    for k in range(2, 50):
        rows = [(1, [0], [k*k])] + [(1, [0], [0])]*(k-1)
        old, new, m, d, _, _ = counted(rows, Q(0))
        need(d == k**3 and m >= d and old-new > Q(1, 10), "rare spike cannot escape")
        clipped = counted([(1, [0], [min(1, y[0])]) for _, _, y in rows], Q(0))
        need(clipped[0]-clipped[1] == Q(1, 8*k), "clipping misses the spikes")
    # On the one-sided test an improvement can temporarily mask a loss.
    x, y, err = Q(1, 2), Q(1), Q(1, 8)
    need(3+x*x == 3-2*err+x*y and err > 0, "one early equality")
    return cases


def intervals():
    # In the scalar solution on a window 1/8 wide, these are the two
    # signed W_1^{10} differences. Their squares already exclude stability.
    c = mp.mpf(1)/4
    A2 = 2*c*c/3

    def g(b):
        return mp.sinc(b/16)**2

    def w(b):
        return g(b)/2+(g(b+2*c)+g(b-2*c))/4

    def delta(f, t):
        return 2*A2*(w(0)-w(f-t))

    values = {}
    for k in (4, 64, 4096, 1048576):
        f = mp.sqrt(k)
        same = delta(f, f+1/(mp.sqrt(k+1)+f))
        far = delta(f, 2*f)
        need(0 < same < 1/k, "near comparison loses the signal")
        if k > 1000:
            need(far > mp.mpf("0.075"), "nonzero remote disagreement")
        values[k] = [float(same), float(far)]
    for step in (lambda j: j+1, lambda j: j*(j+1), lambda j: 1 << (j.bit_length()+1)):
        b = [1]
        for _ in range(7):
            b.append(step(b[-1])+1)
        for i in range(len(b)-2):
            for k in {b[i], b[i+1]-1}:
                need(k <= step(k) < b[i+2], "at most one change over the horizon")
    return values


if __name__ == "__main__":
    mp.dps = 70
    signed, raw = compare(16, 64), compare(16, 64, True)
    need(signed[3] > raw[3]*60, "sensitivity to the charged connection scale")
    print(json.dumps({"printed": reprint(), "settings": checks(),
                      "signed": signed, "raw": raw,
                      "near_far": intervals()}))
