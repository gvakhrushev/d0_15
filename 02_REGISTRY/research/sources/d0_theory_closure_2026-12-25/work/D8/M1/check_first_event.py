"""FIRST_EVENT_RU.md. Exact event tests. Use --field for the original paid experiment."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import product

from check_repeat_origin import complement, need, times, total


BITS = (0, 1)
ZERO, ONE = (0, 0), (1, 0)
PI = ((0, 1), (1, -1))
TWO_PQ = times((2, 0), times(*PI))


def channels():
    # Enumerate actual mixtures of the only three possible response maps.
    count = 0
    for den in range(1, 13):
        for a in range(1, den):
            pi = (F(a, den), F(den-a, den))
            for k in range(den+1):
                w = F(k, den)
                maps = ((1-w, BITS), (w*pi[0], (0, 0)), (w*pi[1], (1, 1)))
                rows = [[sum(m for m, f in maps if f[b] == y) for y in BITS] for b in BITS]
                need(rows[0][0]-rows[1][0] == 1-w, "signal at the first output")
                need(sum(min(r[y] for r in rows) for y in BITS) == w, "largest blind fraction")
                for u in product((F(0), F(1, 3), F(1)), repeat=2):
                    acc = sum(m*pi[b]*u[f[b]] for m, f in maps for b in BITS)
                    blind = sum(m*pi[b]*u[f[b]] for m, f in maps if f[0] == f[1] for b in BITS)
                    need(blind == w*acc, "selection cannot improve reliability")
                # Two independent records, then the same old input on both lines.
                for y, z in product(BITS, repeat=2):
                    mass = sum(m*n*pi[b]*pi[c] for m, f in maps for n, g in maps
                               for b, c in product(BITS, repeat=2)
                               if f[b] == y and g[c] == z and f[0] != f[1] and g[0] != g[1])
                    need(mass == (1-w)**2*pi[y]*pi[z], "independent list")
                same = sum(m*n*pi[b] for m, f in maps for n, g in maps for b in BITS
                           if f[b] == g[b])
                need(same == sum(t*t for t in pi) + 2*pi[0]*pi[1]*(1-w)**2,
                     "shared old input changes the joint law")
                blind_same = sum(m*n*pi[b] for m, f in maps for n, g in maps for b in BITS
                                 if f[b] == g[b] and f[0] == f[1])
                need(blind_same == w*sum(t*t for t in pi), "selection after a shared input")
                for y in BITS:
                    equal = sum(m*n*pi[b] for m, f in maps for n, g in maps for b in BITS
                                if f[b] == g[b] == y)
                    need(equal == pi[y]*((1-w)**2+(1-(1-w)**2)*pi[y]), "equal outputs")
                    if w:
                        blind_match = sum(m for m, f in maps if f[0] == f[1] == y)
                        need(blind_match == w*pi[y] > 0 and
                             blind_match/rows[y][y] == w*pi[y]/(1-w+w*pi[y]),
                             "posterior even after disclosing the true input")
                count += 1
    print("rational channels with all three maps", count)


def exceptions():
    # Uniform X and biased replacement, each map selected independently of X.
    maps = ((F(1, 2), BITS), (F(1, 5), (0, 0)), (F(3, 10), (1, 1)))
    y0 = sum(m/2 for m, f in maps for b in BITS if f[b] == 0)
    need(y0 == F(9, 20) and F(1, 4)/y0 > F(1, 2), "bias exposes which source")
    # X uniform, with U selecting identity only on X=0. On X=1 use constant 1.
    # The output is always X although both settings occur.
    need(all((BITS, (1, 1))[x][x] == x for x in BITS), "dependent setting")
    # For 3 symbols an allowed copy can erase just one pair and still transmit a contrast.
    # Average over three cyclic renamings to keep the uniform input stationary.
    fs = [tuple(((0, 0, 2)[(x-k) % 3]+k) % 3 for x in range(3)) for k in range(3)]
    need(all(len(set(f)) == 2 for f in fs) and
         all(sum(f.count(y) for f in fs) == 3 for y in range(3)), "partial loss")


def slots():
    # Pair the two versions at an old address. y=c is a genuine possible
    # substitution, y=a an intact reading. The choice is made before sigma.
    counts = set()
    for tables in product(BITS, repeat=4):
        for polarity in product(BITS, repeat=2):
            d = [[polarity[a] ^ (1-tables[2*a+s]) for s in BITS] for a in BITS]
            # The early polarity includes m_* in this enumeration.
            rows = [[F(sum((c if d[a][s] else a) == y
                           for c, s in product(BITS, repeat=2)), 4) for y in BITS] for a in BITS]
            lost = sum(map(sum, d))
            slope = rows[1][1] - rows[0][1]
            need(slope == 1-F(lost, 4), "signed response with equal versions")
            if all(r[0] == 0 for r in d):
                need(slope >= F(1, 2), "first version aligned at both addresses")
                counts.add(slope)
            if any(tables[2*a] != tables[2*a+1] for a in BITS):
                need(slope <= F(3, 4), "one conflicting pair is already visible")
    need(counts == {F(1, 2), F(3, 4), F(1)}, "sharp aligned risks")
    print("64 binary table and polarity choices, aligned slopes", sorted(counts))


def letter(x):
    return (x >> 8) & 1


def read_program(out, j):
    # Fix the 7-bit prefix. The old letter is bit 8. The eight free bits include c at bit 0.
    powers = [ONE]
    for _ in range(16):
        powers.append(times(powers[-1], PI[0]))
    mu = [powers[8+bin(k).count("1")] for k in range(256)]
    need(total(mu) == ONE, "fresh law")
    failures, affected, disagreements = 0, 0, 0
    for start in range(0, len(out), 512):
        lost = []
        old_rows, by_event = [[[] for _ in BITS] for _ in BITS], [[[] for _ in BITS] for _ in BITS]
        opened, wrong = [], []
        blind_letters = set()
        for t in range(256):
            x = start + t
            c = t & 1
            pair = (letter(out[x]), letter(out[x+256]))
            transmit = int(pair[0] != pair[1])
            need(pair == (BITS if transmit else (c, c)), "paired intervention")
            if not transmit:
                lost.append(mu[t])
            for a in BITS:
                w = x + 256*a
                v = out[w]
                y = letter(v)
                need(out[v] == w and v >> 9 == w >> 9, "same program and return")
                old_rows[a][y].append(mu[t])
                weight = times(mu[t], PI[a])
                by_event[transmit][y].append(weight)
                if y != a:
                    wrong.append(weight)
                if y != c:
                    need(transmit and y == a, "opened original c")
                    opened.append(weight)
                if not transmit:
                    blind_letters.add(y)
                # Parity of W at the two ends, including equal letters.
                shift = 6-2*(j//4)
                exchanged = bool(j % 4 != 1 and ((w >> 2) & 3) == 1 and
                                 ((w ^ v) >> shift) & 3 == 3)
                if exchanged == transmit:
                    need(a == c, "switch status can differ only on equal inputs")
                    disagreements += 1
        blind = total(lost)
        intact = complement(blind)
        need(intact != ZERO, "real influence in every prefix")
        failures += len(lost)
        affected += int(blind != ZERO)
        need(blind_letters == (set(BITS) if lost else set()), "no equal pair certifies a transfer")
        if j == 2 and start == 5*512:
            need(blind == times((2, 0), powers[11]), "four actual hidden settings")
        for y in BITS:
            for b, mass in enumerate((blind, intact)):
                need(total(by_event[b][y]) == times(mass, PI[y]), "event independent of receipt")
            for a in BITS:
                need(total(old_rows[a][y]) == total([times(blind, PI[y]), intact if y == a else ZERO]),
                     "the two distributions of the old challenge")
        need(total(wrong) == times(TWO_PQ, blind), "observable value error")
        need(total(opened) == times(TWO_PQ, intact), "one-sided proof after opening c")
    return failures, affected, disagreements


def field():
    from check_fixed_comparison import observe_clock
    import check_m1 as m

    programs = [list(map(int, out)) for out in observe_clock(m.original)]
    results = [read_program(out, j) for j, out in enumerate(programs)]
    print("blind settings, affected prefixes, discrepancies from W parity", results)
    need(results == [(0, 0, 0), (0, 0, 0), (4, 1, 4), (1020, 128, 4)]*2,
         "complete signed programs")
    v = programs[2]
    expected = [(0xa54, 0xb64), (0xa55, 0xb65), (0xa56, 0xa97), (0xa57, 0xb97)]
    need([k for k in range(256) if letter(v[0xa00+k]) == letter(v[0xb00+k])]
         == [0x56, 0x66, 0x97, 0xa7], "actual four blind fillings")
    for k, pair in enumerate(expected, 0x54):
        need((v[0xa00+k], v[0xb00+k]) == pair, "intervention on one input only")
        print("paired starts", " ".join("%04x->%04x" % (x, v[x]) for x in (0xa00+k, 0xb00+k)))
    for n in (1024, 4096, 16384):
        for fault in BITS:
            read = m.original.mixed_wave(n, 21, -125, fault, centres=True)
            rows, slots, gain, _ = m.issued(n, m.markers, read)
            need(len(rows) == 74 and all(len(pair) == 2 for pair in rows), "all signs")
            failed = {}
            for k, pair in enumerate(rows):
                for sign, raw in zip((-1, 1), pair):
                    if abs(raw) <= slots:
                        continue
                    excess = (abs(raw)-slots)//16
                    need(excess > 0 and F(16*excess, gain) == abs(F(raw, gain))-F(slots, gain),
                         "an interior discrepancy and an old input in a blind setting")
                    failed[k, sign] = 1 if raw > 0 else -1
            bad = {(1, -1): 1, (1, 1): -1, (5, -1): -1, (5, 1): 1}
            need(failed == (bad if fault else {}), "signed field checks")
            print("grid", n, "perturbation", fault, "forced blind settings on questions", failed)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--field", action="store_true", help="compare with previous_letter and the waves")
    args = parser.parse_args()
    channels()
    exceptions()
    slots()
    if args.field:
        field()
