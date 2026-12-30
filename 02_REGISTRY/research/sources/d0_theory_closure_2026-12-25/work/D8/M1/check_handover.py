"""Check HANDOVER_RU.md on the existing D8 receiver, including possible refusals."""

from argparse import ArgumentParser
from fractions import Fraction
from itertools import product
from math import isqrt

import check_repeat_origin as prior
from check_repeat_origin import need, times, total

BITS = (0, 1)
PAIRS = set(product(BITS, repeat=2))
DIAGONAL = {(0, 0), (1, 1)}


def letter(x):
    return (x >> 8) & 1


def preimages(rel, y):
    return {x for x, z in rel if z == y}


def independent_pairs(rel):
    """For each *observed* pair, compute possible old equality bits."""
    return {(u, v): {int(a == b) for a in preimages(rel, u) for b in preimages(rel, v)}
            for u, v in PAIRS}


def supports():
    """Check all binary relations with diagonal and a three-value exception."""
    for extra in product(BITS, repeat=2):
        rel = DIAGONAL | {pair for pair, keep in zip(((0, 1), (1, 0)), extra) if keep}
        swaps = {y for x, y in rel if x != y}
        certs = [accept for accept in product(BITS, repeat=2)
                 if any(accept) and not any(accept[y] for y in swaps)]
        need(bool(certs) == (rel != PAIRS), "a single possible certificate")
        need(any(len(old) == 1 for old in independent_pairs(rel).values()) == bool(certs),
             "the compare-only version")
        if extra[0] != extra[1]:
            need(certs and swaps, "one-way change can leave a sound outcome")
    other = {(0, 1), (1, 0), (2, 2)}
    need(preimages(other, 2) == {2}, "a third symbol can be safe")
    # A truth tied only to the present pair is preserved even on a complete relation.
    for a, c in PAIRS:
        for delivered, other in ((a, c), (c, a)):
            need((a != c) == (delivered != other), "independent current operands")
    # Reusing the same switch on two lines can preserve a comparison without identity.
    need(all((a == b) == ((1-a) == (1-b)) for a, b in PAIRS), "shared flip")
    # The independent hidden choices must range over the product for each old pair.
    need(all(old == set(BITS) for old in independent_pairs(PAIRS).values()), "full product")



def archive():
    """One statement for two lists, using actual preimages of each observed pair."""
    size = 3
    words = list(product(BITS, repeat=size))
    for free in product(BITS, repeat=size):
        observed = {}
        for x in words:
            for y in words:
                if all(f or a == b for f, a, b in zip(free, x, y)):
                    observed.setdefault(y, []).append(x)
        possible = [{x == z for x, z in product(left, right)}
                    for left, right in product(observed.values(), repeat=2)]
        need(any(s == {True} for s in possible) == (not any(free)), "one certified equality")
        need(any(s == {False} for s in possible) == (not all(free)), "a mismatch suffices")
        for old in observed.values():
            need(len({sum(x) % 2 for x in old}) == 1 + int(any(free)), "old parity")
    print("two three-letter lists, all 8 patterns of possible changes")


def repetitions():
    """Sharp lower ratio at a fixed horizon and full support of both hypotheses."""
    p = Fraction(3, 5)  # a separate rational control, not the clock's measure
    for w in (Fraction(0), Fraction(1, 8), Fraction(2, 3), Fraction(1)):
        row = [[(1-w)*(i == j) + w*pi for j, pi in enumerate((p, 1-p))] for i in BITS]
        law = {(): (1, 1)}
        for k in range(1, 8):
            law = {seq+(j,): tuple(mass[i]*row[i][j] for i in BITS)
                   for seq, mass in law.items() for j in BITS}
            for i, pi in enumerate((p, 1-p)):
                need(sum(pair[i] for pair in law.values()) == 1, "conditional law")
                bound = (w*pi/(1-w+w*pi))**k
                need(min(pair[1-i]/pair[i] for pair in law.values() if pair[i]) == bound,
                     "best possible likelihood ratio with refusals")
                need(law[(i,)*k][1-i] == bound*law[(i,)*k][i], "bound attained")
            need(sum(0 in mass for mass in law.values()) == (0 if w else 2**k),
                 "support of finite histories")
    print("independent repetitions, 4 channels, lengths 1..7")


