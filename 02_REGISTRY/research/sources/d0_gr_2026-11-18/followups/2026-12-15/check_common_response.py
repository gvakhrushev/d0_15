"""KD. Same paths, same represented signs, same fee histograms, different sources.

The 132-address fixture tests the terminal rule, not the geometric compiler.
Only the last real-variable comparisons use approximate arithmetic.
"""
from collections import Counter
from itertools import product
from math import floor, log, sqrt

import check_cylinder_clock as f
from check_clock_ratio import clock_rows, paths
from check_return_selection import ge
from check_single_sign_clock_gauge import (
    a, add, mul, need, neg, one, p, total, zero,
)


def histories(r, c, reverse):
    """Row r, column c in the transpose of the three-split construction."""
    out = {}
    for u, v in product(range(2), repeat=2):
        seq = [r, u, v, c]
        # G Z G Z G, chronological order in the forward operation.
        sign = (-1)**(u + v + sum(i == 1 and j == 0 for i, j in zip(seq, seq[1:])))
        length = sum(1 + ((i != j) ^ (reverse and k != 1))
                     for k, (i, j) in enumerate(zip(seq, seq[1:])))
        out[u, v] = (sign, length)
    return out


def amplitude(history):
    return total(f.ap(k) if sign == 1 else neg(f.ap(k))
                 for sign, k in history.values())


def triples():
    G = f.golden(2, 1)[0]
    g3 = f.serial([G]*3)
    data = {}
    for r, c in product(range(2), repeat=2):
        raw, alt = (histories(r, c, flag) for flag in (False, True))
        need(raw.keys() == alt.keys(), "order tags")
        need(all(raw[key][0] == alt[key][0] for key in raw), "same signs")
        need(Counter(k for _, k in raw.values()) == Counter(k for _, k in alt.values()),
             "same endpoint price multiset")
        need(Counter(raw.values()) != Counter(alt.values()), "changed sign/price pairing")
        for flag, h in enumerate((raw, alt)):
            z = g3.cols[r][c] if r != c else neg(g3.cols[r][c])
            expected = z if flag else G.cols[r][c]
            need(amplitude(h) == expected, "coherent triple identity")
            need(all(k >= 3 and (k - (1 + (r ^ c))) % 2 == 0 for _, k in h.values()),
                 "nonnegative integer excess")
            data[flag, r, c] = h
    for flag, c in product(range(2), repeat=2):
        need(total(f.ap(2*k) for r in range(2)
                   for _, k in data[flag, r, c].values()) == one, "complete code")
    return data


def full_clock(data):
    rows, _, stages = clock_rows()
    start = [stages.index(t) for t in range(9)] + [len(rows)]
    table = paths(start)
    need(len(rows) == 132 and len(table) == 400, "fixture")
    cols = [[{} for _ in rows] for _ in range(2)]
    hist = [[Counter() for _ in rows] for _ in range(2)]
    changed = set()
    for (i, j), (steps, sign) in table.items():
        heads = [(r, c) for (kind, birth, _), r, c in steps
                 if kind == "analysis" and birth == 4]
        need(len(heads) <= 1, "one head per route")
        L = sum(1 + (r ^ c) for _, r, c in steps)
        for flag in range(2):
            t = sign
            if heads:
                r, c = heads[0]
                t *= -1 if (r, c) == (1, 0) else 1
                h = data[flag, r, c]
                d = L - 1 - (r ^ c)
                z = mul(f.ap(d), amplitude(h))
                counts = Counter(d+k for _, k in h.values())
            else:
                z, counts = f.ap(L), Counter({L: 1})
            cols[flag][j][i] = z if t == 1 else neg(z)
            hist[flag][j].update(counts)
            if flag == 0:
                need(cols[0][j][i] == (f.ap(L) if sign == 1 else neg(f.ap(L))),
                     "recover original tick")
            else:
                need(counts == old_counts, "endpoint before summation")
                if cols[1][j][i] != cols[0][j][i]:
                    changed.add((i, j))
            old_counts = counts
    for flag in range(2):
        T = f.plain(cols[flag], len(rows))
        need(f.join(T.adj(), T) == f.eye(len(rows)), "unitary full tick")
        for h in hist[flag]:
            need(total(f.ap(2*k) for k, count in h.items() for _ in range(count))
                 == one, "unsummed mass")
    need(changed and all(j >= start[8] for _, j in changed), "only closure changes")
    need({i % 4 for i, _ in changed} == set(range(4)), "all Spin channels")
    need(hist[0] == hist[1], "identical lengths")
    return len(changed)


