"""Exact finite GAIN consistency check on the 132-dimensional coherent clock.

P[j,i] is the leaf probability of a decision tree started at address j.
It is checked against |T[i,j]|², not a measurement inserted into the clock.
Signed edge gains with prescribed means are tested algebraically. No
physical rule selecting those gains or the normalizing degree is inferred.
"""
from collections import Counter
from fractions import Fraction
from itertools import accumulate

import check_cylinder_clock as fixture
from check_single_sign_clock_gauge import add, mul, need, neg, one, p, power, total, zero
from check_single_sign_integer import sign


def scalar(x):
    return (x, 0, 0, 0)


def inverse(x):
    # Conjugate the coefficients in Q[p], p²=1-p.
    u, odd, v, tail = x
    norm = u*u-u*v-v*v
    need(odd == tail == 0 and norm != 0, "nonzero Q(p) pivot")
    return (Fraction(u-v, norm), 0, Fraction(-v, norm), 0)


def solve(rows, rhs):
    """Sparse elimination of I+P. A pivot in every column proves invertibility."""
    matrix = [dict(row) for row in rows]
    y = list(rhs)
    for j, row in enumerate(matrix):
        row[j] = add(one, row.get(j, zero))
    for j, row in enumerate(matrix):
        scale = inverse(row.pop(j, zero))
        y[j] = mul(y[j], scale)
        for i in row:
            row[i] = mul(row[i], scale)
        for k in range(j+1, len(matrix)):
            other = matrix[k]
            if j not in other:
                continue
            factor = neg(other.pop(j))
            y[k] = add(y[k], mul(factor, y[j]))
            for i, v in row.items():
                fixture.scatter(other, i, mul(factor, v))
    for j in reversed(range(len(matrix))):
        y[j] = add(y[j], neg(total(mul(x, y[i]) for i, x in matrix[j].items())))
    return y


def address_tree(stage, x, start):
    """Yield (word, output, sign). A costs one unit, B costs two."""
    if stage in (0, 4, 6):
        width = start[stage+1]-start[stage]
        yield "A", start[stage+1]+x, 1
        yield "B", start[stage+1]+x+width, 1
    elif stage == 1:
        target = x ^ 1 if x & 4 else x
        yield "", start[2]+target, -1 if x & 4 and x & 1 else 1
    elif stage in (2, 3, 7):
        mask = 16 if stage == 7 else 4
        yield "A", start[stage+1]+x, 1
        yield "B", start[stage+1]+(x ^ mask), -1 if x & mask else 1
    elif stage == 5:
        yield "", start[6]+(x ^ 8 if x & 4 else x), 1
    else:
        need(stage == 8, "closing CX")
        x = x ^ 8 if x & 16 else x
        path = ""
        for child, mask in ((7, 16), (5, 8), (1, 4)):
            # The mean continues with probability p or p². Its complement
            # exits at the actual birth stage and splits there as (-p,a).
            bit = bool(x & mask)
            x &= ~mask
            detail = path+("A" if bit else "B")
            for out, letter in enumerate(("B", "A")):
                yield detail+letter, start[child]+x+out*mask, 1 if out == bit else -1
            path += "B" if bit else "A"
        yield path, x, 1


