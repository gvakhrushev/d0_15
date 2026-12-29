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

def power(n):
    """Exact r^n without a horizon-dependent power table."""
    result, a = ONE, R
    while n > 0:
        if n % 2:
            result = result*a
        a = a*a
        n //= 2
    return result


# Small fixed powers used only in the independent finite checks.
P = tuple(power(i) for i in range(13))


def to_plane(p, q):
    return (p+q)*INV_ROOT, (PHI*p - R*q)*INV_ROOT


def inverse(x, y):
    return R*x + y, PHI*x - y


def wrap(x, y):
    return x.frac(), y.frac()


def close(a, b, eps):
    return all(min((x-y).frac(), (y-x).frac()) <= eps for x, y in zip(a, b))


def position(v):
    result = ZERO
    for bit in reversed(v):
        result = result*R + (ONE if bit == '1' else ZERO)
    return result


def box(v):
    p = position(v)
    return p, p + power(len(v) - 1 + int(v[-1])), -P[2] if v[0] == '1' else -ONE, R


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


def enumerate_boxes(h, colour, point, eps):
    """All compatible outer boxes, without knowledge of the true lift."""
    x, y = wrap(*point)
    result = set()
    for m, n in product(range(-1, 2), repeat=2):
        p, q = inverse(x+Q(m), y+Q(n))
        for v, a, b, c, d in expanded(h, colour, eps):
            if a <= p <= b and c <= q <= d:
                result.add(v)
    return result


def skip_counts(h):
    """Weights for the 0-subtrees in a lexicographic walk. Two live integers."""
    a, b = 1, 1
    for _ in range(h):
        a, b = b, a+b
    for _ in range(h):
        yield a
        a, b = b-a, a


def encode(v):
    """The sender sees just the finite block."""
    if not v or '11' in v or set(v) - set('01'):
        raise ValueError(v)
    rank = sum(skip for bit, skip in zip(v, skip_counts(len(v))) if bit == '1')
    return tag(v, rank)


def candidates(h, colour, point, eps, check_size=False):
    """Walk only surviving prefixes, without access to the source or its lift."""
    x, y = wrap(*point)
    dx, dy = PHI*eps, PHI*PHI*eps
    result = set()
    for m, n in product(range(-1, 2), repeat=2):
        p, q = inverse(x+Q(m), y+Q(n))
        if not (-dx <= p <= PHI+dx and -ONE-dy <= q <= R+dy):
            continue
        left, right = p-dx, p+dx
        active, place = [('', 0, ZERO)], ONE
        for skip in skip_counts(h):
            following = []
            next_place = place*R
            for v, i, a in active:
                if left <= a+place and a <= right:
                    following.append((v+'0', i, a))
                if v.endswith('1') or (not v and q < -R*R-dy):
                    continue
                start = a+place
                if left <= start+next_place and start <= right:
                    following.append((v+'1', i+skip, start))
            if check_size:
                check(len(following) <= 2, 'prefix bound', h, p, q)
            if not following:
                active = []
                break
            active, place = following, next_place
        result.update(v for v, i, _ in active if tag(v, i) == colour)
    return result


def decode(h, colour, point, eps):
    """Public interface. None is allowed on impossible input."""
    if not (h >= 1 and (eps == ZERO or h >= 5 and ZERO < eps and eps+eps < power(h+1))):
        raise ValueError((h, eps))
    possible = candidates(h, colour, point, eps, check_size=True)
    if len(possible) > 1:
        raise ArithmeticError(('ambiguous', h, colour, point, eps, possible))
    return possible.pop() if possible else None


def unpack(v):
    """Return the shortest raw cut, including a possible final B."""
    i, word = 0, []
    while i < len(v):
        word.append('A' if v[i] == '0' else 'B')
        i += 1 if v[i] == '0' else 2
    return ''.join(word)


def answer(h, colour, point, eps, commands):
    """One action type. Any length past exhaustion returns None."""
    if commands < 0:
        raise ValueError(commands)
    v = decode(h, colour, point, eps)
    if v is None:
        return None
    word = unpack(v)
    return word[commands] if commands < len(word) else None


def checked_read(v, colour, point, eps):
    h = len(v)
    result = decode(h, colour, point, eps)
    check(result == v, 'reading', h, colour, point, eps)
    check(enumerate_boxes(h, colour, point, eps) == {result}, 'full enumeration', h, point)


def long_read():
    """Beyond the census: avoid a table with F_130 entries."""
    v = '0010'*32
    h, t = len(v), encode(v)
    p = position(v)
    scale = 1 << 100
    eps = Q(1, 0, scale)
    point = wrap(*(Q((x*Q(scale)).floor(), 0, scale) for x in to_plane(p, ZERO)))
    check(decode(h, t, point, eps) == v, 'long read')
    for command, expected in ((0, 'A'), (2, 'B'), (95, 'B'), (96, None), (1000, None)):
        check(answer(h, t, point, eps, command) == expected, 'raw answer', command)
    print('h=128 | 2^-100 rounding | <=2 active prefixes per lift | AAB x 32 then stop')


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
            checked_read(v, t, exact, ZERO)
            if eps == ZERO:
                continue
            for steps in product((0, 1), repeat=2):
                # Independent directions for the two axes, including seam crossings.
                y = wrap(*(Q((x*Q(scale)).floor()+s, 0, scale) for x, s in zip(exact, steps)))
                check(close(y, exact, eps), 'bad test measurement', h, v)
                checked_read(v, t, y, eps)
                size += 1
    if h >= 5:
        check(size == 20*len(table(h)), 'dyadic coverage', h)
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
        check(all(t == encode(v) for v, t, _ in rows), 'sender rank', h)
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
    long_read()
    print('OK | 7 shifts | h=4 missing (4,6),(5,7) | all 15 merges fail')
    print('OK | zero past and interior collisions | seam | midpoint tie for this tag h=5..10')


if __name__ == '__main__':
    check_all()
