#!/usr/bin/env python3
"""The announced service, its quote and the past calibration.
No probabilities or floating-point logarithms are used to set costs.
"""
from functools import lru_cache
from itertools import product
from math import ceil,floor
from fractions import Fraction as F
from check_carry import LO,HI,check
from check_joint import fib,R,R1,P,P1
from check_scene_price import N, B, price


@lru_cache(None)
def ticks(q,n):
    l,h = floor(q*n*LO),floor(q*n*HI)
    check(l==h and (n==0 or l<q*n*LO), "integer cell")
    return l


def high(q,n):
    return ticks(q,n)+int(n!=0)


@lru_cache(None)
def f(q,n):
    check(N[n][0]==max(N[n]),"largest start")
    return max(0,B(N[n][0]**q)-2)


def resolve(q,k,n,expect):
    a,b=f(q,n),f(q,n+k)
    m=high(q,k)
    t=next(j-1 for j in range(1,1601) if high(q,k+j)!=m+ticks(q,j))
    check((a,b,m,t)==expect,"certificate")
    check(fib(a+2)<N[n][0]**q<=fib(a+3),"standalone code")
    # A different previous zone is necessary for a one-step return to a.
    pop=min(N[n+k])**q if k==1 else N[n+k][0]**q
    check(fib(m+a+2)<pop<=fib(m+a+3),"one less produces a collision")
    # Work of every earlier window ending at the cut.
    W=[m-high(q,k-j) for j in range(k+1)]
    check(W[0]==0 and W[k]==m,"preparation")
    check(all(f(q,n+h)-a==high(q,h) for h in range(1,k+1)),"all shortfalls at this N")
    for i in range(k):
        for j in range(i+1,k+1):
            check(W[j]-W[i]>=f(q,j-i),"past")
    # One fixed preparation. The subsequent pricing is set independently
    # on either of two alternative trials, with no second grant across a cut.
    def restart(j):
        return max(W[h]+f(q,k-h+j) for h in range(k+1))-m
    alternate=[restart(j) for j in range(1,n+1)]
    check(alternate[-1]==a,"future quote from this past")
    original=[ticks(q,j) for j in range(1,t+1)]
    for j,v in enumerate(original,1):
        check(m+v==high(q,k+j),"two measured durations")
        check(m+v+1>high(q,k+j),"extra tick would fail")
    for trial in (original,alternate):
        charged=W+[m+r for r in trial]
        for j in range(k+1,len(charged)):
            for i in range(j):
                check(charged[j]-charged[i]>=f(q,j-i),"all windows")
    # One actual history, in the opposite order: h=n first, then k.
    # No alternative offer is required. Check the exact fees of ALL
    # prefixes from the earlier origin and the surviving cross-window.
    check(all(f(q,n+i)-a==high(q,i) for i in range(k+t+1)),"actual old calendar")
    check(all(f(q,n+k+j)-b==ticks(q,j) for j in range(t+1)),"all stops optimal")
    for j in range(t+1):
        charge = ticks(q,j)
        check(fib(a+high(q,k+j)+2)<N[n+k+j][0]**q,"same reader, one less")
        check(fib(b+charge+3)>=N[n+k+j][0]**q,"actual history, no second allowance")
    check(ticks(q,n)-a==int((q,n)!=(2,11)), "compare with an interior mechanical window")
    print(f"q={q} past={k} test={n} price={a} through={b} forced={m} coverage={t}")


def one_more():
    check(R>F("21.83") and R1<F("21.84") and
          P>F("1.618") and P1<F("1.6181"), "scale")
    for n in range(1,4):
        check(F("1.05")*R1**n<=N[n][0],"start bound")
    for m in (6,7):
        check(fib(m+2)<=F("1.175")*P**m,"fib comparison")
    for q in [1,2]:
        check(F("1.175")*R1**q < F("1.05")**q*P**(6*q+1),"short phase")
        check(F("1.175")*P1**(6*q) < F("1.05")**q*R**q,"next phase")
        misses=[]
        for n in range(1,800):
            m=ticks(q,n)
            n1=ticks(q,n+1)
            check(f(q,n)<=m,"lower price fits")
            if f(q,n)<m:
                check(n1==m+6*q==f(q,n+1),"one more order")
                misses.append(n)
            # Single prescribed future budget on the clock selected in advance.
            check(max(f(q,n),f(q,n+1)-(n1-m))==m, "minimum original bill")
        check(misses, "no nontrivial case")
        print("q",q,"first raw shortages",misses[:12])


def menus():
    def bounds(s,x,i,j):
        shortfall=price(s,i+j)-price(s,i)-price(x,j)
        check(0<=shortfall<=2,"sharp joint bound")
        return shortfall
    check(bounds(2,0,1,5)==2 and bounds(0,1,5,1)==1,"one and two additional ticks")
    for s,x in product(range(3),repeat=2):
        for i in range(1,40):
            if s==x and i==1:continue
            for j in range(1,31):
                bounds(s,x,i,j)
                for l in [0,1,2]:
                    b=price(x,j)+l
                    duty=max(price(s,i),price(s,i+j)-b)
                    for prepay in range(4):
                        a=price(s,i)+prepay
                        later=max(price(s,i+j)-a,price(x,j))
                        check((later<=b)==(a>=duty),"exact declared order")
    check([price(0,5),price(0,6)]==[31,38],"fifth appointment")
    check([max(price(0,6)-v,price(1,1)) for v in (31,32)]==[7,6],"reprice")
    print("announced budgets and one fixed path: 31+7=32+6")


def extra_unit():
    # A paid history with one additional unit at the earlier cut.
    # Compare the observed action list with a genuinely cheaper one.
    h,k,t=20,5,5
    for premium in (0,1):
        A=[f(1,i)+int(i>=h)*premium for i in range(h+k+t+1)]
        check(A[h]==127+premium and A[h+k]-A[h]==33,"same middle")
        check(A[-1]-A[h+k]==32 and A[-1]-A[h]==high(1,k+t),"same deadline")
        alt=A[:h+k+1]+[max(A[i]+f(1,n-i) for i in range(h+k+1))
                      for n in range(h+k+1,h+k+t+1)]
        for paid in (A,alt):
            for j in range(1,len(paid)):
                for i in range(j):
                    check(paid[j]-paid[i]>=f(1,j-i),"every history window")
        check(alt[-1]-alt[h+k]==32-premium,"one unit loses optimality")
    print("h=20 k=5 j=5: same W=33 and observed 32, cheaper 31 iff earlier 128 instead of 127")


if __name__=='__main__':
    menus()
    extra_unit()
    one_more()
    for plan in [(1,1,5,(31,38,7,1)),(1,5,20,(127,160,33,21)),(1,27,47,(300,474,174,48)),
                 (1,125,123,(787,1589,802,173)),(2,5,11,(140,205,65,10)),
                 (2,38,103,(1319,1807,488,86))]:
        resolve(*plan)