def response():
    x, y = add(f.ap(4), f.ap(8)), total((p, p, f.ap(6)))
    m, n = mul(a, x), mul(mul(a, p), y)
    sq = lambda z: mul(z, z)
    need(ge(sq(n), sq(m)) and n != m and ge(mul(m, n), zero), "negative branch")
    need(add(sq(m), sq(mul(p, y))) == one, "rotated head")
    need(ge(p, sq(p)) and p != sq(p), "raw threshold below p^2")
    P = (sqrt(5)-1)/2
    A, B = sqrt(P), sqrt(P)*P
    C, D = A*(4*P**2-1), B*(3-4*P**2)
    def value(q, i):
        u, v = ((A, B), (C, D))[i]
        return u*sqrt(1-q) + v*sqrt(q)
    def slope(q, i):
        u, v = ((A, B), (C, D))[i]
        return (u/sqrt(1-q) - v/sqrt(q))/(2*value(q, i))
    for q in (P**2, .408, .44, .49999, .5):
        b, d = slope(q, 0), -slope(q, 1)
        need(b > 0 and d > 0, "strict orientation")
        alpha = b/(b+d)
        t = sqrt(q/(1-q))
        ratio = D/C
        need(abs(alpha - (t-P)*(1+ratio*t)/((ratio-P)*(1+t*t))) < 1e-14,
             "KD18 at the actual centre")
        need(.22 < alpha < .48, "uniform gap")
        for N in (0, 9, 241):
            for M in (1, 3, 71, 2071):
                k = floor((N+M)*alpha)-floor(N*alpha)
                need(abs(k-M*alpha) < 1, "fixed prefix discrepancy")
            # Prefix counts through N+M on the actual 4-adic schedule.
            k = 0
            ends = []
            threshold = max(128*(N+1), 1000)
            hit = False
            for M in range(1, 16*(threshold+N+1)+1):
                j = M+N
                k += ((j.bit_length()-1)//2) % 2
                if M >= threshold:
                    hit |= abs(k/M-alpha) <= .001
                    if (j+1) & j == 0 and (j+1).bit_length() % 2 == 1:
                        ends.append(k/M-alpha)
                        if len(ends) == 2:
                            break
            need(len(ends) == 2 and ends[0]*ends[1] < 0 and hit, "KD18 continuation")
        for M in (32, 1024, 100003):
            k = floor(M*b/(b+d)+.5)
            t, z = (M-k)*b, k*d
            need(0 < k < M and abs(t-z) <= (b+d)/2+1e-10, "rounding")
            need(t+z >= M*min(b, d)-1e-10, "surviving contrast")
            need(abs(t-z)/(t+z) < 3/M, "common versus contrast")
        # Whole finite J including a non-unit old return. No frozen masses
        # or slopes in the endpoint values used to test differentiation.
        M, r, Aold, z = 10, 4, P**9, .61
        k = floor(M*b/(b+d)+.5)
        def cold(t, s):
            return Aold*value(q+t, 0)**(2*(M-k))*value(q+s*t, 1)**(2*k)
        def price(t, s):
            return -r*log(1-z+z*cold(t, s))
        w = r*z*cold(0, 1)/(1-z+z*cold(0, 1))
        for s in (1, -1):
            e = 1e-5
            rate = (price(e, s)-price(-e, s))/(4*e*w)
            need(abs(rate-((M-k)*b-s*k*d)) < 2e-5, "full feedback secant")
        need(abs((M-k)*b-k*d) < (M-k)*b+k*d, "contrast not a duplicate")


if __name__ == "__main__":
    count = full_clock(triples())
    response()
    print(f"KD: exact same sign/length marginals, {count} changed terminal entries,"
          " two unitary clocks, full feedback and contrast checks passed")
