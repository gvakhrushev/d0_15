"""Local source errors in a private, unconditional SC6 exchange test.

The added baseline is intentional. Here probabilities are Boolean
acceptance before any common Golden visibility. No free Boolean gate,
fixed kappa9, exact controlled permutation or admission is inferred.
An error acts on the initially independent address qubits, before the
program. The entire effect is diagonal in those qubits, which are kept.
"""
from itertools import combinations
from math import comb

import sympy as sp

from check_exchange_ports import affine, bit, need, sc, terms, words, xi


x = sp.Symbol("x")  # probability of a RAW one
gold = x*x-3*x+1   # x=p^2
size = 42*128


def conditionals(n, weights, order):
    """A transitive (order 1) or doubly transitive (order 2) truth set."""
    prob = sum(c*x**w*(1-x)**(n-w) for w, c in weights.items())
    for d in range(1, order+1):
        for j in range(d+1):
            # Each prescribed d-bit pattern with j ones occurs equally
            # often among permutations of the fixed locations.
            parts = []
            for w, count in weights.items():
                if w < j or n-w < d-j:
                    continue
                num = count*comb(w, j)*comb(n-w, d-j)
                den = comb(n, d)*comb(d, j)
                need(num % den == 0, "integral conditional count")
                parts.append((num//den)*x**(w-j)*(1-x)**(n-w-d+j))
            need(sp.rem(sum(parts)-prob, gold, x) == 0, "same law at every local pattern")
    return prob


def stationary_baseline():
    # The old 4*p^7 on all-zero inputs CANNOT be stationary even under a
    # common bias. B=20-52x+gold*H for an integer event polynomial would
    # require (2x-3)*H=52 modulo gold. Norms give -5*N(H)=52^2.
    need(sp.rem(4*(1-x)**7, gold, x) == 20-52*x and
         sp.resultant(gold, 2*x-3, x) == -5 and 52**2 % 5 != 0, "old baseline obstruction")
    # Symmetry and a zero diagonal derivative kill each one-bit row.
    b = conditionals(6, {j: comb(6, j) for j in (2, 5, 6)}, 1)
    need(sp.rem(b, gold, x) == 29-75*x and sp.rem(b.diff(x), gold, x) == 0,
         "six-bit replacement")

    # A small explicit order-two alternative. Take entire FREE AGL(1,29)
    # orbits of subsets at these weights. Nontrivial stabilizers contain
    # a subgroup of prime order. A translation fixes no proper subset;
    # at any given fixed point the subgroups of orders 2 and 7 are unique.
    weights = {5: 127, 11: 5436, 12: 13110, 15: 8762, 16: 3997}
    width = 29*28
    for w, count in weights.items():
        bad = 29*(comb(14, w//2)+(w % 7 <= 1)*comb(4, w//7))
        need(comb(29, w)-bad >= width*count, "enough free orbits")
    b2 = conditionals(29, {w: n*width for w, n in weights.items()}, 2)
    # Double transitivity makes the two mixed derivatives equal for
    # every ordered pair. Thus both one- and two-bit conditionals agree.
    need(sp.rem(b2.diff(x), gold**2, x) == 0, "two-local replacement")
    return b, b2


def address_block(n, weight, count):
    # First count words receive consecutive labels. Everywhere else the
    # seven role bits are zero and the private switch uses its fallback.
    keys = {sum(1 << i for i in subset): k
            for k, subset in enumerate(combinations(range(n), weight)) if k < count}
    need(len(keys) == count and set(keys.values()) == set(range(count)), "active bijection")
    need(all(bin(j).count("1") == weight for j in keys), "equiprobable labels")
    active = count*x**weight*(1-x)**(n-weight)
    inactive = sum((comb(n, i)-count*(i == weight))*x**i*(1-x)**(n-i)
                   for i in range(n+1))
    need(sp.expand(active+inactive) == 1, "no postselection")
    # With r+1 copies, freeze the labels on any r blocks. If one of
    # those is inactive there is no signal. Otherwise each prescribed
    # result has one preimage in the last block, even after a joint
    # error on the other blocks. This is addition modulo count.
    label = 0
    orbit = set()
    for _ in keys:
        orbit.add(label)
        label = (label+1) % count
    need(label == 0 and orbit == set(keys.values()), "translation generator is a full cycle")
    return active


def exchange():
    # Unpack the SUM modulo 5376 only after combining the address blocks.
    # The low seven bits are the XOR mask on the actual port inputs.
    need({divmod(j, 128) for j in range(size)} ==
         {(g, mask) for g in range(42) for mask in words}, "independent uniform names")
    values = [xi([bit(v, i) for i in range(7)]) for v in words]
    for v in words:
        need({v ^ mask for mask in words} == set(words), "uniform physical input")
    # A fixed but arbitrary channel on the masked word induces an error
    # e with law independent of the input. Check every point mass on e.
    for e in words:
        masks = [sum(bit(e, g[i]) << i for i in range(7)) for g in affine]
        signed = (7-2*bin(e).count("1"))**2-7
        need(all(sum(values[v ^ m] for m in masks) == signed*values[v] for v in words),
             "all channel errors, including blind and negative gains")
    names = {int(t["selector"], 2): j for j, t in enumerate(terms)}
    need(len(names) == 8 and all(bin(j).count("1") == 2 for j in names), "SC6")
    # A second, independent set of blocks shifts which of the eight
    # products is used at an active physical SC6 address.
    for v in words:
        table = [bit(v, i)*bit(v, j) if s > 0 else 1-bit(v, i)*bit(v, j)
                 for s, i, j in sc]
        for j in names.values():
            need(sum(table[(j+h) % 8] for h in range(8)) == 4+values[v],
                 "each active SC6 address sees the same average")
        need((v != 0 or sum(table) == 4), "all-zero role fallback")
    return 8*x**2*(1-x)**3


def local_generator(r, condition):
    # The untouched addresses have already been contracted. On the r
    # affected inputs check all matrix units, spanning every Hamiltonian.
    d = 1 << r
    effect = sp.diag(*[condition.subs("a", sp.Rational(j, d-1)) for j in range(d)])
    for i in range(d):
        for j in range(d):
            unit = sp.zeros(d)
            unit[i, j] = 1
            need((unit*effect-effect*unit).expand() == sp.zeros(d), "joint amplitude mixing")


def rows():
    b, b2 = stationary_baseline()
    key = address_block(15, 7, size)
    shift = address_block(5, 2, 8)
    physical = exchange()
    # U,V are independent stationary background bits. If either key
    # is inactive or SC6 has no branch, use U. On a live branch use U
    # for U=V and the selected product (or its complement) otherwise.
    u, v, a, signal = sp.symbols("u v a signal")
    live = u*v+(u+v-2*u*v)*(sp.Rational(1, 2)+signal/8)
    event = (1-a)*u+a*live
    need(sp.expand(event.subs(v, u)-u-a*u*(1-u)*signal/4) == 0, "new contrast")
    need(sp.expand(event.diff(a).subs({v: u, signal: 0})) == 0, "activity derivative")
    # A joint unitary on <=r initial qubits can change their entire
    # joint distribution. Check the conditional effect with untouched
    # blocks averaged: every possible affected bit pattern gives the
    # same center. Independence of U and V is only needed BEFORE error.
    for r, background in ((1, b), (2, b2)):
        activity = key**(r+1)*shift**(r+1)*physical
        gain = activity*background*(1-background)/4
        need(all(0 < poly.subs(x, (3-sp.sqrt(5))/2).expand() < 1
                 for poly in (background, activity, gain)), "nontrivial test")
        for j in range(1, r+1):
            need(sp.rem(background.diff(x, j), gold, x) == 0, "all local background rows")
        # Conditional activity may be arbitrary, including 0 and 1.
        for status in (0, 1):
            need(sp.expand(event.subs({v: u, signal: 0, a: status})-u) == 0,
                 "constant local conditional at the null")
        local_generator(r, event.subs({v: u, signal: 0}))
    need(sp.rem(physical.diff(x), gold, x) != 0, "permutation alone leaves a bias row")
    need(event.diff(a).subs({u: 1, v: 0, signal: 0}) != 0, "unbalanced backgrounds fail")


if __name__ == "__main__":
    rows()
    print("5376 port keys and 8 private shifts, all inactive words retained. "
          "New stationary baselines for 1- and 2-local source errors. GR_closed=false")
