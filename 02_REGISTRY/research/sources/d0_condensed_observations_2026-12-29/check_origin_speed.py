#!/usr/bin/env python3
"""Independent, exact controls for ONE_COMPARISON_RU (247)–(256)."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from io import StringIO
from itertools import product
from math import comb

import origin_test as tested
from check_precision_cost import G, ONE, P, ZERO, length, require, scale, total, words
from check_scale_memory import fib


def read_integer(code, pos):
    end = code.index("A", pos)
    nbits = end-pos
    j, pos = 1, end+1
    for _ in range(nbits):
        if code.startswith("B", pos):
            j, pos = 2*j+1, pos+1
        else:
            require(code.startswith("AA", pos), "bad binary digit")
            j, pos = 2*j, pos+2
    return j-1, pos


def parse_group(h, code, pos, fixed=False):
    """Unrank without constructing the encoder's address table."""
    size, pos = read_integer(code, pos)
    require(size > 0, "empty packet")
    counts = {}
    m, ways = 0, 1
    for w in labels(h) if fixed else sorted(words(h)):
        j, pos = read_integer(code, pos)
        counts[w] = j
        m += j
        ways *= comb(m, j)
    require(m == size, "bad counts")
    b = 0
    while fib(b+1) < ways:
        b += 1
    rank = 0
    while b:
        if code[pos] == "B":
            rank += fib(b)
            b -= 2
        else:
            b -= 1
        pos += 1
        require(b >= 0, "overshoot in exact address")
    require(rank < ways, "unused address")
    out = []
    for left in range(size, 0, -1):
        for w, count in counts.items():
            block = ways*count//left
            if rank < block:
                out.append(w)
                counts[w] -= 1
                ways = block
                break
            rank -= block
    return tuple(out), pos


def replay(h, trials, tape):
    """Decode a fixed old tape, checking real release deadlines in order."""
    v = trials[0].word
    require(tape.startswith(v), "initial word")
    pos = len(v)
    available = trials[0].end-length(v)
    i = 1
    while i < len(trials):
        if tape.startswith("A", pos):
            group, pos = (v, v), pos+1
        else:
            require(tape.startswith("BA", pos), "premature end")
            group, pos = parse_group(h, tape, pos+2)
        require(length(tape[:pos]) <= available+trials[i].first-length(trials[i].word[0]),
                "missed packet deadline")
        for w in group:
            if i == len(trials):
                break
            require(w == trials[i].word, "observable mismatch")
            available += trials[i].end-length(w)
            i += 1
    require(tape[pos:] == "BB", "missing self-delimited end")


@lru_cache(maxsize=None)
def catalog(h, maximum):
    entries = []
    for k in range(1, maximum+1):
        for group in product(sorted(words(h)), repeat=k):
            packet = tested.packet(h, group)
            require(packet.startswith("BA"), "old header")
            actual, end = parse_group(h, packet, 2)
            require(actual == group and end == len(packet), ("decoding", group))
            entries.append((packet, group))
    return entries


def coding():
    checks = 0
    for j in range(2000):
        z = tested.number(j)
        require(read_integer(z, 0) == (j, len(z)), "integer round trip")
        require(length(z) == tested.number_cost(j), "integer price")
    for h in range(1, 11):
        require(list(tested.alphabet(h)) == sorted(words(h)), ("alphabet", h))
        require(tested.cut_size(h) == fib(h+2), "cut size")
        for price in (h, h+1):
            cells = sorted(w for w in words(price) if length(w) == price)
            if price >= 2:
                require(cells == [tested.address(len(cells), i) for i in range(len(cells))],
                        "permutation addresses")
    for h, size in ((1, 8), (2, 5), (3, 4)):
        entries = catalog(h, size)
        codes = sorted(["A", "BB"]+[p for p, _ in entries])
        require(all(not z.startswith(y) for y, z in zip(codes, codes[1:])), "prefix")
        require(total(scale(length(s)) for s in codes) <= ONE, "Kraft incl. STOP")
        costs = {g:length(s) for s, g in entries}
        for g, c in costs.items():
            require(c >= costs.get(g[:-1], 0), "no cheaper hidden suffix")
            checks += 1
    print(f"{checks} encoded packets | unique parsing, counts, exact rank, Kraft, monotone sizes")


