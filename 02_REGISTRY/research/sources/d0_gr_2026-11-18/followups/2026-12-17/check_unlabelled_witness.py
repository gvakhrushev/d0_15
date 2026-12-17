"""Balanced one-contact evidence in the LB207 arithmetic fixture.

Exact Gram graphs for 421 input vectors and both outcomes. By separate
affinity, one need evaluate the law on no more than two groups at a time.
This does not establish physical admission or compile a full field word.
"""
from fractions import Fraction as F
from itertools import combinations, product
from math import lcm

from check_blind_balance import (axes, baseline, equations, gamma, law, move,
                                 ratios, rho, section, tables, uniform)

K = 8
GROUPS = range(6)
NAMES = ("a", "x", "x'", "y", "pi", "tau")
MARKS = [s for s in product((-1, 1), repeat=K) if sum(s) == 0]
SWAPS = [(i, j) for i, j in combinations(range(len(MARKS)), 2)
         if sum(a != b for a, b in zip(MARKS[i], MARKS[j])) == 2]
WALSH = [tuple((-1)**bin(i & j).count("1") for i in range(K)) for j in range(1, K)]


def check(condition, msg):
    if not condition:
        raise ArithmeticError(msg)


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def components(vertices, edges):
    adj = {v: set() for v in vertices}
    for i, j in edges:
        adj[i].add(j)
        adj[j].add(i)
    result = []
    while adj:
        todo = {next(iter(adj))}
        seen = set()
        while todo:
            v = todo.pop()
            if v in adj:
                todo.update(adj.pop(v))
                seen.add(v)
        result.append(seen)
    return result


def padded(v, kappa):
    rows = tables(v)
    for g in GROUPS:
        rows[g] += [v[g]]*(K-len(rows[g]))
        check(len(rows[g]) == K and tuple(sum(col)/K for col in zip(*rows[g])) == v[g],
              "exact centres")
        check(all(move(v, g, d, F(1, 64))[g] in rows[g] for d in axes(g, len(v[g]))),
              "all independent directions")
    for g in (4, 5):
        check(all(sum(r) == 1 and min(r) > 0 for r in rows[g]), "simplex")
    # |C_i| <= 2 throughout the full Cartesian product.
    check(all(abs(x) < 1 for group in rows[:4] for r in group for x in r), "interior")
    max_y = max(abs(y) for r in rows[3] for y in r)
    radius = 3*gamma/2 + 2*max(ratios)*max_y + rho + 2*abs(kappa)
    check(0 < baseline-radius and baseline+radius < F(499, 1000), "both outcomes live")
    return rows


def put(v, g, row):
    return v[:g]+(row,)+v[g+1:]


