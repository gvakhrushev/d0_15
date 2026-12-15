"""JY3–18. Exact Z[sqrt(p)] clocks and separate numerical motion controls.

These are represented coherent matrices. The integer tariffs are existence
examples, not a prescription for cost or for the degree of the physical graph.
"""
from itertools import product
from math import cos, sin, sqrt

from check_clock_ratio import clock_rows, paths, terminal
from check_cylinder_clock import ap, eye, join, plain
from check_single_sign_clock_gauge import add, mul, need, neg, one, p, power, total, zero


def ge(x, y):
    """In Q(p), sign of 2(x-y)=A+B sqrt(5) by integer arithmetic."""
    u, odd, v, tail = add(x, neg(y))
    need(odd == tail == 0, "real quadratic subfield")
    a, b = 2*u-v, v
    if a >= 0:
        return b >= 0 or a*a >= 5*b*b
    return b > 0 and 5*b*b >= a*a


def gauges(length):
    """Two-colour all input/output occurrences with k' as edge difference."""
    adjacent = {}
    for (i, j), k in length.items():
        adjacent.setdefault(i, []).append((~j, k % 2))
        adjacent.setdefault(~j, []).append((i, k % 2))
    d = {}
    for root in adjacent:
        if root in d:
            continue
        d[root] = 0
        stack = [root]
        while stack:
            i = stack.pop()
            for j, parity in adjacent[i]:
                target = d[i] ^ parity
                if j not in d:
                    stack.append(j)
                    d[j] = target
                need(d[j] == target, "compatible integer tariffs")
    return d


