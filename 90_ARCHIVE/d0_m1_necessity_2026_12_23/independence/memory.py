"""All permutations, all (even irreversible) four-symbol encoders,
two global versions, and the paid rows of the calibrated 4D window."""
from collections import defaultdict
import contextlib
from fractions import Fraction as Q
import io
from itertools import permutations, product
import json

from check_access import clock, need, paper
from means import reading, scaled
from volume import count_window


def direct():
    # Both global settings. No intermediate signs guessed by the verifier.
    words = range(4)
    tests = 0
    for tables in range(16):
        count = [sum((tables >> (2*j+i)) & 1 for i in (0, 1)) for j in (0, 1)]
        exact = (2-count[0])*(2-count[1])
        for encode, rename in product(permutations(words), repeat=2):
            unique = [0]*4
            for ranks in words:
                mask = sum(((tables >> (2*j+((ranks >> j) & 1))) & 1) << j for j in (0, 1))
                possible = defaultdict(set)
                for x, s in product(words, range(2)):
                    y = rename[encode[x] ^ ranks ^ (mask*s)]
                    possible[y].add(x)
                need(len(possible) == 4, "all occupied positions")
                for xs in possible.values():
                    need(len(xs) == 1 + bool(mask), "same hidden choice on all lists")
                    if len(xs) == 1:
                        unique[next(iter(xs))] += 1
                tests += 1
            need(unique == [exact]*4, "one certificate for any designated word")
    # If the *same* register is reused, two toggles cancel exactly.
    for x in words:
        need(len({x ^ s ^ s for s in (0, 1)}) == 1, "one place used twice")
        need(len({(x ^ s, x ^ s) for s in (0, 1)}) == 2, "separate copies")
    # The second statement compares outputs on fixed x. To witness a
    # collision one also needs distinct inputs at all physical positions.
    need((0 ^ 1, 0 ^ 1) == (1 ^ 0, 1 ^ 0), "distinct old fillings collide")
    return tests


def recoders():
    # Each link erases one letter with the remaining probability and
    # otherwise carries it exactly. All deterministic encoders on all
    # inputs of both links, with a full 2-place auxiliary register.
    # Common denominators 4 and 6, contrasts 1/2 and 2/3.
    words = range(4)
    mappings = list(product(words, repeat=4))
    average, single = 0, 0
    for first, second in product(mappings, repeat=2):
        mat = []
        for x in words:
            row = [0]*4
            for bit, weight in ((0, 3), (1, 1)):
                w = second[first[x] ^ bit]
                row[w] += 5*weight
                row[w ^ 1] += weight
            mat.append(row)
        gain = sum(map(max, zip(*mat)))
        # Joint discrimination on a chosen three of the four histories.
        subset = max(sum(map(max, zip(*[row for i, row in enumerate(mat) if i != j])))
                     for j in words)
        need(gain <= 64 and subset <= 56, "support bound for every decoder")
        average = max(average, gain)
        single = max(single, subset)
    need((average, single) == (64, 56), "both sharp")
    # An irreversible encoder reserves one side state for a chosen
    # input, so a single unambiguous certificate survives complete erasure.
    collapse = (0, 2, 2, 3)
    need([x for x in words if collapse[x]//2 == 0] == [0], "free space")
    # One uncoupled two-state register can carry all the information
    # about a one-bit task if it owes nobody its own old letter.
    need(all((old, 1-old)[0] == old for old in (0, 1)), "unoccupied bypass")
    return {"maps": len(mappings)**2, "all": str(Q(average, 4*24)),
            "one_more": str(Q(single-48, 24))}


def pair_test():
    marks, M = [-5, -2, 0, 1, 3, 7], 3
    signed = [0]*len(marks)
    total = mixed = 0
    for i, z in enumerate(marks):
        labels = [(0, 1)]*M + [(1, 1 if z >= 0 else -1)]*abs(z)
        for (tag, a), (other, b) in product(labels, repeat=2):
            total += 1
            if tag != other:
                mixed += 1
                signed[i] += a*b
    need(signed == [2*M*z for z in marks], "old calibration from the same pair")
    need(mixed == sum(map(abs, signed)), "both orders and all signs")
    need(total == len(marks)*M*M+sum(z*z for z in marks)+mixed, "all refusals")
    return [mixed, total]


def window(profile, marker):
    alive, previous = Q(1), None
    result = {}
    for n in (16, 32, 64, 128, 256):
        read = reading(profile, n, 94)
        # Spatial homogeneity cancels n^3, common across all terms below.
        readings = []
        for i in range(-n//16, n//16):
            node = scaled(read, i, None)
            values = list(node[:16]+node[64:66])
            for a, b in product(range(2), range(4)):
                row = scaled(read, i, b)
                p = 16+24*a+6*b
                values.extend(n*x for x in row[p:p+6])
            need(len(values) == 66 and values[16] > 0, "same signed reading")
            readings.extend(values)
        M = n**6
        a = Q(sum(x*x for x in readings), M*M*len(readings))
        b = Q(sum(map(abs, readings)), M*len(readings))
        mixed = Q(2*M*sum(map(abs, readings)), sum((M+abs(x))**2 for x in readings))
        need(mixed == 2*b/(1+a+2*b) and 0 < mixed <= Q(1, 2)
             and mixed**2*a <= 4, "calibration and observation")
        # Stage N uses prices through N-1 and the measurement at N.
        tag, load, _, peak, _, _ = count_window(profile, n, marker, read)
        need(peak < 18 and 0 < load < Q(1, 2), "all local losses fit one list")
        if profile == "extra":
            need(tag in (178, 179) and load > Q(1, 179), "extra branch")
        elif previous is not None:
            need(load < previous, "decrease on line")
        result[n] = [float(t) for t in (load, alive, mixed, alive*mixed)]
        previous = load
        alive *= 1-load
    return result


def report():
    need(2*178**124 < 179**124 and 2*178**123 > 179**123, "tail bound")
    paper.mp.dps = 100
    with contextlib.redirect_stdout(io.StringIO()):
        marker = clock.literal_retention()
    data = {"two_versions": direct(), "encoders": recoders(), "cards": pair_test()}
    for profile in ("line", "extra"):
        data[profile] = window(profile, marker)
    return data


if __name__ == "__main__":
    print(json.dumps(report()))
