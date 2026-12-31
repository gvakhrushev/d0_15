#!/usr/bin/env python3
"""Independent finite checks for CLOSURE_RU.md, no network or packages.
All affordability decisions are integer. Irrational intervals are rational.
"""
from bisect import bisect_left
from fractions import Fraction as F
from itertools import product
from math import floor
from check_carry import check, LO, HI, log_bounds
from check_joint import ZONES, P, P1, R, R1, fib, paths, cap

# Counts generated without the cubic recurrence. Do not use a slope to set a price.
N = paths(2400)
CAP = [1, 1]


def B(m):
    check(m > 0, "message count")
    while CAP[-1] < m:
        CAP.append(CAP[-1]+CAP[-2])
    return bisect_left(CAP, m)


def exact_base():
    check(F('1.618') < P < P1 < F('1.6181') and F('21.83') < R < R1 < F('21.84'), "roots")
    for n in (0, 1, 2):
        check(9*R1**n <= 10*min(N[n]) and 10*max(N[n]) <= 11*R**n, "growth")
    for n in (2, 3, 4):
        check(43*max(N[n]) <= 50*min(N[n]), "common bound")
    for a, b in product([7, 8], repeat=2):
        check(50*fib(a+b-2) <= 43*fib(a)*fib(b), "product")
    check(43*fib(8) < 50*20, "first cut")
    for i in (5, 6):
        check(7*P1**i <= 6*fib(i+2) and fib(i+3) <= 2*P**i, "constant gap")
        check(fib(i+8) <= 20*fib(i+2) and 24*fib(i+3) <= fib(i+10), "ticks")
    check(P1 < F(35, 33)**10 and F(9, 10)*P**2 > 2, "strict")
    check(F(9, 10)*R > P1**4, "suffix space")
    print("induction bases and strict gap: exact")


def price(s, n):
    return max(0, B(N[n][s])-2)


def whole(s, n):
    a, b = floor(n*LO), floor(n*HI)
    check(a == b, "phase cell")
    check(price(s, n) <= a, "whole")
    return a


def letters(rank, b):
    check(0 <= rank < cap(b), "slot")
    out = []
    while b:
        if rank < cap(b-1):
            out.append("0")
            b -= 1
        else:
            rank -= cap(b-1)
            out.append("10")
            b -= 2
    return "".join(out)


def undo(word):
    i, r = 0, 0
    while i < len(word):
        if word[i] == "0":
            i += 1
        else:
            check(word[i:i+2] == "10", "readable")
            r += cap(len(word)-i-1)
            i += 2
    return r


def orders(s, n):
    if n == 0:
        yield ()
    else:
        for u, size in enumerate(ZONES):
            if u != s:
                for label in range(size):
                    for tail in orders(u, n-1):
                        yield ((u, label),) + tail


def decode(s, n, m):
    ans = []
    for k in range(n-1, -1, -1):
        for u, size in enumerate(ZONES):
            if u == s:
                continue
            if m < size*N[k][u]:
                label, m = divmod(m, N[k][u])
                ans.append((u, label))
                s = u
                break
            m -= size*N[k][u]
        else:
            raise ValueError("invalid destination")
    check(m == 0, "end")
    return tuple(ans)


def order_test():
    cnt = 0
    for s, n in product(range(3), range(1, 4)):
        seen = set()
        b = price(s, n)+2
        for i, request in enumerate(orders(s, n)):
            msg = letters(i, b)
            check(decode(s, n, undo(msg)) == request, "ordered destination")
            seen.add(msg)
            cnt += 1
        check(len(seen) == N[n][s] > cap(b-1), "irreplaceable leaf")
    print("complete requests with named vertices (1..3):", cnt)


def envelope(z, a, n):
    d = len(a)-1
    return max(x+price(z[t], d+n-t) for t, x in enumerate(a))


def covers(z, a):
    return all(a[j]-a[t] >= price(z[t], j-t) for j in range(1, len(a)) for t in range(j))