def clock_rows():
    word = [fixture.birth(4), fixture.source(8), fixture.golden(8, 4),
            fixture.golden(8, 4), fixture.birth(8), fixture.cx(16, 4, 8),
            fixture.birth(16), fixture.golden(32, 16), fixture.cx(32, 16, 8)]
    direct, _ = zip(*word)
    sizes = [len(g.src) for g in direct]
    start = list(accumulate([0]+sizes))
    references = [g if len(g.src) != len(g.dst) else fixture.eye(len(g.src))
                  for g in direct[:-1]]
    T = fixture.clock(direct, fixture.direct_return(sizes, references))
    need(start[-1] == 132 and fixture.join(T.adj(), T) == fixture.eye(132), "unit tick")
    rows, lengths, stages = [], [], []
    for stage, width in enumerate(sizes):
        for x in range(width):
            col = T.cols[start[stage]+x]
            row, k, words = {}, {}, []
            for word, i, orientation in address_tree(stage, x, start):
                need(i not in row, "no two leaves at the same endpoint")
                need(all(not (w.startswith(word) or word.startswith(w)) for w in words),
                     "prefix-free tree")
                words.append(word)
                k[i] = word.count("A")+2*word.count("B")
                row[i] = power(p, k[i])
                need(col[i] == mul(scalar(orientation), fixture.ap(k[i])),
                     "signed amplitude from the tree")
            need(row == {i: mul(t, t) for i, t in col.items()}, "entrywise squared tick")
            need(total(row.values()) == one, "exhaustive input")
            rows.append(row)
            lengths.append(k)
            stages.append(stage)
    for i in range(len(rows)):
        need(total(row.get(i, zero) for row in rows) == one, "output mass")
    # Suppressing the newest birth detail loses positive mass at every final input.
    for row in rows[start[8]:]:
        kept = total(v for i, v in row.items() if stages[i] != 7)
        need(sign(add(one, neg(kept))) > 0, "missing terminal detail")
    return rows, lengths, stages


def expectation(row, f):
    return total(mul(prob, f(i)) for i, prob in row.items())


def gain(rows, lengths, stages, fee, expected, negative_net):
    costs = [{i: k+1+fee(stage) for i, k in ks.items()}
             for stage, ks in zip(stages, lengths)]
    entropy = [expectation(row, lambda i: scalar(ks[i])) for row, ks in zip(rows, lengths)]
    rhs = [add(expectation(row, lambda i: scalar(c[i])), mul(scalar(Fraction(-3, 2)), H))
           for row, c, H in zip(rows, costs, entropy)]
    h = solve(rows, rhs)
    counts, net_sign = Counter(), Counter()
    for j, row in enumerate(rows):
        need(add(h[j], expectation(row, h.__getitem__)) == rhs[j], "full linear system")
        info = {}
        for i in row:
            c, k = scalar(costs[j][i]), scalar(lengths[j][i])
            half = mul(scalar(Fraction(1, 2)), k)
            info[i] = add(add(c, neg(half)), neg(add(h[j], h[i])))
            counts[sign(info[i])] += 1
            if len(row) == 1:
                need(info[i] == zero, "deterministic edge has zero information")
            # Exact exponents: D_j=p^(2 h_j), so D^(-1/2) A D^(-1/2)
            # has exponent k/2. The edge sign was checked above.
            net = add(c, neg(info[i]))
            net_sign[sign(net)] += 1
            need(add(net, neg(add(h[j], h[i]))) == half, "normalized amplitude")
        need(expectation(row, info.__getitem__) == entropy[j], "conditional GAIN")
    signs = tuple(counts[s] for s in (-1, 0, 1))
    need(signs == expected, "exact signs of the individual gains")
    need(net_sign[-1] == negative_net and net_sign[1] == 400-negative_net,
         "exact signs of the net costs")
    print("fees beyond k+1", [fee(j) for j in range(9)],
          "gain (-,0,+)", signs, "negative net", net_sign[-1])


def swap_control():
    # P exchanges the states. I+P annihilates (1,-1). Both equations
    # demand the same sum of potentials, impossible at costs 1 and 2.
    swap = [{1: one}, {0: one}]
    alternating = [one, neg(one)]
    for j, row in enumerate(swap):
        need(add(alternating[j], expectation(row, alternating.__getitem__)) == zero,
             "bipartite null vector")
    need(total(mul(x, scalar(c)) for x, c in zip(alternating, [1, 2])) != zero,
         "alternating obstruction for unequal deterministic costs")


if __name__ == "__main__":
    data = clock_rows()
    gain(*data, lambda j: 0, (12, 24, 364), 40)
    gain(*data, lambda j: j % 3, (0, 24, 376), 40)
    gain(*data, lambda j: j, (0, 24, 376), 0)
    swap_control()
