"""Exact finite tests of four signed matches against the old frame.

The fixtures model conditional report laws, not a gate synthesis or a price.
All eight draws use integer masses with denominator DEN. Once a tie is
inevitable, all its continuations can be counted together.
"""
from collections import defaultdict
from fractions import Fraction
from itertools import permutations, product
from math import prod


DEN = 128
# The reader is A = B / DEN. Columns of E are the unmodified reference.
B = ((2, 1, 0, -1), (0, 2, -1, 1), (1, 0, 3, 1),
     (-1, 1, 1, 2), (2, -1, 1, 0))
E = ((2, 0, 1, 0), (1, 1, 0, 0), (0, -1, 1, 0), (0, 1, 1, 2))
U = ((2, -1, 1, 0), (1, -2, 0, 0), (0, 1, 1, 0), (0, 1, 1, 2))


def check(ok, what):
    if not ok:
        raise AssertionError(what)


def parity(perm):
    return (-1)**sum(a > b for i, a in enumerate(perm) for b in perm[i+1:])


def det(matrix):
    return sum(parity(perm)*prod(row[j] for row, j in zip(matrix, perm))
               for perm in permutations(range(len(matrix))))


def dot(u, v):
    return sum(a*b for a, b in zip(u, v))


def prediction(reader, data):
    cols = tuple(zip(*reader))
    gram = [[dot(u, v) for u in cols] for v in cols]
    return Fraction(det(gram)*det(data)*det(E), DEN**8)


def law(reader, v, used=(), history=0):
    """Label s with sign t is t times the s-th unit vector. A tie is (None,0)."""
    mass = {}
    for s, row in enumerate(reader):
        target = dot(row, v)
        # Only the components along earlier reports may change their means.
        # On fresh labels the sign-independent mass also depends on the past.
        signed = target + (3*history if s in used else 0)
        base = 4 + history
        for t in (1, -1):
            mass[s, t] = base + max(t*signed, 0)
        if s not in used:
            check(mass[s, 1] - mass[s, -1] == target, "fresh label mean")
    mass[None, 0] = DEN - sum(mass.values())
    check(min(mass.values()) >= 0 and sum(mass.values()) == DEN, "report law")
    return mass


def matches(reader, data, causal):
    # A surviving history needs the two ordered lists and its accumulated sign.
    live = {((), (), 1): 1}
    ties = 0
    for step, v in enumerate((*zip(*data), *zip(*E))):
        nxt = defaultdict(int)
        ties *= DEN
        for (x, y, sign), weight in live.items():
            used = x if step < 4 else y
            # In the second half even the first draw can depend on all of X.
            memory = sign if causal and step else 0
            for (s, t), count in law(reader, v, used, memory).items():
                amount = weight*count
                if not t or s in used or (step >= 4 and s not in x):
                    ties += amount
                elif step < 4:
                    nxt[x+(s,), y, sign*t] += amount
                else:
                    nxt[x, y+(s,), sign*t] += amount
        live = nxt
        check(ties + sum(live.values()) == DEN**(step+1), "all continuations")
    out = {0: ties, 1: 0, -1: 0}
    for (x, y, sign), weight in live.items():
        perm = tuple(x.index(s) for s in y)
        check(sorted(perm) == list(range(4)), "unique matching")
        out[sign*parity(perm)] += weight
    check(min(out.values()) > 0, "both parities and ties occur")
    check(neutral_pair(out) == prediction(reader, data), "signed Gram volume")
    return out


def neutral_pair(out):
    """Count positive, negative and inactive outputs in the basis (1,p)."""
    total = sum(out.values())
    signal = Fraction(out[1] - out[-1], total)
    counts = {t: [0, 0] for t in (1, -1, 0)}
    for chi, weight in out.items():
        for i, j in product(range(2), repeat=2):
            a, b = 1, 0
            for _ in range(2+i+j):
                a, b = b, a-b  # multiply by p, with p^2 = 1-p
            t = 0 if i == j else (chi or (j-i))
            counts[t][0] += weight*a
            counts[t][1] += weight*b
    for t in (1, -1):
        m = total*(1 + t*signal)
        check(counts[t] == [-m, 2*m], "p^3 (1 +/- signal)")
    check(counts[0] == [3*total, -4*total], "inactive 00 and 11")
    return signal


def copied_reference():
    # U = E. Make independent X columns but set Y = X, preserving each
    # one-report marginal, including the chance of no answer.
    laws = [law(B, v) for v in zip(*E)]
    out = {t: 0 for t in (1, -1, 0)}
    marginals = [defaultdict(int) for _ in range(8)]
    for x in product(*laws):
        weight = prod(dist[r] for dist, r in zip(laws, x))
        for counts, r in zip(marginals, x+x):
            counts[r] += weight
        labels = {s for s, _ in x}
        out[int(None not in labels and len(labels) == 4)] += weight
    for counts, dist in zip(marginals, laws+laws):
        check(counts == {r: w*DEN**3 for r, w in dist.items()}, "same marginals")
    return neutral_pair(out)


def main():
    check(det(E) == 2 and det(U) == -4 and det(B[:4]) != 0, "orientation and rank")
    independent = matches(B, U, False)
    causal = matches(B, U, True)
    check(causal[0] != independent[0], "causal law changes success frequency")
    deficient = tuple((a, b, c, a+b) for a, b, c, _ in B)
    check(det([r[:3] for r in deficient[:3]]) != 0, "rank exactly three")
    singular = matches(deficient, U, True)
    check(singular[1] == singular[-1], "rank loss cancels contrast")
    baseline = neutral_pair(matches(B, E, False))
    copied = copied_reference()
    check(copied != baseline > 0, "marginals alone do not suffice")
    print("four signed matches: independent = causal =", neutral_pair(causal))
    print("rank three: zero. U = E: independent =", baseline, "copied =", copied)


if __name__ == "__main__":
    main()
