"""Clock of two sharp issues. Exact Z[a], a^4 + a^2 = 1, per Spin.

Build the paid cuts from the null spaces of actual positive replies.
Verify the complete edge spectra on all 16 work columns, then count
the tensor multiplicity of the reversible records including refusals.
"""
from itertools import product as tuples
from functools import lru_cache

from check_archive_tick import power, rank_mod
from check_record_link import body, diff
from check_tag_return import OLD, EQUAL, times
from check_tag_selection import (
    ID, D, ZERO, P, H as CUBE, I, Z, add, scale, check, adjoint, complement,
    proj, product, linear, apply, inner, trace, hs2, parity, mul,
)


def compose(u, a):
    return product(u, product(a, adjoint(u)))


def plus(a, b):
    return linear((I, a), (I, b))


def pair(x):
    return proj(ID[x], ID[x+1])


def projection(x):
    return x == adjoint(x) and product(x, x) == x


def rank(x):
    check(projection(x), "projector")
    r = trace(x)[0]
    # The trace of an orthogonal projection is its exact rank, with
    # the reduction mod 101 only used to confirm a nonzero minor.
    check(0 <= r <= D and trace(x) == scale(r, I) and rank_mod(x) == r, "rank")
    return r


U, EXPECT, _, _ = body("ok")
PREFIX = [times(U[:t]) for t in range(len(U))]
FRAME = [compose(adjoint(w), a) for w, a in zip(PREFIX, EXPECT)]
OLD_H, C = FRAME[0], FRAME[5]
BOTH = plus(pair(0), pair(2))
UNION = plus(C, diff(BOTH, product(C, BOTH)))
STATES = (ZERO, OLD_H, C, UNION)
Q = (mul(P, P), P)


def certificates():
    check((rank(OLD_H), rank(C), rank(UNION)) == (2, 8, 10), "support ranks")
    check(FRAME == [OLD_H]*5+[C]+[OLD_H]*5+[ZERO]*3, "two real arms")
    hch = product(OLD_H, product(C, OLD_H))
    check(hch == linear((P, proj(ID[0])), (Q[0], proj(ID[2]))), "old answers")
    comm = diff(product(OLD_H, C), product(C, OLD_H))
    check(hs2(comm) == scale(4, CUBE), "no joint sharp record")
    check(hs2(diff(hch, product(hch, hch))) == scale(2, mul(CUBE, CUBE)),
          "failure of idempotence on both names")
    for mask in range(4):
        grants = [a for i, a in enumerate((OLD_H, C)) if mask & (1 << i)]
        span = STATES[mask]
        # The two nonzero weights may differ. The response is not assumed sharp.
        eff = linear((P, OLD_H if mask & 1 else ZERO), (Q[0], C if mask & 2 else ZERO))
        check(product(eff, span) == eff and rank_mod(eff) == rank(span),
              "no spare or invisible directions in the quotient")
        check(all(product(span, a) == a for a in grants), "grant factors")
    # Weak positive replies pH, p^2 C *can* coexist. The four joint
    # effects are 0, pH, p^2 C, and p(I-H)+p^2(I-C).
    check(linear((P, OLD_H), (Q[0], C), (P, complement(OLD_H)),
                 (Q[0], complement(C))) == ID, "hostile weak marginals")
    m = adjoint(times(U))
    y, obs = ID[0], []
    for _ in range(D):
        obs.append(y)
        y = apply(m, y)
    check(rank_mod(obs) == D, "all-future null is zero at the root")
    # Future old hits are transported back to each time by the rest
    # of the current period, including the actual three closing layers.
    for t in range(len(U)):
        pull = adjoint(times(U[t:]))
        check(rank_mod([apply(pull, x) for x in obs]) == D, "all phases")
        check(product(complement(ID), product(U[t], ID)) == ZERO, "no feedback")


@lru_cache(maxsize=None)
def local(t, mask, flags):
    a = STATES[mask]
    if t <= 10:
        # Durable sharp labels on the complete angle plane(s). A label
        # covers the whole plane, unlike the marked answer in it.
        b = ZERO
        for bit, x in enumerate((0, 2, 6)):
            if flags & (1 << bit):
                b = plus(b, pair(x))
        check(product(a, b) == product(b, a), "classical side label")
        a = plus(b, product(complement(b), a))
    return compose(PREFIX[t], a)


