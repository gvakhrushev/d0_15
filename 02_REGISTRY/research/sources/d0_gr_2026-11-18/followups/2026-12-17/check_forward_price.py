"""Exact monitored histories and different Book 03.25 feedback prices.

Run beside check_history_deadline.py. Work in prefix frames of one common
ZC12c clock with spectator Spin I_4. Every sharp test returns a classical
outcome, including misses. A later reader may use the record. The joint
test is fixed: no skipped observations, quantum interventions between
tests, access to an intermediate state, or recombination of histories.

The binary cuts before and after the central edge are part of this
example. The final sign projector uses halves. No synthesis from the
primitive gate alphabet or identification with the physical cut is assumed.
"""
from fractions import Fraction

from check_history_deadline import (
    H, I, O, P, S, V, W, add, basis, branch, check, combine, gram, inner,
    monodromy, mul, scale,
)

d = 8
r = 4
cols = list(map(basis, range(2*d)))
orbit, step, end = monodromy(d)
# Each hidden axis belongs to a different non-root pair. The first row
# is of type A, the second of type B. P keeps the two x coordinates.
x1, y2 = cols[2], cols[8]
x2, y1 = cols[4], cols[6]
A, B = [x1, y2], [x2, y1]
outside = [u for u in cols if u not in A+B]
live = combine((S, W), (scale(-1, P), V))
left = H + [x1, x2]
z = Fraction(1, 2**20)


def plus(x):
    # Resolve the +/- rays separately inside each type without adjoining
    # a square root of two to the amplitude field.
    rays = [combine((I, u), (I, v)) for u, v in (A, B)]
    return combine(*((scale(Fraction(1, 2), inner(ray, x)), ray) for ray in rays))


def cut(frame):
    return lambda x: branch(frame, x)


def complement(op, x):
    return combine((I, x), (scale(-1, I), op(x)))


def schedule(swapped):
    u, v = (y1, x2) if swapped else (x2, y1)
    right = [live, combine((S, x1), (P, u)), combine((S, y2), (P, v))]
    # Stages H,N,A,P,R,zero,A',+,zero. N separates the hidden block.
    # Before R the joint A,P outcomes resolve the four coordinate axes.
    # After R the two fixed tests A',+ resolve four different rays.
    return [cut(H), cut(outside), cut(H+A), cut(left), cut(right),
            cut([]), cut(A), plus, cut([])]


def apply_word(ops, incoming, varying_term=None):
    """All nonempty unnormalized Kraus columns. Never sum distinct words."""
    words = {(): incoming}
    for j, op in enumerate(ops):
        new = {}
        for word, xs in words.items():
            yes = [op(x) for x in xs]
            # For a nonconstant Laurent coefficient of the one varying
            # cut, the coefficient in I-R is just the negative of R's.
            no = negative(yes) if j == varying_term else [
                combine((I, x), (scale(-1, I), y)) for x, y in zip(xs, yes)]
            for answer, ys in enumerate((no, yes)):
                if any(ys):
                    new[word+(answer,)] = ys
        words = new
    return words


def negative(xs):
    return [combine((scale(-1, I), x)) for x in xs]


def monitored(a, b, repeat_h):
    def read(ops):
        if repeat_h:
            ops = [o for op in ops for o in (cut(H), op)]
        return apply_word(ops, cols)

    first, second = read(a), read(b)
    check(first.keys() == second.keys(), "same nonempty full histories")
    opposite = 0
    for word, xs in first.items():
        ys = second[word]
        if ys != xs:
            check(ys == negative(xs), "one sign for the entire operator, not per input")
            opposite += 1
        check(gram(xs) == gram(ys), "identical word effect")
        # Same actual monodromy acts after the last slot in both schedules.
        forward = [step(x) for x in xs]
        other = [step(y) for y in ys]
        check(forward == other or forward == negative(other), "same instrument after wrap")
    check(opposite > 0, "sign information really is discarded")
    # Use only a true W preparation. At least one nonempty two-cycle
    # record actually reaches a branch with the opposite Kraus sign.
    reached = False
    for xs in first.values():
        if not xs[0]:
            continue
        y = step(xs[0])
        for word, zs in first.items():
            if zs != second[word] and combine(*((v, zs[i]) for i, v in y.items())):
                reached = True
    check(reached, "opposite sign is reachable from the true root")
    # Every shorter record is a marginal of these complete histories.
    # Each word map agrees on every input, including a passive reference.
    # Hence composing any finite number of monitored cycles and taking
    # any final prefix also gives identical classical record statistics.
    return len(first), opposite


