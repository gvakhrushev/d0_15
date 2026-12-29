#!/usr/bin/env python3
"""Independent exact replay of PROOF_RU.md, including a finite-precision reader.

No imports from the reference computation. A point is a pair modulo Z^2.
Only the checker knows the source block and the actual measurement error.
"""
from csv import DictReader
from dataclasses import dataclass
from functools import lru_cache, total_ordering
from itertools import combinations, product
from math import gcd, isqrt
from pathlib import Path


def check(ok, *context):
    if not ok:
        raise ArithmeticError(context)


@total_ordering
@dataclass(frozen=True)
class Q:
    """(a + b sqrt(5))/d in lowest terms. All decisions use integers."""
    a: int
    b: int = 0
    d: int = 1

    def __post_init__(self):
        if self.d <= 0:
            raise ValueError(self.d)
        g = gcd(gcd(self.a, self.b), self.d)
        if g != 1:
            for attr in ('a', 'b', 'd'):
                object.__setattr__(self, attr, getattr(self, attr) // g)

    def __neg__(self):
        return Q(-self.a, -self.b, self.d)

    def __add__(self, y):
        return Q(self.a*y.d + self.d*y.a, self.b*y.d + self.d*y.b, self.d*y.d)

    def __sub__(self, y):
        return self + (-y)

    def __mul__(self, y):
        return Q(self.a*y.a + 5*self.b*y.b, self.a*y.b + self.b*y.a, self.d*y.d)

    def __lt__(self, y):
        a, b = self.a*y.d - y.a*self.d, self.b*y.d - y.b*self.d
        if b == 0:
            return a < 0
        if b > 0:
            return a < 0 and a*a > 5*b*b
        return a <= 0 or a*a < 5*b*b

    def __abs__(self):
        return -self if self < ZERO else self

    def floor(self):
        t = isqrt(5*self.b*self.b)
        return (self.a + (t if self.b >= 0 else -t-1)) // self.d

    def frac(self):
        return self - Q(self.floor())


ZERO, ONE, HALF = Q(0), Q(1), Q(1, 0, 2)
R, PHI, INV_ROOT = Q(-1, 1, 2), Q(1, 1, 2), Q(0, 1, 5)
P = [ONE]
for _ in range(20):
    P.append(P[-1]*R)


def to_plane(p, q):
    return (p+q)*INV_ROOT, (PHI*p - R*q)*INV_ROOT


def inverse(x, y):
    return R*x + y, PHI*x - y


def wrap(x, y):
    return x.frac(), y.frac()


def close(a, b, eps):
    return all(min((x-y).frac(), (y-x).frac()) <= eps for x, y in zip(a, b))


def position(v):
    return sum((P[i] for i, bit in enumerate(v) if bit == '1'), ZERO)


def box(v):
    p = position(v)
    return p, p + P[len(v) - 1 + int(v[-1])], -P[2] if v[0] == '1' else -ONE, R


def tag(v, i):
    h = len(v)
    if h <= 3:
        return i
    if h == 4:
        return (0, 1, 2, 3, 4, 5, 4, 5)[i]
    group = int(v[:5] >= '00101') + int(v[:5] >= '10000')
    return 2*group + i % 2


@lru_cache(None)
def table(h):
    """Lexicographic generation without using the cut tree."""
    words = ['']
    for _ in range(h):
        words = [s+t for s in words for t in '01' if not (s+t).endswith('11')]
    return tuple((v, tag(v, i), box(v)) for i, v in enumerate(words))


def shifts():
    # delta < r^(h+1) implies |dp| < r^5, |dq| < r^4. Include both endpoints.
    # Hence |m|<2 and |n|<3, even allowing the larger enclosing box.
    check((PHI+PHI+P[5]+P[4])*INV_ROOT < Q(2), 'm bound')
    check(PHI+P[5]+R < Q(3), 'n bound')
    for m, n in product(range(-1, 2), range(-2, 3)):
        x, y = inverse(Q(m), Q(n))
        if abs(x) <= PHI+P[5] and abs(y) <= PHI+P[4]:
            check(abs(x) <= PHI and abs(y) <= PHI, 'additional noisy shift', m, n)
            yield m, n, x, y


SHIFTS = tuple(shifts())


def collisions(u, v):
    """Actual closed intersection, with a point on each of the two boxes."""
    a, b, c, d = u
    e, f, g, k = v
    for m, n, x, y in SHIFTS:
        p, q = max(a, e-x), max(c, g-y)
        if p <= b and p+x <= f and q <= d and q+y <= k:
            pt = wrap(*to_plane(p, q))
            check(pt == wrap(*to_plane(p+x, q+y)), 'false witness', u, v, m, n)
            yield m, n, pt


@lru_cache(None)
def expanded(h, colour, eps):
    """Outer boxes in the eigenbasis, indexed by public information only."""
    dx, dy = PHI*eps, PHI*PHI*eps
    return tuple((v, a-dx, b+dx, c-dy, d+dy)
                 for v, t, (a, b, c, d) in table(h) if t == colour)


def candidates(h, colour, point, eps):
    """All compatible outer boxes, without knowledge of the true lift."""
    x, y = wrap(*point)
    result = set()
    for m, n in product(range(-1, 2), repeat=2):
        p, q = inverse(x+Q(m), y+Q(n))
        for v, a, b, c, d in expanded(h, colour, eps):
            if a <= p <= b and c <= q <= d:
                result.add(v)
    return result


def decode(h, colour, point, eps):
    if not (1 <= h <= 10 and (eps == ZERO or h >= 5 and ZERO < eps and eps+eps < P[h+1])):
        raise ValueError((h, eps))
    possible = candidates(h, colour, point, eps)
    if len(possible) > 1:
        raise ArithmeticError(('ambiguous', h, colour, point, eps, possible))
    return possible.pop() if possible else None


def sample_readings(h):
    scale = 1
    if h >= 5:
        while not Q(2, 0, scale) < P[h+1]:
            scale *= 2
    eps = Q(1, 0, scale) if h >= 5 else ZERO
    size = 0
    for v, t, (a, b, c, d) in table(h):
        for p, q in list(product((a, b), (c, d))) + [((a+b)*HALF, (c+d)*HALF)]:
            exact = to_plane(p, q)
            check(inverse(*exact) == (p, q), 'inverse', h, v)
            check(decode(h, t, exact, ZERO) == v, 'exact decoder', h, v, exact)
            if eps == ZERO:
                continue
            for step in (0, 1):
                # Both dyadic roundings, including the two sides of the seam.
                y = wrap(*(Q((x*Q(scale)).floor()+step, 0, scale) for x in exact))
                check(close(y, exact, eps), 'bad test measurement', h, v)
                check(decode(h, t, y, eps) == v, 'finite precision', h, v, y)
                size += 1
    if h >= 5:
        check(decode(h, 0, (ONE-eps, ONE-eps), eps) == '0'*h, 'seam', h)
        check(decode(h, 0, (-eps, -eps), eps) == '0'*h, 'lift', h)
    return scale, size


def half_distance(h):
    # Rank 0 at its right endpoint, rank 2 at its left endpoint.
    v, t, (_, p, c, d) = table(h)[0]
    w, u, (p2, _, c2, d2) = table(h)[2]
    check(t == u and c <= ZERO <= d and c2 <= P[h+2] <= d2, 'endpoint boxes', h)
    x, y = to_plane(p, ZERO)
    x2, y2 = to_plane(p2, P[h+2])
    check(x2-x == y2-y == P[h+1] < HALF, 'distance', h)
    mid = wrap((x+x2)*HALF, (y+y2)*HALF)
    eps = P[h+1]*HALF
    check(close(mid, (x, y), eps) and close(mid, (x2, y2), eps), 'midpoint', h)
    check({v, w} <= candidates(h, t, mid, eps), 'missed ambiguity', h)


def criteria(edges):
    """Compare explicit tag assignments with the separately enumerated graph."""
    with Path(__file__).with_name('criteria.csv').open(encoding='utf-8', newline='') as stream:
        for row in DictReader(stream):
            t = row['case']
            check(len(t) == 8 and t.isdigit(), t)
            valid = all(t[i] != t[j] for i, j in edges)
            first = len(set(t[:6])) == 6
            last = t[6] not in t[:4]+t[5] and t[7] not in t[:5]+t[6]
            check([int(valid), int(first), int(last)] ==
                  [int(row[k]) for k in ('goal', 'first_six_distinct', 'last_two_avoid_conflicts')], t)


def check_all():
    check({(m, n) for m, n, _, _ in SHIFTS} ==
          {(0, 0), (0, 1), (0, -1), (-1, 0), (1, 0), (1, 1), (-1, -1)}, 'shifts')
    check(R*PHI == ONE and R+P[2] == ONE and position('00101')+P[5] == R, 'golden')
    # 1000... vs 010101... and the interior pair from the independent audit.
    check(position('1')*(ONE-P[2]) == position('01'), 'first bit')
    check(position('001')*(ONE-P[2]) == position('0001'), 'interior')
    check(-R < P[2] < R and P[2] < ONE, 'interior past at -2')
    print('h blocks edges equal_tag_pairs tags dyadic_scale noisy_reads')
    a, b = 1, 2
    for h in range(1, 11):
        rows = table(h)
        check(len(rows) == b, 'Fibonacci', h)
        a, b = b, a+b
        edges, same = {}, 0
        for i, j in combinations(range(len(rows)), 2):
            _, ti, u = rows[i]
            _, tj, v = rows[j]
            hit = next(collisions(u, v), None)
            if hit is not None:
                check(ti != tj, 'exact collision', h, i, j)
                edges[i, j] = hit
            if ti == tj:
                same += 1
                if h >= 5:
                    for m, n, x, y in SHIFTS:
                        gap_p = max(v[0] - u[1] - x, u[0] + x - v[1])
                        gap_q = max(v[2] - u[3] - y, u[2] + y - v[3])
                        check(gap_p >= P[h] or gap_q >= P[h-1], 'gap', h, i, j, m, n)
        check(all((i-1, i) in edges for i in range(1, len(rows))), 'adjacent', h)
        if h == 4:
            check(set(combinations(range(8), 2)) - edges.keys() == {(4, 6), (5, 7)}, 'h=4')
            check((0, 2) in edges, 'parity')
            criteria(edges)
            for i, j in combinations(range(6), 2):
                m, n, point = edges[i, j]
                merged = candidates(h, i, point, ZERO) | candidates(h, j, point, ZERO)
                check({rows[i][0], rows[j][0]} <= merged, 'colour merge', i, j, m, n)
            print('clique shifts (i,j,m,n) for j minus i:',
                  ' '.join(f'{i},{j},{m},{n}' for (i, j), (m, n, _) in edges.items() if j < 6))
        if h >= 5:
            half_distance(h)
        scale, size = sample_readings(h)
        print(h, len(rows), len(edges), same, len({row[1] for row in rows}), scale, size)
    print('OK | 7 shifts | h=4 missing (4,6),(5,7) | all 15 merges fail')
    print('OK | zero past and interior collisions | seam | midpoint tie for this tag h=5..10')


if __name__ == '__main__':
    check_all()
