"""JB12–20. Exact finite policy affinities, numerical reader and slope tests.

An action is a tuple of children, one per reported answer. Both input labels
use the same instrument. The reader knows only the action and earlier answers.
"""
from fractions import Fraction
from itertools import product
from math import isqrt, sqrt

import numpy as np


def need(ok, message):
    if not ok:
        raise ArithmeticError(message)


def close(x, y, message):
    need(np.max(np.abs(x-y)) < 2.e-12, message)


def affinity(mass):
    """Fixtures have rational leaf affinities, including literal zero."""
    x = mass[0]*mass[1]
    r = Fraction(isqrt(x.numerator), isqrt(x.denominator))
    need(r*r == x, "fixture affinity must be exact")
    return r


class Node:
    def __init__(self, mass, actions):
        self.mass, self.actions = mass, actions
        need(min(mass) >= 0 and max(mass) <= 1, "subnormalized input")
        for children in actions:
            need(children and tuple(map(sum, zip(*(c.mass for c in children)))) == mass,
                 "both input masses conserved separately by every action")
        self.bound = (min(sum(c.bound for c in children) for children in actions)
                      if actions else affinity(mass))

    def policies(self):
        # Independently enumerate the complete leaf lists, respecting the
        # possibility of a different next action after each observed answer.
        if not self.actions:
            yield (self.mass,)
        for children in self.actions:
            for selected in product(*(child.policies() for child in children)):
                yield sum(selected, ())


def columns(mass, c):
    """Two real columns of the prescribed Gram matrix, without inversion."""
    x, y = mass
    need(c*c <= x*y, "positive Gram matrix")
    if not x:
        return np.array([[0., sqrt(y)], [0., 0.]])
    return np.array([[sqrt(x), float(c)/sqrt(x)], [0., sqrt(y-c*c/x)]])


def construct(node, c):
    """Return all instruments at this node, including unreachable branches."""
    need(abs(c) <= node.bound, "requested overlap exceeds the policy bound")
    source = columns(node.mass, c)
    instruments = []
    for children in node.actions:
        total = sum(child.bound for child in children)
        parts = [c*child.bound/total if total else Fraction(0) for child in children]
        need(sum(parts) == c, "JB13 signed allocation")
        target = np.vstack([columns(child.mass, z) for child, z in zip(children, parts)])
        close(target.T@target, source.T@source, "JB13 conserved Gram matrix")
        # Orthogonal extension on the entire two-dimensional input, even
        # for parallel columns, one missing label or zero support.
        left, _, right = np.linalg.svd(target@source.T, full_matrices=False)
        V = left@right
        close(V.T@V, np.eye(2), "JB14 complete isometry")
        close(V@source, target, "JB14 label-blind simultaneous realization")
        subtrees = [construct(child, z) for child, z in zip(children, parts)]
        instruments.append((V, subtrees))
    return instruments


def replay(node, state, instruments):
    # Feed actual projected amplitudes down every path, without substituting
    # the target columns or renormalizing after a zero-probability answer.
    close(np.sum(state**2, axis=0), np.array(node.mass, float), "JB14 path masses")
    need(len(instruments) == len(node.actions), "missing action")
    for children, (V, subtrees) in zip(node.actions, instruments):
        branches = V@state
        close(V.T@branches, state, "JB14 coherent inverse before registration")
        for child, projected, subtree in zip(children, branches.reshape(-1, 2, 2), subtrees):
            replay(child, projected, subtree)


def check(node):
    values = []
    for leaves in node.policies():
        need(tuple(map(sum, zip(*leaves))) == node.mass, "JB12 normalized policy")
        values.append(sum(map(affinity, leaves)))
    need(min(values) == node.bound, "JB12 exhaustive policy minimum")
    for scale in (-1, Fraction(-2, 5), 0, Fraction(3, 7), 1):
        c = scale*node.bound
        replay(node, columns(node.mass, c), construct(node, c))
    return values