def enumeration():
    checked = 0
    for z in product(range(3), repeat=4):
        if any(x == y for x, y in zip(z, z[1:])):
            continue
        for paid in product((5, 6, 7, 8), repeat=3):
            a = [0]
            for v in paid:
                a.append(a[-1]+v)
            if not covers(z, a):
                continue
            check(envelope(z, a, 0) == a[-1], "past")
            original = [envelope(z, a, i) for i in range(1, 8)]
            for offset in (1, 2):
                v, charges = list(z), a[:]
                for i, req in enumerate(original):
                    # Greedy solver, with *all* past and already generated cuts.
                    # Verify prices by trying every smaller nonnegative increment.
                    v.append((v[-1]+offset) % 3)
                    def accepted(k):
                        return all(cap(charges[-1]+k-x+2) >= N[len(charges)-t][v[t]]
                                   for t, x in enumerate(charges))
                    next_tick = next(k for k in range(8) if accepted(k))
                    check(req == charges[-1]+next_tick, "first achievable bill")
                    charges.append(req)
                    check(envelope(v, charges, 6-i) == original[-1], "resumption")
                    checked += 1
                check(covers(v, charges), "all windows")
    z = (0, 1, 0)
    a = [0, 6, 12]
    check(envelope(z, a, 1) == 19 and a[-1]+price(0, 1) == 18, "reset fails")
    check(fib(21) == 10946 < N[3][0] == 11190, "244 missing")
    check(covers((0, 1, 0, 2), a+[19]), "schedule")
    print("restart/attainment steps:", checked, "fresh reset misses:", N[3][0]-fib(21))


def potential(s, t):
    # V_s - V_t = log_phi ((rho+size_t)/(rho+size_s)).
    if s == t:
        return F(0), F(0)
    if t < s:
        a, b = potential(t, s)
        return -b, -a
    x = (R1+ZONES[t])/(R1+ZONES[s])
    y = (R+ZONES[t])/(R+ZONES[s])
    a = log_bounds(x)[0]/log_bounds(P1)[1]
    b = log_bounds(y)[1]/log_bounds(P)[0]
    fac = 10**20
    return F(floor(a*fac),fac), F(floor(b*fac)+1,fac)


V = [[potential(s, t) for t in range(3)] for s in range(3)]


def J(s, n, x):
    a, b = V[s][x]
    return n*LO+a, n*HI+b


def record(z, a):
    lo, hi = zip(*[(x-J(z[0], i, z[i])[1], x-J(z[0], i, z[i])[0])
                   for i, x in enumerate(a)])
    return max(lo), max(hi)


def regimes():
    upto = 166
    for s, u in product(range(3), repeat=2):
        lo, hi = J(s, 1, u)
        check(6 < lo <= hi < 7, "one step")
        for n in range(1, upto+1):
            lo, hi = J(s, n, u)
            check(price(s, n) < lo and floor(lo) == floor(hi), "admissible window")
            check(price(s, n)+F(1, 10) < n*LO <= n*HI < price(s, n)+2, "gap")
    for s in range(3):
        floor_law = [0]+[floor(J(s, n, 0)[0]) for n in range(1, upto+1)]
        paid = [price(s, i) for i in range(upto+1)]
        check(floor_law[1] == 6, "first")
        for i in range(1, upto):
            for j in range(1, upto-i+1):
                for x in range(3):
                    check(paid[i+j]-paid[i] >= price(x, j), "all joins")
                    check(floor_law[i+j]-floor_law[i] >= price(x, j), "upper feasible")
            check(paid[i+1]-paid[i] in (6, 7), "step")
    check([price(s, 1) for s in range(3)] == [6, 6, 5], "initial release")
    check(price(0, 5) == 31 and whole(0, 5) == 32, "two zero-defect policies")
    check(0 < V[1][2][0] < V[0][2][1] < F(1, 2), "endpoint distinction")
    over = [record([0, y], [0, 7]) for y in (1, 2)]
    check(over[0][0] > over[1][1] > 0, "preannounced overcharge")
    print("zero drift need not minimize gross: at d=5 from zone 9, 31 vs 32")
    print("first 7-tick excess per line by terminal zone, intervals ×10^-6:",
          [(floor(a*10**6), floor(b*10**6)+1) for a,b in over])


