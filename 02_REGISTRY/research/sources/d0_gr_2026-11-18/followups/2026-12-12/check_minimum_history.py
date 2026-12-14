"""§7hs: exact fresh SN1 fork and matched microscopic/registered histories.

Uses the quartic ring of §7hq. The Spin index is the native ordered 4-vector,
so SourceI is diag(I4, L_i) on port,Spin. No intermediate basis is measured.
"""
from collections import Counter
from functools import reduce
from itertools import product

from check_early_work import A, ONE, P, Z, check, mul, neg, plus

V = (A, P)
G = ((A, neg(P)), (P, A))
BIRTH = ('birth',)
SOURCE = ('SourceI',)
PHASE = [SOURCE, SOURCE]


def power(n):
    return reduce(mul, [P]*n, ONE)


def positive(x):
    """Exact sign of m+n*p by comparing 2m-n and -n*sqrt(5)."""
    m, b, n, d = x
    check(b == d == 0, "not in Z[p]")
    u = 2*m-n
    if n == 0:
        return u > 0
    if n > 0:
        return u >= 0 or 5*n*n > u*u
    return u > 0 and u*u > 5*n*n


def cx(i, j):
    return ('CX', i, j)


def swap(i, j):
    return [cx(i, j), cx(j, i), cx(i, j)]


def encoder(r, t):
    return [BIRTH, cx(r, t), ('G', t), cx(r, t)]


def successors(x, gate):
    """Target, signed amplitude, exponent of p in the squared modulus."""
    op, *idx = gate
    if op == 'birth':
        for b in (0, 1):
            yield x+(b,), V[b], 1+b
    elif op == 'G':
        i, = idx
        for b in (0, 1):
            yield x[:i]+(b,)+x[i+1:], G[b][x[i]], 1+(b != x[i])
    elif op == 'CX':
        i, j = idx
        yield x[:j]+(x[i] ^ x[j],)+x[j+1:], ONE, 0
    else:
        check(gate == SOURCE, gate)
        s, port = x[:2]
        yield (s ^ port,)+x[1:], neg(ONE) if port and s % 2 else ONE, 0


def run(word, initial):
    # Keep coherent sums and minimum path exponents in parallel. A dark
    # column of a prefix can still be reached by individual matrix paths.
    states = {initial: (ONE, 0)}
    for gate in word:
        new = {}
        for x, (value, exponent) in states.items():
            for y, factor, cost in successors(x, gate):
                check(mul(factor, factor) == power(cost), "edge magnitude")
                best = exponent+cost
                old, previous = new.get(y, (Z, best))
                new[y] = plus(old, mul(factor, value)), min(previous, best)
        states = new
    return states


def amplitude(states):
    return {x: v for x, (v, _) in states.items() if v != Z}


def sn1():
    # (Spin, old port, fresh r, fresh t, fresh e)
    route = swap(1, 4)
    word = ([BIRTH]+encoder(2, 3)+[BIRTH]+route+PHASE+[('G', 1)]
            +PHASE+route+[cx(2, 4)])
    check(Counter(g[0] for g in word) ==
          {'birth': 3, 'CX': 9, 'G': 2, 'SourceI': 4}, "SN1 inventory")
    # Gv=(p^3, 2ap). e has copied r with no change to any old column.
    tail = (power(3), plus(mul(A, P), mul(A, P)))
    for old in product(range(4), range(2)):
        expected = {old+(0, b, 0): mul(A, tail[b]) for b in (0, 1)}
        expected[old+(1, 0, 1)] = P
        out = amplitude(run(word, old))
        check(out == expected, ("SN1 full column", old))
        for b in (0, 1):
            mass = reduce(plus, (mul(y, y) for x, y in out.items() if x[-1] == b), Z)
            check(mass == power(1+b), ("registered mass", old, b))
    return len(word)


def selector(stages):
    leaves = {}

    def extend(prefix, weight):
        if len(prefix) == 4 or (len(prefix) == 2 and prefix != '00'):
            leaves[prefix] = weight
            return
        for b in (0, 1):
            extend(prefix+str(b), mul(weight, mul(V[b], V[b])))

    extend('', ONE)
    powers = {'01': 3, '10': 3, '11': 4, '0000': 4, '0001': 5, '0010': 5, '0011': 6}
    check(leaves == {x: power(k) for x, k in powers.items()}, "all seven leaf masses")
    check(reduce(plus, leaves.values(), Z) == ONE, "all tags retained")
    codes = {x: ''.join('0' if b == '0' else '10' for b in x) for x in leaves}
    check(all(not codes[x].startswith(codes[y]) for x in leaves for y in leaves if x != y),
          "prefix-free parsed words")
    check((codes['01'], codes['10']) == ('010', '100'), "leading parsed words")
    for x, prob in leaves.items():
        if x in ('01', '10'):
            check(len(x)*stages == 36 and prob == power(3), "matched leaders")
        else:
            check(positive(plus(power(3), neg(prob))), "strictly smaller leaf")
    print("SN1: 8 input columns; leading tags 010 and 100 at 36 stages; 7 leaves.")


def diagnostic(routed):
    # Direct: r is the original freshly born SourceI port. Alternatively
    # route each Z_r through the fixed old port and restore every old input.
    r = 2 if routed else 1
    route = swap(1, r) if routed else []
    phase = route+PHASE+route
    turn = [('G', r)]
    q = {}
    for n, split in [(53, 52), (13, 32)]:
        word = [BIRTH]+turn*split+phase+turn*(52-split)+phase+encoder(r, r+1)
        check(Counter(g[0] for g in word) ==
              {'birth': 2, 'G': 53, 'SourceI': 4, 'CX': 14 if routed else 2},
              "matched inventories")
        c, s = ONE, Z
        for _ in range(n):
            c, s = plus(mul(A, c), neg(mul(P, s))), plus(mul(P, c), mul(A, s))
        q[n] = mul(s, s)
        check(plus(mul(c, c), q[n]) == ONE, "normalized")
        for spin in range(4):
            for old in ([(spin, 0), (spin, 1)] if routed else [(spin,)]):
                out = run(word, old)
                expected = {old+(0, 0): mul(c, power(3)),
                            old+(0, 1): mul(c, plus(mul(A, P), mul(A, P))),
                            old+(1, 0): s}
                check(amplitude(out) == expected, ("effective power", n, old))
                check(old+(1, 1) in out and out[old+(1, 1)][0] == Z,
                      "invalid 11 has paths but cancels")
                best = min(k for _, k in out.values())
                check(best == 55 and [x for x, (_, k) in out.items() if k == best]
                      == [old+(0, 0)], "microscopic mode")
    check(positive(plus(q[53], neg(power(2)))) and positive(plus(q[13], neg(q[53])))
          and positive(plus(ONE, neg(plus(q[13], q[13])))), "p^2 < q53 < q13 < 1/2")
    print(len(word), "stages: p^2 < q53 < q13 < 1/2; maximum path modulus squared p^55.")


if __name__ == '__main__':
    selector(sn1())
    diagnostic(False)
    diagnostic(True)
