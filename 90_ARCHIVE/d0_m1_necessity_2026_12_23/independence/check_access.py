"""Two passes of the existing clock, two timing choices and all signed rows.

All Golden probabilities involving individual transfers are counted in Z[p].
Only the comparisons to the original floating point matrices use tolerances.
No change to the imported clock or to the archived input studies.
"""
import contextlib
from fractions import Fraction as Q
from functools import lru_cache
import inspect
import io
from itertools import product
import json
from math import isqrt, log1p
from pathlib import Path
import sys

import numpy as np

from late import Late, ones
from one_call import budget

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "05_EXPERIMENTS/CausalIntervals"))
from check_price import clock, issued_base, paper, last_interior


def need(ok, message):
    if not ok:
        raise ArithmeticError(message)


# The pair (a,b) represents a+b*p with p²=1-p.
@lru_cache(None)
def power(k):
    if k == 0:
        return (1, 0)
    if k < 0:
        a, b = power(k+1)
        return (a+b, a)
    a, b = power(k-1)
    return (b, a-b)


def add(*terms):
    return tuple(map(sum, zip(*terms)))


def scale(j, u):
    return tuple(int(j)*k for k in u)


def mul(u, v):
    a, b = u
    c, d = v
    return a*c+b*d, a*d+b*c-b*d


def truth_table():
    # Hidden context has two equally likely values. c may be biased.
    # Enumerate all controls depending on a,c,context, even nonpermutations.
    # Only conservation of a+c is used in the proof.
    runs = 0
    for flags in product((0, 1), repeat=8):
        q, losses = [0, 0], [0, 0]
        for k, (a, c, h) in enumerate(product((0, 1), repeat=3)):
            after, complement = (c, a) if flags[k] else (a, c)
            w = (2, 1)[c]
            q[a] += w*complement
            losses[a] += w*(after != a)
        need(q[1]-q[0] == sum(losses), "conserved marginal")
        for u, v in product(range(5), repeat=2):
            decoded = [(6-b)*u+b*v for b in q]
            need(decoded[1]-decoded[0] == (v-u)*sum(losses), "arbitrary channel")
            need((decoded[0] == decoded[1]) == (u == v or sum(losses) == 0),
                 "a nonconstant channel ignores a exactly on perfect records")
            runs += 1

    # Controls: exact late comparison under an erroneous first swap,
    # an independent masking bit, and a second, nonconserving involution.
    for a, c in product((0, 1), repeat=2):
        old, fresh = c, a
        need((fresh, old) == (a, c), "the second swap restores everything")
        need(sum(fresh ^ r for r in (0, 1)) == 1, "side input masks the choice")
        # An invertible corruption using only the auxiliary pair h.
        for h in (0, 1):
            bad = (h, c, a)
            need(bad[1] == c and (bad[2], bad[1], bad[0]) == (a, c, h),
                 "a third place breaks the implication")
    return {"controlled_maps": 256, "channel_cases": runs}


def occupied_switches():
    """Run previous_letter on its actual previous/fresh issue. Observe the
    finite permutations after the checks in the owner, before summary output.
    Each table uses all 2**16 occupied input words, not a sampled subset."""
    unit, switch = np.arange(4), np.array([0, 2, 1, 3])
    prev = clock.complete_birth([unit, switch], 1, mode="released")
    grown = clock.complete_birth([unit, unit], 0, prev, (11, [unit, switch], 1), "released")
    S, g, L = grown["S"], grown["g"], grown["ticks"]
    end = g.shape[0]
    path = np.empty((L+1, end), dtype=np.int32)
    path[L] = S.shape[0]+np.arange(end)
    path[L-1] = S.shape[1]+g.indices
    for i in range(L-1, 0, -1):
        path[i-1] = S.indices[path[i]-2]
    need(path[0, 0] == 0 and np.all(path[0, 1:] == 1), "the two origin inputs")
    tables = []
    lines, start = inspect.getsourcelines(clock.previous_letter)
    at, = [start+j for j, line in enumerate(lines) if "losses.append(" in line]

    def probe(frame, event, _):
        if event == "line" and frame.f_lineno == at:
            f = frame.f_locals
            tables.append((f["m"], f["inside"], f["incorrect"], f["claim"],
                           f["out"].copy(), int(f["conflicts"])))
        return probe

    def choose(frame, event, value):
        return probe if frame.f_code is clock.previous_letter.__code__ else None

    prior = sys.gettrace()
    try:
        sys.settrace(choose)
        clock.previous_letter(grown, path, prev["ticks"])
    finally:
        sys.settrace(prior)
    need(len(tables) == 8 and end == 65537, "missed a pair of actual controls")
    return Late(grown, prev, path, clock.p), tables