def extra(m, u):
    b = B((m+u-1)//u)
    check(u*cap(b-1) < m <= u*cap(b), "last address")
    return b


def old_test():
    # Counts, not Monte Carlo. The horizon sample checks identities, not limits.
    T, nmax = 7, 720
    s = 0
    for z, a in [([0, 1], [0, 7]), ([0, 2], [0, 7]),
                 ([0, 1, 2, 0, 1, 0], [0, 6, 12, 19, 25, 32]),
                 ([0, 1, 2, 0, 1, 0], [0, 6, 12, 19, 25, 31])]:
        x, d = z[-1], len(a)-1
        check(covers(z, a), "test start")
        C, I, gap = 0, 0, 0
        for n in range(1, nmax+1):
            M, U = N[3*n+T][s], N[n][x]**2
            m = N[3*n+T-d][x]
            Dx, Ds, Du = extra(M, U), extra(M, N[n][s]**2), extra(m, U)
            L = envelope(z, a, n)-a[-1]
            check(L >= price(x, n), "local test")
            C += 2*a[-1]+(2*L+Dx)-(2*price(s,n)+Ds)
            I += Dx-Du
            add = a[-1]+L-price(s, d+n)
            check(add >= 0, "anchor")
            gap += add
        lo, hi = record(z, a)
        if a[-1] == 31:
            check(gap == 0, "fresh costs telescope")
        elif a[-1] == 7:
            check(gap > 0, "finite counter to blanket zero")
        elif a[-1] == 32:
            check(hi == 0 and gap == 0, "no surplus in these 720 nonempty residual tests")
        jl, jh = J(s,d,x)
        # Independent finite diagnostics near the claimed limits.
        def bracketed(m, l, h):
            check(l-F(1, 12) <= F(m,nmax) <= h+F(1, 12), "Cesaro diagnostic")
        bracketed(C, 2*jl+2*lo, 2*jh+2*hi)
        bracketed(I, jl, jh)
        bracketed(gap, lo, hi)
        print("charges", a, "end", ZONES[x], "sum_C, sum_I, lane surplus /", nmax,
              "=", C, I, gap)


def tree(m):
    b = B(m)
    check(b >= 3, "base tree size")
    # Number of leaves by length in a complete 0/10 tree. Stop at first
    # crossing of b-2, then expand m-F_b of the short leaves.
    k = m-fib(b)
    counts = {b-2: fib(b-1)-k, b-1: fib(b-2)+k, b: k}
    check(min(counts.values()) >= 0 and sum(counts.values()) == m, "complete prefix")
    return b, counts


def variable_split():
    tests = 0
    for n in range(1, 61):
        for origin, x in product(range(3), repeat=2):
            M, m = N[3*n][origin], N[n][x]
            t = B(M)
            b, sizes = tree(m)
            check(t >= 2*b, "no empty branch")
            # Enumerate all *length classes*, not a fit to the leading term.
            total = sum(u*v*cap(t-i-j) for i,u in sizes.items() for j,v in sizes.items())
            check(total == cap(t), "complete two-prefix partition")
            check(m*m <= M <= total, "every pair selectable")
            check(sizes[b-2]+sizes[b-1] > 0 and cap(b-1) < m, "violates stop right")
            tests += 1
    print("dropped right: variable split covers all, lacks a retest, instances:", tests)


def main():
    exact_base()
    order_test()
    enumeration()
    regimes()
    old_test()
    variable_split()


if __name__ == "__main__":
    main()