@lru_cache(maxsize=4096)
def alternatives(h, trials):
    """Brute force: try whole fixed scripts including unobserved tails."""
    series = tuple(t.word for t in trials)
    v = series[0]
    n = len(series)
    entries = [("A", (v, v))] + catalog(h, n)
    def search(i, script):
        if i >= n:
            return True
        deadline = sum(t.end-length(t.word) for t in trials[:i])
        deadline += trials[i].first-length(series[i][0])
        for code, g in entries:
            if length(script+code) > deadline or g[:n-i] != series[i:i+len(g)]:
                continue
            if search(i+len(g), script+code):
                return True
        return False
    return search(1, v)


def histories():
    checked = admitted = 0
    for h, size in ((1, 5), (2, 3), (3, 2)):
        for series in product(sorted(words(h)), repeat=size):
            for delays in product((0, 1, 13, 20), repeat=size):
                ts = [tested.Trial(w, 2*length(w[0])+r, 2*length(w)+r)
                      for w, r in zip(series, delays)]
                failed, plan = tested.explain(h, ts)
                expected = next((j for j in range(1, size+1) if not alternatives(h, tuple(ts[:j]))), None)
                require(failed == expected, (series, delays, failed, expected))
                if not failed:
                    replay(h, ts, tested.witness(h, ts, plan))
                    admitted += 1
                checked += 1
    print(f"{checked} histories | {admitted} old tapes decoded | earliest exclusion vs all partitions")


def inputs():
    def parse(body, h=1):
        return tested.read_trials(StringIO("word,reply,first,ticks\n"+body), h)
    for t in range(4, 25):
        trials = parse(f"A,A,2,2\nB,B,{t},{t}\n")
        failed, plan = tested.explain(1, trials)
        require(bool(failed) == (t < 16), "BA clock threshold")
        if plan:
            replay(1, trials, tested.witness(1, trials, plan))
    early = parse("B,B,4,4\nAA,AA,30,32\n", 2)
    late = parse("B,B,4,4\nAA,AA,2,32\n", 2)
    require(not tested.explain(2, early)[0] and tested.explain(2, late)[0] == 2,
            "same endpoints but different first deadline")
    for s in ("", "A,B,2,2", "B,B,3,3", "A,A,2,4", "AA,AA,2,4", "C,C,4,4",
              "B,B,4", "B,,4,4", "A,A,2,2\nA,B,2,2", "B,B,4,0"):
        try:
            parse(s)
        except ValueError:
            continue
        raise ArithmeticError(("invalid input accepted", s))
    for sign in ("A,B,2,2\nB,A,4,4", "A,A,2,2\nB,B,4,4"):
        log = tested.read_trials(StringIO("word,reply,first,ticks\n"+sign), 1, both=True)
        require(tested.stream_explain(sign[2], log)[0] == 2, "old reply is public")
    try:
        tested.read_trials(StringIO("word,reply,first,ticks\nA,A,2,2\nB,A,4,4"), 1, both=True)
    except ValueError:
        pass
    else:
        raise ArithmeticError("inconsistent bit accepted")
    print("21 deadlines | first vs final clock | both bit values | 11 hostile logs rejected")

def labels(r):
    return ["".join(t) for t in product("AB", repeat=r)]