def clock_case(out):
    """A word consists of 7 old prefix bits, the old letter, and 8 fresh bits."""
    one, p, q = (1, 0), (0, 1), (1, -1)
    powers = [one]
    for _ in range(18):
        powers.append(times(powers[-1], p))
    weights = [powers[9+bin(k).count("1")] for k in range(512)]
    need(total(weights) == one, "conditional law given prefix")
    lost = 0
    for start in range(0, len(out), 512):
        col = out[start:start+512]
        mass = {(i, j): [] for i, j in PAIRS}
        old_without_c = {}
        for k, y in enumerate(col):
            x = start + k
            need(y >> 9 == start >> 9 and out[y] == x, "allowed reverse input")
            need((letter(x) ^ (x & 1)) == (letter(y) ^ (y & 1)), "old relation at two sockets")
            mass[letter(x), letter(y)].append(weights[k])
            old_without_c.setdefault(y >> 1, set()).add(letter(x))
        rel = {pair for pair, terms in mass.items() if terms}
        need(rel in (DIAGONAL, PAIRS), "all four possibilities or just the diagonal")
        lost += int(rel == PAIRS)
        need({old for y in BITS for old in preimages(rel, y)} == set(BITS), "both old letters")
        need(all((len(v) == 2) == (rel == PAIRS) for v in independent_pairs(rel).values()),
             "two readers, all four observations")
        need(any(len(s) == 1 for s in old_without_c.values()), "safe extra evidence is possible")
        need(any(len(s) == 2 for s in old_without_c.values()) == (rel == PAIRS),
             "all but c cannot decide on every input")
        table = {key: total(terms) for key, terms in mass.items()}
        half = table[0, 1]
        need(half == table[1, 0], "equal directed masses")
        for j, pi in enumerate((p, q)):
            need(total(table[i, j] for i in BITS) == pi, "unchanged output weights")
        for u in product(range(4), repeat=2):
            if u == (0, 0):
                continue
            # Acceptance with probabilities u[j]/3. Cross multiply by p.
            # p * false - (R/2) * accepted = (R/2) * (p-q) * u[1].
            false = times(half, (sum(u), 0))
            accepted = total(times((v, 0), pi) for v, pi in zip(u, (p, q)))
            gap = times(times(half, (-1, 2)), (u[1], 0))
            need(times(p, false) == total([times(half, accepted), gap]), "conditional error")
            need((false == (0, 0)) == (rel == DIAGONAL), "no sound positive off the diagonal")
    return lost


def clock():
    data = prior.signed_runs(prior.calibration_reader())
    prior.check_clock(data)
    counts = [clock_case(out) for out in data]
    need(counts == [0, 0, 1, 128]*2, "changed prefixes")
    print("full relation at prefixes out of 128 per program", counts)
    v = data[2]
    x = 0x0B56
    y = v[x]
    words = []
    for changed in (x, y):
        output = v[changed]
        same = v[(output & ~1) | letter(output)]
        need(v[same] >> 1 == output >> 1 and letter(same) == letter(output) != letter(changed),
             "opposite verdict at identical output without c")
        words.extend(((changed, output), (same, v[same])))
    need(words == [(0x0B56, 0x0A97), (0x0A96, 0x0A96),
                   (0x0A97, 0x0B56), (0x0B97, 0x0B57)], "signed quartet")
    print("four starts", " ".join("%04x->%04x" % pair for pair in words))


def field():
    """Check the cost obstruction before projection, without choosing a microscopic order."""
    import check_m1 as m

    for n in (1024, 4096, 16384):
        for defect in BITS:
            read = m.original.mixed_wave(n, 21, -125, defect, centres=True)
            rows, slots, gain, missed = m.issued(n, m.markers, read)
            bound = Fraction(9, 8*isqrt(n))
            need(Fraction(slots, gain) == bound, "actual signed density threshold")
            excess = {}
            for i, pair in enumerate(rows):
                for sign, raw in zip((-1, 1), pair):
                    need(raw % 16 == slots % 16 == 0, "integer counts")
                    count = (abs(raw)-slots)//16
                    if count > 0:
                        need(Fraction(16*count, gain) == abs(Fraction(raw, gain))-bound,
                             "unavoidable number beyond last mark")
                        excess[i, sign] = count
            need(set(excess) == (set(product((1, 5), (-1, 1))) if defect else set()),
                 "each signed question before projection")
            need(len(rows) == 74 and sum(map(len, missed)) == len(excess), "all 148 signed inputs")
            if not defect:
                need(not any(x for pair in rows for x in pair), "unperturbed solution")
            print("n", n, "defect", defect, "questions forcing a changed prefix", sorted(excess))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--field", action="store_true", help="include original paid clock and D8 waves")
    args = parser.parse_args()
    supports()
    archive()
    repetitions()
    if args.field:
        clock()
        field()
