"""The common prefix, the actual graph, and three exact negative controls.

All weights and matrices below are algebraic. The detector examples test
implications of the abstract readout rules, not physical admission in #334.
"""
from itertools import product

from sympy import Matrix, Rational, diag, eye, simplify, sqrt, zeros

from check_access import reachable, require

p = (sqrt(5) - 1) / 2
q = 1 - p


def equal(x, y):
    return simplify(x - y) == 0


def same(x, y):
    return all(equal(a, 0) for a in x - y)


def birth():
    """One root. No discarding of AA and BB to force a two-way split."""
    require(equal(q, p**2) and 0 < q < p < 1, "phi weights")
    law = {(): 1}
    for n in range(1, 9):
        old = law
        law = {s+(i,): m*v for s, m in old.items() for i, v in enumerate((p, q))}
        require(all(equal(m*p + m*q, m) for m in set(old.values())), "prefix mass")
        require(len(law) == 2**n, "full support")
        if n < 2:
            continue
        require(equal(law[(0, 1)+(0,)*(n-2)], law[(1, 0)+(0,)*(n-2)]), "AB/BA")
        # Before the return both see the original pair, then their own births.
        views = {(s[:2]+s[2::2], s[:2]+s[3::2]) for s in law}
        counts = sorted(len(reachable(views, (w+(0,)*((n-1)//2), w+(0,)*((n-2)//2))))
                        for w in product(range(2), repeat=2))
        require(counts == [1 << (n-2)]*4, "four components on the unconditioned tree")
    # Independently recompute every overlap on four free births.
    checks = 0
    for left, right in product(range(16), repeat=2):
        edges = {(s & left, s & right) for s in range(16)}
        for x in range(16):
            seen = reachable(edges, (x & left, x & right))
            for y in range(16):
                require(((y & left, y & right) in seen) == (((x ^ y) & left & right) == 0),
                        "overlap")
                checks += 1
    # Deleting the mixed inputs invalidates the full-product converse.
    require((1, 1) not in reachable({(0, 0), (1, 1)}, (0, 0)), "constrained trials")
    print("one root, 256 leaves, components", counts, "overlap comparisons", checks)


def transfer():
    # W is the actual phi inclusion. An amplitude-preserving lower
    # triangular contraction can still leak outside its range.
    a = sqrt(p)
    w, h = Matrix([a, p]), Matrix([p, -a])
    require(same(w*w.T+h*h.T, eye(2)), "orthogonal birth")
    old = Rational(1, 2)
    t = old*eye(2) + h*w.T/4
    require(same(w.T*t, old*w.T) and equal((w.T*t.T*t*w)[0], old**2+Rational(1, 16)),
            "raw compression without compatible polar part")
    # Fixed unpriced U = I. Equal mean attenuation when the one-sided
    # cap is dropped does not imply a compatible amplitude.
    tilted = diag(old+q/4, old-p/4)
    require(equal((w.T*tilted*w)[0], old) and not same(w.T*tilted, old*w.T),
            "balanced shift")
    require(not same(w.T*(old*eye(2)), w.T), "attenuation not detected by rays")
    # Even both old identities allow new modes. T = swap * diag(S,I).
    # The archive is computed on Q T P, never on a polar normalization.
    loss = diag(1, 0)
    parent = Matrix([[0, 1], [old, 0]])
    W = diag(w, w)
    U = eye(2)
    O = zeros(2)
    z = Rational(1, 2**20)
    factors = []
    for value in (p, q):
        S = old*w*w.T + value*h*h.T
        T = O.row_join(U).col_join(S.row_join(O))
        P = diag(1, 1, 0, 0)
        Q = eye(4)-P
        require(same(W.T*T, parent*W.T) and same(W.T*T.T*T, parent.T*parent*W.T),
                "both old projections")
        require(same(Q*T*Q, zeros(4)), "no return inside Q")
        L = Q*T*P
        base = (eye(2)-z*old**2*loss).det()
        factors.append(simplify((eye(4)-z*L.T*L).det()/base))
        require(equal(factors[-1], 1-z*value**2), "new archive factor")
    require(factors[0] < factors[1], "invisible on old inputs, different archive")
    print("phi transfer: raw leakage 1/16, balanced shift, two distinct QTP factors")


def warning():
    # One joint measurement preserving the exact first answer. Both
    # individual signed names have a positive warning, Omega has none.
    a = sqrt(p)
    e = Matrix([1, 0, 0])
    omega = Matrix([0, a, p])
    detail = Matrix([0, p, -a])
    vectors = (a*e+p*omega, -p*e+a*omega, detail)
    E, B, M = (x*x.T for x in vectors)
    require(same(E+B+M, eye(3)), "complete measurement")
    require(same((E+M)*vectors[0], vectors[0]) and same(B*vectors[1], vectors[1]),
            "early outcome")
    require(same(M*e, zeros(3, 1)) and same(M*omega, zeros(3, 1)) and
            equal(M[1, 1], q) and equal(M[2, 2], p), "coherent cancellation")
    # Recover the sharp constant independently by evaluating the two
    # pure reports of the exact early answer on the two tested inputs.
    rates = [(simplify((e.T*A*e)[0]), simplify((omega.T*A*omega)[0])) for A in (E, B)]
    require(all(x >= p*y for x, y in rates) and equal(rates[1][0], p*rates[1][1]),
            "sharp relative threshold")
    print("exact early answer: sharp false/true ratio p, signed alarms q,p, coherent alarm 0")


if __name__ == "__main__":
    birth()
    transfer()
    warning()
