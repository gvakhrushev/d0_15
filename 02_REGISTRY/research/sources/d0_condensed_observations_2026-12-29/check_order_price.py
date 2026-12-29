#!/usr/bin/env python3
"""Independent finite controls for PRICE_OF_ORDER_RU.md. No floating point."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import factorial

from check_precision_cost import G, ONE, P, ZERO, require, scale, total


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a+b
    return a


def capacity(budget):
    return fib(budget+1)


def need(count):
    b = 0
    while capacity(b) < count:
        b += 1
    return b


def extra(count, budget):
    require(count <= capacity(budget), "impossible baseline")
    h = 0
    while count * fib(h+3) <= capacity(budget):
        h += 1
    require(count*fib(h+2) <= capacity(budget) < count*fib(h+3), "one more question")
    # 0 <= budget - log_phi(count) - h < 3
    require(scale(h-budget) >= G(count) > scale(h+3-budget), "reserve accuracy")
    return h


def walks(graph, start, n):
    if n == 0:
        yield ()
    else:
        for label, (target, c) in graph[start].items():
            for tail in walks(graph, target, n-1):
                yield ((start, label, target, c),)+tail


def profile(walk, machine):
    state = 0
    counts = Counter()
    for s, label, _, _ in walk:
        counts[s, state, label] += 1
        state = machine(state, label)
    return tuple(sorted(counts.items()))


def euler_bounds(key):
    # Number of lists of ordered exits; retain the actual last exit at each vertex.
    counts = defaultdict(list)
    for (s, d, _), n in key:
        counts[s, d].append(n)
    upper, penalty, mle = 1, 1, F(1)
    for vals in counts.values():
        n = sum(vals)
        count, local = factorial(n), F(1)
        for k in vals:
            count //= factorial(k)
            local *= F(k, n)**k
        mle *= local
        require(local*count <= 1 <= local*count*(n+1)**len(vals), "multinomial bound")
        upper *= count
        penalty *= n
    return upper, penalty, mle


def finite_paths(max_n=11):
    # Alphabet on the 0/10 tape, now at individual tick resolution.
    tape = {0: {0: (0, 1), 1: (1, 1)}, 1: {0: (0, 1)}}
    # Arbitrary parallel distinct edges and an additional conditional state.
    multi = {0: {0: (0, 1), 1: (0, 2)}}
    paths = types = 0
    for graph in (tape, multi):
        for n in range(1, max_n+1):
            by_type = [Counter(), Counter(), Counter()]
            qs = ZERO
            for walk in walks(graph, 0, n):
                paths += 1
                prob, bill = ONE, 0
                for s, label, t, c in walk:
                    prob = prob * (ONE if s else scale(1+label))
                    bill += c
                final_state = walk[-1][2]
                require(prob == scale(bill+final_state), "pending zero endpoints")
                shifted = sum(c+2*(t-s) for s, _, t, c in walk)
                require(prob == scale(shifted-final_state), "signed endpoint shift")
                qs = qs+prob
                for k, machine in enumerate((lambda r, x: 0, lambda r, x: x,
                                              lambda r, x: (r+1) % 3)):
                    key = profile(walk, machine)
                    by_type[k][bill, key] += 1
            require(qs == ONE, ("ordered paths", n))
            for results in by_type:
                for (bill, key), size in results.items():
                    types += 1
                    upper, penalty, mle = euler_bounds(key)
                    require(size <= upper <= size*penalty, "last exits")
                    require(size*mle <= 1, "entropy upper bound")
                    extra(size, bill+2)
    # Full literal stream can have every answer and a linear reserve.
    for n in range(1, 101):
        require(extra(1, n) == n-1, "all-A")
    # Long repeated B: the older detector sees no hidden random alternatives.
    for n in range(1, 20):
        require(extra(1, 2*n) == 2*n-1, "all-B")
    return paths, types


def k913():
    sizes = (9, 11, 13)
    # Full ordered archive; counts of distinguishable next vertices, not zones.
    adj = tuple(tuple(x if i != j else 0 for j, x in enumerate(sizes))
                for i in range(3))
    def step(y):
        return tuple(sum(a*b for a, b in zip(row, y)) for row in adj)
    require(sum(x*sum(row) for x, row in zip(sizes, adj)) == 718, "original graph")
    y = (1, 1, 1)
    rows = {}
    for n in range(1, 65):
        y = step(y)
        if n == 1:
            require(y == (24, 22, 20), "P8 step 1")
        if n == 2:
            require(y == (502, 476, 458), "P8 step 2")
        if n in (1, 2, 8, 32, 64):
            rows[n] = (tuple(map(need, y)), tuple(((c-1)//capacity(n)).bit_length() for c in y))
        for c in y:
            require(c > capacity(n), "one tick fails")
    # Positive cubic root lies strictly between rational endpoints.
    def cubic(x):
        return x**3-359*x-2574
    lo, hi = F(218373824011, 10**10), F(218373824012, 10**10)
    require(cubic(lo) < 0 < cubic(hi), "rho")
    require(cubic(1) < 0 and scale(-6) < G(lo) < G(hi) < scale(-7), "critical rate")
    return rows


def stop():
    """Every duration allowed, charged on release. Integer fees are excluded."""
    sizes = (9, 11, 13)
    for c in (7, 8, 9):
        x = scale(c)
        den = ONE - G(359)*x*x - G(2574)*x*x*x
        require(den > ZERO, "convergence")
        num = [(ONE+G(sizes[(i+1)%3])*x)*(ONE+G(sizes[(i+2)%3])*x) for i in range(3)]
        for i in range(3):
            rhs = den + x*total(G(sizes[j])*num[j] for j in range(3) if j != i)
            require(num[i] == rhs, "stopped resolvent")
            k = (3 if i == 0 else 2) if c == 7 else (1 if c == 8 else 0)
            require(num[i]*scale(k) > den > num[i]*scale(k+1),
                    ("no integer reset fee", c, i))
    # Binary loop, STOP=B, wait=A. The finite cut includes its pending state.
    for n in range(1, 100):
        require(total(scale(j+2) for j in range(n))+scale(n) == ONE, "clock tail")


if __name__ == "__main__":
    print("OK walks and empirical classes", finite_paths())
    print("OK K913 (horizon: address ticks, extra binary labels)", k913())
    stop()
    print("OK reset-price exclusions and pending-clock control")
