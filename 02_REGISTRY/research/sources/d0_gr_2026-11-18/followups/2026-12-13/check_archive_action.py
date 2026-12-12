"""Exact checks on the §7fy full pair-receipt task, not a physical tariff claim."""
from collections import Counter
from fractions import Fraction as F
from itertools import product


def check(ok, message):
    if not ok:
        raise ArithmeticError(message)


K = 2
WORDS = tuple(product((0, 1), repeat=K))
U = F(4, 25)  # both-click probability q² with q=2/5


def support(i, j):
    # One earlier, current, or third retained word, chosen before the data.
    return (i, j, (i + 1) % j)[(2*i + j) % 3]


def fee(words, i, j):
    return 1 + (words[support(i, j)][i % K] ^ ((i + j) % 2))


def probability(h, adaptive):
    if not adaptive:
        return U
    return F(20 + (len(h) + 3*sum(h)) % 5, 50)**2


def backward(adaptive):
    """Conditional value recursion. Each live bit-prefix probability is free."""
    rows, leaves = {}, Counter()

    def visit(h, mass):
        paid = 0
        if h and len(h) % K == 0:
            w = [h[i:i+K] for i in range(0, len(h), K)]
            j = len(w)-1
            paid = sum(fee(w, i, j) for i in range(j))
            if w[j] in w[:j]:
                leaves[h] = mass
                return F(paid)
        u = probability(h, adaptive)
        zero = visit(h+(0,), mass*(1-u))
        one = visit(h+(1,), mass*u)
        rows[h] = mass*(one-zero)
        return paid + zero + u*(one-zero)

    value = visit((), F(1))
    check(len(leaves) == 196 and sum(leaves.values()) == 1, "stopped law")
    return value, rows


def audit(adaptive):
    """All virtual tapes; after a repeat there are no more charged calls."""
    value, rows = backward(adaptive)
    scores, deleted, touched, survival = (Counter() for _ in range(4))
    total = norm = F(0)
    for w in product(WORDS, repeat=len(WORDS)+1):
        h, mass, tape = (), F(1), []
        for word in w:
            for x in word:
                u = probability(h, adaptive)
                mass *= u if x else 1-u
                tape.append((h, 1/u if x else -1/(1-u)))
                h += (x,)
        norm += mass
        for j in range(1, len(w)):
            # Receipt i,j exists iff the j earlier words were all distinct.
            distinct = len(set(w[:j])) == j
            if distinct:
                survival[j] += mass
            for i in range(j):
                bill = fee(w, i, j)*mass
                if distinct:
                    total += bill
                for l in range(j+1):
                    reads = l == support(i, j)
                    erased = w[:l] + w[l+1:j] if l < j else w[:j]
                    for prefix, score in tape[K*l:K*(l+1)]:
                        if distinct:
                            scores[prefix] += bill*score
                            if reads:
                                touched[prefix] += bill*score
                        elif not adaptive and not reads and len(set(erased)) == len(erased):
                            # The enlarged survival event ignores word l.
                            deleted[prefix] -= bill*score
    check(norm == 1 and total == value, "DP vs full expansion")
    check(rows.keys() == scores.keys() and rows == scores, "all independent scores")
    if not adaptive:
        untouched = {h: v-touched[h] for h, v in rows.items()}
        check(all(untouched[h] == deleted[h] for h in rows)
              and set(deleted) <= rows.keys(), "omitted-word cancellation")
        bound = 2*K/U * sum(j*j*(survival[j-1]-survival[j])
                            for j in range(2, len(WORDS)+1))
        check(0 < sum(map(abs, untouched.values())) <= bound, "deletion bound")
        check(sum(rows.values()) > 0 and min(rows.values()) < 0, "signed rows")
    print("adaptive" if adaptive else "product", len(rows), "rows;",
          "diagonal", sum(rows.values()), "dual norm", sum(map(abs, rows.values())))


def threshold():
    """Rational margins for a causal prefix surcharge; no large tree is generated."""
    k, root_c, delta, eta = 1024, 10**9, F(1, 1000), F(1, 8)
    # n = root_c² k. For every k >= 1024 both endpoints have b <= 7/10.
    bmax = F(7, 10)
    for u in (F(1, 5)-delta/k, F(1, 5)+delta/k):
        check(eta < u < F(1, 4) and u*u+(1-u)**2 <= bmax, "symbol collar")
    check(bmax*F(k+1, k)**2 < 1, "n² bmax^k decreases")
    # Blocks of ceil(2/sqrt(s)) iid words collide with probability >=1/4
    # by the pair second moment. E tau^4 <= 81*4!*4^4/s²; V>=1/(32s).
    # Chebyshev on nk virtual symbols gives error <= 1/(4*root_c²*delta²).
    check(16**2 * 81 * 24 * 4**4 <= 12000**2, "Cauchy constant")
    wrong = F(12000, 2*root_c*delta)
    before = 16*(root_c**2*k)**2*bmax**k  # lost surcharge before word n
    # AR2: |d log V| <= 4k/eta. Use exp(x) <= 1/(1-x).
    x = 8*delta/eta
    check(x < 1 and 2-wrong-before > (1+wrong)/(1-x), "reversed contrast")
    print("threshold: surcharge after n=10^18 k, reversed contrast for k>=1024")


def receipt_paths():
    """Trace the original two routed Z operations and the displayed XOR bit.

    SourceI squared is diagonal on WORK. It contributes no CX count.
    Branching G is expanded at both outputs, with the honest one selected
    by the final registered receipt, never by a path probability.
    """
    def swap(u, v):
        changed = 0
        for _ in range(3):
            changed += u
            v ^= u
            u, v = v, u
        return (v, u), changed

    def roundtrip(u, v):
        pair, j = swap(u, v)
        restored, l = swap(*pair)
        check(pair == (v, u) and restored == (u, v), "port and target")
        check(j == l == 2*int(bool(u or v)), "actual swap flips")
        return j+l

    legal = Counter()
    for port, left, right, z, output in product((0, 1), repeat=5):
        before = roundtrip(port, z)
        after = roundtrip(port, output)
        answer = output ^ left ^ right
        display = roundtrip(port, answer)
        if answer != left ^ right:
            continue
        legal[port, left, right] += 1
        cx = before + after + left + right + display
        check(output == 0 and cx >= 4*(z + answer), "CX floor")
        check(cx + (z != output) >= 5*(z + answer), "CX and G floor")
    check(len(legal) == 8 and set(legal.values()) == {2}, "legal reset multiplicity")
    p, a = F(619, 1000), F(787, 1000)
    check(p+p*p > 1 and a*a > p and F(618, 1000)**4 > F(13, 100)
          and F(618, 1000)+F(618, 1000)**2 < 1, "golden bounds")
    check(2*F(13, 100)*F(87, 100) > F(9, 40), "pair density")
    check((1+p**4)**2*p < 1 and (1+p*p*a)**16*p**9 < 1, "coherent decay")
    print("receipt: 32 paths, 16 honest, both exponential bounds strict")


if __name__ == "__main__":
    audit(False)
    audit(True)
    threshold()
    receipt_paths()
