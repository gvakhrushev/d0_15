#!/usr/bin/env python3
"""Exact finite tests of the archive, the cost cut, composition and closed noise.

A reading and its error are doubled, so every comparison stays in Z[r].
The decoder sees only the budget, the measurement, the error bound and the bit.
"""

from bisect import bisect_left, bisect_right
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parents[1] / "d0_condensed_observations_2026-12-29"
sys.path.insert(0, str(SOURCE))
from check_observations import (  # noqa: E402
    Golden, ONE, PHI, POWER, R, ZERO, check, check_archive, check_cut, interval, labels, tape,
)
sys.path.pop(0)

TWO = Golden(2)


def cost(letter):
    check(letter in ("A", "B"), letter)
    return 1 if letter == "A" else 2


def cut(word, h):
    for i, letter in enumerate(word):
        if not h:
            return word[:i]
        h = max(0, h - cost(letter))
    check(h == 0, ("insufficient history", word, h))
    return word


@lru_cache(None)
def words(h):
    if h == 0:
        return ("",)
    return tuple(a + w for a in "AB" for w in words(max(0, h - cost(a))))


@lru_cache(None)
def plan(h):
    entries = words(h)
    bounds = [interval(w) for w in entries]
    return ({w: i % 2 for i, w in enumerate(entries)},
            [TWO * l for l, _ in bounds], [TWO * r for _, r in bounds])


def bit(h, word):
    return plan(h)[0][word]


def compatible(h, y2, eps2):
    _, lo, hi = plan(h)
    return range(bisect_left(hi, y2 - eps2), bisect_right(lo, y2 + eps2))


def decode(h, y2, b, eps2=ZERO):
    candidates = [words(h)[j] for j in compatible(h, y2, eps2) if j % 2 == b]
    check(len(candidates) == 1, ("inadmissible or ambiguous", h, y2, b, eps2, candidates))
    return candidates[0]


def transition(h, z2, b):
    """Return current observation and the new exact target state."""
    if h == 0:
        return "!", (h, z2, b)
    w = decode(h, z2, b)
    a, suffix = w[0], w[1:]
    k = max(0, h - cost(a))
    z2_next = PHI * z2 if a == "A" else PHI * PHI * (z2 - TWO * R)
    return a, (k, z2_next, bit(k, suffix))


def coarsen(h, z2, b):
    check(h > 0, "cannot coarsen level zero")
    decoded = decode(h, z2, b)
    return h - 1, z2, bit(h - 1, cut(decoded, h - 1))


def first_lifts():
    previous = 2
    for n in range(9):
        stage = (previous + 2)**2 + 2
        modulus = (stage + 1)**4
        lifts = (0, modulus)
        check(modulus < (stage + 2)**4 and all(v % modulus == 0 for v in lifts),
              ("projection collision", n))
        prefix = "A" * n  # every earlier projection of zero is again zero
        histories = [prefix + ("A" if v < modulus else "B") for v in lifts]
        answers = []
        for word in histories:
            h = n + 1
            state = (h, TWO * interval(word)[0], bit(h, word))
            for _ in range(n):
                letter, state = transition(*state)
                check(letter == "A", ("common prefix", n))
            answers.append(transition(*state)[0])
        check(answers == ["A", "B"], ("last program", n, answers))
        previous = stage
    print("h=1..9 | last insufficient archive level | separating program of length h-1")


def action_controls():
    tested = 0
    for h in range(9):
        for s in product("AB", repeat=h + 2):
            word = "".join(s)
            wanted = cut(word, h)
            remaining, actual = h, word
            for j in range(h + 3):
                seen = actual[0] if remaining else "!"
                expected = wanted[j] if j < len(wanted) else "!"
                check(seen == expected, ("clipped command", h, word, j))
                if remaining:
                    remaining = max(0, remaining - cost(seen))
                    actual = cut(actual[1:], h) + "A" * (h + 2)
            tested += 1
        shifted = "B" * (h + 2)
        clipped = cut(shifted, h) + "A" * (h + 2)
        check(clipped[h] != shifted[h], ("changed far tail", h))
    # Identity agrees on the only visible letter at h=1, and fails
    # after one action on AB... at h=2.
    for h in (1, 2):
        expected = cut("AB", h)
        actual = "A" * h
        check((actual == expected) == (h == 1), ("identity command", h))
    print("h=0..8 |", tested, "preparations | clipped action | identity fails at h=2")


def endpoints():
    checks = 0
    for h in range(13):
        for w in words(h):
            for endpoint_index, z in enumerate(interval(w)):
                state = (h, TWO * z, bit(h, w))
                # A program of j deletions followed by the sole test, for all
                # j up to h+2. This includes the empty program and repeated stops.
                for j in range(h + 3):
                    a, after = transition(*state)
                    check(a == (w[j] if j < len(w) else "!"), ("read", h, w, j))
                    if j >= len(w):
                        check(after == state, ("step after halt", h, w, j))
                    else:
                        u = w[j + 1:]
                        remaining = max(0, h - len(tape(w[:j + 1])))
                        check(after == (remaining, TWO * interval(u)[endpoint_index],
                                        bit(remaining, u)), ("step", h, w, j))
                    state = after
                    checks += 1
                state = (h, TWO * z, bit(h, w))
                for k in reversed(range(h)):
                    state = coarsen(*state)
                    check(state == (k, TWO * z, bit(k, cut(w, k))), ("tower", h, w, k))
                    check(decode(*state) == cut(w, k), ("read after coarsening", h, k, w))
    print("h=0..12 | both endpoints |", checks, "program answers | all coarsenings")


