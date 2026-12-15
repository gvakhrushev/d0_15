"""Cylinder overlaps on one complete H.1 coherent G3-G6 clock.

Exact Z[a] arithmetic. Inverse Haar steps are incidence coordinates
of G3 only. No extra active calls or physical admission claim.
"""
from dataclasses import dataclass

from check_single_sign_clock_gauge import (
    a, add, minus, mul, need, neg, one, p, power, scatter, zero,
)


def ap(k):
    # a^2=p and p^2+p=1 imply a^-1=a+a^3.
    return power(a if k >= 0 else add(a, power(a, 3)), abs(k))


@dataclass
class Map:
    # Boundary norms a^k for each input and output coordinate.
    src: list
    dst: list
    cols: list

    def adj(self):
        rows = [{} for _ in self.dst]
        for j, col in enumerate(self.cols):
            for i, z in col.items():
                rows[i][j] = z
        return Map(self.dst, self.src, rows)

    def unit(self):
        cols = [{i: mul(z, ap(-self.src[j]-self.dst[i])) for i, z in col.items()}
                for j, col in enumerate(self.cols)]
        return plain(cols, len(self.dst))


def plain(cols, n):
    return Map([0]*len(cols), [0]*n, cols)


def eye(n):
    return plain([{i: one} for i in range(n)], n)


def join(L, R, glue=True):
    need(len(L.src) == len(R.dst), "common address")
    mid = [ap(-x-y) if glue else one for x, y in zip(L.src, R.dst)]
    cols = []
    for col in R.cols:
        out = {}
        for k, u in col.items():
            for i, v in L.cols[k].items():
                scatter(out, i, mul(v, mul(mid[k], u)))
        cols.append(out)
    return Map(R.src, L.dst, cols)


def complement(J):
    gram = join(J, J.adj())
    result = eye(len(J.dst))
    for r, col in zip(result.cols, gram.cols):
        for i, z in col.items():
            scatter(r, i, neg(z))
    return result


def cylinder():
    mu = p, mul(p, p)
    tests = ((one, one), (neg(p), one))
    M = Map([0, 1], [1, 2],
            [{i: mul(mu[i], x) for i, x in enumerate(f)} for f in tests])
    need(M.cols == [{0: p, 1: ap(4)}, {0: neg(ap(4)), 1: ap(4)}],
         "integer powers and signs")
    need(join(M.adj(), M).unit() == eye(2), "orthogonal normalized tests")
    need(M.unit() == plain([{0: a, 1: p}, {0: neg(p), 1: a}], 2), "Golden G")
    # Index 1 is the second coordinate, the detail.
    need(1 not in join(M, M, False).cols[1] and
         join(M, M).unit().cols[1][1] == ap(6), "M^2_11=0 but G^2_11=p^3")
    return M


M = cylinder()


def haar(n, mask):
    H = eye(n)
    for i in range(n):
        t, base = int(bool(i & mask)), i & ~mask
        H.src[i], H.dst[i] = M.src[t], M.dst[t]
        H.cols[i] = {base+k*mask: z for k, z in M.cols[t].items()}
    return H


def birth(n):
    return plain([{i: a, i+n: p} for i in range(n)], 2*n), join(
        haar(2*n, n), plain([{i: one} for i in range(n)], 2*n))


def golden(n, mask):
    G = plain([({i-mask: neg(p), i: a} if i & mask else {i: a, i+mask: p})
               for i in range(n)], n)
    return G, haar(n, mask)


def source(n):
    # SourceI on the lowest WORK bit. L_i = diag(J,J) on Spin.
    S = plain([({i ^ 1: minus if i & 1 else one} if i & 4 else {i: one})
               for i in range(n)], n)
    return S, S


def cx(n, c, t):
    C = plain([{i ^ t if i & c else i: one} for i in range(n)], n)
    return C, C


def stack(*blocks):
    src, dst, cols = [], [], []
    for B in blocks:
        cols.extend({len(dst)+i: z for i, z in col.items()} for col in B.cols)
        src.extend(B.src)
        dst.extend(B.dst)
    return Map(src, dst, cols)


def serial(maps, glue=True):
    result = maps[0]
    for B in maps[1:]:
        result = join(B, result, glue)
    return result


def direct_return(sizes, J):
    # B_{j,f} omits every active operation. D_j=I-J_{j-1}J_{j-1}*.
    R = plain([{} for _ in range(sizes[-1])], sum(sizes))
    B = eye(sizes[-1])
    details = [eye(sizes[0])]+[complement(X) for X in J]
    for j in reversed(range(len(sizes))):
        for k, col in enumerate(join(details[j], B.adj()).cols):
            R.cols[k].update({sum(sizes[:j])+i: z for i, z in col.items()})
        if j:
            B = join(B, J[j-1])
    need(join(R.adj(), R) == eye(sizes[-1]), "G4 isometry")
    need(join(R, R.adj()) == stack(*details), "G4 every birth defect")
    return R


