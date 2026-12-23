#!/usr/bin/env python3
"""One-interval diagnostics for Book 07. Exact rational arithmetic.

Use --order to test a proposed interior before supplying any clock or fields.
For the other modes select a physical diamond first. A DAG
alone cannot establish its dimension, sampling measure, orientation or time.
Use the event order, squared distances from both tips, or both. The input
can include centre and direction metadata for 1, 9, 10 or 13 samples. See
--directions for the order. Fractions are strings. Physical access, clock
calibration and sampling remain external checks.
"""
import argparse
from collections import deque
from fractions import Fraction as Q
from itertools import combinations
from math import comb, factorial, isqrt
import json
from pathlib import Path


def reach(n, edges):
    """Strict predecessors and successors. Transitive edges count only once."""
    if type(n) is not int or n < 3:
        raise ValueError("expected at least three interior events")
    graph = [set() for _ in range(n)]
    pending = [0] * n
    for i, j in edges:
        if any(type(k) is not int or k < 0 or k >= n for k in (i, j)):
            raise ValueError("expected integer IDs in [0,N)")
        if j not in graph[i]:
            graph[i].add(j)
            pending[j] += 1
    free = deque(i for i, k in enumerate(pending) if k == 0)
    order = []
    while free:
        i = free.popleft()
        order.append(i)
        for j in graph[i]:
            pending[j] -= 1
            if not pending[j]:
                free.append(j)
    if len(order) != n:
        raise ValueError("cycle in a strict order")
    up, down = [0] * n, [0] * n
    for i in order:
        for j in graph[i]:
            down[j] |= (1 << i) | down[i]
    for i in reversed(order):
        for j in graph[i]:
            up[i] |= (1 << j) | up[j]
    return down, up


def degrees(n, edges):
    """Number of strict predecessors and successors of each interior event."""
    down, up = reach(n, edges)
    return [(x.bit_count(), y.bit_count()) for x, y in zip(down, up)]