def physical_exchange():
    probe, tables = occupied_switches()
    x = np.arange(probe.old*probe.width)
    a, c = x >> 8 & 1, x & 1
    exponents = np.fromiter((16+ones(i) for i in range(len(x))), dtype=int)
    def mass(mask, condition=None):
        shift = 0
        if condition is not None:
            mask = mask & (a == condition)
            shift = 1+condition
        counts = np.bincount(exponents[mask]-shift)
        return add((0, 0), *(scale(m, power(i)) for i, m in enumerate(counts) if m))
    need(mass(c == 1) == power(2), "fresh letter distribution")
    for b in (0, 1):
        need(mass(c == 1, b) == power(2), "the two preparations are independent")
    base = mass(a != c)
    need(base == scale(2, power(3)), "two opposite letters")
    checks = []
    for m, inside, wrong, claim, out, conflicts in tables:
        late = out[out]
        need(np.array_equal(late, x), "late negative control")
        first_a, first_c = out >> 8 & 1, out & 1
        need(np.all(a+c == first_a+first_c), "conservation on every word")
        need(np.array_equal(exponents[out], exponents), "full name prices")
        need(mass(first_c == 1) == power(2), "unconditional marginal hides every error")
        lost = first_a != a
        r = mass(lost)
        gap = add(mass(first_c == 1, 1), scale(-1, mass(first_c == 1, 0)))
        need(gap == add(mass(lost, 0), mass(lost, 1)), "two positive errors")
        need(base == add(mass(a != first_c), r), "one comparison reconstructed after g")
        need(int(lost.sum()) == conflicts, "one omitted letter error count")
        defect = scale(4, mul(power(6), mul(gap, gap)))
        exact_defect = (0, 0)
        for i, j in product((0, 1), repeat=2):
            dev = add(mass((a == i) & (first_c == j)), scale(-1, power(2+i+j)))
            exact_defect = add(exact_defect, mul(dev, dev))
        need(defect == exact_defect, "Book 00 coincidence defect")
        need((gap != (0, 0)) == (conflicts > 0) == (inside and wrong),
             "first handover and error dates")
        answer = probe.test(out, a, c, lost)
        checks.append({"after_g": answer, "m": m, "interior": inside, "wrong": wrong, "claim": claim,
                       "loss_count": conflicts, "lost_mass": r, "gap": gap, "defect": defect})
    from first_port import compare
    from borrowed_pair import verify
    from shared_question import check
    from local_mark import check as local
    from issued_score import check as score
    return {"states_per_case": len(x), "ports": probe.ports, "cases": checks,
            **compare(probe, tables, (add, scale, power, mul)), **verify(probe, tables),
            **check(probe, tables, (add, scale, power, mul)),
            **local(probe, tables, (add, scale, power, mul)), **score(probe, tables)}


