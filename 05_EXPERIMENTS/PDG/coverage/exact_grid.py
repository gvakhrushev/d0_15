"""Exact positive grid in Z[φ] after multiplication by 2^16. No floating comparisons."""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from decimal import Decimal
from functools import total_ordering
from itertools import product

KAPPAS = (1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144)
SCALE = 2**16
EXPONENTS = range(-16, 17)


def require(test, message):
    if not test:
        raise ValueError(message)


@total_ordering
@dataclass(frozen=True)
class Point:
    """a + b φ, with φ² = 1 + φ."""
    a: int
    b: int = 0

    def __mul__(self, other):
        if isinstance(other, int):
            return Point(self.a*other, self.b*other)
        return Point(self.a*other.a + self.b*other.b,
                     self.a*other.b + self.b*(other.a + other.b))

    def __lt__(self, other):
        # Twice the difference is u + v sqrt(5). Square only opposite signs.
        v = self.b - other.b
        u = 2*(self.a - other.a) + v
        if v == 0:
            return u < 0
        if v > 0:
            return u < 0 and u*u > 5*v*v
        return u <= 0 or u*u < 5*v*v

    def decimal(self):
        """Only for displaying the unscaled mass or generating a float probe."""
        return (Decimal(self.a) + self.b*(1 + Decimal(5).sqrt())/2) / SCALE


LO = Point(SCALE//2)
HI = Point(200000*SCALE)
PHI = Point(0, 1)


def point(code):
    n, k, c = code
    require(n in EXPONENTS and k in EXPONENTS and c in KAPPAS, "outside passport")
    # φ^(-1) = φ - 1. The minimum n fixes a common integer rescaling.
    t = Point(c * (1 << (n + 16)))
    factor = PHI if k >= 0 else Point(-1, 1)
    for _ in range(abs(k)):
        t = t * factor
    return t


def priority(code):
    """Remaining lexicographic key after exact logarithmic distance."""
    n, k, c = code
    return abs(n)+abs(k)+KAPPAS.index(c)+1, abs(n), abs(k), c, n, k


def groups(codes):
    by_value = {}
    for code in codes:
        t = point(code)
        require(t > Point(0), "nonpositive point")
        by_value.setdefault(t, []).append(code)
    return {t: sorted(by_value[t], key=priority) for t in sorted(by_value)}


def grids():
    box = set(product(EXPONENTS, range(3, 16), (1,)))
    full = set(product(EXPONENTS, EXPONENTS, KAPPAS))
    require(len(box) == 429 and len(full) == 11979 and box.issubset(full), "search mismatch")
    return groups(box), groups(full)


def closest(points, x):
    """One or both exact log minimizers, without logarithms."""
    require(x > Point(0) and points, "a positive target and nonempty grid are required")
    j = bisect_left(points, x)
    if j == 0:
        return (points[0],)
    if j == len(points):
        return (points[-1],)
    left, right = points[j-1], points[j]
    compare, border = x*x, left*right
    if compare == border:
        return left, right
    return (left,) if compare < border else (right,)


@dataclass(frozen=True)
class Ratio:
    """Squared multiplicative loss. Both arguments are strictly positive."""
    num: Point
    den: Point

    def compare(self, other):
        u, v = self.num * other.den, other.num * self.den
        return int(u > v) - int(u < v)

    def below(self, a, b):
        return self.num * (b*b) < self.den * (a*a)

    def bracket(self, digits=13):
        """Outward integer bounds on the square root, with denominator 10^digits."""
        d = 10**digits
        lo, hi = d, 2*d
        while not self.below(hi, d):
            hi *= 2
        while hi - lo > 1:
            middle = (lo + hi)//2
            if self.below(middle, d):
                hi = middle
            else:
                lo = middle
        return lo, hi, d


def boundaries(points):
    low, high = LO*LO, HI*HI
    for a, b in zip(points, points[1:]):
        require(Point(0) < a < b, "not a strictly ordered positive grid")
        if low <= a*b <= high:
            yield a, b


def envelope(grid, upper=(103, 100)):
    """Worst squared multiplicative loss at endpoints and all active log ties."""
    points = sorted(grid)
    require(points and points[0] > Point(0), "empty or nonpositive grid")
    worst = Ratio(Point(1), Point(1))
    for endpoint in (LO, HI):
        for candidate in closest(points, endpoint):
            small, large = sorted((candidate, endpoint))
            r = Ratio(large*large, small*small)
            if r.compare(worst) > 0:
                worst = r
    winners = []
    active = 0
    for a, b in boundaries(points):
        active += 1
        r = Ratio(b, a)
        change = r.compare(worst)
        if change > 0:
            worst, winners = r, []
        if change >= 0:
            winners.append((a, b))
    require(worst.below(*upper), f"coverage failed for factor {upper}")
    upper_ties = sum(priority(grid[b][0]) < priority(grid[a][0]) for a, b in winners)
    summary = dict(formulas=sum(map(len, grid.values())), distinct=len(points),
                   inside=sum(LO <= t <= HI for t in points), boundaries=active,
                   worst_ties=len(winners), upper_chosen=upper_ties, bracket=worst.bracket())
    return worst, summary


def minimum_deletions(grid, percentage, witness_mev):
    """Fewest distinct points / individual codes needed to lose the strict bound.

    A log-nearest failure requires an empty open interval (m/c, c*m).
    Its occupancy can decrease only when a point exits at the lower end.
    At simultaneous events both endpoints are excluded. Evaluate that exact
    mass as well as the endpoints of the allowed range.
    """
    p = 100 + percentage
    points = sorted(grid)
    prefix = [0]
    for t in points:
        prefix.append(prefix[-1] + len(grid[t]))
    # X = 100 * m in the same scaled coordinates as each point t.
    exits = [t*p for t in points]
    scaled = [t*10000 for t in points]

    def interval(x):
        return bisect_right(exits, x), bisect_left(scaled, x*p)

    events = [LO*100, HI*100] + [x for x in exits if LO*100 <= x <= HI*100]
    counts = [interval(x) for x in events]
    min_points = min(j - i for i, j in counts)
    min_codes = min(prefix[j] - prefix[i] for i, j in counts)

    mass = Point(witness_mev*SCALE)
    require(LO <= mass <= HI, "witness outside domain")
    i, j = interval(mass*100)
    require(0 < i < j < len(points) and j-i == min_points and prefix[j]-prefix[i] == min_codes,
            "deletions do not attain both lower bounds")
    a, b = points[i-1], points[j]
    # Stronger than needed: even an unrestricted choice among the survivors fails.
    require(a*100 < mass*(100-percentage) and b*100 > mass*p, "a surviving point can pass")
    return dict(nodes=min_points, codes=min_codes, witness_mev=witness_mev,
                left=grid[a][0], right=grid[b][0], removed=points[i:j])