def extension_failure():
    for h in range(18):
        u = "A" * h
        left, right = u + "A", u + "B"
        z = interval(left)[1]
        check(z == interval(right)[0], ("adjacent branches", h))
        check(bit(h + 1, left) != bit(h + 1, right), ("fine bit", h))
        common = (h, TWO * z, bit(h, u))
        for v in (left, right):
            check(coarsen(h + 1, TWO * z, bit(h + 1, v)) == common, ("lift", h))
    check(interval("A")[1] == interval("B")[0] == R, "equal data")
    check(transition(1, TWO * R, 0) == ("A", (0, TWO, 0)), "A followed by B forever")
    check(transition(1, TWO * R, 1) == ("B", (0, ZERO, 0)), "B followed by A forever")
    print("h=0..17 | two fine inputs over one coarse pair | z alone fails both diagrams")


def errors():
    tested = 0
    for h in range(1, 19):
        entries = words(h)
        if h >= 2:
            check_cut(entries, h + 1)
        safe = POWER[h + 2] if h >= 2 else Golden(10**6)
        for i, w in enumerate(entries):
            # The extremal points of the noisy closed interval suffice here.
            l, r = interval(w)
            for y2 in (TWO * l - safe, TWO * r + safe):
                check(decode(h, y2, i % 2, safe) == w, ("closed input", w, y2))
                tested += 1
            check((r-l) <= POWER[h], ("minimax upper", w))
        check(interval("A" * h) == (ZERO, POWER[h]), ("minimax sharp", h))
        if h >= 2:
            middle = "A" * (h-1) + "B"
            l, r = interval(middle)
            check(r - l == POWER[h + 1], ("width", h))
            check(l + r == POWER[h-2], ("doubled midpoint", h))
            simultaneous = tuple(entries[j] for j in compatible(h, l + r, r - l))
            check(simultaneous == ("A" * h, middle, "A" * (h-2) + "B"), simultaneous)
            for assignment in product((0, 1), repeat=3):
                check(len(set(assignment)) < 3, "a bit cannot distinguish the three histories")
    print("h=1..18 |", tested, "noisy endpoints | sharp triples | minimax | h=1 arbitrary error")



def capacity_controls():
    # With the real-valued reading ranging over R, the set of possible
    # answers changes only at endpoints. Closed intervals include both
    # touching cylinders at equality. Compare two independent methods.
    cases = 0
    for h in range(10):
        cells = list(map(interval, words(h)))
        for eps2 in (ZERO, POWER[h + 2], POWER[h + 1], R, ONE):
            enlarged = [(TWO * a - eps2, TWO * b + eps2) for a, b in cells]
            events = {y for bounds in enlarged for y in bounds}
            fibres = [[i for i, (a, b) in enumerate(enlarged) if a <= y <= b]
                      for y in events]
            k = max(map(len, fibres))
            check(k == labels(cells, eps2), ("occupancy", h, eps2))
            for fibre in fibres:
                check(len({i % k for i in fibre}) == len(fibre),
                      ("residues", h, eps2, fibre))
            if k > 1:
                worst = max(fibres, key=len)
                check(len({i % (k-1) for i in worst}) < len(worst),
                      ("one label short", h, eps2))
            cases += 1
    print("h=0..9 |", cases, "precision/budget pairs | all closed events | rank mod K")


def criteria():
    # h=2, K in {1,2}. Determine feasibility by exhaustive assignments,
    # independently of the strict threshold and rank colouring.
    entries = list(map(interval, words(2)))
    rows = ["case,goal,two_labels,strict_precision"]
    for size in (1, 2):
        for name, eps2 in (("zero", ZERO), ("r4", POWER[4]),
                           ("r3", POWER[3]), ("one", ONE)):
            allowed = any(all(colours[i] != colours[j] or b + eps2 < c
                              for i, (_, b) in enumerate(entries)
                              for j, (c, _) in enumerate(entries) if i < j)
                          for colours in product(range(size), repeat=len(entries)))
            rows.append(f"K{size}_{name},{int(allowed)},{size-1},{int(eps2 < POWER[3])}")
    saved = Path(__file__).with_name("criteria.csv").read_text(encoding="utf-8")
    check(saved.splitlines() == rows, ("criterion table", rows))
    print("h=2 | independent truth table | 8 cases | 1 or 2 labels")


if __name__ == "__main__":
    check_archive()
    first_lifts()
    action_controls()
    endpoints()
    extension_failure()
    errors()
    capacity_controls()
    criteria()
    print("Finite checks only. No physical access, runtime or independence inferred.")
