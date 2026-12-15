"""JU. One color per trial on the actual B25 free coordinates.

Check the A11 product graph without expanding its monomials. Replay
the four signed modes using the full exterior trace at Lorentz links.
The displacement is a one-axis Cayley update, not B25's joint SAM
exponential. The extra selector and the centered marks are ideal laws.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json

import numpy as np

from check_compact_julia import (ETA, K, ONE, ZERO, addresses, axes, close, dag, direct,
                                 nu_h_inv2, p, planes, require, sites)


source = direct.parent/"open"
names = [json.loads(s) for s in (source/"round21/L4_INTERIOR_CHART_COORDINATES.jsonl")
         .read_text(encoding="utf-8").splitlines()]
coords = np.array([site["site"] for site in sites])
index = {tuple(v): j for j, v in enumerate(coords)}
plus = np.array([[index[tuple((v+w) % 4)] for v in coords] for w in np.eye(4, dtype=int)])
eye = np.eye(4)
generators = np.array([ETA @ (np.outer(eye[i], eye[j])-np.outer(eye[j], eye[i]))
                       for i, j in planes])


def matter_class(z):
    a, b, c, d = (int(i) & 1 for i in z)
    return a ^ (2*b) ^ (3*c) ^ (4*d)


def color(kind, z, role, component):
    if kind == "u":
        return 4*role+component
    if kind == "M":
        return 16+2*(6*role+component)+sum(z) % 2
    return 64+8*component+matter_class(z)


def assign():
    # One row is (array, site, role, component/axis, SAM bit).
    groups = [[] for _ in range(80)]
    for j, row in enumerate(names):
        z = tuple(row["site"])
        require(row["sam_index"] == j, "SAM bit ordering")
        role = row.get("role", 0)
        if row["kind"] == "proper_link":
            key, k = "M", planes.index(tuple(row["generator"]))
        elif row["kind"] == "coframe":
            key, k = "u", row["component"]
        else:
            require(row["kind"] == "matter", "B25 coordinate")
            key, k = "X", (0, 15).index(row["grade"])
        groups[color(key, z, role, k)].append((key, index[z], role, k, j))
    entries = {v[:4] for group in groups for v in group}
    require(len(names) == len(entries) == 2688 and len(groups) == 80, "all B25 coordinates")
    require(Counter(map(len, groups)) == {64: 16, 32: 48, 8: 16}, "color populations")
    return groups


def graph():
    # A product joins every pair across different factors. Inside each
    # factor the induction has already recorded the possible coincidences.
    # For a matrix leaf group all entries of a single link into one address.
    reachable = set()
    todo = list(dag["roots"].values())
    while todo:
        i = todo.pop()
        if i not in reachable:
            reachable.add(i)
            todo.extend(dag["nodes"][i].get("args", ()))
    support, pairs = {}, set()
    for i in sorted(reachable):
        node = dag["nodes"][i]
        if node["op"] == "var":
            name = node["name"]
            support[i] = {name.rsplit("/", 2)[0] if name.startswith("M/") else name}
        else:
            require(node["op"] in ("const", "add", "mul"), "A11 operations")
            children = [support[j] for j in node.get("args", ())]
            support[i] = set().union(*children)
            if node["op"] == "mul":
                for left, right in combinations(children, 2):
                    pairs.update(product(left, right))
    all_vars = set().union(*(support[i] for i in dag["roots"].values()))
    require(len(all_vars) == 42 and {k[0] for k, l in pairs if k == l} == {"u", "M", "X"},
            "repeated addresses included")

    def colors(v, z):
        kind, loc, k = v.split("/")
        if kind == "u":
            return {color(kind, z, int(loc), int(k))}
        if loc != "base":
            z = z.copy()
            z[int(loc[-1])] ^= 1   # parity under +1, including every even-period wrap
        if kind == "X":
            return {color(kind, z, 0, (0, 15).index(int(k)))}
        return {color(kind, z, int(k), axis) for axis in range(6)}

    # Repeated scalar u and X occurrences are at most quadratic. For
    # links the separate CAR16 Cayley identity handles the whole matrix.
    for v in all_vars:
        if not v.startswith("M/"):
            degree = {}
            for i in sorted(reachable):
                node = dag["nodes"][i]
                d = [degree[j] for j in node.get("args", ())]
                degree[i] = (sum(d) if node["op"] == "mul" else
                             max(d, default=int(node.get("name") == v)))
            require(max(degree.values()) <= 2, "quadratic in each scalar")
    for parity in product(range(2), repeat=4):
        z = np.array(parity)
        table = {v: colors(v, z) for v in all_vars}
        require(all(i == j or table[i].isdisjoint(table[j]) for i, j in pairs),
                "all A11 monomial pairs on any even period")
    require(len(coords) == 256 and all(site["SITE_index"] == j for j, site in enumerate(sites)),
            "all SITE addresses")
    for i, z in enumerate(coords):
        raw = addresses(sites[i])
        for k in axes:
            require(raw[f"X/plus{k}"] == plus[k, i] and raw["X/base"] == i and
                    raw[f"u/{k}"] == 1+4*i+k, "A11 site addresses")
            for j in axes:
                if j != k:
                    require(raw[f"M/plus{k}/{j}"] == 1025+4*plus[k, i]+j and
                            raw[f"M/base/{j}"] == 1025+4*i+j, "A11 face addresses")
        require({matter_class(z), *(matter_class(coords[plus[k, i]]) for k in axes)}
                == {matter_class(z) ^ k for k in range(5)}, "actual five-point stencil")
        require(all(sum(coords[plus[k, i]]) % 2 != sum(z) % 2 for k in axes), "link parity")
    print("A11 reachable nodes", len(reachable), "co-occurrence pairs", len(pairs))


def labels():
    # A signed response of zero on the unused words means disabled LR,
    # with all their mass still in the mark. Each of the two negative
    # modes reverses both sign bits before A,B.
    active = [w for w in range(2048) if bin(w).count("1") == 5]
    require(len(active) == 462, "11 RAW bits")
    key = {w: divmod(j, 4) for j, w in enumerate(active[:320])}
    require(set(key.values()) == set(product(range(80), range(4))), "equal word per mode")
    P = K(0, 1)
    idle = sum((P**(11+bin(w).count("1")) for w in range(2048) if w not in key), ZERO)
    require(idle+320*P**16 == ONE, "every inactive word")
    for b in range(2):
        total, mark = [ZERO]*3, ZERO
        for r, mass in enumerate((P, P**2)):
            for j, direction in enumerate((2*b-1, 1-2*r, 1, -1)):
                for k in range(3):
                    total[k] += mass*(1 if j < 2 else -1)*direction**k
                mark += mass*direction
        require(total == [ZERO, 2*(b-P**2), ZERO] and mark == total[1],
                "constant and quadratic parts cancel, first moment retained")


def mm(*matrices):
    out = matrices[0]
    for m in matrices[1:]:
        out = np.einsum("...ij,...jk->...ik", out, m)
    return out


def tr(x):
    return np.trace(x, axis1=-2, axis2=-1)


def source_at(fields, det=False):
    u, U, psi = fields
    sharp = mm(ETA, U.swapaxes(-1, -2), ETA)
    f = 0
    for r, s in planes:
        loop = mm(U[:, r], U[plus[r], s], sharp[plus[s], r], sharp[:, s])
        wedge = np.einsum("ni,nj->nij", u[:, :, r], u[:, :, s])
        D = mm(wedge-wedge.swapaxes(-1, -2), ETA)
        if det:
            # Independent full exterior trace via the derivative of det.
            value = np.linalg.det(eye+loop)*tr(mm(np.linalg.inv(eye+loop), D, loop))
        else:
            first = tr(mm(D, loop))
            second = tr(loop)*first-tr(mm(D, loop, loop))
            third = -tr(mm(D, ETA, loop.swapaxes(-1, -2), ETA))
            value = first+second+third
        f -= value/8
    diff = (psi[plus]-psi).transpose(1, 0, 2)
    q = tr(mm(u.swapaxes(-1, -2), ETA, u, diff, diff.swapaxes(-1, -2)))
    return float(nu_h_inv2)*np.stack((f, q))


def cayley(Y):
    return mm(np.linalg.inv(eye-Y/2), eye+Y/2)


def scene():
    with np.load(source/"round25/CENTRE_FIELDS.npz") as saved:
        base = [saved["current_mark_"+s] for s in ("u", "links", "psi")]
    u, U, psi = base
    # A deterministic regular off-shell deformation of the B25 center.
    rng = np.random.default_rng(2049)
    u += rng.normal(0, .001, u.shape)
    psi += rng.normal(0, .001, psi.shape)
    X = np.einsum("...k,kij->...ij", rng.normal(0, .002, (256, 4, 6)), generators)
    U[:] = mm(cayley(X), U)
    close(mm(U.swapaxes(-1, -2), ETA, U), ETA, "Lorentz")
    close(source_at(base), source_at(base, True), "full CAR16 trace at center", 1e-11)
    return base


def trial(base, groups, seed):
    bits = np.random.default_rng(seed).integers(2, size=len(names))
    d = 1/64
    # One common step d even on the boost, rotation and null axes.
    a = tr(mm(generators, generators))/2
    t = 2*d/(1+np.sqrt(1+a*d*d))
    close(t/(1-a*t*t/4), d, "axis scale", 1e-14)
    moves = {s: cayley(s*t[:, None, None]*generators) for s in (-1, 1)}
    m = p**16
    velocity = [np.zeros_like(a) for a in base]
    average = [(1-320*m)*v for v in base]
    untouched = (1-320*m)*base[1]
    even = np.zeros_like(base[1])
    activity = np.zeros(base[1].shape[:2], dtype=int)
    for group in groups:
        for kind, z, role, k, bit in group:
            v = bits[bit]-p*p
            if kind == "u":
                velocity[0][z, k, role] = v
            elif kind == "X":
                velocity[2][z, k] = v
            else:
                activity[z, role] += 1
                velocity[1][z, role] += v*mm(generators[k], base[1][z, role])
                even[z, role] += moves[1][k]+moves[-1][k]-2*eye
    # Each mode is evaluated at all sites. A single common r suffices.
    response = np.zeros((2, 256))
    uncorrected = np.zeros_like(response)
    for group in groups:
        for mode, mass, polarity in ((0, 1, 1), (1, p, 1), (-1, p*p, 1),
                                     (1, 1, -1), (-1, 1, -1)):
            shifted = [v.copy() for v in base]
            stay = np.ones_like(activity)
            for kind, z, role, k, bit in group:
                sign = mode or (2*bits[bit]-1)
                if kind == "u":
                    shifted[0][z, k, role] += d*sign
                elif kind == "X":
                    shifted[2][z, k] += d*sign
                else:
                    shifted[1][z, role] = mm(moves[sign][k], base[1][z, role])
                    stay[z, role] = 0
            current = mass*source_at(shifted)
            response += polarity*current
            if polarity > 0:
                uncorrected += current
            untouched += m*mass*stay[:, :, None, None]*shifted[1]
            for mark, v in zip(average, shifted):
                mark += m*mass*v
    # Recover the center using only the unchanged-link event and its
    # known unconditional mass. Absent coordinates have no displacement.
    require(set(activity.flat) == {0, 6}, "fixed and free links")
    recovered = untouched/(1-4*m*activity[:, :, None, None])
    close(recovered, base[1], "unmoved mark", 2e-13)
    require(np.max(abs(average[1]-base[1]-2*m*d*velocity[1])) > 1e-9,
            "raw matrix mark retains the even displacement")
    average[1] -= 2*m*mm(even, recovered)
    for mark, center, row in zip(average, base, velocity):
        close(mark, center+2*m*d*row, "calibrated unconditional mark", 2e-13)
    # Complex-step derivative of the unsplit determinant formula.
    # The linear path has the proper tangent, including inverse edges.
    eps = 1e-25
    direction = [v+1j*eps*dv for v, dv in zip(base, velocity)]
    target = source_at(direction, True).imag/eps
    normalized = response/(2*d)
    close(normalized, target, "all SITE signed responses", 2e-10)
    # Simply removing two center values does not cancel the even terms.
    naive = (uncorrected-160*source_at(base))/(2*d)
    require(np.all(np.max(abs(naive-target), axis=1) > 1e-6), "two modes alone fail")
    # At the one external SITE law, inverse PF is applied once.
    pf = np.array([float(Fraction(site["PF_probability"])) for site in sites])
    inv = np.array([float(Fraction(site["inverse_PF_once"])) for site in sites])
    close((m*response*pf*inv).sum(axis=1)/(2*m*d), target.mean(axis=1),
          "full spatial sum", 2e-10)
    require(np.all(abs(target.mean(axis=1)) > 1e-6), "two nonzero integrated responses")
    print("seed", seed, "max normalized SITE error", np.max(abs(normalized-target)),
          "spatial mean", target.mean(axis=1))


if __name__ == "__main__":
    graph()
    labels()
    groups = assign()
    center = scene()
    for seed in (42, 2688):
        trial(center, groups, seed)