def price():
    # Every independent integer assignment at three moving dates.
    # Two B names, gross and two endpoint credits expressed as extra units.
    # Only nonnegative delays here, then a separate general-code control.
    runs = 0
    u = Q(3, 5)
    for factors in product((Q(1), Q(1, 4)), repeat=9):
        g = factors[0]*factors[1]*factors[2]
        z = (factors[3]*factors[4]*factors[5]*u +
             factors[6]*factors[7]*factors[8]*(1-u))
        stop, late = u/(u+(1-u)*z), u*g/(u*g+(1-u)*z)
        need((stop <= u <= late) == all(t == 1 for t in factors), "literal receipt")
        for lost in (0, Q(1, 8), Q(1, 2)):
            y, r = z/2, z*lost
            diff = (1-u)*y/(u*g+(1-u)*z)-(1-u)*(y-r)/(u+(1-u)*z)
            need(diff >= 0 and (diff == 0) == (lost == 0 and g == 1),
                 "positive contrast including clock motion")
            runs += 1

    # General code of §7.7с.6: swap the lengths at birth and add one unit
    # on BB. The two frequencies both pass, support and Kraft are preserved.
    lengths = (2, 3, 3, 4)
    extra = (1, 1, -1, 0)
    z = add(*(power(i+2*k) for i, k in zip(lengths, extra)))
    q = add(*(power(i+k) for i, k in zip(lengths, extra)))
    need(z == (1, 0) and q == add((1, 0), scale(-1, power(5))), "tilted code")
    need(add(power(2), power(1)) == (1, 0), "first code")
    need(add(*(power(i+(i == 4)) for i in lengths)) ==
         add((1, 0), scale(-1, power(6))), "second code")

    # Measure the changed feedback on the actual old detector. Read the existing
    # comparison with the tilted input in both orders without altering a command.
    from issued_score import rebill
    readings, codes = [], []
    def capture(frame, event, value):
        if (event == "return" and frame.f_code.co_name == "read_price" and
                frame.f_back.f_code is clock.whole_receipt.__code__ and value is not None):
            loc = frame.f_back.f_locals
            if frame.f_locals["expected"] is loc["tilted"]:
                readings.append(float(value))
                codes.append(rebill(loc, (add, scale, power, mul), clock.p, clock.z))
    old = sys.getprofile()
    unit = np.arange(4)
    normal = []
    try:
        sys.setprofile(capture)
        for turn, tail in enumerate([unit, np.array([0, 2, 1, 3])]):
            case = clock.complete_birth([unit, unit, tail], turn, mode="port")
            normal.append(float(clock.whole_receipt(case, turn)))
    finally:
        sys.setprofile(old)
    need(len(readings) == 2, "missing tilted code replay")
    step = -log1p(-clock.z)
    need(abs((normal[1]-normal[0])/step-264) < 2e-8, "both real passes")
    shifts = [float((x-y)/step) for x, y in zip(readings, normal)]
    need(min(map(abs, shifts)) > 1e-4, "a wrong payment changes feedback")
    return {"timing_cases": runs, "recodings": codes, "tilted_power": z, "tilted_mean": q,
            "two_pass_change_in_j1": round((normal[1]-normal[0])/step, 8),
            "feedback_shift_in_j1": [round(k, 8) for k in shifts]}


def coarse_moments():
    # Paired comparisons on the WHOLE name A or Bw. Work before division
    # to keep all of (a+b*p) exact, including the common price control.
    def dot(a, b):
        return add(*(mul(i, j) for i, j in zip(a, b)))

    def distance(a, b):
        cost = add(dot(a, a), scale(-2, dot(a, b)), dot(b, b))
        diff = [add(i, scale(-1, j)) for i, j in zip(a, b)]
        need(cost == dot(diff, diff), "coincidences reproduce the sum of squares")
        return cost

    trials = []
    for extra, e in [((0, 0, 0, 0), 0), ((0, 0, 0, 0), 1),
                     ((1, 1, 1, 1), 1), ((1, 1, -1, 0), 0)]:
        lengths = (2, 3, 3, 4)
        a, b = power(1), power(2)
        mu = [power(i) for i in lengths]
        after = [power(i+2*j) for i, j in zip(lengths, extra)]
        z, g = add(*after), power(2*e)
        q = add(a, mul(b, z))
        late = add(mul(a, g), mul(b, z))
        nominal = [a] + [mul(b, x) for x in mu]
        stop = [a] + [mul(b, x) for x in after]
        need(add(*nominal) == (1, 0) and add(*stop) == q, "same denominator")
        cost = distance([mul(x, q) for x in nominal], stop)
        change = add(mul(a, late), scale(-1, mul(mul(a, g), q)))
        need(change == mul(mul(mul(a, b), z), add((1, 0), scale(-1, g))),
             "e timing discrepancy")
        need((cost == (0, 0)) == (extra == (0,)*4), "detect the distorted B paths")
        need((cost == (0, 0) and change == (0, 0)) ==
             (extra == (0,)*4 and e == 0), "exact calibration")
        need((mul(a, g) == mul(a, late)) == (g == z), "late response alone")
        trials.append({"path_exponents": list(extra), "power": z, "clock_power": g,
                       "scaled_squared_distance": cost, "scaled_difference": change})
    return trials


