"""Independent finite controls for measurement, veto, raw signal and survival.

The input to the signed calculation is the list of actually accepted signed
displacements in repeat.json, already replayed against the integer clock.
All decisions here are integer or exact arithmetic in Z[p], p^2 = 1-p.
"""
from collections import Counter
from itertools import product
import json
from pathlib import Path

ZERO = (0, 0)
ONE = (1, 0)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def add(x, y):
    return x[0]+y[0], x[1]+y[1]


def mul(x, y):
    a, b = x
    c, d = y
    return a*c+b*d, a*d+b*c-b*d


def complement(x):
    return 1-x[0], -x[1]


def p(n):
    # binary powering, independent of the Fibonacci recursion in check_phi
    u, v = ONE, (0, 1)
    while n:
        if n % 2:
            u = mul(u, v)
        n, v = n//2, mul(v, v)
    return u


def count_weight(counter, n):
    total = ZERO
    for b, count in counter.items():
        total = add(total, mul((count, 0), p(n+b)))
    return total


def final_abs(t, word):
    z = 0
    for j in range(t):
        z = z+1 if word >> j & 1 else abs(z-1)
    return z


def table(t):
    return [final_abs(t, w) for w in range(2**t)]


def detectors():
    # Four actual profiles and all their possible deterministic record partitions.
    # Each richer transcript may depend on the entire old history.
    def extend(labels):
        if len(labels) == 4:
            yield labels
        else:
            for next_label in range(max(labels)+2):
                yield from extend(labels+(next_label,))
    plans = {}
    for obs in extend((0,)):
        possible = {tuple(dec[c] for c in obs) for dec in product((0, 1), repeat=max(obs)+1)}
        for task in product((0, 1), repeat=4):
            same = all(task[i] == task[j] for i in range(4) for j in range(4)
                       if obs[i] == obs[j])
            require(same == (task in possible), "a hidden test slipped into the record")
        plans[obs] = possible
    finer = 0
    for crude, rich in product(plans, repeat=2):
        if all(crude[i] == crude[j] for i in range(4) for j in range(4)
               if rich[i] == rich[j]):
            require(plans[crude] <= plans[rich], "a readable old answer disappeared")
            finer += 1
    require(len(plans) == 15 and finer == 60, "all observable partitions")
    # A history with no B and one whose first B is just beyond the current cut.
    # Both have identical observations until that cut. The eventual numbers
    # differ by 1, or by p^r if the first-B weight is used instead.
    pairs = []
    for r in range(10):
        x, y = 0, 2**r
        prefix = (1 << r)-1
        require(x & prefix == y & prefix, "old prefix")
        require((x >> r & 1) != (y >> r & 1), "first difference")
        pairs.append({"depth": r, "pointwise_gap": 1, "weighted_gap": p(r)})
    return {"partitions": len(plans), "actions": 16*len(plans),
            "refinements": finer, "first_difference": pairs}


