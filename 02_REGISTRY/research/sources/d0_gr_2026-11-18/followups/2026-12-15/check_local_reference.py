"""Exact local reductions, copied reference overlaps and a deferred B register.

One group with k=4, two additional copies per bit. Before WORK gates, groups
are independent. Afterward conjugating the WORK factor by any common unitary
preserves its distance to the maximally mixed state. No bound on the cost of
an operation jointly reading WORK and the computed flag is assumed.
"""
from itertools import combinations, product

import sympy as sp


# a=sqrt(p). All amplitude equalities are polynomial identities modulo a^4+a^2-1.
x = sp.Symbol("x")
field = sp.QQ.alg_field_from_poly(sp.Poly(x**4+x**2-1, x))
a, one, zero = field.unit, field.one, field.zero
p = a*a
v = (a, p)
k, ell = 4, 2


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


def amplitude(word):
    out = one
    for bit in word:
        out *= v[bit]
    return out


def group(copies):
    # ZGZ v = |0>. Each CX maps (y,0) to (y,y); these are basis copies.
    need((a*a+p*p, a*p-p*a) == (one, zero), "zero preparation")
    state = []
    for y in product((0, 1), repeat=k):
        ref = tuple(bit for bit in y for _ in range(copies+1))
        sign = (-1)**sum(y[:k//2])
        state.append((ref, sum(y) % 2, sign*amplitude(y)))
    return state


def reduced(state, kept):
    """Trace every unobserved wire; keep the WORK parity and named wires."""
    env = {}
    for ref, u, amp in state:
        hidden = tuple(bit for i, bit in enumerate(ref) if i not in kept)
        label = (tuple(ref[i] for i in kept), u)
        env.setdefault(hidden, []).append((label, amp))
    rho = {}
    for terms in env.values():
        for (i, s), (j, t) in product(terms, repeat=2):
            rho[i, j] = rho.get((i, j), zero)+s*t
    return {key: value for key, value in rho.items() if value}


def local():
    state = group(ell)
    e = [zero, zero]
    for ref, u, amp in state:
        e[u] += amp*amplitude(ref)
    A, C = p*a**ell, p**2*p**ell
    need(e == [(A*A-C*C)**(k//2), zero], "passive even and odd overlaps")
    need(e[0]**4 == (A*A-C*C)**(2*k), "four independent groups including c")
    for size in range(ell+1):
        for kept in combinations(range(k*(ell+1)), size):
            rho = reduced(state, kept)
            need(all(i == j for i, j in rho), "no visible coherences")
            # A repeated observation of the same source counts only once.
            groups = [i//(ell+1) for i in kept]
            m = len(set(groups))
            need(len(rho) == 2**(m+1), "exact support")
            for ((word, u), _), mass in rho.items():
                obs = dict(zip(groups, word))
                prob = amplitude(obs.values())**2
                sign = (-1)**(sum(obs.values())+u)
                need(2*mass == prob*(one+sign*p**(3*(k-m))), "conditional bias")
    # Missing one copy gives access to all remaining representatives of y_0.
    # Merely tracing a copy that was made would still remove the coherence.
    bad = reduced(group(ell-1), tuple(range(ell)))
    need(any(i != j for i, j in bad), "missing-copy negative control")


def deferred():
    # A controlled flag with integer Walsh exponents as in check_masked_record.
    # On each unchanged reference word the two orders act as F_u x U.
    # Check the full target ket on every parity sector, with a nontrivial
    # WORK operation coupling two bits after the initial G on e,r,t.
    G = ((a, -p), (p, a))
    words = list(product((0, 1), repeat=4))

    def character(w, u):
        return (-1)**sum(x*y for x, y in zip(w, u))

    dirty = [u for u in words if not u[3] and any(u[:3])]
    coeff = [sum(character(w, u) for u in dirty) for w in words]
    visible, clean = zero, zero
    for u in words:
        # Original y controls implement the character with unchanged y.
        # On c=1 or clean the angle vanishes, on dirty c=0 it is 32 theta.
        exponent = 2*sum(n*character(w, u) for n, w in zip(coeff, words))
        need(exponent == (32 if u in dirty else 0), "Walsh mask")
        r, s = one, zero
        for _ in range(exponent):
            r, s = a*r-p*s, p*r+a*s
        flag = (r, s)
        need(sum((z*z for z in flag), zero) == one, "flag is normalized")
        mass = s*s
        for bit in u:
            mass *= (one+(-1)**bit*p**(3*k))/2
        visible += mass
        if not any(u[:3]):
            clean += mass
        for e, r, t in product((0, 1), repeat=3):
            work = (G[e][u[0]], G[e ^ r][u[1]], G[t][u[2]])
            for z in flag:
                early = ((z*work[0])*work[1])*work[2]
                late = ((work[0]*work[1])*work[2])*z
                need(early == late, "deferred flag preserves the joint state")
    # If B were available during WORK, the nonzero flag selects dirty
    # inputs only. The clean projection then vanishes instead of having
    # maximally mixed weight 1/8.
    need(visible != zero and clean == zero, "premature B excludes the clean input")


if __name__ == "__main__":
    local()
    deferred()
    print("Exact local reference reductions, passive overlaps, deferred B "
          "and missing-copy control. GR_closed=false")
