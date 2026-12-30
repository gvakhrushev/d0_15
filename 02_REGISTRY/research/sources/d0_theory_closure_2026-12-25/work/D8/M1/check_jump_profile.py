"""Exact finite tests for the transfer from the two paid returns to #596.

Numbers in the interval solver are the original Golden values. For the
binary experiment we work in units of 1/3, including the admissible budget.
Nothing in this file assumes that a new detector is physically available.
"""
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] /
                       "d0_condensed_observations_2026-12-29"))
from check_observations import Golden, ONE, PHI, R, ZERO, check, interval, tape

S = R*R
TWO, THREE = Golden(2), Golden(3)
DIGITS = (-1, 0, 1)
CODES = {2: ("A", "B"), 3: ("AA", "AB", "B")}


def mean(a, b):
    return R*a + S*b


@lru_cache(None)
def ranges(data):
    """Breadth-first tree, with free values on the frontier."""
    n = len(data)
    bounds = [(-ONE, ONE)]*(2*n+1)
    for i in reversed(range(n)):
        a, b = bounds[2*i+1]
        c, d = bounds[2*i+2]
        y = Golden(data[i])
        lo = max(-ONE, y+mean(a, c))
        hi = min(ONE, y+mean(b, d))
        if hi < lo:
            return None
        bounds[i] = lo, hi
    return tuple(bounds)


def choose(data):
    bounds = ranges(data)
    x = [min(max(ZERO, bounds[0][0]), bounds[0][1])]
    for i, digit in enumerate(data):
        a, b = bounds[2*i+1]
        c, d = bounds[2*i+2]
        y = x[i] - Golden(digit)
        lo = max(a, (y-S*d)*PHI)
        hi = min(b, (y-S*c)*PHI)
        check(lo <= hi, "empty fibre in witness")
        u = min(hi, max(lo, ZERO))
        v = (y-R*u)*(PHI*PHI)
        check(c <= v <= d and y == mean(u, v), "bad witness")
        x.extend((u, v))
    return x


@lru_cache(None)
def choices(prefix):
    return tuple(i for i in DIGITS if ranges(prefix+(i,)) is not None)


def decode(source):
    out = ()
    while source:
        allowed = choices(out)
        code = CODES[len(allowed)]
        hit = [i for i, word in enumerate(code) if source.startswith(word)]
        check(len(hit) == 1, "ambiguous prefix")
        out += (allowed[hit[0]],)
        source = source[len(code[hit[0]]):]
    return out


def serial():
    family = {(): ""}
    degrees = {2: 0, 3: 0}
    for n in range(7):
        following = {}
        for data, prefix in family.items():
            allowed = choices(data)
            check(len(allowed) in CODES and 0 in allowed, "invalid degree")
            degrees[len(allowed)] += 1
            # The old frontier may take a value supplied by ANY unit solution.
            c = choose(data)[n]
            check((1 if c >= ZERO else -1) in allowed, "no second branch")
            for value, word in zip(allowed, CODES[len(allowed)]):
                following[data+(value,)] = prefix+word
        family = following
        check(all(n+1 <= len(w) <= 2*(n+1) and len(tape(w)) <= 3*(n+1)
                  for w in family.values()), "letter or cost overhead")
        check(all(decode(w) == data for data, w in family.items()), "decoder")
        cells = sorted(interval(w) for w in family.values())
        check(cells[0][0] == ZERO and cells[-1][1] == ONE and
              all(a[1] == b[0] for a, b in zip(cells, cells[1:])), "not a cut")
    check(set(family) == {d for d in product(DIGITS, repeat=7)
                          if ranges(d) is not None}, "missing input")
    check(all(degrees.values()), "must see both degrees")
    check(decode("AB") == (0,) and decode("B") == (1,), "root assignment")
    print("serial: 7 ternary positions,", len(family), "valid menus out of 2187;",
          degrees[2], "double and", degrees[3], "triple branches")
    return family


def finite_twin(family):
    """Hard signs through six levels, then a continuously liftable tail."""
    for data in family:
        values = choose(data)
        for i, d in enumerate(data):
            top, lower = ((-1, -1), (1, -1), (1, 1))[d+1]
            a, b = (TWO*values[j] for j in (2*i+1, 2*i+2))
            left, right = a+Golden(lower), b+Golden(lower)
            check(TWO*values[i]-mean(left, right) == Golden(top), "top sign")
            check(left-a == right-b == Golden(lower), "second sign")
            check(max(left, right) <= THREE and -THREE <= min(left, right), "inner budget")
            check(top+lower == 2*d, "sign recovery")
        for u in set(values[len(data):]):
            c = TWO*u
            for bit in (-ONE, ONE):
                odd = c-bit
                check(-THREE <= odd <= THREE, "tail budget")
                check(c-mean(odd, odd) == bit and odd-mean(c, c) == -bit, "tail pair")
    # A finite truncation cannot fix a root continuously on all unit data.
    for h in range(6):
        z = (0,)*(2**h-1)
        for sign in (-1, 1):
            data = z+(sign,)*(3*2**h)
            check(ranges(data)[0] == (Golden(sign), Golden(sign)), "forced root")
    print("twins: all admissible 6-level sign menus, both next signs; forced roots at 6 depths")