@lru_cache(maxsize=None)
def block_entries(slots, limit):
    """Whole packets including every extension up to the next r-boundary."""
    out = []
    for r in range(1, slots.bit_length()):
        if 2+tested.number_cost(r)+2**r+5+4 > slots:
            continue
        for k in range(1, (limit+r-1)//r+1):
            for g in product(labels(r), repeat=k):
                tape = tested.stream_witness([(r, "".join(g))])
                cost = length(tape)-1
                if cost <= slots:
                    out.append(("".join(g), cost))
    return out


def stream_brute(prior, ts):
    text = "".join(t.reply or t.word for t in ts)
    def oldest(i, charged):
        due = sum(t.end-length(t.word) for t in ts[:i+1])-charged
        tail = text[i:]
        for zg, cost in block_entries(due, len(tail)):
            if zg.startswith(tail) or (tail.startswith(zg) and oldest(i+len(zg), charged+cost)):
                return True
        return False
    return prior.startswith(text) or (text.startswith(prior) and oldest(len(prior), 0))


def stream_controls():
    checked = fitted = 0
    for bit, log in product((0, 1), product("AB", repeat=5)):
        for prior in ("", "A", "BB", "ABBAAA", "".join(log[:2])):
            for delta in (0, 12, 14, 15, 16, 17, 18, 19, 20, 22, 24, 34, 39):
                for where in (0, 2):
                    commands = "".join(log)
                    if bit:
                        commands = commands.translate(str.maketrans("AB", "BA"))
                    ts = [tested.Trial(a, t, t, log[j]) for j, a in enumerate(commands)
                          for t in [2*length(a)+(delta if j == where else 0)]]
                    failed, plan = tested.stream_explain(prior, ts)
                    want = next((i for i in range(1, len(log)+1)
                                 if not stream_brute(prior, ts[:i])), None)
                    require(failed == want, ("old stream", prior, ts, failed, want))
                    checked += 1
                    if failed:
                        continue
                    fitted += 1
                    tape = tested.stream_witness(plan)
                    pos = 0
                    seq = prior
                    while len(seq) < len(ts):
                        require(tape[pos] == "B", "end before expected")
                        r, pos = read_integer(tape, pos+1)
                        packet, pos = parse_group(r, tape, pos, fixed=True)
                        due = sum(t.end-length(t.word) for t in ts[:len(seq)+1])
                        require(length(tape[:pos]) <= due, "continuous deadline")
                        seq += "".join(packet)
                    require(seq.startswith("".join(log)) and tape[pos:] == "A", "continuous witness")
    print(f"{checked} continuous histories | {fitted} tapes including partial last blocks")


def fair_controls():
    # A BA group has header cost >= 3+5+5+(|W_h|-1).
    # At h=1 and n<=5 the entire old window is smaller even for all B.
    for n in range(2, 6):
        unresolved = ZERO
        for s in product("AB", repeat=n):
            ts = [tested.Trial(w, 2*length(w), 2*length(w)) for w in s]
            failed, _ = tested.explain(1, ts)
            if failed is None:
                unresolved += scale(length("".join(s)))
        require(unresolved == scale(n)+scale(2*n), ("fair survival", n))
    # On the sampled tree the very first disagreement at n=2,3 has
    # probability p^L. Repeated setup C0 does not cancel across depths.
    w2, w3 = "AB", "AAB"
    for base in range(3):
        ratios = []
        for w in (w2, w3):
            L = length(w)
            S = 2*L+len(w)*base-L
            ratios.append(scale(S-L))
        require((ratios[0] == ratios[1]) == (base == 0), "variable setup not constant")
    for h in range(1, 10):
        xs = sorted(words(h))
        pxy = ZERO
        for x, y in product(xs, repeat=2):
            tx = [tested.Trial(w, 2*length(w[0]), 2*length(w)) for w in (x, y)]
            failure, _ = tested.explain(h, tx)
            require((failure is None) == (x == y), "first difference excludes A and BA")
            if failure is None:
                pxy += scale(length(x)+length(y))
        require(pxy == G(fib(h+1))*scale(2*h)+G(fib(h))*scale(2*h+2), "deadline law")
    q = G(F(2, 3), F(1, 3))
    require(q*(ONE-G(2)*scale(4)) == P and q < ONE, "integer code weight")
    rho = P+scale(3)*(q-P)*q*q
    m, s, n = 32, 25, 1024
    weight = ONE
    for _ in range(m):
        weight *= rho
    require(G(40000)*(weight+scale(s)+scale(n-m*(s+2))) < ONE-rho, "observer time bound")
    # (263a): one early terminal and a positive serial overhead on every later active word.
    require(P*scale(2) > ZERO and scale(2)+scale(4) > ZERO, "terminal and surviving mass")
    require(total(scale(2*length(a)) for a in "AB") == scale(2)+scale(4), "third setup")
    print("fair survival through 5 trials | setup counterexample | (238) at h=1..9 | tail <1/40000")


def paid_monitor():
    # Prior AA. The first mismatching command decides against the old
    # output. If both agree then a whole old packet cannot fund command 3.
    # Use j paid arrivals to test prefix j, starting after the first arrival.
    leaves = {}
    for seq in product("AB", repeat=7):
        long = "".join(seq)
        ts = [tested.Trial(w, 2*length(w), 2*length(w)) for w in seq]
        proof = tested.stream_explain("AA", ts)[0]
        require(proof == (1 if seq[0] == "B" else 2 if seq[1] == "B" else 3),
                "decision before extra observations")
        arrived, stages = 1, 0
        while True:
            stages += 1
            require(stages <= arrived, "monitor inspected future")
            prefix = long[:stages]
            arrived += stages
            if not "AA".startswith(prefix):
                break
        require(stages == proof and arrived == 1+proof*(proof+1)//2, "causal stopping")
        terminal = long[:arrived]
        leaves[terminal] = leaves.get(terminal, ZERO)+scale(length(long))
    require(Counter(map(len, leaves)) == {2:2, 4:4, 7:32}, "stopped depths")
    require(total(leaves.values()) == ONE, "complete delayed cut")
    prefixes = {w[:i] for w in leaves for i in range(len(w))}
    require(not prefixes.intersection(leaves), "prefix-free terminal")
    serial = set()
    for w, prob in leaves.items():
        cost, info = 2*length(w), length(w)
        require(prob == scale(cost-info), "joint action at delayed decision")
        serial.add(scale(cost-info+len(w)-1-length(w)))
    require(len(serial) == 3, "serial action cannot use a single normalizer")
    for u in prefixes:
        for a in "AB":
            mass = total(p for w, p in leaves.items() if w.startswith(u+a))
            require(mass == scale(length(u)+length(a)), "unchanged probabilities while checking")
    print("38 delayed terminals | 3 different serial factors | 1 joint law")


def funding():
    # One BA packet fits the stated number of signs at *every* type.
    k = 4096
    width = tested.width(2**k)
    D = width+3+3*tested.number_cost(k)
    require(width == 5901 and fib(width) < 2**k <= fib(width+1), "Fibonacci threshold")
    require(D == 6051 and D == 3*((4035-1)//2), "zero initial reserve")
    x = F(16, 15)
    r = x**D*((1/x+1/x**2)/2)**k
    require(r < F(1, 40) and 1-r/(1-r) > F(38, 39), "exact drift bound")
    # A late tick in every trial is sufficient even at the least favourable letter.
    require(D < 2*k, "delay alone funds the packet")
    # A half tick on every word already funds all orders for a pooled port.
    # A port that resets after each word loses exactly that contribution.
    require(k*(1+F(1, 2)) >= D > k*int(1+F(1, 2)), "fractional carry")
    for grouped in range(1, 17):
        for loss in range(5):
            start = D+loss+1
            earned = int(grouped*k*(1+F(1, 2)))-loss
            require(start+earned >= D*(grouped+1), "fund next packet despite rounding")
    # Two stationary windows may share their entire randomness. Use all
    # rotations as a stationary preparation, compute the balance directly.
    count = 0
    for n in range(1, 8):
        for x in product((-2, -1, 0, 2), repeat=n):
            survivors = 0
            for i in range(n):
                steps = x[i:]+x[:i]
                s = low = 0
                for a in steps:
                    s += a
                    low = min(low, s)
                survivors += int(low == 0)
            require(sum(x) <= 2*survivors, ("window bound", x))
            count += 1
    print(f"4096 trials per packet | exact 6051 signs, r<1/40 | {count} stationary windows")


if __name__ == "__main__":
    coding()
    inputs()
    histories()
    stream_controls()
    fair_controls()
    paid_monitor()
    funding()
