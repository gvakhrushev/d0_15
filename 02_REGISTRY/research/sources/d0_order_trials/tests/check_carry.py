#!/usr/bin/env python3
"""Independent exact controls. No packages, network, shell commands or fitted data."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import ceil, floor
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import argparse
import csv
import sys


def check(ok, message):
    if not ok:
        raise ValueError(message)


def bracket(f, a, b):
    a, b = F(a), F(b)
    check(f(a) < 0 < f(b), "initial interval")
    for _ in range(96):
        c = (a + b) / 2
        if f(c) < 0:
            a = c
        else:
            b = c
    return a, b


def log_bounds(z):
    # Positive terms of 2 atanh((z-1)/(z+1)), then a geometric majorant.
    check(1 <= z <= 2, "log input")
    x = (z - 1) / (z + 1)
    a = sum(2 * x ** k / k for k in range(1, 55, 2))
    return a, a + 2 * x ** 55 / (55 * (1 - x * x))


def slope():
    # K(9,11,13) with no intra-zone edge, quotient matrix by destination zone.
    sizes = (9, 11, 13)
    q = [[v if i != j else 0 for j, v in enumerate(sizes)] for i in range(3)]
    check(sum(n*sum(row) for n, row in zip(sizes, q)) == 718, "scene")
    a = sum(q[i][j]*q[j][i] for i in range(3) for j in range(i))
    b = q[0][1]*q[1][2]*q[2][0] + q[0][2]*q[2][1]*q[1][0]
    check((a, b) == (359, 2574), "characteristic polynomial")
    f = lambda x: x**3 - a*x - b
    for l, r in ((-13, -12), (-10, -9), (21, 22)):
        check(f(l)*f(r) < 0, "three nonintegral real roots")
    u, v = bracket(f, 21, 22)
    p, P = bracket(lambda x: x*x-x-1, 1, 2)
    dl, dr = log_bounds(F(2))
    low = (4*dl + log_bounds(u/16)[0]) / log_bounds(P)[1]
    high = (4*dr + log_bounds(v/16)[1]) / log_bounds(p)[0]
    base = 10**22
    lo, hi = F(floor(base*low), base), F(ceil(base*high), base)
    check(6 < lo < hi < 7 and hi-lo <= F(2, base), "slope enclosure")
    return lo, hi


LO, HI = slope()


@lru_cache(None)
def clock(n, phase):
    check(0 <= phase < 1, "phase")
    a, b = ceil(n*LO-phase), ceil(n*HI-phase)
    check(a == b, f"clock not resolved at {n}, {phase}")
    return a


def word(n, phase):
    return tuple(clock(i+1, phase)-clock(i, phase) for i in range(n))


def cells(n):
    # Interval enclosures of lengths. The order is certified before use.
    knots = [(F(0), F(0)), (F(1), F(1))]
    for i in range(1, n+1):
        m = floor(i*LO)
        check(m == floor(i*HI), "knot at the seam")
        knots.append((i*LO-m, i*HI-m))
    knots.sort()
    out = []
    for (_, b), (c, _) in zip(knots, knots[1:]):
        check(b < c, "overlapping enclosures")
        out.append(c-b)
    return out


def miss(n, k):
    # Lower bound for the complement of any k phase cells.
    return sum(sorted(cells(n))[:max(0, n+1-k)], F(0))


@dataclass(frozen=True)
class Result:
    slack: tuple
    overflow: int
    intervals: tuple
    surplus: int
    resets: tuple


def audit(work, income):
    """Split a measured path at successive full positions. No physical store used."""
    check(len(work) == len(income) and work, "empty or unequal lengths")
    r = [1]
    loss = surplus = last = 0
    resets, witnesses = [], []
    for t, (w, y) in enumerate(zip(work, income), 1):
        check(0 <= w <= 14 and y >= 0, "cost or income out of domain")
        z = r[-1] + y - w
        surplus += y - w
        if z < 0:
            witnesses.append((last, t, 1-z))
            resets.append(t)
            r.append(1)
        elif z > 1:
            loss += z-1
            resets.append(t)
            r.append(1)
        else:
            r.append(z)
        if r[-1] == 1:
            last = t
    end = 0
    for i, j, d in witnesses:
        check(end <= i < j and 2 <= d <= 15, "non-disjoint or invalid deficit")
        check(sum(work[i:j]) - sum(income[i:j]) == d, "wrong cut")
        end = j
    check(surplus+1-r[-1] == loss-sum(d for i, j, d in witnesses), "balance")
    check(len(resets) <= surplus+1+16*len(witnesses), "reset budget")
    return Result(tuple(r), loss, tuple(witnesses), surplus, tuple(resets))


def actual_draw(work, income):
    high = level = peak = 0
    for w, y in zip(work, income):
        level += y - w
        peak = max(peak, high - level)
        high = max(high, level)
    return peak


def top_exact(words, marks, k):
    tally = defaultdict(Counter)
    for u, z in zip(words, marks):
        tally[z][u] += 1
    return sum(sum(v for _, v in row.most_common(k)) for row in tally.values())


def finite_bound(data, n, ell, keep=None):
    """Exact certificate on completed windows. Input trace shows what was counted."""
    N = len(data)
    check(0 < n <= N and ell >= 0, "invalid window")
    a, b, y, state, tape, mark, depth = map(tuple, zip(*data))
    check(all(t in (6, 7) for t in a+b), "clock")
    check(all(k >= 0 for k in depth), "lookback")
    trial = audit(tuple(x+z for x,z in zip(a,b)), y)
    blocks = N-n+1
    obs = [(state[i], tape[max(0,i-ell):i]) for i in range(blocks)]
    count = Counter(obs)
    if keep is None:
        keep = len(count)
    check(keep > 0, "empty retained set")
    kept = {x for x,v in count.most_common(keep)}
    outside = sum(x not in kept for x in obs)
    coarse = 2*len(kept)
    predicted = {}
    resets = set(trial.resets)
    bypass = mismatch = fault = 0
    for i, rec in enumerate(obs):
        too_far = any(depth[i+j] > ell+j for j in range(n))
        bad = any(i+j+1 in resets for j in range(n))
        off = a[i:i+n] != b[i:i+n]
        bypass += too_far
        mismatch += off
        fault += bad
        if rec not in kept or bad or off or too_far:
            continue
        key = (rec, trial.slack[i], mark[i:i+n])
        val = a[i:i+n]
        check(predicted.setdefault(key, val) == val, f"forecast collision at {i}")
        for j in range(i, i+n):
            check(2*a[j] == (trial.slack[j]+y[j])//2*2, "binary forecast")
    top = top_exact((a[i:i+n] for i in range(blocks)),
                    (mark[i:i+n] for i in range(blocks)), coarse)
    tail = sum(min(n, max(0, k-ell)) for k in depth)
    check(bypass <= tail and fault <= n*len(resets), "window count")
    check(blocks <= top+outside+bypass+fault+mismatch, "cover")
    lower = max(0, ceil(F(blocks-top-outside-tail-mismatch-n*(trial.surplus+1),16*n)))
    check(lower <= len(trial.intervals), "witness lower bound")
    return dict(N=N, n=n, ell=ell, retained=len(kept), top=top, windows=blocks,
                outside=outside, tail=tail, mismatch=mismatch, surplus=trial.surplus,
                forced=lower, found=len(trial.intervals),
                first=trial.intervals[:3])


def two_clocks(n, theta, eta, lag):
    """The two schedules use the same two initial 6+6 placeholders and two old units."""
    a = word(n, theta)
    b = word(n, eta)
    w = tuple(x+z for x,z in zip(a,b))
    y = ((12,)*lag+w)[:n]
    state = [((12,)*lag+w)[i:i+lag] for i in range(n)]
    return list(zip(a,b,y,state,w,('e',)*n,(0,)*n))



def unrestricted_minimum(word_due, initial, incumbent):
    """Independent reachability. After spending above incumbent a cheaper
    solution is impossible. No capacity restriction is imposed on rivals.
    Even a clairvoyant rival can make only the listed cumulative payments.
    Discarding useful stock cannot help when there is no upper capacity."""
    frontier = {(initial, 0)}
    for w in word_due:
        new = set()
        for held, paid in frontier:
            for y in range(max(0, w-held), incumbent-paid+1):
                new.add((held+y-w, paid+y))
        check(new, "incumbent could not complete the task")
        frontier = new
    return min(paid for _,paid in frontier)


def orders(work, income, stock, lengths, verbose=False):
    """Validate balances, exhibit cut endpoints, then seek cheaper plans.
    'stock' includes the initial amount and all N measured terminal amounts."""
    N = len(work)
    check(len(stock) == N+1, "stock row")
    check(all(isinstance(r,int) and 0<=r<=2 for r in stock), "measured store outside [0,2]")
    losses = [stock[i]+income[i]-w-stock[i+1] for i,w in enumerate(work)]
    check(all(isinstance(x,int) and x>=0 for x in losses), "local solvency")
    test = audit(work,income)
    bound = test.surplus+stock[0]
    check(sum(losses)+stock[-1]==bound, "global balance")
    ends = set()
    for i,j,d in test.intervals:
        check(d==2 and stock[i]==2 and stock[j]==0 and not any(losses[i:j]),
              "witness endpoints")
        ends.add(j)
    minima = {}
    answer = {}
    for h in lengths:
        check(1<=h<=N, "order length")
        good = cheap = optimal = 0
        for j in range(h,N+1):
            i = j-h
            billed = sum(income[i:j])
            cert = j in ends and not any(losses[i:j])
            key = (tuple(work[i:j]),stock[i],billed)
            if key not in minima:
                minima[key] = unrestricted_minimum(*key)
            price = minima[key]
            check(not cert or price==billed, "cheaper alternative at certified order")
            good += cert
            cheap += price < billed
            optimal += price == billed
        floor_bound = max(0, len(ends)-(h-1)-h*bound)
        check(floor_bound<=good<=optimal and optimal+cheap==N-h+1, "fixed order count")
        answer[h] = (floor_bound,good,optimal,cheap)
        if verbose:
            print("length",h,"guarantee / witnessed / optimal / dominated", answer[h])
    return answer


def check_orders(rows):
    a,b,y,*_ = zip(*rows)
    work = tuple(i+j for i,j in zip(a,b))
    stock = (2,)+tuple(14-w for w in work)
    plain = orders(work,y,stock,(1,3,8,17),True)
    leak = tuple(p + (i in (80,354,816,1547,7161)) for i,p in enumerate(y))
    noisy = orders(work,leak,stock,(1,3,8,17),True)
    check(noisy[17][1]<plain[17][1] and noisy[17][1]>0, "loss controls")
    check(orders((12,14,12),(12,12,14),(2,2,0,2),(3,))[3][-1]==1,
          "the lag-one counterexample must be detected")
    for wrong, reason in [((3,2,0,2), "measured store"),((2,2,1,2), "local solvency")]:
        try:
            orders((12,14,12),(12,12,14),wrong,(3,))
        except ValueError as e:
            check(reason in str(e), "unexpected stock failure")
        else:
            raise ValueError("bad inventory accepted")
    # With an initial reserve of three, an actual two-unit deficit does
    # not force optimality. The admissible competitor spends only 11.
    check(unrestricted_minimum((14,),3,12)==11, "missing extra-stock exception")



def controls():
    k = F(93,100)
    for phase, expected in zip((F(43,100),F(21,25),k),
                [(12,26,38,52,64,78,90,102), (12,24,38,50,64,76,90,102),
                 (12,24,38,50,64,76,88,102)]):
        check(tuple(2*clock(i,phase) for i in range(1,9)) == expected,
              "changed fixture (161)")
    check(miss(4,4) > F(64,348), "exact lower bound for two states")
    check(miss(4,4) == 13-2*HI-2*(HI-LO) and miss(4,4) < F(64,347), "smallest gap")
    print("K(9,11,13), 718 arrows | 10^22 kappa between",
          int(10**22*LO), "and", int(10**22*HI))
    print("n=4, m=2 | forced disjoint intervals per step > 1/348")
    total = 0
    for n in range(1, 5):
        for work in product((12,13,14),repeat=n):
            for funds in product((0,11,12,13,14,16),repeat=n):
                cut = audit(work,funds)
                d = max(sum(work[i:j])-sum(funds[i:j])
                       for j in range(n+1) for i in range(j+1))
                check(d == actual_draw(work,funds), "direct draw")
                check((d>=2) == bool(cut.intervals), "cut completeness")
                total += 1
    print(total, "unrestricted short ledgers agree with every cut")
    a = F(43,100)
    first = two_clocks(3,a,a,1)
    second = two_clocks(3,a,a,2)
    bill = [u[0]+u[1] for u in first]
    received = [[u[2] for u in w] for w in (first,second)]
    check((bill,received)==([12,14,12],[[12,12,14],[12,12,12]]), "two competing schedules")
    check(all(sum(bill[:j]) <= 2+sum(y[:j]) for j in range(1,4) for y in received),
          "partial solvency")
    print("same start, due",bill,"drawn",received,"totals",[sum(y) for y in received])
    for lag in (1,2):
        for theta,eta in ((a,a), (k,k), (a,k), (k,F(841,1000))):
            rows = two_clocks(500,theta,eta,lag)
            c, d, y, *_ = zip(*rows)
            w = [v+z for v,z in zip(c,d)]
            D = actual_draw(w,y)
            check(D <= 2 and (theta!=eta or D == 2), "funding missed")
            level = 2
            for t,(z,paid) in enumerate(zip(w,y)):
                level += paid-z
                check(0 <= level <= 2, "renewal")
                if t+1>=lag:
                    check(level == (12*lag+2)-sum(w[t+1-lag:t+1]), "boundary identity")
    rows = two_clocks(8192,k,k,1)
    one = finite_bound(rows,4,0)
    check(one['forced']>0 and one['found']>=one['forced'], "measured trial")
    print("lag one",one)
    check_orders(rows)
    # Excess is perfectly usable if the old channel is physically isolated.
    # Such a supply violates the zero-rate hypothesis.
    a,b,_,s,t,z,d = zip(*rows)
    over = finite_bound(list(zip(a,b,(14,)*len(a),s,t,z,d)),4,0)
    check(over['found']==over['forced']==0 and over['surplus']>len(a), "always 14")
    # Advance response is an extra input. If declared, it makes top = windows.
    oracle = list(zip(a,b,t,s,t,a,d))
    out = finite_bound(oracle,4,0)
    check(out['top']==out['windows'] and out['found']==0, "undeclared advance")
    # Hiding this input creates two different answers on the same decoder data.
    try:
        finite_bound(list(zip(a,b,t,s,t,z,d)),4,0)
    except ValueError as e:
        check('forecast collision' in str(e), "bad error")
    else:
        raise ValueError("hidden signal was not detected")
    # A full history reader funds the worst compatible next bit at each time.
    l, h = F(0), F(1)
    hist = []
    for j, x in enumerate(a,1):
        p, q = j*LO % 1, j*HI % 1
        check(p<=q and (q<k or p>k), "threshold interval")
        f = floor(j*LO)
        prev = clock(j-1,k)
        paid = 2*(f+(1 if p>l else 0)-prev)
        check(2*x<=paid<=14, "history reader")
        hist.append((x,x,paid,'free',x,'e',j-1))
        if q < k: l=max(l,q)
        else: h=min(h,p)
        check(l<k<h, "past cell")
    unbounded = finite_bound(hist,4,0)
    check(unbounded['found']==0 and unbounded['tail'] > len(a)*3, "long reads")
    print("negative controls | always 14, oracle, hidden signal, unrestricted lookback")
    print("full history",unbounded)
    # Same finite-window inequality at multiple lookback scales.
    ell = 0
    for n in (9, 94, 952):
        # For a two-state register, two possible slack values and ell past
        # durations there are at most 4*(ell+1) possible words.
        gap = miss(n,4*(ell+1))
        check(gap > F(1,3), "tail witness")
        print("ell",ell,"n",n,"missing mass >",floor(10000*gap),"/10000")
        ell += n


def load_trace(path):
    with Path(path).open(encoding="utf-8", newline="") as f:
        rows = csv.reader(f)
        check(next(rows,[]) == ["a","b","income","state","symbol","mark","depth"], "trace columns")
        return [(int(a),int(b),int(y),s,t,z,int(d)) for a,b,y,s,t,z,d in rows]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--n", type=int, default=4)
    parser.add_argument("--ell", type=int, default=0)
    parser.add_argument("--keep", type=int)
    args = parser.parse_args()
    if args.csv:
        print(finite_bound(load_trace(args.csv),args.n,args.ell,args.keep))
    else:
        controls()


if __name__=="__main__":
    try:
        main()
    except (ValueError, OSError) as e:
        sys.exit(f"FAIL {e}")