def radius_controls():
    """(83)-(84). Test the inequalities and centres, not the compactness argument."""
    # Coordinates in thirds. When two odd children receive the same sign,
    # measuring the jump itself misses the independent spread of their slopes.
    for digit in DIGITS:
        top, lower = ((-1, -1), (1, -1), (1, 1))[digit+1]
        for a, b in product((-ONE, ZERO, ONE), repeat=2):
            u = Golden(digit)+mean(a, b)
            if not -ONE <= u <= ONE:
                continue
            ev = TWO*u
            odd = tuple(TWO*v+Golden(lower) for v in (a, b))
            check(ev-mean(*odd) == Golden(top), "equation for exact readout")
            check(-TWO <= ev <= TWO and all(-TWO <= t-Golden(lower) <= TWO
                                             for t in odd), "radius 2/3")
    # At a zero jump, both extreme slopes occur; their paired lifts have
    # equal reported interval centres in both even and odd vertices.
    for h in range(1, 6):
        pair = []
        for sign in (-1, 1):
            data = (0,)*(2**h-1)+(sign,)*(3*2**h)
            x = choose(data)
            pair.append((TWO*x[0], TWO*x[1]-ONE))
        check(all(v-u == Golden(4) for u, v in zip(*pair)), "diameter in thirds")
    for m in range(1, 9):
        for n in range(1, 9):
            # a = 2 - 1/(m+1), b = 3n/2. Minimal integral height in (83).
            k = 3*n*(m+1)//2 + 1
            check(2*(k-1) <= 3*n*(m+1) < 2*k, "first admissible height")
            check(3*n*(m+1)+2*k*(2*m+1) < 4*k*(m+1), "strict diameter test")
    print("radius: paired centres within 2/3, 64 strict diameter thresholds by (83)")


def paid_controls():
    count = 0
    for size in range(6):
        for letters in product("AB", repeat=size):
            w = "".join(letters)
            for m in range(1, 7):
                u = w+"B"+"A"*m+"B"*(m-1)
                v = w+"A"+"B"*m+"A"*(m-1)
                check(u[size] != v[size] and len(u) == len(v), "lost old distinction")
                check(len(tape(u)) == len(tape(v)) == len(tape(w))+3*m, "open charge")
                ua, ub = interval(u)
                va, vb = interval(v)
                check(ub-ua == vb-va and va < ua, "weights or orientation")
                count += 1
    for h in range(1, 10):
        variation = ZERO
        for j in range(h):
            for letters in product("AB", repeat=j):
                w = "".join(letters)
                a, b = interval(w)
                left, middle = interval(w+"A")
                right, end = interval(w+"B")
                check((left, middle, end) == (a, right, b), "partition")
                variation += b-a  # three times the absolute prescribed jump
        check(variation == Golden(h), "variation lower bound")
    print("paid: %d balanced word pairs, equal open weights and different letters; H/3 through 9" % count)


def linked_inputs():
    """Use (77), keeping all commands free. Only the old centre family changes."""
    n = 7
    vectors = tuple(product((0, 1), repeat=3))
    linked = {tuple(sum(x*y for x, y in zip(a, v)) % 2 for v in vectors[1:])
              for a in vectors}
    check(len(linked) == n+1, "dimension of linked family")
    for i, j in combinations(range(n), 2):
        pairs = [(e[i], e[j]) for e in linked]
        check(all(pairs.count(p) == 2 for p in product((0, 1), repeat=2)), "pair not free")
    # With sigma all minus, each tau is available and Y determines the command
    # given the old e. This subset already attains the general upper bound.
    commands = tuple(product((-1, 1), repeat=n))
    for allowed in (linked, set(product((0, 1), repeat=n))):
        profiles = set()
        for e, tau in product(allowed, commands):
            y = tuple(int(t != 2*b-1) for t, b in zip(tau, e))
            check(tau == tuple((2*b-1)*(-1)**r for b, r in zip(e, y)), "decode tau")
            profiles.add((y, tau))
        check(len(profiles) == 2**n * len(allowed), "wrong profile count")
    check(2**n*len(linked) < 3**n < 4**n, "wrong side of the threshold")
    print("linked: 21 complete pair projections; 1024 < 2187 < 16384 profiles by (77)")


def jump_profile():
    family = serial()
    finite_twin(family)
    radius_controls()
    paid_controls()
    linked_inputs()


if __name__ == "__main__":
    jump_profile()