def finite_gaps():
    # The price may amplify individual names under the aggregate code.
    # Deliberately include even non-codes for the linear estimate.
    r = Q(2, 3)
    count = 0
    for a in [Q(1, 5), Q(1, 2), Q(3, 4)]:
        w = [(1-a)*x for x in (Q(1, 4), Q(1, 4), Q(1, 2))]
        for f2 in product([r*r, r, 1, 1/r, 1/(r*r)], repeat=len(w)):
            q = a + sum(u*t for u, t in zip(w, f2))
            norm = (a-a/q)**2 + sum((u-u*t/q)**2 for u, t in zip(w, f2))
            for u, t in zip(w, f2):
                if t <= r:
                    need(norm >= (a*u*(1-r))**2/(a*a+(r*u)**2), "classical floor")
                    count += 1
            # Given the B lower test (or the original prefix bound),
            # the late threshold detects every loss on e.
            if all(t == 1 for t in f2):
                for g in [r*r, r, 1]:
                    need((a*g/(a*g+(1-a)) > a*r/(a*r+(1-a))) == (g == 1),
                         "strict threshold at r")
    # Loss of a fixed amount on exactly one rare B word. At depth m, the
    # required resolution cannot be uniform over unbounded alphabets.
    floors = []
    for m in (4, 8, 16, 32):
        p = paper.mp.mpf(2)/(paper.mp.sqrt(5)+1)
        w = p**(2*m+2)
        lo = (p*w*(1-p))**2 / (p*p+(p*w)**2)
        q = 1-w*(1-p)
        collision = p**2 + p**4*(p**2+p**4)**m
        loss = (w*(1-p)/q)**2 * (1-2*w+collision)
        need(lo <= loss < 2*lo, "order of the finite precision threshold")
        floors.append({"letters": m, "sufficient": f"{float(lo):.10g}",
                       "single_rare_loss": f"{float(loss):.10g}"})
    return {"detected": count, "gaps": floors}


def optimal_orders():
    # Exhaust ALL placements and precommitted orientations in a six-rank
    # group; compare minima to the absolute cardinality gap, also after
    # erasing a given number of interior questions chosen by an adversary.
    tested = 0
    for L, g in ((2, 1), (3, 1), (3, 2)):
        n = L*g
        interior = (1 << (n-g))-1
        results = {}
        for left, right, before in product(range(1 << n), repeat=3):
            # The two choices of m lead to the same error count per polarity.
            # A one in before means that b equals m before the submission.
            errors = ones((left ^ before) & interior) + \
                     ones((right ^ before) & interior)
            x, y = ones(left), ones(right)
            need(errors >= max(0, abs(x-y)-g), "arbitrary precommitted order")
            results[x, y] = min(results.get((x, y), 2*n), errors)
            tested += 1
        for (x, y), errors in results.items():
            need(errors == max(0, abs(x-y)-g), "achievable optimum")
            for r in range(n-g+1):
                need(max(0, errors-r) == max(0, abs(x-y)-g-r), "missing questions")
    return tested


