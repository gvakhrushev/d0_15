"""Exact cells from the shared PDG grid and the geometry of the uncertainty set."""

from fractions import Fraction as F

from flint import arb

from passport import IDS, require


def real(x):
    q = F(x)
    return arb(q.numerator) / q.denominator


def bounds(x, digits=10):
    """Outward decimal endpoints, checked when exported. Never used as proof inputs."""
    d = 10**digits
    a = int((x*d).lower().floor().unique_fmpz())-1
    b = int((x*d).upper().ceil().unique_fmpz())+1
    require(real(F(a, d)) < x < real(F(b, d)), "outward endpoints")

    def show(n):
        m = abs(n)
        return ("-" if n < 0 else "") + f"{m//d}.{m%d:0{digits}d}"
    return [show(a), show(b)]


class Cells:
    def __init__(self, grid, owner, table):
        self.grid = grid
        self.table = table
        _, groups = grid.grids()
        self.keys = list(groups)
        self.codes = list(groups.values())
        stream = {(n, k, c): cost for n, k, c, value, cost in owner.BASIS}
        require(len(stream) == len(owner.BASIS) == 11979 and len(groups) == 9900
                and stream == {code: grid.priority(code)[0] for codes in self.codes for code in codes},
                "owner grid and complexity")
        self.cuts = [a*b for a, b in zip(self.keys, self.keys[1:])]
        require(all(a < b for a, b in zip(self.cuts, self.cuts[1:])), "ordered cuts")
        self.active = {pid: range(self.indices(m-e)[0], self.indices(m+e)[-1]+1)
                       for pid, (m, e) in table.items()}
        require(sum(map(len, self.active.values())) == 73, "occupied intervals")

    def indices(self, mass):
        """All minimizers, by comparing m^2 with products of adjacent grid masses."""
        q = F(mass)
        t = self.grid.Point((self.grid.SCALE*q.numerator)**2)
        den2 = q.denominator**2
        require(q > 0 and self.cuts[0]*den2 < t < self.cuts[-1]*den2, "exterior cell")
        a, b = 0, len(self.cuts)-1
        while a < b:
            i = (a+b)//2
            if self.cuts[i]*den2 < t:
                a = i+1
            else:
                b = i
        return [a, a+1] if self.cuts[a]*den2 == t else [a]

    def choose(self, indices):
        return min((code for i in indices for code in self.codes[i]), key=self.grid.priority)

    def cut(self, i):
        product = self.cuts[i]
        return (arb(product.a) + arb(product.b)*(1+arb(5).sqrt())/2).sqrt()/self.grid.SCALE

    def special(self, pid, power):
        matches = [i for i in self.active[pid] if any(abs(n) == power for n, k, c in self.codes[i])]
        require(len(matches) == 1 and len(self.codes[matches[0]]) == 1, "isolated switch")
        return matches[0]


def switches(cells):
    b = cells.special(5, 16)
    left, right = cells.special(1, 11), cells.special(1, 9)
    require(left == cells.active[1].start and right == cells.active[1].stop-1, "d end cells")
    grid = cells.grid
    indices = (b-1, b, left, right-1)
    # Coefficients in Z[phi] of the unscaled squared switch masses.
    products = [(6684672, 6684672), (5111808, 7667712), (-1920, 1200), (5304, -3264)]
    ties = []
    for i, (u, v), winner in zip(indices, products, [0, 0, 7, 7]):
        require(cells.cuts[i] == grid.Point(u, v)*grid.SCALE**2, "exact cut")
        tied = cells.choose([i, i+1])
        require(abs(tied[0]) == winner, "boundary key")
        ties.append(dict(left=cells.codes[i], right=cells.codes[i+1], winner=tied))
    b_min, b_max, d_min, d_max = map(cells.cut, indices)
    mb, eb = map(real, cells.table[5])
    md, ed = map(real, cells.table[1])
    a, h, t, w = (b_min-mb)/eb, (b_max-mb)/eb, (md-d_min)/ed, (d_max-md)/ed
    require(0 < a < real(F(1, 7)) < h < t < real(F(5, 7)) < w < 1, "switch ordering")
    return (a, h, t, w), dict(masses=[bounds(x, 17) for x in (b_min, b_max, d_min, d_max)],
                              standardized=[bounds(x, 16) for x in (a, h, t, w)], ties=ties)


def rho_interval(x, y):
    length = ((1-x*x)*(1-y*y)).sqrt()
    return x*y-length, x*y+length


def sensitivity(edges):
    a, h, t, w = edges
    # Negative d shift: lower endpoint at the largest b, upper at the smallest.
    left = rho_interval(h, -t)[0]
    right = rho_interval(a, -t)[1]
    # Positive d shift gives a strictly smaller reachable correlation interval.
    inner = (rho_interval(a, w)[0], rho_interval(h, w)[1])
    require(-1 < left < inner[0] < 0 < inner[1] < right < 1, "nested correlation bands")
    x, y = real(F(1, 7)), real(F(-5, 7))
    require(x*x+y*y < 1 and a < x < h and y < -t, "ellipsoid witness")
    l2 = (a*a+t*t).sqrt()
    require(t < l2 < a+t < w, "minimum distances")
    return dict(linf=bounds(t, 16), l2=bounds(l2, 16), l1=bounds(a+t, 16),
                unit_ellipsoid=[bounds(s, 16) for s in (left, right)],
                mixed_necessary=[bounds(s, 16) for s in inner],
                pair_projection=[bounds(s, 16) for s in rho_interval(x, y)])


def multiplicities(cells):
    repeated = {}
    for pid in IDS[1:]:
        rows = [cells.codes[i] for i in cells.active[pid] if len(cells.codes[i]) > 1]
        if rows:
            repeated[pid] = rows
    require({pid: len(groups) for pid, groups in repeated.items()} == {1: 2, 2: 3, 3: 1},
            "repeated representations")
    for mass in ("4.667", "4.670"):
        require(cells.choose(cells.indices(F(mass))) == (4, -4, 2), "same exact repeated value")
    return repeated