def noisy_event():
    """Fixed event-only channels. The last two compete for the best policy."""
    p = (sqrt(5)-1)/2
    b0, b1 = p**2, p**3
    z, old = .13, np.array([.4, .9])
    channels = [
        ([1., 0., 0.], [0., 1., 0.]),  # exact event, plus unreachable leaf
        ([.4, 0., .6], [.4, 0., .6]),  # no information
        ([.5, .5], [.5+1.e-10, .5-1.e-10]),  # below subtraction precision
        ([.5, .5, 0.], [0., 1., 0.]),
        ([0., .22, .78], [.11, .11, .78]),
    ]

    def deficit(Q, channel):
        A, B = np.asarray(channel)
        close(np.array([A.sum(), B.sum()]), 1., "JB16 normalized laws")
        q = p*p+p**3*Q
        u = q*(1-q)
        r = np.array([p*p*Q/(1-q), p*Q/q])
        dr = p**3/np.array([1-q, q])**2
        d = p**3*Q*(1-Q)/u
        close(r[1]-r[0], d, "JB16 posterior gap")
        dd = p**3*(1-2*Q)/(Q*(1-Q)*u)
        close((dr[1]-dr[0])/d, dd, "JB18 logarithmic derivative")
        live = A+B > 0
        A, B = A[live], B[live]
        root = np.sqrt((1-r[:, None])*A+r[:, None]*B)
        denom = root.sum(axis=0)
        terms = .5*(d*(B-A)/denom)**2
        D = terms.sum()
        close(1-D, np.sum(root[0]*root[1]), "JB17 affinity")
        lower, upper = 2*dd-p/(Q*(1-q)), 2*dd+p/((1-Q)*q)
        log_slopes = 2*dd-(dr[:, None]*(B-A)/root).sum(axis=0)/denom
        need(.07/Q < lower and np.all(log_slopes >= lower-1.e-12)
             and np.all(log_slopes <= upper+1.e-12), "JB18 leafwise bounds")
        slope = np.sum(terms*log_slopes)
        tv = np.abs(B-A).sum()/2
        witness = .5*(d*tv)**2
        need(D >= witness*(1-1.e-12), "JB19 TV witness")
        need(1-D >= p**1.5/sqrt(u)-1.e-12, "JB19 event is more informative")
        if tv:
            need(D > 0 and lower-1.e-12 <= slope/D <= upper+1.e-12, "JB18 slope")
        else:
            need(D == slope == 0, "JB18 identical histories")

        # One fixed nonzero RC3 old compression. The larger axis value
        # decreases while the negative log determinant increases.
        gap = sqrt((b0-b1)**2+4*b0*b1*(1-D)**2)
        h = (b0+b1+gap)/2
        dh = -2*b0*b1*(1-D)*slope/gap
        diagonal = 1-z+z*h*old
        W = np.sum(z*old/diagonal)
        bound = 2*W*b0*b1/(b0+b1)*p**1.5/sqrt(u)*.07/Q*witness
        need(-W*dh >= bound >= 0 and (bound > 0) == (tv > 0), "JB20 positive gain")
        return D, slope, -np.log(diagonal).sum(), -W*dh

    previous = None
    winners = set()
    for Q in (.064, .09, .13, .16, .194):
        results = [deficit(Q, channel) for channel in channels]
        need(0 < results[2][0] < 1.e-18, "JB17 weak distinction survives")
        for channel, (_, slope, _, gain) in zip(channels, results):
            step = 1.e-6
            lo, hi = [deficit(Q+t, channel) for t in (-step, step)]
            numeric = (hi[0]-lo[0])/(2*step)
            need(abs(numeric-slope) <= 2.e-8*abs(slope), "JB18 relative derivative")
            need(abs((hi[2]-lo[2])/(2*step)-gain) < 3.e-10, "JB20 RC3 derivative")
        best = max((3, 4), key=lambda i: results[i][0])
        winners.add(best)
        D, _, J, _ = results[best]
        if previous:
            q0, d0, j0 = previous
            need(D >= (Q/q0)**.07*d0 and J > j0, "JB19–20 increasing envelope")
        previous = Q, D, J
    need(winners == {3, 4}, "JB19 genuine change of optimal policy")


def main():
    def node(x, y, *actions):
        # The unnormalized root weights are 9/25 and 4/25.
        return Node((Fraction(9*x, 625), Fraction(4*y, 625)), actions)

    # The first action looks better immediately. The second allows a
    # different informative continuation at each of its two answers.
    first = (node(9, 16), node(16, 9))
    second = (node(9, 9, (node(4, 0), node(0, 4), node(5, 5)), (node(9, 9),)),
              node(16, 16, (node(16, 16),), (node(12, 0), node(0, 12), node(4, 4))))
    root = node(25, 25, first, second)
    values = check(root)
    immediate = [sum(affinity(c.mass) for c in action) for action in root.actions]
    need(immediate[0] < immediate[1] and values[0] > min(values),
         "JB15 greedy choice fails")
    need(len(values) == 5 and values[2] == root.bound == Fraction(54, 625)
         and min(values[1], values[4]) > root.bound, "JB15 adaptation is strict")
    # An overlap compatible with both first readings is ruled out by the
    # actual leaves of a single adaptive policy, by branchwise Cauchy–Schwarz.
    too_large = (root.bound+min(immediate))/2
    need(all(too_large <= a for a in immediate) and any(too_large > x for x in values),
         "JB15 local feasibility is insufficient")
    check(node(25, 25, (node(9, 9), node(16, 16), node(0, 0))))
    check(node(25, 25, (node(25, 0), node(0, 25)), first))
    check(node(0, 25, (node(0, 9), node(0, 16))))
    check(node(0, 0, (node(0, 0), node(0, 0))))
    noisy_event()
    print(f"JB12–20 greedy={immediate[0]}, adaptive={root.bound}, paths and slopes OK."
          " GR_closed=false")


if __name__ == "__main__":
    main()