def sparse_scale(markers):
    """(Ск68) at the actual two threshold schedules. Every third issue
    carries the sharp perturbation. The other issues are exactly flat."""
    checks = []
    for k in (15, 18, 19, 21, 24):
        n = 4**k
        r = 4**(k//3)
        m = n**6

        def scene(x):
            row = [0]*74
            row[0] = row[5] = row[10] = row[15] = row[64] = row[65] = m
            if k % 3 == 0:
                j = x[0]//2
                row[5] += round(Q(n**4*j*r, r*r+j*j))
            return tuple(row)

        exact = Q(round(Q(n**4*r, r*r+1)), 2*n**4) if k % 3 == 0 else Q(0)
        for power, s in ((2, isqrt(n)), (4, 2**(k//2))):
            T = n**12*s
            tau = Q(18, s)
            raw = clock.issued_differences(n, scene, markers, widths=(m, T))
            vals = [[Q(sign*int(d)*n**8, 32*(2*T)**4)
                     for sign, d in zip((-1, 1), row)] for row in raw]
            need(vals[29] == [exact, exact], "both signed readings at the true width")
            need(len(vals) == 74, "keep all companion rows")
            if k % 3:
                need(max(abs(z) for row in vals for z in row) <= tau, "flat issue")
            need((exact > tau) == (k >= 18 and k % 3 == 0 and power == 2),
                 "separate pointwise feasibility from vanishing action")
            checks.append({"k": k, "s": s, "link_29_over_tau": float(exact/tau)})
    return checks


def signed_rows(markers=None):
    # Work in the native ordering of (e,K,ell,y). Every numerator is
    # calculated by the original issued_differences on both endpoints.
    # Counts use a common multiplicity q=1, with D_2 kept explicitly.
    paper.mp.dps = 92
    if markers is None:
        markers = clock.literal_retention()
    D = 11*13*(11+13)
    result = []
    for kind in ("extra", "line", "circle", "transverse", "radiation"):
        for n in (64, 256, 1024, 4096):
            T = n**12*isqrt(n)
            L = 16*T
            raw = clock.issued_differences(n, issued_base(kind, n), markers,
                                           widths=(n**6, T))
            need(len(raw) == 74 and all(len(row) == 2 for row in raw), "signed dimensions")
            for side in (8, 16):
                N = (n//side)**4
                g = 288*D*L**3*N
                tau = Q(73728*N*n**8, T)
                need(tau*L == (288 if side == 8 else 18)*n**12, "window volume")
                vals, gaps, record = [], [], []
                for row, pair in enumerate(raw):
                    group, probes = [], []
                    for sign, dy in zip((-1, 1), pair):
                        x = Q(sign*int(dy)*n**8, 32*(2*T)**4)
                        dK = abs(int(dy))*D
                        need(dK % 32 == 0, "even polarities")
                        H = dK//32
                        need(H <= L*g and abs(x) == tau*H/g, "correct gain and count")
                        failed = max(0, H-g)
                        gap = Q(failed, 2*L*g)
                        need(2*L*tau*gap == max(0, abs(x)-tau), "minimum gap")
                        if side == 16:
                            need((last_interior(n, T, x) > 0) == (gap > 0), "old control")
                        if row in (0, 64, 65) and kind == "extra":
                            target = -Q(15, 16) if row == 0 else -Q(15, 8)
                            need(abs(x-target) < Q(1, n*n), "nonstationary branch")
                        group.append(abs(x))
                        probes.append(gap)
                        record.append((row, sign, x, gap))
                    vals.append(group)
                    gaps.append(probes)
                mean = sum(map(sum, vals))/148
                peak = sum(map(max, vals))/74
                signal = sum(map(sum, gaps))/148
                need(2*L*tau*signal <= mean <= tau+2*L*tau*signal,
                     "one marginal recovers average magnitude")
                need(mean <= peak <= 2*mean, "both signs before the norm")
                failed_rows = sorted({r for r, _, x, gap in record if gap})
                if kind == "extra":
                    need(failed_rows == sorted(j for j, expected in
                         [(0, Q(15, 16)), (5, Q(15, 16)), (10, Q(15, 16)),
                          (15, Q(15, 16)), (64, Q(15, 8)), (65, Q(15, 8))]
                         if expected > tau), "all nonzero limiting coordinates")
                if kind in ("line", "transverse"):
                    need(not failed_rows, "recovery with matter")
                e = min(gaps[64])
                result.append({"profile": kind, "n": n, "side": "1/"+str(side),
                               "tau": str(tau), "failed": failed_rows,
                               "rank_cost": budget(record, tau, g, n),
                               "mean_abs": f"{float(mean):.11g}",
                               "least_gap_average": f"{float(signal):.11g}",
                               "ell0_smallest_gap": f"{float(e):.11g}",
                               "omitted_from_mean": f"{float(mean-2*L*tau*signal):.11g}"})
    return result


def main():
    paper.mp.dps = 92
    with contextlib.redirect_stdout(io.StringIO()):
        markers = clock.literal_retention()
        evidence = {"controls": truth_table(), "physical": physical_exchange(),
                    "timing": price(), "collisions": coarse_moments(),
                    "finite": finite_gaps(),
                    "order_trials": optimal_orders(), "scale": sparse_scale(markers),
                    "signed": signed_rows(markers)}
    print(json.dumps(evidence, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
