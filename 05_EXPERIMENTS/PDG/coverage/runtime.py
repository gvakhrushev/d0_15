"""Machine replay and an exact comparison with all stored logarithms and outputs."""
from __future__ import annotations

from bisect import bisect_left
from decimal import Decimal, localcontext
from functools import lru_cache
import math

from exact_grid import Point, SCALE, LO, HI, boundaries, closest, priority, require

N = 1000
DEN = 10**18


@lru_cache(maxsize=1)
def table():
    """Outward rational bounds on 10^(j/1000) for 0 <= j < 1000."""
    with localcontext() as ctx:
        ctx.prec = 50
        guess = int(Decimal(10)**(Decimal(1)/N) * DEN)
    require(guess**N < 10*DEN**N < (guess+1)**N, "bad bracket for decimal root")
    values = [(DEN, DEN)]
    for _ in range(1, N):
        a, b = values[-1]
        values.append((a*guess//DEN, (b*(guess+1)+DEN-1)//DEN))
    return values


def bound(exponent, *, upper):
    decades, j = divmod(exponent, N)
    q = table()[j][int(upper)]
    return q*10**max(0, decades), DEN*10**max(0, -decades)


def enclosure(stored):
    require(math.isfinite(stored) and abs(stored) < 20, "bad log coordinate")
    a, b = stored.as_integer_ratio()
    j = (a*N)//b
    # Use the upper approximation on the left and the lower on the right.
    # For x strictly inside these guards, |log10(x) - stored| < 2/N.
    return bound(j-1, upper=True), bound(j+2, upper=False)


def certify_stored(owner, grid, worst):
    """Exact integer checks on this runtime's actual float constants and pow outputs."""
    require(worst.below(100925, 100000) and 100925**250 < 10*100000**250,
            "ideal logarithmic radius not below 0.004")
    require(10**11 * 100**N < 103**N, "0.011 is too large for a 3% guarantee")
    entries = {code: t for t, codes in grid.items() for code in codes}
    require(len(entries) == len(owner.BASIS), "formula count differs")
    for n, k, c, stored, penalty in owner.BASIS:
        code = (n, k, c)
        require(code in entries and penalty == priority(code)[0], "unknown key or penalty")
        t = entries.pop(code)
        (a, b), (u, v) = enclosure(stored)
        require(Point(a*SCALE) < t*b and t*v < Point(u*SCALE), "misplaced decimal log")
        f, g = (10**stored).as_integer_ratio()
        require(a*g < b*f and v*f < u*g, "reported mass outside logarithmic guards")
    require(not entries, "missing formulas")


def machine_probe(owner, grid):
    """Exercise the real selector at both endpoints and every rounded in-band tie.

    The closest stored coordinate on each side and any further equal-distance
    values determine the same key as the full scan. Exact aliases may split
    on a machine. At the algebraic boundary accept either adjacent value.
    """
    codes = {code: t for t, group in grid.items() for code in group}
    sorted_logs = sorted((p, (n,k,c)) for n, k, c, p, _ in owner.BASIS)
    logs = [p for p, _ in sorted_logs]

    def select(target):
        x = math.log10(target)
        i = bisect_left(logs, x)
        candidates = []
        for indices in (range(i-1, -1, -1), range(i, len(logs))):
            for j in indices:
                p, code = sorted_logs[j]
                d = abs(x-p)
                if candidates and d > min(item[0] for item in candidates):
                    break
                candidates.append((d, priority(code), code, p))
        _, _, expected, pred = min(candidates)
        hit = owner.fit_lattice(x)
        actual = (hit.n, hit.k, hit.kappa)
        require(actual == expected and pred == hit.log10_pred and x-pred == hit.dlog,
                "stored distance or tie key disagrees with fit_lattice")
        require(abs(10**pred-target)/target < 0.03, "machine error at boundary")
        return codes[actual]

    points = sorted(grid)
    changed_side = 0
    ties = 0
    with localcontext() as ctx:
        ctx.prec = 85
        for t in (LO, HI):
            require(select(float(t.decimal())) in closest(points, t), "wrong endpoint")
        for a, b in boundaries(points):
            ideal = a if priority(grid[a][0]) < priority(grid[b][0]) else b
            target = float((a.decimal()*b.decimal()).sqrt())
            selected = select(target)
            require(selected in (a,b), "rounded boundary escaped the adjacent pair")
            changed_side += int(selected != ideal)
            ties += 1
    return dict(stored_log_values=len(set(logs)), boundaries=ties, other_side=changed_side)