def single_edge(a, b):
    # A separate experiment can start at ANY edge with an input supported
    # on one monodromy pair, including every individual delay M^k W.
    for v in orbit:
        check(len({j//2 for j in v}) == 1, "one occupied pair")
    for i in range(len(a)):
        for j in range(d):
            results = []
            for ops in (a, b):
                right = ops[i+1] if i+1 < len(ops) else cut(end)
                words = apply_word([cut(H), ops[i], right], cols[2*j:2*j+2])
                results.append({word: gram(xs) for word, xs in words.items()})
            check(results[0] == results[1], "same H,P,R effects on each pair")


def price(ops):
    # Full-space F per stage. At the boundary R = M* H M. The spectrum
    # outside m consists of zeros and ones, checked by idempotence.
    integer = 0
    tr, tr2 = O, O
    for j, (p, right) in enumerate(zip(ops, ops[1:]+[cut(end)])):
        images = [p(x) for x in cols]
        check(gram(images) == [[inner(x, y) for y in images] for x in cols],
              "orthogonal physical cut")
        f = gram([complement(right, x) for x in images])
        trace = add(*(row[i] for i, row in enumerate(f)))
        tr = add(tr, trace)
        tr2 = add(tr2, *(mul(a, a) for row in f for a in row))
        if j == 3:
            check(all(v == O for i, row in enumerate(f) for k, v in enumerate(row)
                      if i not in (0, 2, 4) or k not in (0, 2, 4)), "central support")
            check(f[0][0] == mul(P, P) and f[0][2] == f[0][4] == O, "same root effect")
            check(add(f[2][2], f[4][4]) == I, "hidden trace one")
            product = add(mul(f[2][2], f[4][4]), scale(-1, mul(f[2][4], f[4][2])))
            hidden = add(scale(1-z, I), scale(z*z, product))
        else:
            for x in images:
                y = p(complement(right, x))
                check(p(complement(right, y)) == y, "integral leakage off m")
            check(trace[1:] == (0, 0, 0) and int(trace[0]) == trace[0], "integer rank")
            integer += int(trace[0])
    det = scale((1-z)**integer, mul(add(I, scale(-z, mul(P, P))), hidden))
    # The same underlying U (time shift with M on wrap) fixes every
    # heat mode. The projectors occur in the feedback determinant only.
    return integer, tr, tr2, hidden, mul(mul(det, det), mul(det, det))


def interpolate(a, b):
    """Exact Laurent coefficients in w=exp(2i theta), with w*=w^-1."""
    # R has A,A and B,B blocks pI and p^2 I, and B,A block
    # sqrt(p)*p (Pi_plus + w Pi_minus). The opposite block is its adjoint.
    half = scale(Fraction(1, 2), I)
    u, v = (combine((I, x), (scale(-1, I), y)) for x, y in (A, B))
    k = mul(half, mul(S, P))
    coeff = {
        0: lambda x: combine((half, a[4](x)), (half, b[4](x))),
        1: lambda x: combine((mul(k, inner(u, x)), v)),
        -1: lambda x: combine((mul(k, inner(v, x)), u)),
    }
    for x in cols:
        for sign, ops in ((1, a), (-1, b)):
            check(combine(*((I if j == 0 else scale(sign, I), op(x))
                            for j, op in coeff.items())) == ops[4](x), "real endpoints")
        for j, op in coeff.items():
            check(all(inner(y, op(x)) == inner(coeff[-j](y), x) for y in cols),
                  "Hermitian Laurent projector")
        for n in range(-2, 3):
            square = combine(*((I, f(g(x))) for j, f in coeff.items()
                               for l, g in coeff.items() if j+l == n))
            check(square == (coeff[n](x) if n in coeff else {}), "R(theta)^2 = R(theta)")
    for j, op in coeff.items():
        check(add(*(inner(x, op(x)) for x in cols)) == (scale(3, I) if j == 0 else O),
              "rank and contribution of R to the next edge are constant")

    # Each complete record contains exactly one use of R. Expand its
    # entire Kraus matrix, including misses, without choosing an angle.
    for repeat_h in (False, True):
        def read(op, nonconstant):
            ops = a[:4] + [op] + a[5:]
            if repeat_h:
                ops = [test for item in ops for test in (cut(H), item)]
            return apply_word(ops, cols, (9 if repeat_h else 4) if nonconstant else None)

        reference = read(a[4], False)
        pieces = {j: read(op, j != 0) for j, op in coeff.items()}
        check(set().union(*pieces.values()) == set(reference), "same record support")
        for word, xs in reference.items():
            powers = [j for j, part in pieces.items() if word in part]
            check(len(powers) == 1 and pieces[powers[0]][word] == xs,
                  "one Laurent monomial for the whole Kraus matrix")
        check(all(pieces.values()), "all three phase classes occur")
        # K_word(theta) = w^j K_word(0), so K' = 2ij K. The phase cancels
        # in the output density matrix and its derivative on every input.

    # Only the edge into R has a variable determinant. On its hidden
    # input (x1,x2) calculate the determinant of I-z(I-R) coefficientwise.
    def entry(x, y, n):
        return add(scale(1-z, inner(x, y)) if n == 0 else O,
                   scale(z, inner(x, coeff[n](y))))

    det = {}
    for n in range(-2, 3):
        terms = []
        for i in coeff:
            j = n-i
            if j in coeff:
                terms.append(mul(entry(x1, x1, i), entry(x2, x2, j)))
                terms.append(scale(-1, mul(entry(x1, x2, i), entry(x2, x1, j))))
        det[n] = add(*terms)
    slope = scale(z*z, mul(P, mul(P, P)))
    check(det[-2] == det[2] == O and det[-1] == det[1] == scale(Fraction(-1, 4), slope),
          "nonconstant coefficients of z^2 p^3 sin^2(theta)")
    # At pi/4 the phases are w=i and 1/w=-i. Both have derivative -2.
    check(det[0] == add(scale(1-z, I), scale(Fraction(1, 2), slope)),
          "hidden determinant at pi/4")
    check(scale(-2, add(det[1], det[-1])) == slope != O, "nonzero angular derivative")
    print("All angles: one common phase per word. At pi/4 the hidden determinant slope is z^2 p^3.")


def main():
    a, b = schedule(False), schedule(True)
    for j in range(len(a)):
        check((j == 4) == any(a[j](x) != b[j](x) for x in cols), "only R changes")
        check(add(*(inner(x, a[j](x)) for x in cols)) ==
              add(*(inner(x, b[j](x)) for x in cols)), "matched ranks")
    for repeated in (False, True):
        count, signs = monitored(a, b, repeated)
        print("repeat H", repeated, "full words", count, "opposite signs", signs)
    single_edge(a, b)
    interpolate(a, b)
    ka, ta, ua, ha, da = price(a)
    kb, tb, ub, hb, db = price(b)
    p3 = mul(P, mul(P, P))
    check(ka == kb and ta == tb, "same integer background and trace")
    check(add(ua, scale(-1, ub)) == scale(2, p3), "different second moments")
    check(ha == scale(1-z, I) and hb == add(ha, scale(z*z, p3)) and da != db,
          "different exact full determinants")
    # Skipping the fixed type filter before m and coherently combining
    # two different pairs reveals the missing off-diagonal matrix entry.
    probe = combine((S, x1), (P, x2))
    check(inner(probe, probe) == I, "golden coherent probe")
    check(inner(probe, a[4](probe)) == I and
          inner(probe, b[4](probe)) == add(I, scale(-2, p3)), "separating intervention")
    print("Noncentral unit modes per Spin:", ka)
    print("Tr(F_a^2)-Tr(F_b^2) = 2 r p^3, r =", r)
    print("det_b/det_a = (1 + z^2 p^3/(1-z))^r, equal full heat.")
    print("Fixed monitored history only. GR_closed=false")


if __name__ == "__main__":
    main()
