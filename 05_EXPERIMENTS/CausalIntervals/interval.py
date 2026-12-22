#!/usr/bin/env python3
"""One-interval diagnostics for Book 07. Exact rational arithmetic.

The input is the interior of an already selected physical diamond. A DAG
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
import json
from pathlib import Path


def degrees(n, edges):
    """Strict predecessors and successors. Transitive edges count only once."""
    if n < 3:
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
    return [(x.bit_count(), y.bit_count()) for x, y in zip(down, up)]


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
    deg = degrees(n, sample["edges"])
    pairs = sum(a for a, _ in deg)
    triples = sum(a*b for a, b in deg)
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
    f2, f3 = Q(pairs, total), Q(triples, total*(n-2))
    result = infer((1-20*f2)/tau2, (1-2100*f3)/tau2, *map(sum, variances),
                   [[v/tau2 for v in row] for row in means], sum(x*x for x in drift)/tau2)
    return {"N": n, "C2": pairs, "C3": triples, "f2": f2, "f3": f3, **result,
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
    args = parser.parse_args()
    try:
        if args.directions:
            d = directions()
            answer = {"fit": d[1:10], "original_order": d, "holdout_indices": [0, 10, 11, 12]}
        else:
            answer = audit(json.loads(args.input.read_text(encoding="utf-8"), parse_float=str)["samples"])
    except (ValueError, TypeError, KeyError, OSError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(json.dumps(answer, default=str, ensure_ascii=False, indent=2))
