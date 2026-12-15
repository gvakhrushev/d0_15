"""Three-address check of the diagonal metric and the IG44 orientation.

Assumes one common positive diagonal weight on output addresses, including
after CX. All comparisons are between normalized probabilities.
"""
from itertools import product

import sympy as sp


def need(test, label):
    if not test:
        raise ArithmeticError(label)


p = sp.Symbol("p", positive=True)
bits = (1, 2, 4)
q = sp.symbols("q0:8", positive=True)


def size(mask):
    return bin(mask).count("1")


def factor(S):
    return q[0]*sp.prod(q[i]/q[0] for i in bits if i & S)


def masses(S, i, target=0):
    """Unnormalized masses for control i on G_S e, optionally after CX."""
    out = [0, 0]
    for X in range(8):
        if X & ~S:
            continue
        bit = int(bool(X & i))
        address = X ^ target if bit else X
        out[bit] += p**(size(S)+size(X))*q[address]
    return out


def difference(left, right):
    # Clear both positive denominators in Pr_left(1) - Pr_right(1).
    return sp.expand(left[1]*right[0]-right[1]*left[0])


def metric():
    known, first, second = {}, [], []
    for S in sorted(range(1, 8), key=size):
        for i in bits:
            if not i & S:
                continue
            eq = difference(masses(S, i), masses(i, i))
            first.append(eq)
            # Check each choice separately. Only proper subsets were solved.
            expected = p**(2*size(S)+1)*q[0]*(q[S]-factor(S))
            need(sp.cancel(eq.subs(known)-expected) == 0, "triangular recurrence")
        if size(S) > 1:
            known[q[S]] = factor(S)

    # When control = 0 the entire mass is unchanged. For control = 1
    # the two target weights exchange places.
    for i in bits:
        for j in bits:
            if i == j:
                continue
            before = masses(i | j, i)
            after = masses(i | j, i, j)
            eq = difference(after, before)
            second.append(eq)
            scale = before[0]*p**3*(1-p)
            need(sp.expand(eq-scale*(q[i | j]-q[i])) == 0, "CX exchange")
            expected = scale*q[i]*(q[j]-q[0])/q[0]
            need(sp.cancel(eq.subs(known)-expected) == 0, "one arrow per target")
    equal = {w: q[0] for w in q}
    need(all(factor(S).subs(equal) == q[0] for S in range(8)), "common scalar")
    need(all(eq.subs(equal) == 0 for eq in first+second), "flat metric passes")

    # Neither family alone suffices, even with every choice of control.
    def passes(equations, values):
        return all(sp.rem(eq.subs(values), p**2+p-1, p) == 0 for eq in equations)

    only_first = {q[X]: 2**size(X) for X in range(8)}
    only_second = {q[X]: 1 if X else 2 for X in range(8)}
    need(passes(first, only_first) and not passes(second, only_first), "product gauge")
    need(passes(second, only_second) and not passes(first, only_second), "free q0")


def orientation():
    # Allow even separate real signs for the two address rotations.
    a = sp.Symbol("a", positive=True)
    golden = a**4+a**2-1

    def gate(sign):
        return sp.Matrix([[sign*a, -a**2], [a**2, sign*a]])

    lo, hi = sp.Rational(78, 100), sp.Rational(79, 100)
    need(golden.subs(a, lo) < 0 < golden.subs(a, hi), "positive root bracket")
    for control, target in product((-1, 1), repeat=2):
        G = gate(control)
        state = sp.kronecker_product(G[:, 0], gate(target)[:, 0]).as_mutable()
        state.row_swap(2, 3)
        out = sp.kronecker_product(G, sp.eye(2))*state
        need(sp.rem(out.dot(out)-1, golden, a) == 0, "unit output")
        amplitude = control*a**4*(target+a)
        need(all(sp.expand(t-amplitude) == 0 for t in out[2:]), "IG44 amplitudes")
        # The strict label ordering fixes the target sign independently
        # of the control. Both probabilities use the common scalar metric.
        if target == 1:
            need(2*lo**8*(1+lo)**2 > sp.Rational(1, 2), "positive orientation")
        else:
            need(2*hi**8*(1-lo)**2 < sp.Rational(1, 2), "opposite orientation")


if __name__ == "__main__":
    metric()
    orientation()
    print("n=3: four subset comparisons + three CX targets force q_X=q0")
    print("IG44 fixes each target sign. Each metric family alone leaves freedom.")