def chain_floor(n, width, pairs, k):
    """Book 06. Lower bound on the number of k-chains for width <= width."""
    q, s = divmod(n, width)

    def balanced(j):
        return (width-s)*comb(q, j)+s*comb(q+1, j)

    if k == 2 or width == 1:
        return balanced(k)
    cross = max(0, pairs-balanced(2))
    ways = width*(width-1)
    # First fill ranks a+b < r. Cap r for the balanced-partition bound.
    r = min((q-1)//2, (isqrt(1+8*cross//ways)-1)//2)
    rest = cross-ways*comb(r+1, 2)
    return balanced(k)+ways*(k-1)*comb(r+1, k)+rest*comb(r, k-2)


def width(up):
    """Minimum chain cover by matching two copies of the strict order.

    Each matched arc puts a successor on the same chain. Certify optimality
    using an antichain found by alternating paths from unmatched left vertices.
    """
    n = len(up)
    after, before = [-1]*n, [-1]*n
    free = (1 << n)-1

    def augment(start):
        parent = {}
        queue = deque([start])
        seen = 0
        while queue:
            i = queue.popleft()
            available = up[i] & free
            if available:
                last = j = (available & -available).bit_length()-1
                parent[j] = i
                while j >= 0:
                    i = parent[j]
                    old = after[i]
                    after[i], before[j] = j, i
                    j = old
                return 1 << last
            rest = up[i] & ~seen
            seen |= rest
            while rest:
                bit = rest & -rest
                j = bit.bit_length()-1
                parent[j] = i
                queue.append(before[j])
                rest ^= bit
        return 0

    for i in range(n):
        free ^= augment(i)
    queue = deque(i for i, j in enumerate(after) if j < 0)
    left, right = sum(1 << i for i in queue), 0
    while queue:
        rest = up[queue.popleft()] & ~right
        right |= rest
        while rest:
            bit = rest & -rest
            i = before[bit.bit_length()-1]
            if i < 0:
                raise ArithmeticError("unmatched end of an alternating path")
            left |= 1 << i
            queue.append(i)
            rest ^= bit
    witness = left & ~right
    if (witness.bit_count() != free.bit_count()
            or any(row & witness for i, row in enumerate(up) if witness >> i & 1)
            or any(j >= 0 and (before[j] != i or not up[i] >> j & 1)
                   for i, j in enumerate(after))):
        raise ArithmeticError("chain cover and antichain disagree")
    return witness.bit_count()


def flat_chain(k):
    """Expected C_k/(N)_k at fixed N in a uniform flat 4D diamond."""
    return Q(6*12**(k-1), k*factorial(2*k-1)*factorial(2*k+1))


def flat_cover_bound(n, w):
    """Upper bound on P(width <= w), conditional on N=n. Book 06.41."""
    if not 1 <= w <= n:
        raise ValueError("width must be between 1 and N")
    q, s = divmod(n, w)
    factor = Q(factorial(n)*comb(n-1, w-1), factorial(w))
    return min(Q(1), factor*flat_chain(q)**(w-s)*flat_chain(q+1)**s)


def probability_text(p):
    # Round up with integers. Never round a small positive probability to 0.
    e = max(0, p.denominator.bit_length()-p.numerator.bit_length())
    if p.numerator << e > p.denominator:
        e -= 1
    return "1" if e == 0 else f"2^-{e}"


def order_data(n, edges, *, measure_width=False):
    """Summarize the order before using field values, a duration or a volume."""
    down, up = reach(n, edges)
    deg = [(x.bit_count(), y.bit_count()) for x, y in zip(down, up)]
    pairs = sum(a for a, _ in deg)
    triples = sum(a*b for a, b in deg)
    # For each middle pair x < y there are past(x)*future(y) four-chains.
    # Bit sets let us sum past(x) over all x < y without listing the pairs.
    four = 0
    for k in range(n.bit_length()):
        mask = sum(1 << i for i, (p, _) in enumerate(deg) if (p >> k) & 1)
        four += sum((past & mask).bit_count()*q for past, (_, q) in zip(down, deg)) << k
    counts = pairs, triples, four
    lower = next(w for w in range(1, n+1) if all(
        c >= chain_floor(n, w, pairs, k) for k, c in enumerate(counts, 2)))
    norm = n*(n-1)
    result = {"N": n, "C2": pairs, "C3": triples, "C4": four,
              "f2": Q(pairs, norm), "f3": Q(triples, norm*(n-2)),
              "f4": Q(four, norm*(n-2)*(n-3)) if n > 3 else None,
              "width_at_least": lower}
    if n >= 4:
        # Divide by duration**2 on a calibrated, shrinking diamond.
        x, y, z = (1-result["f"+str(k)]/flat_chain(k) for k in (2, 3, 4))
        result["order_balance"] = 70*x-84*y+33*z
    if measure_width:
        w = width(up)
        if w < lower:
            raise ArithmeticError("inconsistent chain counts")
        result["width"] = w
        result["flat_iid_width_tail_upper"] = probability_text(flat_cover_bound(n, w))
    return deg, result


def kinetic(v1, v2):
    return {"J_uu": (-240*v1 + 420*v2) / 13, "tr_J": (-750*v1 + 630*v2) / 13}


def contrast(first, second):
    """Book 04.25. A zero U_uu leaves the weight unidentifiable here."""
    tr = first["tr_J"] - second["tr_J"]
    return {"U_uu": 3*(first["J_uu"] - second["J_uu"] - tr/4), "tr_DJ": tr}


def infer(d2, d3, v1, v2, means, drift2):
    """Invert the leading moments. All scalar inputs already use 1/duration²."""
    ric = (2205*d2 - 945*d3) / 2
    ru = -315*d2 + 315*d3 / 2
    total = kinetic(v1, v2)
    ju, trace_j = total["J_uu"], total["tr_J"]
    lam = (-ric + 3*trace_j) / 4
    energy = ru - ric/2 - 3*(ju - trace_j/2)
    wave = [(-1050*x + 735*y + 315*z) / 8 for x, y, z in zip(*means)]
    balance = 315*d2/2 + (4410*v1 - 5670*v2)/13
    return {
        "R": ric, "Ric_uu": ru, **total,
        "E_uu": energy, "lambda": lam, "S_uu": energy - lam,
        "wave": wave, "balance": balance,
        "balance_by_drift": 315*d2/2 + 90*v1 - 48600*drift2,
    }


def read(sample):
    duration = Q(str(sample["duration"]))
    if duration <= 0:
        raise ValueError("duration must be positive")
    events = sample["events"]
    if any(not isinstance(v, (list, tuple)) or len(v) != 2 for v in events):
        raise ValueError("expected pairs [Phi_0,Phi_15]")
    fields = [tuple(Q(str(x)) for x in v) for v in events]
    n = len(fields)
    deg, order = order_data(n, sample["edges"])
    pairs, triples = order["C2"], order["C3"]
    if not triples:
        raise ValueError("no strict triple, the middle measurement is undefined")
    w = ([1]*n, [a+b for a, b in deg], [a*b for a, b in deg])
    mass = (n, 2*pairs, triples)
    columns = list(zip(*fields))

    def mean(values, weights, count):
        return sum(v*k for v, k in zip(values, weights)) / count

    tau2 = duration**2
    means = [[mean(c, weights, m) for c in columns] for weights, m in zip(w, mass)]
    variances = [
        [mean([(x-mu)**2 for x in c], weights, m) / tau2 for c, mu in zip(columns, centre)]
        for weights, m, centre in zip(w[:2], mass[:2], means)
    ]
    per_field = [kinetic(*v) for v in zip(*variances)]
    total = n*(n-1)
    drift = [mean(c, [a-b for a, b in deg], total) for c in columns]
    f2, f3 = order["f2"], order["f3"]
    result = infer((1-20*f2)/tau2, (1-2100*f3)/tau2, *map(sum, variances),
                   [[v/tau2 for v in row] for row in means], sum(x*x for x in drift)/tau2)
    return {**order, **result,
            "J_per_field": per_field, **contrast(*per_field)}


def clock_kinetic(v0, v1):
    return {"J_uu": 80*v1-60*v0, "tr_J": 120*(v1-v0)}


def clock_response(x, y, scale, v0, v1, means):
    """x = 1 - normalized second moment, y = normalized cross moment - 1.
    The two variances are unscaled. One common clock unit is used throughout.
    """
    a, b = x/scale, y/scale
    plain, weighted = means
    energy = 900*a - 180*b - 60*v1/scale
    lam = 270*a - 180*b + 90*(v1-v0)/scale
    return {"R": 720*b-1080*a, "Ric_uu": 360*a+180*b,
            **clock_kinetic(v0/scale, v1/scale),
            "E_uu": energy, "lambda": lam, "S_uu": energy-lam,
            "wave": [240*(v-u)/scale for u, v in zip(plain, weighted)]}


def clock_rows(rows):
    """One pass over ((Phi_0, Phi_15), (past², future²), volume) rows."""
    mass = [Q(0), Q(0)]
    sums = [[Q(0), Q(0)] for _ in mass]
    squares = [[Q(0), Q(0)] for _ in mass]
    second = cross = Q(0)
    count = 0
    for fields, times, weight in rows:
        if any(not isinstance(v, (tuple, list)) or len(v) != 2 for v in (fields, times)):
            raise ValueError("expected two fields and two squared durations per event")
        volume = Q(str(weight))
        a, b = (Q(str(x)) for x in times)
        if volume <= 0 or min(a, b) < 0:
            raise ValueError("expected positive volumes and nonnegative squared durations")
        count += 1
        second += volume*(a*a+b*b)/2
        cross += volume*a*b
        phi = [Q(str(x)) for x in fields]
        for i, w in enumerate((volume, volume*(a+b)/2)):
            mass[i] += w
            for j, x in enumerate(phi):
                sums[i][j] += w*x
                squares[i][j] += w*x*x
    if not mass[1]:
        raise ValueError("the mean squared duration must be positive")
    means = [[x/w for x in row] for row, w in zip(sums, mass)]
    var = [[x/w-m*m for x, m in zip(row, mu)] for row, mu, w in zip(squares, means, mass)]
    mean = mass[1]/mass[0]
    scale = 6*mean
    x = 1 - 5*second/(9*mass[0]*mean**2)
    y = 5*cross/(3*mass[0]*mean**2) - 1
    result = clock_response(x, y, scale, *map(sum, var), means)
    per_field = [clock_kinetic(a/scale, b/scale) for a, b in zip(*var)]
    return {"N": count, "scale2": scale, "x": x, "y": y, **result,
            "J_per_field": per_field, **contrast(*per_field)}


def read_clocks(sample):
    events = sample["events"]
    volumes = sample.get("volumes", [1]*len(events))
    return clock_rows(zip(events, sample["tips2"], volumes, strict=True))


AXES = range(1, 4)
MIXED = list(combinations(AXES, 2))


def directions():
    """Same ten probes and three controls as the supplied study."""
    rest = [(Q(1), Q(0), Q(0), Q(0))]
    axial = [(Q(5, 4), *(Q(s*(i == j)*3, 4) for j in AXES))
             for i in AXES for s in (1, -1)]
    both = [(Q(9, 7), *(Q(4*(k in ij), 7) for k in AXES)) for ij in MIXED]
    hold = []
    for nums, den in [((1, -1, 1), 5), ((-1, 2, 1), 6), ((2, 0, -1), 7)]:
        b = [Q(v, den) for v in nums]
        a = sum(x*x for x in b)
        hold.append(((1+a)/(1-a), *(2*x/(1-a) for x in b)))
    return rest + axial + both + hold


def recover(rows):
    """Six axial boosts, three mixed boosts, one trace from the first boost."""
    if len(rows) != 9:
        raise ValueError("expected nine tilted directions")
    d = [row["E_uu"] for row in rows]
    e = [[Q(0)]*4 for _ in range(4)]
    e[0][0] = (36*rows[0]["lambda"] + 8*sum(d[:6])) / 84
    for i in AXES:
        a, b = d[2*i-2:2*i]
        e[0][i] = e[i][0] = 4*(a-b)/15
        e[i][i] = (8*(a+b)-25*e[0][0])/9
    for x, (i, j) in zip(d[6:], MIXED):
        e[i][j] = e[j][i] = (49*x-81*e[0][0]-72*(e[0][i]+e[0][j])-16*(e[i][i]+e[j][j]))/32
    return e


def audit(samples):
    if len(samples) not in (1, 9, 10, 13):
        raise ValueError("provide one sample, nine boosts, or the original 10/13")
    modes = {("edges" in s, "tips2" in s) for s in samples}
    if len(modes) != 1 or (False, False) in modes:
        raise ValueError("use the same observation method in every direction")
    order, clocks = modes.pop()
    if order and any("volumes" in s for s in samples):
        raise ValueError("order statistics require equal weights, omit volumes")
    if not order:
        return report(samples, read_clocks)
    out = report(samples, read)
    if clocks:
        out["clocks"] = report(samples, read_clocks)
        out["clock_minus_order"] = [
            {k: a[k]-b[k] for k in ("E_uu", "lambda", "R", "Ric_uu")}
            for a, b in zip(out["clocks"]["intervals"], out["intervals"])
        ]
    return out


def report(samples, reader):
    rows = list(map(reader, samples))
    out = {"status": "diagnostic only", "intervals": rows}
    if len(rows) > 1:
        if any("centre" in s for s in samples):
            centres = [tuple(Q(str(x)) for x in s.get("centre", [])) for s in samples]
            if any(c != centres[0] or len(c) != 2 for c in centres):
                raise ValueError("inconsistent centre metadata")
        if any("direction" in s for s in samples):
            expected = directions()[1:10] if len(rows) == 9 else directions()[:len(rows)]
            for sample, u in zip(samples, expected):
                if tuple(Q(str(x)) for x in sample.get("direction", [])) != u:
                    raise ValueError("inconsistent direction metadata")
        fit = rows if len(rows) == 9 else rows[1:10]
        e = recover(fit)
        out["E"] = e
        out["trace_spread"] = max(abs(r["lambda"]-fit[0]["lambda"]) for r in rows)
        out["wave_spread"] = [max(abs(r["wave"][k]-fit[0]["wave"][k]) for r in rows)
                              for k in (0, 1)]
        if len(rows) >= 10:
            vec = directions()
            out["holdout_errors"] = [
                sum(vec[k][i]*e[i][j]*vec[k][j] for i in range(4) for j in range(4))
                - rows[k]["E_uu"] for k in [0, *range(10, len(rows))]
            ]
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--directions", action="store_true")
    group.add_argument("--input", type=Path)
    group.add_argument("--order", type=Path, help="order only, JSON with N and edges")
    args = parser.parse_args()
    try:
        if args.directions:
            d = directions()
            answer = {"fit": d[1:10], "original_order": d, "holdout_indices": [0, 10, 11, 12]}
        elif args.order:
            sample = json.loads(args.order.read_text(encoding="utf-8"))
            _, answer = order_data(sample["N"], sample["edges"], measure_width=True)
        else:
            answer = audit(json.loads(args.input.read_text(encoding="utf-8"), parse_float=str)["samples"])
    except (ValueError, TypeError, KeyError, OSError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(json.dumps(answer, default=str, ensure_ascii=False, indent=2))