def pulse_check():
    # On each fresh input use actual, possibly signed amplitudes, in
    # units of sqrt(eta * weight). Old quadrant norms need no square roots.
    y = (2, -3, 0, 1)
    energy = sum(a*a for a in y)
    trials = slots = 0
    for t in range(0, 11, 2):
        z = table(t)
        for mask in range(2**(t//2)):
            # No monotonicity of admissible displacements.
            ok = [v == 0 or bool((2*mask) >> (v//2) & 1) for v in z]
            bad = count_weight(Counter(bin(i).count("1") for i, q in enumerate(ok) if not q), t)
            for eta in (ONE, p(3)):
                best = distorted = ZERO
                for w, serves in enumerate(ok):
                    mass = mul(eta, p(t+bin(w).count("1")))
                    for i, old in enumerate(y):
                        here = old if serves else 0
                        perturbed = here + (1 if i == 2 and serves else 0)
                        best = add(best, mul(mass, ((here-old)**2, 0)))
                        distorted = add(distorted, mul(mass, ((perturbed-old)**2, 0)))
                        slots += 1
                target = mul(mul(eta, (energy, 0)), bad)
                require(best == target and (best == ZERO) == all(ok), "exact projection")
                require(distorted == add(target, mul(eta, complement(bad))), "extra pulse")
                require(distorted != best, "control must change the observed norm")
                trials += 1
    return {"filters_times_apertures": trials, "signed_entries": slots, "energy": energy}


def horizon(lengths, gated):
    # Exhaust ALL full input histories, then compare with the product.
    blocks, expected, total = [], ONE, 0
    theta = p(3) if gated else ONE
    for stage, t in enumerate(lengths):
        z = table(t)
        limit = 2*(stage % 2)
        ok = [v <= limit for v in z]
        bad = count_weight(Counter(bin(w).count("1") for w, v in enumerate(ok) if not v), t)
        expected = mul(expected, complement(mul(theta, bad)))
        blocks.append((total, (1 << t)-1, ok))
        total += t + 2*int(gated)
    passed = Counter()
    for history in range(1 << total):
        for offset, mask, ok in blocks:
            word = history >> offset
            if gated:
                active = word & 3 == 2  # AB read least significant bit first
                word >>= 2
                if not active:
                    continue
            if not ok[word & mask]:
                break
        else:
            passed[bin(history).count("1")] += 1
    measured = count_weight(passed, total)
    require(measured == expected and measured not in (ZERO, ONE), "unconditioned survival")
    return {"letters": lengths, "active": theta, "histories": 1 << total,
            "live_names": sum(passed.values()), "remaining_mass": measured}


def signed_centres():
    data = json.loads((Path(__file__).parent/"checks/repeat.json").read_text())
    values, kept = [], {}
    for item in data["signed_centers"]:
        n, t, mode = item["n"], item["letters"], item["profile"]
        # Independent unsigned walk. The other calculation uses a joint
        # recurrence for two signed assignments.
        ok = set(item["accepted_abs_sums"])
        bad = count_weight(Counter(bin(w).count("1") for w, z in enumerate(table(t))
                                   if z not in ok), t)
        require(complement(bad) == tuple(item["mass"]["feedback"]), "absolute walk")
        require((bad == ZERO) == (mode == "wave" or (mode == "extra" and n == 64)),
                "known failure modes")
        old = kept.get(mode, ONE)
        # theta=1, one fresh word at every opening. This is not a sample frequency.
        kept[mode] = mul(old, complement(bad))
        require(add(kept[mode], mul(old, bad)) == old, "survival accounting")
        values.append({"n": n, "profile": mode, "lost_here": bad,
                       "joint_mass_through_here": kept[mode]})
    require(len(values) == 18 and kept["wave"] == ONE, "signed runs")
    return values


def meter():
    # Test the concrete clock at k=0 and four smaller test tables. Units are
    # counts, not normalized conditional probabilities of golden words.
    rows = []
    for depth in range(1, 6):
        a = 2**depth
        z = 18*a
        base = 15*z
        pos = range(base+z)
        relay = list(pos)
        relay[a:2*a], relay[base:base+a] = relay[base:base+a], relay[a:2*a]
        require(all(relay[relay[i]] == i and relay[i] % a == i % a for i in pos),
                "involution and tag preservation")
        names, charges, admissions = {}, set(), 0
        for word in product((0, 1), repeat=depth):
            tag = sum(v << j for j, v in enumerate(word))
            actual = 0
            for v in word:
                actual = 2*actual + v
            # The fee is independently read from all the actual transactions.
            bills = [1+int(t < actual) for t in range(a)]
            counts = (sum([1]*a), sum(bills))
            require(counts == (a, a+actual), "wrong true ticks")
            names[tag] = counts
            charges.add(counts)
            # All 16 four-bit extensions of this record and both possible
            # endpoints, in units of 1/(16*a).
            ends = [actual*16+j+end for j in range(16) for end in range(2)]
            require(max(ends)-min(ends) == 16, "conditional price diameter")
            left, right = (set(relay[:n]) for n in counts)
            require(left ^ right == set(range(base, base+actual)), "terminal allocation")
            for i in range(base):
                for m in (0, 1):
                    sent = m if relay[i] < a else 1-m
                    for line in (left, right):
                        require((sent if i in line else 1-sent) == m, "failed old bit")
            # Test every terminal capacity up to a. The restricted relay
            # interchanges only the first g pairs. A counting obstruction
            # checks rejection independently of this proposed relay.
            for g in range(a+1):
                move = list(pos)
                move[a:a+g], move[base:base+g] = move[base:base+g], move[a:a+g]
                require(all((v < base+g) == (i < base+g) for i, v in enumerate(move)),
                        "left the group")
                inside = [set(v for v in move[:n] if v < base) for n in counts]
                ok = inside[0] == inside[1]
                require(ok == (max(counts)-g <= min(counts)), "capacity test")
                require(ok == (actual < g+1), "integer threshold")
                admissions += ok
        require(len(names) == len(charges) == a, "a name was lost")
        require(admissions == a*(a+3)//2, "permission count")
        rows.append({"depth": depth, "k_zero": depth == 5, "registrations": a,
                     "tested_groups": a*(a+1), "admitted": admissions,
                     "line_bit_tests": 4*base*a})
    levels = []
    # Six exact full dimensions. No array of length 2^405 is allocated.
    for k in range(6):
        n, bits = 4**k, 5+80*k
        a = 2**bits
        require(a == 32*n**40, "address count")
        amount = 1 << (bits-2)  # 01000...
        require(4*amount == a and 1 < amount <= 18*a, "same charged history")
        levels.append({"k": k, "a": a, "m": amount, "keep_one": amount <= 1,
                       "all_ranks": amount <= 18*a})
    return {"tables": rows, "quarter_price": levels}



def run():
    return {"ring": "a+b*p, p^2=1-p", "readout": detectors(),
            "pulses": pulse_check(), "blocks": [horizon([2, 4, 6, 8], False),
                                                 horizon([2, 4, 6], True)],
            "centres": signed_centres(), "meter": meter()}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
