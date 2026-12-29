"""Outward enclosures for every admissible lifted coordinate and fitted shell."""

from fractions import Fraction
from itertools import product

from flint import arb

from cells import bounds, real
from passport import GROUPS, IDS, require


class Atlas:
    def __init__(self, cells):
        self.cells = cells
        self.phi = (1+arb(5).sqrt())/2
        self.delta = self.phi-real("1.5")
        scale = arb(2)**23 * (2*arb.pi())**3 * self.phi**(arb(233)/4)
        self.offset = (scale/real("0.51099895")).log_base(10)/self.delta
        self.mass = {}
        for pid, (m, e) in cells.table.items():
            self.mass[pid] = real(m-e).union(real(m+e))
        ref = self.height(self.mass[3])
        self.reference = ref-13*int(float(ref.mid())//13)
        require(0 < self.reference < real("6.5"), "reference and gamma lift")
        self.turns = {}
        for pid, interval in self.mass.items():
            h = self.height(interval)
            # A float proposes a single turn. The ball certifies that choice on the whole box.
            turn = round(float((h-self.reference).mid())/13)
            require(abs(h-13*turn-self.reference) < real("6.5"), "ambiguous lift")
            self.turns[pid] = turn

    def height(self, mass):
        return self.offset + mass.log_base(10)/self.delta

    def y(self, pid, mass):
        result = self.height(mass)-13*self.turns[pid]
        require(abs(result-self.reference) < real("6.5"), "out of branch")
        return result

    def node(self, pid, mass):
        if pid == 0:
            return (0, arb(0))
        m, e = self.cells.table[pid]
        require(m-e <= mass <= m+e, "point outside PDG box")
        code = self.cells.choose(self.cells.indices(mass))
        return (abs(code[0]), self.y(pid, real(mass)))

    def points(self, changes):
        masses = {pid: Fraction(changes.get(pid, m)) for pid, (m, e) in self.cells.table.items()}
        return {i: self.node(pid, masses.get(pid)) for i, pid in enumerate(IDS, 1)}

    def boxes(self):
        out = {1: {0: arb(0)}}
        for i, pid in enumerate(IDS[1:], 2):
            heights = {}
            for j in self.cells.active[pid]:
                region = self.cells.cut(j-1).union(self.cells.cut(j))
                y = self.y(pid, region.intersection(self.mass[pid]))
                # Keep all repeated representations, even those not selected in exact arithmetic.
                for n, k, c in self.cells.codes[j]:
                    x = abs(n)
                    heights[x] = heights[x].union(y) if x in heights else y
            out[i] = heights
        return out


def circle(data):
    """Regress squared norms on (2x, 2y, 1) after projecting out 1 and x."""
    n = len(data)
    mx = arb(sum(x for x, y in data))/n
    my = (sum(y for x, y in data)/n).mid()
    x = [u-mx for u, v in data]
    y = [v-my for u, v in data]
    xx = sum(t*t for t in x)
    require(xx > 0, "constant abscissa")
    slope = sum(t*s for t, s in zip(x, y))/xx
    w = [sum((int(i == j)-arb(1)/n-x[i]*x[j]/xx)*y[j] for j in range(n)) for i in range(n)]
    ww = sum(t*t for t in w)
    gram = 16*n*xx*ww
    if not gram > 0:
        return None
    squares = [t*t+s*s for t, s in zip(x, y)]
    cy = sum(t*s for t, s in zip(w, squares))/(2*ww)
    cx = sum(t*s for t, s in zip(x, squares))/(2*xx) - slope*cy
    radius2 = (sum(squares)-2*cy*sum(y))/n + cx*cx + cy*cy
    if not radius2 > 0:
        return None
    return radius2.sqrt(), gram


def hull(intervals):
    return min(r.lower() for r in intervals).union(max(r.upper() for r in intervals))


def split(data, depth):
    if not depth:
        yield data
        return
    i = max(range(len(data)), key=lambda j: float(data[j][1].rad()))
    x, y = data[i]
    for end in (y.lower(), y.upper()):
        half = end.union(y.mid())
        require(half.contains(end) and half.contains(y.mid()), "subdivision")
        yield from split(data[:i] + ((x, half),) + data[i+1:], depth-1)


def enclose(data, depth):
    rs, gs = [], []
    for batch in split(tuple(data), depth):
        fit = circle(batch)
        require(fit is not None, "cannot certify radius and rank")
        radius, det = fit
        rs.append(radius)
        gs.append(det.lower())
    return hull(rs), min(gs)


def shell(boxes, name, depth):
    return {tuple(x for x, y in data): enclose(data, depth)
            for data in product(*(boxes[i].items() for i in GROUPS[name]))}


def inside(ratio):
    return real("0.5") < ratio < real("1.5")


def single_changes(atlas, boxes):
    nominal = atlas.points({})
    report = {}
    for i, pid in enumerate(IDS[1:], 2):
        grid = {k: {x: y} for k, (x, y) in nominal.items()}
        grid[i] = boxes[i]
        a, b, c = [hull([r for r, gram in shell(grid, group, 3).values()]) for group in GROUPS]
        u, v = a/(atlas.phi**2*b), c/(atlas.phi**4*b)
        require(inside(u) and inside(v), "one-mass decision")
        report[pid] = dict(u=bounds(u, 5), v=bounds(v, 5))
    return report


def mixed_cell(atlas, boxes):
    # Hold all other masses nominal. Certify the whole two-dimensional cell.
    fixed = atlas.points({})
    b = circle([fixed[i] for i in GROUPS["B"]])[0]
    base = ((16, boxes[2][16]), (9, boxes[3][9]))
    c, _ = enclose(base+(fixed[12], fixed[13]), 5)
    v = c/(b*atlas.phi**4)
    require(real("0.4965") < v < real("0.4991"), "mixed cell with two varying masses")
    # Keep b=4184 and vary d across the high endpoint cell. The shifted t,H reverse the result.
    extra = atlas.points({5: 4184, 6: 172850, 25: 125300})
    c_shift, _ = enclose((extra[2], base[1], extra[12], extra[13]), 5)
    shifted = c_shift/(b*atlas.phi**4)
    require(real("0.5007") < shifted < real("0.5010"), "mixed cell with t,H shifted")
    return dict(two_varying=bounds(v, 7), shifted_at_4184=bounds(shifted, 7))


def joint(atlas):
    boxes = atlas.boxes()
    a, b, c = [shell(boxes, name, depth) for name, depth in zip("ABC", (3, 5, 5))]
    require((len(a), len(b), len(c)) == (108, 1, 12), "shell coverage")
    floor = [400000, 4000, 100]
    for lower, fits in zip(floor, (a, b, c)):
        require(all(det > lower for _, det in fits.values()), "Gram determinant")
    rb, = [r for r, det in b.values()]
    u = hull([r for r, det in a.values()])/(rb*atlas.phi**2)
    require(real("0.962") < u < real("1.155"), "A/B test")
    report = {}
    for (xb, xd, xt, xh), (rc, _) in sorted(c.items()):
        v = rc/(rb*atlas.phi**4)
        require((xt, xh) == (13, 16), "fixed t,H exponents")
        if (xb, xd) == (16, 11):
            require(real("0.226") < v < real("0.252"), "lower d cell")
        elif (xb, xd) != (16, 9):
            require(real("0.665") < v < real("1.403"), "remaining cells")
        report[f"{xb},{xd}"] = bounds(v, 6)
    return dict(gram_gt=floor, u=bounds(u, 6), v=report, mixed=mixed_cell(atlas, boxes),
                exponents={i: sorted(group) for i, group in boxes.items()},
                singles=single_changes(atlas, boxes))


def trial_bounds(atlas, changes, binary):
    points = atlas.points(changes)
    for i, (x, y) in binary["coordinates"].items():
        xx, yy = points[i]
        require(x == xx and abs(yy-real(y)) < real("1e-10"), "owner coordinates")
    result = [circle([points[i] for i in group]) for group in GROUPS.values()]
    require(all(result), "point rank")
    radii = [r for r, gram in result]
    a, b, c = radii
    u, v = a/(atlas.phi**2*b), c/(atlas.phi**4*b)
    exact = [*radii, u, v]
    observed = [*binary["radii"], binary["u"], binary["v"]]
    require(all(abs(x-real(y)) < real("1e-10") for x, y in zip(exact, observed)), "binary comparison")
    require(inside(u) and (inside(v) if binary["passed"] else v < real("0.5")), "strict v decision")
    return radii, u, v