def clocks():
    rows, _, stages = clock_rows()
    start = [stages.index(t) for t in range(9)] + [len(rows)]
    table = paths(start)
    need(len(rows) == 132 and len(table) == 400, "whole clock")
    # Three work bits on the fixture in order 4,8,16. The test labels
    # concern the last two only. The intervening gates are kept.
    seen = set()
    for mask in range(128):
        def length_of(steps):
            k = 0
            for (kind, birth, x), r, c in steps:
                if kind == "analysis":
                    level = {0: 0, 4: 1, 6: 3}[birth]
                    flipped = (mask >> (level+x//4)) & 1
                else:
                    flipped = 0
                k += 1 + (r ^ c ^ flipped)
            return k

        length = {ij: length_of(steps) for ij, (steps, _) in table.items()}
        d = gauges(length)
        columns = [{} for _ in rows]
        for (i, j), k in length.items():
            gain2 = d[j] ^ d[~j]
            cost2 = 4+k+d[i]+d[j]+gain2
            need(cost2 % 2 == 0 and cost2 > 0, "integer work")
            raw = ap(cost2-gain2)
            entry = mul(raw, ap(-d[i]-d[j]-4))
            need(entry == ap(k), "one normalization at both ends")
            columns[j][i] = entry if table[i, j][1] > 0 else neg(entry)
        v = plain(columns, len(rows))
        need(join(v.adj(), v) == eye(len(rows)), "all columns orthonormal")
        if mask == 0:
            original = columns[:start[8]]
        need(columns[:start[8]] == original, "unchanged open operators")

        for spin in range(4):
            masses = [zero]*3
            for word in range(8):
                idx = start[8]+terminal(4*word+spin)
                z = columns[idx][spin]
                j = 0 if not word & 2 else 1+int(bool(word & 4))
                masses[j] = add(masses[j], mul(z, z))
            m, n, invalid = masses
            need(total(masses) == one and ge(m, power(p, 2)) and ge(power(p, 2), n)
                 and ge(n, power(p, 4)) and ge(invalid, power(p, 4)), "JY5")
            seen.add((m, n))
    need((p, power(p, 3)) in seen and (power(p, 2), power(p, 2)) in seen,
         "both signs at the positive alignment")
    return len(seen)


def adjoint_parity():
    """Actual common fractional part condition on three consecutive births.

    Solve the mod-2 equations from the direct births with d_root=C=0.
    For general C subtract C/2 at all vertices first; the root can then
    be shifted to 0 by the common mod-2 ambiguity of 1.
    """
    accepted = []
    for bits in product((0, 1), repeat=7):
        def flip(prefix):
            return bits[2**len(prefix)-1+int(prefix or "0", 2)]

        ok = True
        for word in map("".join, product("01", repeat=3)):
            mean = [1+(int(b) ^ flip(word[:i])) for i, b in enumerate(word)]
            degree = sum(mean) % 2  # terminal input from root row
            for i in range(len(word)):
                for child in (0, 1):
                    out = sum(1+int(x) for x in word[:i])+1+child
                    k = sum(mean[i+1:])+(3-mean[i])+(2-child)
                    ok &= (out+k+degree) % 2 == 0
        if ok:
            accepted.append(bits)
    need(len(accepted) == 16 and all(b[:3] == (0, 0, 0) for b in accepted),
         "all but last level forced, last level genuinely free")


def raw_boundary():
    """The last split may mix equally. Its normalization is then not integral."""
    for n in range(0, 15):
        # Norm of 1+p^n via p'=-1-p. Negative powers only change a unit.
        conj = neg(add(one, p))
        norm = mul(add(one, power(p, n)), add(one, power(conj, n)))
        need((norm == one or norm == neg(one)) == (n == 1), "unit JY14d")
    p0 = (sqrt(5)-1)/2
    # Head exchanged, tail with lambda=0, optionally followed by a new birth.
    # Compute incidence exponents from independent probabilities.
    from math import log

    def feasible(choice):
        def congruent(x):
            return abs(x-2*round(x/2)) < 1e-12

        for w in product((0, 1), repeat=len(choice)):
            k = [-log((1 if not b else p0**l)/(1+p0**l))/log(1/p0)
                 for l, b in zip(choice, w)]
            # Set d^+ by the row contrast, then test every direct parent.
            parent = 0
            for i, b in enumerate(w):
                for child in (0, 1):
                    out = sum(k[:i])+choice[i]+child
                    detail = sum(k[i+1:])+k[i]+(1-2*b)*choice[i]+2-child
                    need(congruent(out+detail-sum(k)), "row contrasts JY14c")
                if not congruent(parent+sum(k[:i])+choice[i]+b+1+b):
                    return False
                parent = sum(k[:i])+choice[i]+b
        return True

    need(feasible((-1, 0)), "last split can be flat")
    need(not feasible((-1, 0, 1)), "one more real birth rules it out")
    need(feasible((1, -1, 0)), "last two still flexible")
    need(feasible((1, 1, 3)), "last ratio need not be golden")
    need(abs((p0/2)/(p0*p0+p0/2)-1/sqrt(5)) < 1e-14, "reversed threshold")


def extension():
    """One old bit archived, one fresh bit. Independence is a true condition."""
    for flips in product((0, 1), repeat=2):
        law = [[power(p, 1+x+1+(y ^ flips[x])) for y in range(2)] for x in range(2)]
        old = list(map(total, law))
        new = list(map(total, zip(*law)))
        need(old == [p, power(p, 2)], "old marginal alone")
        independent = all(law[x][y] == mul(old[x], new[y])
                          for x, y in product((0, 1), repeat=2))
        need(independent == (new[0] in old) == (flips[0] == flips[1]),
             "JY12a and arbitrary prefix-dependent last bit")


def controls():
    p0 = (sqrt(5)-1)/2
    eta = 1-p0**4
    for q in (0.39, 0.4, 0.45, 0.49):
        for m, n in ((sqrt(p0), p0**1.5), (p0, p0)):
            for s in (-1, 1):
                u, v = m*sqrt(1-q), n*sqrt(q)
                f = u+s*v
                slope = n*n-m*m+s*m*n*(1-2*q)/sqrt(q*(1-q))
                need(abs(slope-f*(-m/sqrt(1-q)+s*n/sqrt(q))) < 1e-14,
                     "JY7 product derivative")
                if s == -1:
                    need(-slope >= 2*p0**3*(1-2*q), "uniform saddle bound")
                else:
                    need((slope < 0) == (m > n), "minimum really changes sign")
                for w in (0.001, 0.2, 0.9):
                    phase = complex(cos(w), sin(w))
                    c = u*phase+s*v*phase.conjugate()**2
                    rho, sigma = abs(1-phase), abs(1-phase**2)
                    e = u*rho**2 + v*sigma**2
                    d = u*rho + v*sigma
                    need(abs(abs(c)**2-f*f) <= abs(f)*e+d*d+1e-14,
                         "JY9 on complex perturbations")
        m, n = sqrt(eta*(1-q)), sqrt(eta*q)
        f = m*sqrt(1-q)+n*sqrt(q)
        fixed = -m/sqrt(1-q)+n/sqrt(q)
        moving = sqrt(1-q)*(-eta/(2*m))+sqrt(q)*eta/(2*n)
        need(abs(f*f-eta) < 1e-14 and abs(fixed+2*moving) < 1e-14, "JY17–18")
        # A constant angular offset has nonzero frozen derivative,
        # cancelled by the derivative of the actual sector masses.
        t = 0.13
        m2, n2 = m*cos(t)-n*sin(t), m*sin(t)+n*cos(t)
        fixed2 = -m2/sqrt(1-q)+n2/sqrt(q)
        moving2 = (-sqrt(1-q)*n2+sqrt(q)*m2)/(2*sqrt(q*(1-q)))
        need(abs(fixed2) > 0.1 and abs(fixed2+2*moving2) < 1e-14, "JY16")
    # Positive axis depending on the complete rotation. This particular
    # example contracts; the existence proof does not require contraction.
    for s in (-1, 1):
        theta = 0.4
        for _ in range(50):
            theta = 0.7+s*0.2*cos(theta)
        target = 0.7+s*0.2*cos(theta)
        need(0 < theta < 1.57 and abs(theta-target) < 1e-14, "JY15")
        for x in (theta, 0.0):
            c, t = cos(x), sin(x)
            need(abs(1-t*t/(1+c)-c) < 1e-14, "rotation including pole")


if __name__ == "__main__":
    profiles = clocks()
    adjoint_parity()
    raw_boundary()
    extension()
    controls()
    print("128 clocks, 132 addresses, 400 prices each,", profiles, "mass pairs")
    print("16/128 adjoint-compatible orientations for consecutive births; JY7–18 controls")
