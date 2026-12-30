#!/usr/bin/env python3
"""All-remaining-length bounds for the independent one-tick exchanges.
No transcendental floating-point evaluations and no fitted frequency."""
from fractions import Fraction as F
from math import floor
from itertools import product
from check_carry import log_bounds, check, LO, HI
from check_scene_price import N, P, P1, R, R1, price, fib, envelope, covers

L = 84
DEN = 10**15


def down(x, den=DEN):
    return F(floor(x*den), den)


def up(x, den=DEN):
    return -down(-x, den)


def delta_band():
    # Convex combinations after scaling by the true positive roots.
    v = 5*L
    cmin = min(F(N[n][0])/R1**n for n in range(L, L+3))
    cmax = max(F(N[n][0])/R**n for n in range(L, L+3))
    fmin = min(F(fib(n+2))/P1**n for n in (v, v+1))
    fmax = max(F(fib(n+2))/P**n for n in (v, v+1))
    x, y = down(fmin/cmax,10**23), up(fmax/cmin,10**23)
    a = down(log_bounds(x)[0]/log_bounds(P1)[1])
    b = up(log_bounds(y)[1]/log_bounds(P)[0])
    check(F(19, 100) < a < b < F(20, 100), "isolated threshold")
    check(0 < b-a < F(1, 10**13), "enclosure")
    # PMAX at start 9 follows for all n>=1 by the three-step recurrence.
    check(all(N[n][0] == max(N[n]) for n in (1, 2, 3)), "worst zone")
    # For j below L explicitly test k*j-p(j)>a. Thus the infimum over
    # ALL j>=1 is in [a,b], by the proof of density.
    least = min((j*LO-price(0,j), j) for j in range(1, L))
    check(least[0] > a, "finite minimum")
    print("induction tail from", L, "and", v, "first finite minimum at", least[1])
    print("D in", floor(a*DEN), floor(b*DEN), "divided by", DEN)
    return a, b


def phase(i):
    k = floor(i*LO)
    check(k == floor(i*HI), "phase ambiguity")
    return i*LO-k, i*HI-k


def classification(a, b):
    # The implication is proved for the entire tail in the text.
    # For early i use the separate finite count certificate and a few
    # additional one-sided witnesses, which cannot prove a necessity.
    chosen = []
    for i in range(1, L):
        p = price(0, i)
        m = p+1
        f = max(F(fib(m+r), fib(r)) for r in (7,8))
        if (m+6 <= price(0, i+1) and
                all(f*N[j][0] <= N[i+j][0] for j in (2,3,4))):
            chosen.append(i)
    check(5 in chosen and price(0,5) == 31 and price(0,6) == 38, "5")
    for i in range(L, 1701):
        x, y = phase(i)
        p = price(0, i)
        check(p+a < i*LO and i*HI < p+1+b, "tail")
        if x > b-a and y < a:
            chosen.append(i)
        elif x > b:
            check(p == floor(i*LO), "no persistent exchange here")
        else:
            raise ValueError("edge of a phase cell in this finite sample")
    for i in chosen:
        check((price(0,i)-price(0,i-1),price(0,i+1)-price(0,i)) == (6,7), "swappable")
        check(all(price(0,i)+1+price(0,j) <= price(0,i+j) for j in range(1, 129)),
              "independent audit")
    check(all(y > x+1 for x,y in zip(chosen,chosen[1:])), "overlap")
    print("certified early dates:", [i for i in chosen if i < L])
    print("sufficient positive-tail and early certificates through 1700:", len(chosen))
    return chosen


def mixed(chosen):
    dates = chosen[:7]
    d = max(dates)+1
    z = [i % 3 for i in range(d+1)]
    cnt = 0
    for bits in product((0,1), repeat=len(dates)):
        flag = dict(zip(dates,bits))
        paid = [price(0,i)+flag.get(i,0) for i in range(d+1)]
        check(covers(z, paid), "retained comparisons")
        for i in range(d+1):
            for j in (1,2,3,5,8,13):
                check(envelope(z[:i+1],paid[:i+1],j) == price(0,i+j), "full bill")
                cnt += 1
    print("independent schedules:", 2**len(dates), "checked full totals:", cnt)



def siblings():
    from check_scene_price import J, V
    # D1=8 gives 55 transcripts even allowing a half-letter at the cut.
    # D2=14, D3=21, D4=27. Charge sum already includes the 2 prepared ticks.
    demand = [(1,1,1)]
    for width in (6,7,6):
        old = demand[-1]
        strides = [9*old[0],11*old[1],13*old[2]]
        total = sum(strides)
        demand.append(tuple(-((w-total)//fib(width+2)) for w in strides))
    check(demand == [(1,1,1),(2,2,1),(2,1,2),(2,3,2)], "immutable prefixes")
    need = 11*demand[-1][1]+13*demand[-1][2]
    check(need == 59 > fib(10) == 55, "no fixed tape")
    vc = V[1][2]
    prior = [0]
    by_time = []
    for i in range(1,5):
        new = set()
        for parent in prior:
            x,y = [j for j in range(3) if j != parent]
            new.update((x,y))
            lo, hi = J(0,i,x)
            yl,yh = J(0,i,y)
            check(floor(lo)==floor(hi)==floor(i*LO), "highest-V child")
            check(floor(i*LO)+1-hi >= 13-2*HI or (i==2 and x==0), "forced excess")
            check(floor(i*LO)+1-hi > vc[1], "positive gap")
            check((x,y)==(1,2) or V[x][y][0] > vc[1], "sibling distortion")
            # If an amount may be selected on the child itself the monotonicity
            # argument no longer applies. Verify the first-level algebra separately.
            for m,k in product((0,1,2),repeat=2):
                if m==k==0:
                    continue
                l,h = m*lo-k*yh,m*hi-k*yl
                check(floor(l)==floor(h) and l > floor(l), "integer cancellation")
                by_time.append(min(l-floor(l),floor(l)+1-h))
        prior=sorted(new)
    check(1 + F(6,100) < (R1+13)/(R1+11), "odds")
    print("immutable deadlines:", need,"needed versus",fib(10),
          "available; odds distortion > 1.06 when costs preannounced")
    print("arbitrary integral prices: first four levels, distance to integer >",
          down(min(by_time), 1000000))


if __name__ == "__main__":
    mixed(classification(*delta_band()))
    siblings()
