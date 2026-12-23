"""Independent checks for two occupied letters, including selective refusal."""
from itertools import permutations, product


def require(value, message):
    if not value:
        raise AssertionError(message)


def old_bit():
    pairs = list(product(range(2), repeat=2))
    # All diagonal-preserving deliveries, one visible bit, all decoders.
    for u, v in pairs:
        r = dict(zip(pairs, (0, u, v, 1)))
        for ask in pairs:
            possible = any(all(read[r[a, c]] == ask[a] for a, c in pairs)
                           for read in pairs)
            require(possible == (ask[0] == ask[1] or (u, v) == (0, 1)),
                    "exact use of the former letter")
    # Freeze the first context. Try every permitted exchange and
    # every acceptance mask, including silence and selective refusal.
    for a, exchange, ok in product(range(2), pairs, pairs):
        r, s = zip(*((c, a) if exchange[c] else (a, c) for c in range(2)))
        require((r[1-a] == a) == (s[0] != s[1]), "one unequal challenge")
        if all(not ok[c] or r[c] == a for c in range(2)):
            live = {s[c] for c in range(2) if ok[c]}
            require((len(live) == 2) == all(ok), "successful preparations")
    # Independent apparatuses can both return the required inequality.
    # Neither receiver can decode a from that one bit alone.
    def compare(a, c):
        return int(a != c), c
    for a, c in pairs:
        require(compare(*compare(a, c)) == (a, c), "return")
        for b, d in pairs:
            require((compare(a, c)[0], compare(b, d)[0]) == (a ^ c, b ^ d),
                    "independently variable inputs")
    require(compare(0, 0)[0] == compare(1, 1)[0], "old letter is not visible")
    print("first use: every nonconstant question forces the old letter at this cut")


def one_hit():
    # A certificate can be offered on either visible bit or on both.
    # Refusal coinciding with an unseen preparation is not a local decision.
    bits = range(2)
    words = list(product(bits, repeat=2))
    for exchange, target, cert in product(bits, bits, product(bits, repeat=2)):
        def step(x):
            return x[::-1] if exchange else x

        accepted = {x for x in words if cert[step(x)[0]]}
        if accepted and all(a == target for a, c in accepted):
            require(all(step(x) == x for x in words), "reverse trial forbids loss")
            require({step(x)[1] for x in accepted} == {0, 1}, "both trials")

    # Remove BA from the permitted starts. AA succeeds, and no permitted
    # input gives a false A. AB loses the second distinction under swap.
    starts = {(0, 0), (0, 1), (1, 1)}
    require({x for x in starts if x[::-1][0] == 0} == {(0, 0)}, "missing reverse trial")
    require({x[::-1][1] for x in starts if x[0] == 0} == {0}, "lost second record")
    # With joint access one can authorize only equal copies on all four starts.
    require({x for x in words if x[0] == x[1]} == {(0, 0), (1, 1)}, "joint decision")
    print("one conclusive old answer covers both letters on a reversible local test")


def occupied_words():
    # Two possible implementations, each an arbitrary bijection on two bits.
    # u alone must certify one old first bit on BOTH, before seeing S.
    versions = list(permutations(range(4)))
    common = mixed = 0
    for left, right, u in product(versions, versions, range(2)):
        steps = left, right
        starts = {v.index(2*u+s) for v in steps for s in range(2)}
        if len({t >> 1 for t in starts}) != 1:
            continue
        require(len(starts) == 2 and all({v[t] for t in starts} == {2*u, 2*u+1}
                                         for v in steps), "one full occupied word")
        for s, c in product(range(2), repeat=2):
            exact = all(v.index(2*u+s) % 2 == c for v in steps)
            reads = all((v[t] % 2 == s) == (t % 2 == c) for v in steps for t in starts)
            require(exact == reads, "one comparison across implementations")
        if left.index(2*u) == right.index(2*u):
            common += 1
        else:
            mixed += 1
    require(common == mixed == 32, "same old answer, two possible orientations")
    # All three bits are occupied. Checking only a permits a swap of w and c.
    move = {(a, w, c): (a, c, w) for a, w, c in product(range(2), repeat=3)}
    require(set(move) == set(move.values()) and all(
        move[t][0] == t[0] and move[t][2] == move[t[0], t[1], 1-t[2]][2] for t in move),
        "a short certificate cannot fix the physical socket")
    print("one old word: 32 common codes and 32 opposite codes on two implementations")


def unmarked_verdicts():
    # 0, 1 and refusal. The output symbols have fixed meanings.
    live = []
    for q in product(range(3), repeat=4):
        # Compare two actual trials. No chosen reference pair or inverse map.
        recovers = all(((s == v) == ((r == u) == (q[2*r+s] == q[2*u+v])))
                       for r, s, u, v in product(range(2), repeat=4))
        require(recovers == (q == q[::-1] and len(set(q)) > 1), "relative comparison")
        if recovers:
            live.append(q)
    require(len(live) == 6, "all nonconstant unmarked verdicts")
    # An old sample can travel with a name change. With the sample fixed
    # the verdict can then vary and still ignore the second letter.
    def match(r, sample):
        return int(r == sample)

    for r, sample in product(range(2), repeat=2):
        require(match(r, sample) == match(1-r, 1-sample) != match(1-r, sample),
                "a retained sample makes the first letter sufficient")
    return live


def without_second():
    # The reader sees the first output and one retained bit. Compute all
    # possible verdicts without looking at the second output of this run.
    words = range(4)
    masks = list(product(range(2), repeat=4))
    for v in permutations(words):
        if any(v[v[x]] != x for x in words):
            continue
        for ok, evidence, ask in product(masks, repeat=3):
            # For the issuance test, ok is eligibility BEFORE certification.
            # The decision ask may still be a refusal on a legal input.
            faithful = v[0] == 0 and v[3] == 3 and all(
                not (ok[t] and ask[t]) or v[t] >> 1 == t >> 1 for t in words)
            for x in words:
                if not ok[x]:
                    continue
                first, saved = v[x] >> 1, evidence[x]
                candidates = (v[2*first], v[2*first+1])
                answers = {ask[t] for t in candidates if ok[t] and evidence[t] == saved}
                direct = {ask[t] for t in words
                          if ok[t] and evidence[t] == saved and v[t] >> 1 == first}
                other = v[v[x] ^ 1]
                need = ok[other] and evidence[other] == saved and ask[other] != ask[x]
                require(answers == direct and (len(direct) == 2) == bool(need),
                        "physical preimages and independent classification disagree")
                if faithful and ask[x]:
                    two = {t & 1 for t in words if ok[t] and ask[t] and
                           evidence[t] == saved and v[t] >> 1 == first and t >> 1 == x >> 1}
                    compatible = ok[other] and evidence[other] == saved
                    require((len(two) == 2) == (bool(compatible) and direct == {1}),
                            "a confirmed issue must cover the compatible opposite bit")
    print("omitting S: all decisions, retained bits and refusals on two bits")


if __name__ == "__main__":
    old_bit()
    one_hit()
    occupied_words()
    print("nonconstant verdicts on an unmarked pair:", len(unmarked_verdicts()))
    without_second()
