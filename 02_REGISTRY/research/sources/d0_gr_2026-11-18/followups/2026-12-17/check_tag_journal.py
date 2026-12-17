"""Deterministic finite monitored tests. No trajectory sampling or postselection.

Sparse real density matrices use Z[a], a^4+a^2=1. Bounds on a are proved
by integer comparisons. No decision is made from a floating point value.
"""
from fractions import Fraction
from itertools import combinations_with_replacement
from math import isqrt

from check_tag_selection import (
    D, ID, I, P, Z, add, check, complement, cut_data, mul, paid_clock,
    product, scale, trace,
)


def bracket(x):
    """An absolute enclosure even if the coefficients have grown enormously."""
    b = max(abs(c).bit_length() for c in x) + 80
    den = 1 << b
    a = isqrt((isqrt(5*den**4)-den**2)//2)

    def poly(u):
        return u**4 + u*u*den**2 - den**4

    check(poly(a) <= 0 < poly(a+1), "square-root enclosure")
    val = sum(c*a**i*den**(3-i) for i, c in enumerate(x))
    eps = sum(i*abs(c) for i, c in enumerate(x))*den**2
    return Fraction(val-eps, den**3), Fraction(val+eps, den**3)


def neg(x):
    return scale(-1, x)


def higher(x, y):
    return bracket(add(x, neg(y)))[0] > 0


def density_step(B):
    """Store every nonzero column of rho -> B rho B^T."""
    return {(i, j): [((s, t), mul(a, b)) for s, a in x.items() for t, b in y.items()]
            for i, x in enumerate(B) for j, y in enumerate(B) if x and y}


def apply(op, x):
    result = {}
    for ij, a in x.items():
        for st, b in op.get(ij, ()):
            result[st] = add(result.get(st, Z), mul(a, b))
    return {ij: a for ij, a in result.items() if a != Z}


def total(x):
    return add(Z, *(a for (i, j), a in x.items() if i == j))


def merge(x, y):
    return {ij: v for ij in x.keys() | y.keys()
            if (v := add(x.get(ij, Z), y.get(ij, Z))) != Z}


def journal(layers, extra, horizon, dormant=False):
    """One full Spin copy. 'No' continues at every layer, including the seam."""
    _, _, live, cuts = cut_data(layers, extra, dormant)
    length = len(layers)
    size = length*D
    e = add(*(trace(m) for m in live))
    rank = add(*(trace(m) for m in cuts))
    steps = []
    for i, step in enumerate(layers):
        nxt = cuts[(i+1) % length]
        yes = product(nxt, step)
        no = product(complement(nxt), step)
        steps.append((density_step(yes), density_step(no)))
    accepted = {(0, 0): I}
    denied = {}
    yes_count = no_count = exits = first = alive = losses = Z
    for k in range(horizon):
        t = k % length
        ok, fail = steps[t]
        old = merge(accepted, denied)
        alive = add(alive, total(old))
        yes_count = add(yes_count, total(accepted))
        no_count = add(no_count, total(denied))
        exits = add(exits, total(apply(fail, accepted)))
        admitted, denied = apply(ok, old), apply(fail, old)
        escaped = add(total(old), neg(total(admitted)), neg(total(denied)))
        losses = add(losses, scale(k+1, escaped))
        if t == length-1:
            first = add(first, scale(k+1, total(admitted)))
            accepted = {}
        else:
            accepted = admitted
    tail = add(total(accepted), total(denied))
    budget = scale(size, I)
    d = add(budget, neg(first))
    a = add(budget, neg(e), neg(no_count))
    residual = add(budget, neg(alive))
    delta_rank = add(rank, neg(e))
    check(d == add(residual, scale(horizon, tail), losses), "weighted first hits")
    check(alive == add(yes_count, no_count), "partition of the journal")
    check(a == add(delta_rank, residual, yes_count, neg(rank)), "archive count")
    check(not higher(delta_rank, a), "rank bound")
    return d, a, exits, residual, losses


def gap_control():
    # Exact finite hostile controls for the arity bound, including saturation.
    v = [I]
    for _ in range(14):
        v.append(mul(v[-1], P))
    for s in range(1, 5):
        candidates = (add(*(v[k] for k in exps))
                      for exps in combinations_with_replacement(range(1, 13), s))
        for mass in candidates:
            delta = add(I, neg(mass))
            if higher(delta, Z):
                check(not higher(v[2*s], delta), "forbidden narrow integer deficit")
        check(add(*v[1:2*s:2], v[2*s]) == I, "sharp geometric row gap")
    # Two signed routes in one cell can defeat the single-arrow hypothesis.
    x = add(I, neg(v[12]))
    check(higher(I, mul(x, x)) and higher(mul(x, x), add(I, neg(v[4]))),
          "destructive interference bypasses the single-arrow gap")


def verify():
    layers, _ = paid_clock()
    horizon = 18*len(layers)*(D//2)
    budgets = []
    for extra, dark, rank, hidden in ((0, False, 0, 0), (4, False, 2, 1),
                                      (8, False, 2, 2), (0, True, 1, 1)):
        d, a, exits, rem, loss = journal(layers, extra, horizon, dark)
        check(loss == Z, "unitarity throughout the clock")
        gap = add(mul(P, P), scale(1+hidden, I), neg(exits))
        check(not higher(Z, gap) and not higher(gap, rem), "independent feedback count")
        check(not higher(scale(rank, I), a), "extra ranks")
        budgets.append(add(d, a))
        print(f"extra={extra} late={dark} N={horizon} "
              f"d={float(bracket(d)[1]):.12g} a={float(bracket(a)[1]):.12g} "
              f"10={float(bracket(exits)[1]):.12g}")
    check(higher(I, scale(8*4, budgets[0])), "finite strict test on all four Spin copies")
    check(higher(scale(71, I), scale(4000, budgets[0])) and
          higher(scale(4000, budgets[0]), scale(70, I)), "0.070 < total < 0.071")
    # If one of four Spin copies loses probability eta every step, its
    # histories of length j get factor (1-eta)^j. Even this non-unitary
    # clock passes the numerical threshold without the integer restriction.
    eta = Fraction(1, 10**8)
    check(4*bracket(budgets[0])[1]+2*D*len(layers)*horizon*eta < Fraction(1, 8),
          "the continuous-loss control also passes the coarse threshold")
    early_d, early_a, _, _, _ = journal(layers, 0, 8*len(layers)*(D//2))
    check(higher(add(early_d, early_a), I), "the eight-block journal is inconclusive")
    check(all(higher(x, I) or x == I for x in budgets[1:]), "all wrong cuts rejected")
    other, _ = paid_clock(-1)
    check(journal(layers, 0, horizon) == journal(other, 0, horizon),
          "one mandatory journal leaves an orientation unresolved")
    partial = layers.copy()
    # Erase part of the address entering the root; count missing mass separately.
    partial[-1] = product([{0: P}] + ID[1:], layers[-1])
    d, _, _, _, loss = journal(partial, 0, horizon)
    check(higher(loss, Z) and not higher(P, d), "d bounds the true loss p")
    gap_control()
    print("Integer row gaps for s=1..4, interference and loss controls verified.")


if __name__ == "__main__":
    verify()
