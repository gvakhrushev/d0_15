"""Exact two-copy SAM effect after a diagonal record isometry.

The record sectors are orthogonal. Within each sector the recovered SAM
labels share the same frame. This is a finite matrix witness only. No
physical implementation, access to sealed wires or price is assumed.
"""
from fractions import Fraction as R
from itertools import product
from math import isqrt, prod


def need(condition, label):
    if not condition:
        raise ArithmeticError(label)


def root(q):
    value = R(isqrt(q.numerator), isqrt(q.denominator))
    need(value * value == q, "non-square rational")
    return value


m, M = 2, 2
labels = range(1 << m)
inputs = range(1 << (m * M))
records = tuple(product((0, 1), repeat=M))
half = R(1, 2)
q = (R(20, 29)**2, R(65, 97)**2, R(65, 97)**2, R(65, 97)**2)


def complement(b):
    return b ^ (len(inputs) - 1)


def blocks(b):
    return tuple((b >> (m * j)) & (len(labels) - 1) for j in range(M))


def matrix(entry):
    return tuple(tuple(entry(b, c) for c in inputs) for b in inputs)


def diagonal_part(effect):
    return matrix(lambda b, c: effect[b][c] if b == c else R(0))


def pair_mean(effect, b, sign):
    """Expectation on (|b> + sign |complement(b)>)/sqrt(2)."""
    c = complement(b)
    return half * (effect[b][b] + effect[c][c]
                   + sign * (effect[b][c] + effect[c][b]))


def main():
    need(len(q) == len(labels) and len(set(q)) >= 2, "single-copy table")
    for x in q:
        # p^2 = (3 - sqrt(5))/2, and 3 - 2*x is positive here.
        need(0 < x < half and (3 - 2*x)**2 < 5, "golden collar")
        need(root(x)**2 + root(1-x)**2 == 1, "normalized amplitudes")
    affinity = {}
    for i in labels:
        j = i ^ (len(labels) - 1)
        affinity[i] = root(q[i] * q[j]) + root((1-q[i]) * (1-q[j]))
    need(min(affinity.values()) == R(2812, 2813), "nontrivial affinity")
    need(max(affinity.values()) == 1, "equal-law control")

    t = {b: {r: prod(q[i] if bit else 1-q[i]
                     for i, bit in zip(blocks(b), r)) for r in records}
         for b in inputs}
    for b in inputs:
        need(sum(t[b].values()) == 1, "record mass")
        for j, i in enumerate(blocks(b)):
            need(sum(t[b][r] for r in records if r[j]) == q[i], "marginal")

    # Direct compression sum_r K_r^* P K_r, K_r = diag(sqrt(t_b(r))).
    P = matrix(lambda b, c: half * ((b == c) + (complement(b) == c)))
    E = matrix(lambda b, c: sum(root(t[b][r]) * P[b][c] * root(t[c][r])
                                for r in records))
    for b in inputs:
        c = complement(b)
        factor = prod(affinity[i] for i in blocks(b))
        need(E[b][b] == half and E[b][c] == E[c][b] == half * factor,
             "record sum versus product")
        need(all(E[b][d] == 0 for d in inputs if d not in (b, c)),
             "complement-pair support")

    # The symmetric 2x2 blocks have the complete +/- pair eigenbasis.
    errors = []
    for b in inputs:
        if b < complement(b):
            for sign in (-1, 1):
                need(pair_mean(P, b, sign) == half * (1+sign), "P eigenvalue")
                value = pair_mean(E, b, sign)
                need(0 <= value <= 1, "recovered effect")
                errors.append(abs(value - pair_mean(P, b, sign)))
    norm = max(errors)
    need(len(errors) == len(inputs) and 0 < norm < half, "error spectrum")
    need(norm == half * (1-min(affinity.values())**M), "operator norm")

    # Complete SAM dephasing kills all off-diagonals. Classical inputs
    # cannot distinguish any of these effects, even on every basis label.
    dephased = diagonal_part(E)
    need(dephased == diagonal_part(P) and dephased != E, "classical tests")
    need(pair_mean(dephased, 0, 1) == half and pair_mean(P, 0, 1) == 1,
         "dephasing error 1/2")

    # With all SAM bits live, the even-parity test in the X eigenbasis
    # realizes P algebraically. H tensor 4 has exact entries +/- 1/4.
    H = matrix(lambda b, c: R((-1)**bin(b & c).count("1"), 4))
    even = [k for k in inputs if bin(k).count("1") % 2 == 0]
    need(matrix(lambda b, c: sum(H[k][b]*H[k][c] for k in even)) == P,
         "live X parity")
    # Before recording, replacing the SAM basis would also change the
    # prescribed diagonal record effects whenever they fail to commute.
    need(any(t[0][r] != t[complement(0)][r] for r in records),
         "record does not commute with P")
    # Seal any SAM bit before that test, with no prior parity copy.
    # I_sealed tensor any live effect has zero matrix element between
    # complementary labels, even with access to every record sector.
    for bit in range(m*M):
        mask = 1 << bit
        for b in inputs:
            c = complement(b)
            overlap = int((b & mask) == (c & mask))
            need(all(overlap * root(t[b][r]*t[c][s]) == 0
                     for r in records for s in records),
                 "cross term after tracing out the sealed bit")
            need(E[b][c] > 0, "sealed test cannot reproduce the live effect")

    print(f"SAM m={m} M={M} inputs={len(inputs)} records={len(records)} "
          f"min_affinity={min(affinity.values())} error_norm={norm}")
    print("classical_gap=0 dephased_error=1/2 live_X_parity=exact "
          "sealed_SAM_contrast=0")


if __name__ == "__main__":
    main()