def check_graph(v, active, kappa=F(0), split=False):
    def q(w):
        return law(w)+kappa*(w[4][0]-w[4][1])*equations(w)[2]

    rows = padded(v, kappa)
    mean = q(v)
    # Blank versus each local sign; all 560 single-swap edges within each
    # group. Only after establishing connectivity may we contract the group.
    singles = [[q(put(v, g, row)) for row in rows[g]] for g in GROUPS]
    links = set()
    for g, marginal in enumerate(singles):
        check(sum(marginal)/K == mean, "one-group conditional mean")
        den = lcm(*(x.denominator for x in marginal))
        weights = [int(den*x) for x in marginal]
        for b in (0, 1):
            masses = weights if b else [den-x for x in weights]
            scores = [dot(s, masses) for s in MARKS]
            check(any(scores) == (g in active), ("blank overlap", g, b, active))
            if any(scores):
                links.add((-1, g))
            edges = [(i, j) for i, j in SWAPS
                     if sum(a*c*w for a, c, w in zip(MARKS[i], MARKS[j], masses)) != 0]
            check(len(edges) == len(SWAPS) and len(components(range(70), edges)) == 1,
                  ("connected by swaps", g, b))

    # For distinct groups the Gram entry is the signed conditional mean,
    # with the opposite sign at b=0. The seven nonconstant Walsh signs
    # span the centred space, so absent edges are certified for ALL signs.
    for g, h in combinations(GROUPS, 2):
        pair = [[q(put(put(v, g, r), h, s)) for s in rows[h]] for r in rows[g]]
        check([sum(r)/K for r in pair] == singles[g] and
              [sum(r)/K for r in zip(*pair)] == singles[h], "two-group marginals")
        mixed = [[x-singles[g][i]-singles[h][j]+mean for j, x in enumerate(r)]
                 for i, r in enumerate(pair)]
        den = lcm(*(x.denominator for r in mixed for x in r))
        mat = [[int(x*den) for x in r] for r in mixed]
        contrasts = {(s, t): dot(s, [dot(r, t) for r in mat])
                     for s, t in product(WALSH, repeat=2)}
        edge = next((st for st, value in contrasts.items() if value), None)
        check((edge is not None) == any(any(r) for r in mat), "mixed support")
        if edge is not None:
            links.add((g, h))
            s, t = edge
            z = F(contrasts[edge], den*K*K)
            for b in (0, 1):
                gram = sum(s[i]*t[j]*(x if b else 1-x)
                           for i, r in enumerate(pair) for j, x in enumerate(r))/(K*K)
                check(gram == (z if b else -z) != 0, "both cross Gram entries")
            if (g, h) == (4, 5):
                # The same overlap is the blank versus one JOINT mark.
                dp = [dot(s, col)/K for col in zip(*rows[g])]
                dt = [dot(t, col)/K for col in zip(*rows[h])]
                check(z == rho*dot(dp, dt) != 0, "joint pi,tau mark")
    check((4, 5) in links, "live pi-tau contrast")
    parts = components(range(-1, 6), links)
    if split:
        check(len(parts) == 2 and {-1, 0, 1, 2, 3} in parts and {4, 5} in parts,
              "false positive: addresses disconnected")
    elif active:
        check(len(parts) == 1, "no nonconstant fact")
    else:
        check(len(parts) == 2 and {-1} in parts, "only blank separates")
    sizes = sorted(sum(1 if g == -1 else 70 for g in piece) for piece in parts)
    print("blank overlaps", [NAMES[g] for g in sorted(active)], "kappa", kappa,
          "component sizes for both b:", sizes)


def omissions(good):
    yield 0, section(F(1, 5))
    # mu_i = pi_i ratios_i y_i / gamma. The x,h,d rows after division
    # by gamma are -1/2+mu0-mu1-d*mu2, 1+mu2, mu1-x*mu2.
    a = F(1, 4)
    for g, x, mu in [(1, a, (0, -a/2, F(-1, 2))),
                     (2, F(1, 5), (0, F(1, 5)-F(1, 2), -1))]:
        y = tuple(gamma*t/(p*d) for t, p, d in zip(mu, uniform, ratios))
        yield g, section(x)[:3]+(y, uniform, uniform)
    # Change h alone, compensating the pi derivative with tau.
    v = move(good, 1, (0, 1), F(1, 64))
    shift = [d*y*c/rho for d, y, c in zip(ratios, v[3], equations(v))]
    tau = tuple(p+sum(shift)/3-z for p, z in zip(uniform, shift))
    yield 3, v[:5]+(tau,)
    yield 4, move(good, 5, (1, -1, 0), F(1, 32))
    yield 5, section(a, (F(1, 2), F(1, 6), F(1, 3)))


if __name__ == "__main__":
    check(len(MARKS) == 70 and len(SWAPS) == 560, "balanced sign orbit")
    check(all(s in MARKS and all(dot(s, t) == K*int(s == t) for t in WALSH)
              for s in WALSH), "orthogonal basis inside balanced orbit")
    good = section(F(1, 4))
    check_graph(good, set())
    for g, v in omissions(good):
        check_graph(v, {g})
    bad = put(good, 3, (F(0),)*3)
    check(not any(equations(bad)) and bad[4] == bad[5] == uniform, "false centre")
    check_graph(bad, {1}, split=True)
    check_graph(bad, {1}, kappa=F(1, 1024))
    print("All six deletions miss a fault; the added joint pi,tau mark fails. GR_closed=false")
