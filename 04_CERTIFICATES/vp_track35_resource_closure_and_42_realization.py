#!/usr/bin/env python3
"""Track 35. Finite channel, slope, threshold and linear-functional checks.

Research draft. The available messages and the required distinctions
are hypotheses. The 42 coordinates are supplied independently of the
radial parameters. Matching the index counts gives no identification
with the reviewed physical measurements, sources or family.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Assertions are required. Run without -O.")

from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, permutations, product
import math
from pathlib import Path
import re
from typing import Callable, NamedTuple

from vp_track23_einstein_maxwell_spectral_a4 import check_source, strip_comments
from vp_track28_condensed_liquid_propinquity import finite_real
from vp_track33_two_verifier_condensed_gr_finish import allocations, check_radial, reading

ROOT = Path(__file__).resolve().parent.parent
CONDENSED = ROOT / "03_FORMALIZATION/D0/Condensed"
LEAN_35A = CONDENSED / "ResourceClosedChannelBound.lean"
LEAN_35B = CONDENSED / "CondensedGRFinish42Realization.lean"

THEOREMS_35A = (
    "binary_overflow_channel_strictly_below_ternary",
    "header_channel_below_ternary_of_le",
    "fixed_header_channel_below_ternary_eventually",
    "correlated_refinement_capacity_threshold",
    "resource_closed_single_channel_kills_hidden1",
    "header_channel_collision_of_le",
    "resource_closed_with_bounded_header_kills_hidden1",
    "monotone_kink_sum_eq_boundary_diff",
    "twice_kink_count_eq_boundary_diff",
    "kink_count_zero_iff_boundary_slopes_equal",
    "opposite_jumps_same_boundary",
    "free_side_bit_per_site_restores_sr",
    "late_slice_separates",
    "late_pair_attains",
    "late_feasible_iff",
    "late_message_lower",
    "late_exact_size",
    "late_binary_rigidity",
    "late_price_only_iff",
)

THEOREMS_35B = (
    "twoVerifier74ProbeReading_possible_iff",
    "twoVerifier74ProbeReading_bound_iff",
    "directional_74_probes_separate_components",
    "condensedGR42Stage_nonzero_leakage",
    "condensedGRFinish42_solves_iff",
    "condensedGR42Reports_repeat",
    "condensedGR42Reports_eq_of_abs",
    "condensedGRFinish42_issued_iff",
    "condensedGR42Reports_of_issued",
    "condensedGRFinish42_admission",
    "condensedGRFinish42_limits",
    "condensedGRFinish42_realization",
    "condensedGRFinish42_stationary_iff",
    "condensedGR42_opposite_issued",
    "condensedGR42_no_source_basis_decoder",
    "condensedGR42_no_paid_decoder",
    "condensedGR42_issued_gap",
    "condensedGR42_issued_weighted_gap_zero",
    "condensedGR42_same_reports_distinct_stationarity",
    "offShell_42_kottler_defect_rejected",
    "constant_leakage42_breaks_small_work",
    "threshold_determines_zero_iff",
    "singleton_threshold_not_scales",
    "threshold_determines42_stationarity_iff",
    "condensedGR42_single_threshold_insufficient",
    "finite_prefix_threshold_scales",
    "decay_requires_many_answers",
    "finite_feedback_misses_decay",
    "decay_budget_tends_to_infinity",
    "reciprocal42_stationary_iff",
    "finite_feedback_misses42_stationarity",
    "delayed42Bit_at",
    "delayed42_stationary_iff",
    "blockRegister42_le",
    "delayed42Bit_from_register",
)


def check_lean_sources() -> None:
    lemmas = ("probeToComponent_primary", "einsteinSource42_apply", "einsteinSource42_norm_le",
              "einsteinSource42_basis", "abs_le_einsteinSource42_norm",
              "condensedGR42Stage_sub_eq", "condensedGR42Stage_paid_on_lift")
    definitions = (
        "probeToComponent", "componentPrimaryProbe", "twoVerifier74ProbeReading",
        "proj42", "lift42", "leakage42",
        "einsteinSource42", "condensedGR42Stage", "condensedGR42_rowReadout",
        "condensedGRFinish42Family", "condensedGR42Reports", "condensedGR42Paid",
        "ThresholdScales", "ThresholdDeterminesZero", "ThresholdDetermines42Stationarity",
        "DetectsDecay", "reciprocal42Tape", "delayed42Bit",
        "passCount42", "blockRegister42",
    )
    for path, required in ((LEAN_35A, THEOREMS_35A), (LEAN_35B, THEOREMS_35B)):
        check_source(str(path), required + (lemmas if path == LEAN_35B else ()))
        code = strip_comments(path.read_text(encoding="utf-8"))
        assert not re.search(r"\bnative_decide\b", code), path
        for name in required:
            assert re.search(rf"^\s*theorem\s+{re.escape(name)}\b", code, re.M), name
        if path == LEAN_35A:
            for name in ("LateCorrect", "LocalSeparation"):
                assert re.search(rf"^def {name}\b", code, re.M), name
        if path == LEAN_35B:
            for name in definitions:
                assert re.search(rf"^\s*(?:noncomputable\s+)?def\s+{name}\b", code, re.M), name
            for name in ("Curved42DEinsteinState", "CondensedGR42Tape"):
                assert re.search(rf"^\s*structure\s+{name}\b", code, re.M), name
            assert re.search(r"theorem\s+condensedGRFinish42_realization\b[^=]*:=\s*"
                             r"sameFamily_of_row_error\b", code)


def check_resource_closed_capacity_bounds() -> None:
    # Cardinality calculations assume the given input set and channel.
    assert 2**0 == 3**0 == 4**0
    for n in range(1, 25):
        assert 2**n < 3**n < 4**n
        assert 2**n * 2**n == 4**n

    for c in [1, 2, 4, 8, 16]:
        for n in range(2 * c, 2 * c + 10):
            assert c * (2**n) < 3**n
            # Two different inputs collide using a cyclic header and n low bits.
            def message(x):
                return (x >> n) % c, tuple(bool(x & (1 << j)) for j in range(n))

            assert message(0) == message(c << n)
    # Both outcomes are possible below the sufficient cutoff N=2C.
    assert 2 * 2**1 > 3**1 and 2 * 2**2 < 3**2

    for n in range(6):
        states = tuple(product(range(3), repeat=n))
        paired = {tuple((x == 1, x == 2) for x in state) for state in states}
        assert len(paired) == 3**n
        assert {tuple(int(a) + 2*int(b) for a, b in word) for word in paired} == set(states)
        assert len({tuple(a for a, _ in word) for word in paired}) == 2**n
        if n:
            assert tuple((False, False) for _ in range(n)) in paired
            assert tuple((False, True) for _ in range(n)) in paired
    # If all ternary coordinates repeat one symbol, two bits already suffice.
    assert len({(x,)*2 for x in range(3)}) <= 2**2 < 3**2

    flat = [3, 3, 3, 3, 3]
    assert all(flat[i + 1] == flat[i] for i in range(len(flat) - 1))
    assert flat[-1] == flat[0]

    kinked = [3, 3, 5, 5, 7]
    jumps = [kinked[i + 1] - kinked[i] for i in range(len(kinked) - 1)]
    assert all(j in (0, 2) for j in jumps)
    assert sum(jumps) == kinked[-1] - kinked[0] == 4
    assert kinked[-1] != kinked[0]
    assert jumps.count(2) == 2

    for length in range(1, 6):
        for slopes in product((-1, 0, 1, 3), repeat=length):
            steps = [slopes[i+1]-slopes[i] for i in range(length-1)]
            span = slopes[-1]-slopes[0]
            assert sum(steps) == span
            changes = sum(x != 0 for x in steps)
            if all(x >= 0 for x in steps):
                assert (changes == 0) == (span == 0)
            if set(steps) <= {0, 2}:
                assert 2*changes == span  # M1_LEDGER_RU §29 (70)
    # Equal endpoints allow cancellation. A growing sequence with a jump
    # of four has one kink, so the count formula needs the step restriction.
    opposite = (0, 2, 0)
    assert opposite[0] == opposite[-1] and opposite[0] != opposite[1]
    assert 2*sum(x != 0 for x in (0, 4)) != sum((0, 4))


def ledger77(n):
    """Commands on the selected sites of (72), (77). Use h as the unit."""
    rows = {}
    for e in product((0, 1), repeat=n):
        commands = []
        for sigma, tau in product(product((-1, 1), repeat=n), repeat=2):
            price = []
            for i in range(n):
                # X/h before the knot. Z/(h/4) uses the far end only at minus.
                x = -6*i
                z = x if sigma[i] == 1 else x - 2*e[i]
                gap = abs(x-z + sigma[i]-tau[i])
                assert gap in (0, 2)
                y = gap // 2
                table = (0, 1, 0, 1) if e[i] else (0, 1, 1, 0)
                assert y == table[2*(sigma[i] < 0) + (tau[i] < 0)]
                if sigma[i] < 0:
                    assert (tau[i] > 0) == (e[i] ^ y)
                else:
                    assert (tau[i] < 0) == y
                price.append(y)
            commands.append((sigma, tau, tuple(price)))
        assert len(commands) == 4**n
        assert len({y for s, _, y in commands if s == (-1,)*n}) == 2**n
        rows[e] = commands
    return rows


def joint_minimum(rows, old):
    # A single message selects one table of answers. Each command row
    # constrains that table only at the questions its readers can ask.
    # Each bit marks a row. Minimize the number of tables whose union
    # covers every row. Overlaps are allowed, with no imposed message layout.
    requirements = {}
    # Sorting only orders the exact search (all minus first per price).
    inputs = sorted((price, sigma, tau, old[e]) for e in old for sigma, tau, price in rows[e])
    for k, (price, sigma, tau, observations) in enumerate(inputs):
        for i, y in enumerate(price):
            requirements.setdefault(("price", i), [0, 0])[y] |= 1 << k
            key = (i, observations[i], sigma[i])
            requirements.setdefault(key, [0, 0])[tau[i] > 0] |= 1 << k
    full = (1 << len(inputs)) - 1
    # Each answer excludes the rows requiring its opposite. A question
    # with only one required answer need never exclude additional rows.
    masks = {full}
    for pair in requirements.values():
        masks = {m & ~bad for m in masks for bad in (pair if m & pair[0] and m & pair[1] else (0,))}
    # Subsets never improve a cover.
    maximal = []
    for m in sorted(masks, key=lambda x: bin(x).count("1"), reverse=True):
        if all(m & ~larger for larger in maximal):
            maximal.append(m)

    @lru_cache(None)
    def options(first):
        return tuple(m for m in maximal if first & m)

    @lru_cache(None)
    def cover(left):
        if not left:
            return 0
        first = left & -left
        return 1 + min(cover(left & ~m) for m in options(first))

    return cover(full)


def conflict_colors(old):
    # Independent graph search on old words only.
    words = tuple(old)
    edges = {(u, v) for u, v in combinations(words, 2)
             if any(u[i] != v[i] and old[u][i] == old[v][i] for i in range(len(u)))}

    def fits(k, labels):
        if len(labels) == len(words):
            return True
        v = words[len(labels)]
        blocked = {color for u, color in labels.items() if (u, v) in edges}
        return any(fits(k, {**labels, v: c}) for c in range(k) if c not in blocked)

    return next(k for k in range(1, len(words)+1) if fits(k, {}))


def check_sender(rows):
    # The sender sees Y and g(e). Sending that entire pair is the most
    # informative option at unrestricted capacity. Try every binary g.
    crossed = {e: e[::-1] for e in rows}
    for labels in product((0, 1), repeat=len(rows)):
        g = {e: labels[k] for k, e in enumerate(rows)}
        for old in (crossed, {e: e for e in rows}, {e: (0, 0) for e in rows}):
            separates = all(g[u] != g[v] or old[u][i] != old[v][i] or u[i] == v[i]
                            for u, v in combinations(rows, 2) for i in range(2))
            answers_by_key = {}
            for e, commands in rows.items():
                for sigma, tau, price in commands:
                    for i in range(2):
                        key = (price, g[e], i, old[e][i], sigma[i])
                        answers_by_key.setdefault(key, set()).add(tau[i])
            assert all(len(values) == 1 for values in answers_by_key.values()) == separates
            if old == crossed and not any(labels):
                assert answers_by_key.get(((0, 0), 0, 0, 0, -1)) == {-1, 1}

    # With crossed observations and constant g, the first reader has
    # the same old zero, both first signs are minus and the prices coincide.
    for e in ((0, 0), (1, 0)):
        assert e[1] == 0
        assert ((-1, -1), (2*e[0]-1, -1), (0, 0)) in rows[e]
    # With parity, each reader recovers its missing bit from one old bit.
    for e, commands in rows.items():
        parity = e[0] ^ e[1]
        for sigma, tau, price in commands:
            for i in range(2):
                bit = parity ^ e[1-i]
                assert bit == e[i]
                expected = 1 - 2*price[i] if sigma[i] > 0 else 2*(bit ^ price[i]) - 1
                assert expected == tau[i]


def check_local_records():
    # Every nonempty D on two sites. Local information is fixed before
    # the commands. The price reader receives no old value.
    rows = ledger77(2)
    check_sender(rows)
    for size in range(1, 5):
        for domain in combinations(rows, size):
            costs = []
            for old in ({e: e for e in domain}, {e: e[::-1] for e in domain},
                        {e: (0, 0) for e in domain}):
                cost = joint_minimum(rows, old)
                assert cost == 4*conflict_colors(old)
                costs.append(cost)
            # The third case recovers the no-access cost from §31,
            # matching (57) despite the different command rule in §26.
            assert costs[0] == 4 and costs[2] == 4*size
            if size == 4:
                assert costs == [4, 8, 16]

    # On these correlated words the conflicts form a five-cycle.
    # Pairwise incompatible sets have size at most two.
    rows = ledger77(3)
    old = {e: (e[0], e[0] | (e[1] & e[2]), sum(e) % 2) for e in tuple(rows)[:5]}
    assert conflict_colors(old) == 3 and joint_minimum(rows, old) == 24
    full = {e: (e[1], e[2], e[0]) for e in rows}
    assert joint_minimum(rows, full) == 8*conflict_colors(full) == 32

    # All permutations through four sites, including fixed points.
    for n in range(1, 5):
        words = tuple(product((0, 1), repeat=n))
        for p in permutations(range(n)):
            kept, omitted = set(), set()
            for i in range(n):
                if i in kept or i in omitted:
                    continue
                omitted.add(i)
                j = p[i]
                while j != i:
                    kept.add(j)
                    j = p[j]

            # Send Y plus one adjacent XOR per retained edge. A local
            # decoder has only this payload and e[p[i]] to recover e[i].
            decoder = {}
            tags = set()
            for e in words:
                tag = tuple(e[i] ^ e[p[i]] for i in sorted(kept))
                tags.add(tag)
                for i in range(n):
                    assert decoder.setdefault((tag, i, e[p[i]]), e[i]) == e[i]
            # Fix one coordinate per cycle. Any two remaining words must
            # conflict, giving the matching lower bound at each price.
            clique = [e for e in words if not any(e[i] for i in omitted)]
            for u, v in combinations(clique, 2):
                assert any(u[i] != v[i] and u[p[i]] == v[p[i]] for i in range(n))
            assert len(clique) == len(tags) == 2**(n-len(omitted))
            assert 2**n*len(tags) == 2**(2*n-len(omitted))


ZERO = (0,)*42
ONES = (1,)*42
PARAMS = (1, F(3, 10), 4)
QUESTIONS = tuple(product(range(74), (False, True)))
READINGS = (reading(1, 0, 0), reading(1, 0, 1))


class Tape(NamedTuple):
    params: tuple
    seq: Callable[[int], tuple]


def vector42(v):
    if len(v) != 42 or not all(map(finite_real, v)):
        raise ValueError("expected 42 finite coordinates")
    return tuple(map(F, v))


def component(j):
    if type(j) is not int or not 0 <= j < 74:
        raise ValueError("invalid probe")
    return j % 42


def answers(e, n):
    """Return the full reading for each address and sign on the sole copy."""
    if type(n) is not int or n < 0:
        raise ValueError("invalid stage")
    e = vector42(e)
    edge = F(1, n+1)
    # The sign argument is unused in the Lean question.
    return {(j, sign): READINGS[abs(e[component(j)]) <= edge] for j, sign in QUESTIONS}


def rejected(reports):
    assert len(reports) == 148 and set(reports) == set(QUESTIONS)
    assert all(reports[i, False] == reports[i, True] for i in range(74))
    assert all(reports[42+i, False] == reports[i, True] for i in range(32))
    failed = set()
    for key, record in reports.items():
        size, sets = record
        left, right, budget = map(len, sets)
        possible = bool(allocations(record))
        assert possible == (left <= right + budget and right <= left + budget)
        assert (size, left, right, budget) == (2 + int(possible), 1, 0, int(possible))
        if not possible:
            failed.add(key)
    return failed


def stage(e, w, u, leakage):
    """At unit gain compare the source on w and full price on (w,u)."""
    e, w = vector42(e), vector42(w)
    if not all(map(finite_real, (u, leakage))):
        raise ValueError("invalid apparatus data")
    pulled = sum(e[i]*w[i] for i in range(42))
    coefficients = e + (F(leakage),)
    variation = w + (F(u),)
    paid = sum(coefficients[i]*variation[i] for i in range(43))
    return pulled, paid


def weighted_norm(e, tail):
    # On the sup-norm cube the sign vector attains the sum of absolute
    # coefficients. The lift w -> (w,0) preserves the norm, so the weight is 2.
    e = vector42(e)
    if not finite_real(tail):
        raise ValueError("invalid leakage coefficient")
    tail = F(tail)
    vertex = tuple(1 if x >= 0 else -1 for x in e)
    source = sum(map(abs, e))
    assert max(map(abs, e)) <= source <= 42*max(map(abs, e))
    assert stage(e, vertex, 0, tail) == (source, source)
    pull, paid = stage(e, vertex, 1 if tail >= 0 else -1, tail)
    assert pull == source and paid == source + abs(tail)
    return 2*paid


def check_weighted_norm():
    # The stage tapes use positive leakage. Also test the helper on signed
    # coefficients and compare with all vertices of the active subcube.
    assert weighted_norm(ZERO, F(-1, 3)) == F(2, 3)
    for x, y in ((0, 0), (2**53, -1.0), (-0.1, F(1, 3))):
        e = (x, y) + ZERO[2:]
        for t in (0, F(-1, 2), F(1, 2), 0.1):
            maximum = max(abs(F(x)*a + F(y)*b + F(t)*c)
                          for a, b, c in product((-1, 1), repeat=3))
            assert weighted_norm(e, t) == 2*maximum


def check_tapes():
    # The two issued examples attain the threshold for every n. At gain
    # one the same variation (ones, 1) tests both sources and full prices.
    positive = Tape(PARAMS, lambda n: (F(1, n+1),)*42)
    negative = Tape(PARAMS, lambda n: (F(-1, n+1),)*42)
    zero = Tape(PARAMS, lambda n: ZERO)
    constant = Tape(PARAMS, lambda n: (1,) + ZERO[1:])
    # The initial 1 sits on the threshold. From n=1 on, both this
    # shrinking component and the constant 1 strictly exceed it.
    shrinking = Tape(PARAMS, lambda n: (min(1, F(2, n+1)),) + ZERO[1:])
    assert positive.params == negative.params == zero.params == constant.params == shrinking.params
    assert check_radial(*positive.params)[1] > 0

    for n in (*range(20), 40, 1100, 100000):
        edge, tail = F(1, n+1), F(1, 2**n)
        a, b = positive.seq(n), negative.seq(n)
        assert a == tuple(-x for x in b) and min(a) == max(a) == edge
        same = answers(a, n)
        assert same == answers(b, n) == answers(zero.seq(n), n)
        assert not rejected(same)
        assert all(same[j, False] == same[j, True] == reading(1, 0, 1) for j in range(74))

        src_a, price_a = stage(a, ONES, 1, tail)
        src_b, price_b = stage(b, ONES, 1, tail)
        assert src_a == 42*edge == -src_b
        assert price_a - src_a == price_b - src_b == tail > 0
        assert price_a - price_b == src_a - src_b == 84*edge > 0
        for e, expected in ((a, edge), (b, -edge)):
            assert stage(e, (1,) + ZERO[1:], 0, tail) == (expected, expected)
        assert weighted_norm(a, tail) == weighted_norm(b, tail) == 84*edge + 2*tail
        # The zero tape has only the apparatus term. A constant unit
        # component instead gives weighted price at least 2 at every stage.
        z, c, shrinking_e = zero.seq(n), constant.seq(n), shrinking.seq(n)
        assert stage(z, ONES, 1, tail) == (0, tail)
        assert stage(c, ONES, 1, tail) == (1, 1 + tail)
        assert weighted_norm(z, tail) == 2*tail
        assert weighted_norm(c, tail) == 2 + 2*tail > 2
        # Constant and shrinking have identical reading records. Only the
        # second has a vanishing weighted price. Both fail issuance at n=1.
        off = answers(c, n)
        assert off == answers(shrinking_e, n)
        assert rejected(off) == (set(product((0, 42), (False, True))) if n else set())
        assert (off == same) == (n == 0)
        assert weighted_norm(shrinking_e, tail) <= 4*edge + 2*tail


def block_bits(seq, levels):
    """One output per tick. Two data registers with level-dependent ranges."""
    previous = current = 0
    yield 0  # Ignore the initial sample.
    for n in range(1, 2**len(levels)):
        j = n.bit_length()-1
        offset = n - 2**j
        if offset == 0:
            previous, current = current, levels[j]
        x = max(map(abs, vector42(seq(n))))
        rank = max((k for k in range(1, levels[j]+1) if x <= F(1, k)), default=0)
        current = min(current, rank)
        assert 0 <= current <= levels[j]
        assert 0 <= previous <= (levels[j-1] if j else 0)
        yield int(offset+1 <= previous)


def check_block_readout():
    # Compare a finite trace against direct tests on whole blocks. The
    # last output block drains the preceding data. No limit is tested.
    levels = tuple(1 + j//2 for j in range(8))
    assert all(1 <= levels[j] <= j+1 for j in range(len(levels)))
    assert all(levels[j-1] <= levels[j] for j in range(1, len(levels)))

    def compare(seq):
        ticks = []

        def observe(n):
            ticks.append(n)
            return seq(n)

        actual = tuple(block_bits(observe, levels))
        expected = [0]*len(actual)
        assert len(actual) == 2**len(levels)
        assert ticks == list(range(1, len(actual)))
        assert all(type(bit) is int and bit in (0, 1) for bit in actual)
        for j, cap in enumerate(levels[:-1]):
            start, end = 2**j, 2**(j+1)
            peak = max(abs(x) for n in range(start, end) for x in seq(n))
            for k in range(1, cap+1):
                expected[end+k-1] = int(k*peak <= 1)
        assert actual == tuple(expected)
        return actual

    # These two tapes fail the original coordinate-zero question alike.
    # The block reader sees x_n directly, which is an extra observation.
    def shrinking(n):
        return (F(2, n+1),) + ZERO[1:]

    def persistent(n):
        return (2,) + ZERO[1:]

    for n in (0, 1, 2, 7, 8, 127):
        assert answers(shrinking(n), n) == answers(persistent(n), n)
    assert not any(compare(persistent))
    passing = compare(shrinking)
    assert passing == compare(lambda n: ZERO)
    assert passing == compare(lambda n: ZERO if n else (999,)*42)
    assert passing[128:133] == (1, 1, 1, 1, 0)

    # A last-tick violation, equality on the next last tick, then a
    # first-tick violation. Both signs enter through the sup norm.
    half = F(1, 2)
    above = half + F(1, 2**80)
    samples = {7: -above, 15: -half, 16: above, 32: F(1, 3)}
    bits = compare(lambda n: ZERO[:-1] + (samples.get(n, 0),))
    assert bits[8:11] == (1, 0, 0)
    assert bits[16:19] == (1, 1, 0)
    assert bits[32:36] == (1, 0, 0, 0)
    assert bits[64:68] == (1, 1, 1, 0)


def check_row(n):
    # The p=1/2 witness is a singleton at the cut. Choose exact squares
    # for the apparatus coordinate so the half-power budget is rational.
    weights = [F(1, 2**j) for j in range(n+3)]
    tail = weights[n]
    assert max(weights[n:]) == tail == F(1, 2**n)
    assert stage(ZERO, ZERO, 1, tail) == (0, tail)
    e = (1, -1) + ZERO[2:]
    for sign, root in product((-1, 1), (F(0), F(1, 2), F(2, 3), F(1))):
        u = sign * root**2
        assert max(max(map(abs, ONES)), abs(u)) == 1
        row = [u if j == n else F(0) for j in range(len(weights))]
        budget = [root if j == n else F(0) for j in range(len(weights))]
        assert all(budget[j]**2 == abs(row[j]) for j in range(len(weights)))
        for cut in range(len(row)+1):
            assert sum(budget[:cut]) == (root if cut > n else 0) <= 1
        terms = [weights[j]*row[j] for j in range(len(weights))]
        actual = sum(terms) - sum(terms[:n])
        pulled, paid = stage(e, ONES, u, tail)
        assert pulled == 0 and paid - pulled == actual == tail*u
        assert abs(actual) == tail*sum(budget)**2 <= tail
        if u:
            assert sum(terms[n+1:]) == 0 != actual
    # A constant positive error would already persist on (0,1).
    for c in (F(1, 10), F(1)):
        pull, paid = stage(e, ZERO, 1, c)
        assert 2*abs(paid-pull) == 2*c > c


def check_invalid_inputs():
    for f, args in (
        (component, (74,)), (component, (-1,)), (component, (False,)),
        (answers, (ZERO, True)), (answers, (ZERO, -1)), (answers, (ZERO[:-1], 0)),
        (answers, (ZERO + (1,), 0)), (answers, ((math.nan,)+ZERO[1:], 0)),
        (stage, (ZERO, ZERO[:-1], 1, 1)), (stage, (ZERO, ZERO, math.inf, 1)),
        (stage, (ZERO, ZERO, 1, math.nan)),
        (weighted_norm, (ZERO, False)), (weighted_norm, (ZERO, math.inf)),
        (weighted_norm, ((math.nan,) + ZERO[1:], 1)),
    ):
        try:
            f(*args)
        except ValueError:
            continue
        raise AssertionError(f"invalid input accepted by {f.__name__}")


def check_42_component_74_probe_realization() -> None:
    # Each primary address must select its own component. The 32 extra
    # addresses repeat the first 32 tests on the same vector.
    covered = {j % 42 for j in range(74)}
    assert covered == set(range(42))
    double_checked = [mu for mu in range(42) if sum(1 for j in range(74) if j % 42 == mu) == 2]
    assert len(double_checked) == 32
    assert tuple(map(component, range(74))) == tuple(range(42)) + tuple(range(32))
    assert double_checked == list(range(32))

    M, Lam, r = 1.0, 0.3, 4.0
    f = 1.0 - 2.0 * M / r - (Lam / 3.0) * r**2
    fp = 2.0 * M / r**2 - (2.0 * Lam / 3.0) * r
    assert abs(r * fp + f - 1.0 + Lam * r**2) < 1e-14
    K = 48.0 * M**2 / r**6 + (8.0 / 3.0) * Lam**2
    assert K > 0.0
    exact_f, exact_K = check_radial(*PARAMS)
    assert exact_f == F(-11, 10) and exact_K == F(3, 256) + F(6, 25)
    assert math.isclose(f, exact_f, rel_tol=1e-14)
    assert math.isclose(K, exact_K, rel_tol=1e-14)
    assert check_radial(1, 0, 4)[1] > 0 == check_radial(0, 0, 4)[1]

    check_weighted_norm()
    check_tapes()
    check_block_readout()
    check_row(0)
    for n in range(1, 20):
        leakage = 0.5**n
        weighted_pull_bound = 84.0 / (n + 1)
        assert leakage > 0.0
        assert weighted_pull_bound > 0.0
        assert leakage == F(1, 2**n)
        assert math.isclose(weighted_pull_bound, F(84, n+1), rel_tol=1e-15)
        check_row(n)
    assert (1.0 + 1.0) * (0.5**40) < 1e-11
    assert 84.0 / 100001 < 1e-3
    assert 2*F(1, 2**40) < F(1, 10**11)
    assert F(84, 100001) < F(1, 1000)

    tol = 1.0 / 2.0
    mixed = tuple((-1)**i * F(i+1, 42) for i in range(42))
    assert answers(mixed, 1) == answers(tuple(map(abs, mixed)), 1)
    assert rejected(answers(mixed, 1)) == {(j, s) for j, s in QUESTIONS if j % 42 >= 21}
    for mu in range(42):
        defect = [1.0 if k == mu else 0.0 for k in range(42)]
        assert abs(defect[mu]) > tol
        for nu in range(42):
            if nu != mu:
                assert abs(defect[nu]) <= tol
        targets = {mu, mu+42} if mu < 32 else {mu}
        failed = set(product(targets, (False, True)))
        assert not rejected(answers(defect, 0))
        assert stage(mixed, defect, 0, F(1, 2)) == (mixed[mu], mixed[mu])
        for n in (1, 7):
            assert rejected(answers(defect, n)) == failed
            # The same basis vector also tests the source and its lift.
            assert stage(defect, defect, 0, F(1, 2**n)) == (1, 1)
        for sign in (-1, 1):
            outside = [F(0)]*42
            outside[mu] = sign*(F(1, 2) + F(1, 2**80))
            assert rejected(answers(outside, 1)) == failed
    check_invalid_inputs()


def main() -> None:
    check_lean_sources()
    check_resource_closed_capacity_bounds()
    check_local_records()
    check_42_component_74_probe_realization()
    print("PASS Track 35 finite channel, slope, 42-coordinate and 74-probe checks.")


if __name__ == "__main__":
    main()