def cylinder_return(sizes):
    final, total = sizes[-1], sum(sizes)
    # Decode from the newest bit. Only the zero suffix goes on to
    # the next pair. After the first 1 the column bypasses all others.
    decoders, targets, restore = [], [], [eye(sizes[0])]
    for j, n in enumerate(sizes[1:], 1):
        if n == sizes[j-1]:
            restore.append(eye(n))
        else:
            H = haar(n, n//2)
            restore.append(H)
            decoders.append(stack(H.adj(), eye(final-n)))
            targets.append((n//2, n, sum(sizes[:j])))
    route = []
    for x in range(final):
        if x < sizes[0]:
            route.append({x: one})
        else:
            address, = [start+x for low, high, start in targets if low <= x < high]
            route.append({address: one})
    factors = list(reversed(decoders))+[plain(route, total), stack(*restore)]
    return serial(factors), serial([B.adj() for B in reversed(factors)])


def clock(word, R):
    # S + R g E_f, no identity step after the final physical CX.
    body = stack(*word[:-1])
    last = join(R, word[-1])
    start = len(word[0].src)
    dst = last.dst[:start]+body.dst
    need(all(dst[i] == last.dst[i] for col in last.cols for i in col),
         "one output norm on shared birth pairs")
    cols = [{i+start: z for i, z in col.items()} for col in body.cols]+last.cols
    return Map(body.src+last.src, dst, cols)


def reverse_clock(word, back):
    # Apply the reversed incidence factors before the last gate adjoint,
    # summing contributions from all stages, never projecting out details.
    body = stack(*(B.adj() for B in word[:-1]))
    terminal = join(word[-1].adj(), back)
    start = len(word[0].src)
    src = terminal.src[:start]+body.src
    cols = [{} for _ in range(start)]+[dict(x) for x in body.cols]
    for j, col in enumerate(terminal.cols):
        if col:
            need(src[j] == terminal.src[j], "shared reverse boundary")
            cols[j].update({len(body.dst)+i: z for i, z in col.items()})
    return Map(src, body.dst+terminal.dst, cols)


def pairing(T, F, back, z, reciprocal, *, moved_input=False):
    # One common metric B=(I+zz*)^2 on the two frames I,F. Mix actual
    # addresses, including a coordinate of the terminal stage.
    n = len(T.src)
    I, L, K = eye(n), eye(n), eye(n)
    denominator = one
    for i, x in z.items():
        denominator = add(denominator, mul(x, x))
        for j, y in z.items():
            scatter(L.cols[j], i, mul(x, y))
            scatter(K.cols[j], i, neg(mul(reciprocal, mul(x, y))))
    need(mul(denominator, reciprocal) == one, "rank-one inverse coefficient")
    B = join(L, L)
    A, reverse = join(B, F), join(back, B)
    need(reverse == A.adj() and A != reverse and join(F, B) != A,
         "noncommuting pairing and swapped frames")
    gram = join(reverse, F)
    # Positivity follows from L=I+zz*, unitary F and back=F*.
    for Q, root, inverse in ((B, L, K), (gram, serial([F, L, back]), serial([F, K, back]))):
        need(root.adj() == root and join(root, root) == Q, "positive frame root")
        need(inverse.adj() == inverse and join(inverse, root) == join(root, inverse) == I,
             "inverse frame root")
    right = serial([F, K, back])
    W = serial([right, A, K])
    V = serial([K, reverse, right])
    need(W == T and V == T.adj() and join(V, W) == join(W, V) == I,
         "common positive metric cancels in both orders")
    for wrong in (join(K, A), join(A, right)):
        need(wrong != T and join(wrong.adj(), wrong) != I, "one-sided normalization fails")
    # A single degree B instead gives B^(1/2) T B^(-1/2). Similarity
    # preserves the spectrum, but V*V=I would require T*BT=B.
    V = serial([K, A, K])
    need(V == serial([K, T, L]) and serial([L, V, K]) == T,
         "one degree is a similarity")
    need(gram != B and join(V.adj(), V) != I, "different Grams break unitarity")
    # Even when the two-frame U equals T, fixed raw root labels need
    # not be orthogonal after identifying the new and old coordinates.
    root = plain([{i: one} if i < 4 else {} for i in range(n)], n)
    for metric, sqrt, inv, changes in ((B, L, K, True),
                                       (gram, serial([F, L, back]), right, moved_input)):
        moved = serial([inv, root, sqrt])
        need((join(metric, root) != join(root, metric)) == changes, "root commutator")
        need(join(moved, moved) == moved and (moved != moved.adj()) == changes,
             "raw root label stays orthogonal exactly in the commuting case")
    return right


def scalar_degree(T, sizes):
    """Check the hypotheses forcing a common degree on the whole clock."""
    n, final = sum(sizes), sizes[-1]
    need(sizes[0] == 4 and final == 32, "Spin and all three WORK bits")
    # Each root <- terminal WORK block is an invertible scalar times I_4.
    # Thus under DT=TD a scalar root degree forces the same terminal
    # degree if D preserves the stages and separates terminal WORK words.
    for w in range(final//4):
        y = w ^ (2 if w & 4 else 0)  # the actual final CX
        c = ap(3 + bin(y).count("1"))
        for spin in range(4):
            col = T.cols[n-final+4*w+spin]
            need({i: z for i, z in col.items() if i < 4} == {spin: c} and c != zero,
                 "full root block on every terminal WORK word")
    # If D acts as cI on the entire terminal subspace and commutes with
    # T, then (D-cI) vanishes on each earlier stage: its forward image
    # lies in the next stage and T is injective. Check every column,
    # including those outside the physically prepared prefix.
    stop = n-final
    for width, next_width in reversed(list(zip(sizes, sizes[1:]))):
        start = stop-width
        step = plain([{i-stop: z for i, z in col.items()} for col in T.cols[start:stop]],
                     next_width)
        need(all(0 <= i < next_width for col in step.cols for i in col), "one next stage")
        need(join(step.adj(), step) == eye(width), "backwards propagation by isometry")
        stop = start
    need(stop == 0, "all stages covered")


def two_copies(T):
    # X=(I,I)^t/sqrt(2), Y=XT. Omit the common 1/sqrt(2) until
    # pairing, so all three computed forms are twice the true Grams.
    n = len(T.src)
    X = plain([{i: one, i+n: one} for i in range(n)], 2*n)
    Y = join(X, T)
    price = [p if (i % n + i//n) % 2 else ap(-4) for i in range(2*n)]
    W = plain([{i: w} for i, w in enumerate(price)], 2*n)
    need(all(price[i] != price[i+n] for i in range(n)) and price[0] != price[1],
         "p and p^(-2) in opposite orders")
    A2 = serial([Y, W, X.adj()])
    B2 = serial([X, W, X.adj()])
    C2 = serial([Y, W, Y.adj()])
    # (p+p^(-2))/2=p^(-1), so the true inverse square root is aI.
    twice = plain([{i: add(one, one)} for i in range(n)], n)
    inv = plain([{i: a} for i in range(n)], n)
    need(B2 == C2 and serial([inv, B2, inv]) == twice, "common scalar mean")
    need(serial([inv, A2, inv]) == join(twice, T), "prices cancel on every column")


def verify():
    # Spin remains arbitrary. Three true WORK births, a SourceI through
    # the original port, then a final literal fullStep G;CX on a pair.
    sample = [birth(4), source(8), golden(8, 4), golden(8, 4),
              birth(8), cx(16, 4, 8), birth(16), golden(32, 16), cx(32, 16, 8)]
    direct, raw = zip(*sample)
    sizes = [len(B.src) for B in direct]
    J = [B if len(B.src) != len(B.dst) else eye(len(B.src)) for B in direct[:-1]]
    R = direct_return(sizes, J)
    forward, backward = cylinder_return(sizes)
    need(forward.unit() == R and backward.unit() == R.adj(), "G3 both directions")
    T = clock(direct, R)
    C = clock(raw, forward)
    reverse_tick = reverse_clock(raw, backward)
    need(C.unit() == T, "G5 including all unused columns")
    need(reverse_tick == C.adj(), "reversed incidence and adjoint agree before normalization")
    need(join(C.adj(), C).unit() == join(C, C.adj()).unit() == eye(sum(sizes)),
         "G6 both full products")

    scalar_degree(T, sizes)
    two_copies(T)

    # Physical word on every root column, then reverse ALL stages.
    U = serial(direct)
    reverse = serial([B.adj() for B in reversed(raw)])
    need(serial(raw).unit() == U and reverse.unit() == U.adj(), "ordered products")
    need(serial(raw, False).unit() != U, "unglued physical word")
    root = plain([{i: one} for i in range(4)], sum(sizes))
    cycle = serial([C]*len(raw))
    need(join(cycle, root).unit() == join(R, U), "physical word enters G3 once")
    need(serial([reverse_tick]*len(raw)).unit() == cycle.unit().adj(),
         "all-clock adjoint in the opposite order")
    need(serial([C]*len(raw), False).unit() != cycle.unit(), "unglued clock")
    # ||z||^2=p or 1+p, so both reciprocals belong to Z[a].
    z1 = {0: p, 11: neg(ap(4)), 131: ap(5)}
    z2 = {0: one, 76: p, 119: neg(ap(3))}
    R1 = pairing(T, C.unit(), reverse_tick.unit(), z1, p, moved_input=True)
    R2 = pairing(T, C.unit(), reverse_tick.unit(), z2, ap(4))
    need(join(R1, R2) != join(R2, R1), "noncommuting boundary metrics")
    # Same births and closing incidence, a different physical G/SourceI order.
    alt = sample.copy()
    alt[1], alt[2] = alt[2], alt[1]
    direct2, raw2 = zip(*alt)
    T2 = clock(direct2, R)
    need(T2 != T, "the metric does not erase a change of body")
    pairing(T2, clock(raw2, forward).unit(), reverse_clock(raw2, backward).unit(), z2, ap(4))
    print("H.1 coherent fixture, G3-G6 dimension", sum(sizes), "terminal dimension", sizes[-1])
    print("Two noncommuting positive pairings, both directions and one-sided controls.")
    print("Single-degree similarity, root labels, backward propagation and paired prices.")
    print("Three births, SourceI, G, CX, all columns and reversed word. GR_closed=false")


if __name__ == "__main__":
    verify()