@lru_cache(maxsize=None)
def edge(t, first, second, flags):
    # Recompute F on the *original* clock, not in the contact basis.
    x = local(t, first, flags)
    y = local((t+1) % len(U), second, flags)
    loss = product(complement(y), product(U[t], x))
    f = product(adjoint(loss), loss)
    live = [int({first, second} == {1, 2} and not flags & (1 << i)) for i in range(2)]
    unit = add(trace(f), *(scale(-n, q) for n, q in zip(live, Q)))[0]
    check(0 <= unit <= D-sum(live), "integer units")
    fp = f
    for k in range(1, D+1):
        check(trace(fp) == add(scale(unit, I),
                               *(scale(n, power(q, k)) for n, q in zip(live, Q))),
              "first 16 powers fix the full characteristic polynomial")
        fp = product(f, fp)
    return (unit, *live)


def spectral(word, flags=0):
    check(len(word) == 11, "issue interval")
    word = word+[0]*3
    return tuple(map(sum, zip(*(edge(t, a, b, flags)
                               for t, (a, b) in enumerate(zip(word, word[1:]+word[:1]))))))


def schedules():
    # Left arm looks at the old issue, right arm at the returned issue.
    # Only the centre can deliver the comparison. Both boundaries are
    # included at their own position, radii count the current stage.
    for left, right in tuples(range(1, 9), repeat=2):
        word = [int(t < left) for t in range(5)]
        word += [2+int(left > 5 or right > 5)]
        word += [int(10-t < right) for t in range(6, 11)]
        valid = 0 not in word and 3 not in word
        check(valid == (left == right == 5), "two deadlines")
        actual = spectral(word)
        if valid:
            check(actual == (8, 2, 2), "both contacts")
            check([local(t, v, 0) for t, v in enumerate(word+[0]*3)] == EXPECT,
                  "actual selected old circuit")
        if left == right < 5:
            check(actual == (12, 0, 0), "gap")
        if left == right > 5:
            check(actual == (10, 0, 0), "overlap")
    # Every single succession on each arm. Also allow reappearances:
    # orientation reversal contributes rank differences exactly once.
    for mid in tuples((1, 2), repeat=8):
        word = [1]+list(mid[:4])+[2]+list(mid[4:])+[1]
        changes = sum(a != b for a, b in zip(word, word[1:]))
        check(changes >= 2 and changes % 2 == 0, "two boundary changes")
        for flags in range(8):
            a = rank(local(0, 1, flags))
            b = rank(local(5, 2, flags))
            check(spectral(word, flags) ==
                  (a+changes//2*(b-a), 0 if flags & 1 else changes,
                   0 if flags & 2 else changes), "unshielded characters")
    for i, j in tuples(range(1, 6), repeat=2):
        word = [1]*i+[2]*(11-i-j)+[1]*j
        check(spectral(word) == (8, 2, 2), "free dates")
    # If no task returns, the current affirmative set is empty. The 3
    # subsequent closing commands are still executed on ALL columns.
    check(spectral([0]*11) == (0, 0, 0), "blank signal")


def recording():
    # All three answers can be retained by two controlled permutations,
    # each with an additional parity companion. This is the full active
    # and inactive tape. Each insertion returns the current cut tensored
    # with the identity, and each naked bridge is tensored by the same I.
    tape = 16
    for t in (5, 10):
        a = EXPECT[t]
        check(a == proj(*(ID[x] for x in (EQUAL if t == 5 else OLD))), "coordinate issue")
        perm = set()
        for i in range(D):
            code = int(i in EQUAL) if t == 5 else 2 if i == 0 else 4 if i == 2 else 0
            for u in range(tape):
                v = u ^ code ^ (parity(code) << 3)
                check(parity(v) == parity(u) and (i, v) not in perm, "paid XOR")
                perm.add((i, v))
                check((not a[i]) == (code == 0), "both rejections")
        check(len(perm) == D*tape, "entire tape")
    for i in OLD:
        y = apply(PREFIX[5], ID[i])
        for sel in (EXPECT[5], complement(EXPECT[5])):
            x = apply(adjoint(PREFIX[5]), apply(sel, y))
            check(inner(x, x) == (P if (i == 0) == (sel == EXPECT[5]) else Q[0]),
                  "actual output including rejection")
            check(inner(ID[2-i], x) == Z, "other name never forged")
    check(tape*(8+len(OLD)+3*D//2) == 544 and tape*2 == 32, "final price")


if __name__ == "__main__":
    certificates()
    schedules()
    recording()
    print("Exact: 64 pairs of deadlines, 25 single changes, 256 schedules x 8 masks.")
    print("Full feedback per Spin: 544*j(1)+32*(j(p)+j(p^2)). All futures: zero.")
