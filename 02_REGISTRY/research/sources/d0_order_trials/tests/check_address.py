#!/usr/bin/env python3
"""Worst-case integer fee and limits. All comparisons use integers or fractions."""
from fractions import Fraction as F
from itertools import product
from math import floor,ceil
from check_carry import check, log_bounds, LO, HI
from check_joint import R,R1,P,P1,ZONES,cap
from check_scene_price import N,B,CAP

Z=range(3)


def move(s,x):
    if x<s:
        hi,lo=move(x,s)
        return -lo,-hi
    u=log_bounds((R1+ZONES[x])/(R1+ZONES[s]))[0]/log_bounds(P1)[1]
    v=log_bounds((R+ZONES[x])/(R+ZONES[s]))[1]/log_bounds(P)[0]
    base=10**12
    return F(floor(u*base),base), F(ceil(v*base),base)


def bill(m,u):
    a=(m+u-1)//u
    w=B(a)
    check(m<=u*CAP[w] and (w==0 or u*CAP[w-1]<m),"threshold")
    q,r=divmod(m-1,u)
    check(q==a-1 and q<CAP[w] and 0<=r<u,"last address")
    return w


def basics():
    check([(a,b) for a,b in product(range(5),repeat=2)
        if (a**3-359*a*b*b-2574*b**3)%5==0]==[(0,0)],"mod 5")
    # Fractional order comparison fails for a rational slope:
    # same integer observations can encode distinct offsets.
    for n in range(50):
        check(ceil(6*n+F(1,4))==ceil(6*n+F(3,4)),"periodic control")
    for m,u in product(range(1,91),range(1,35)):
        w=bill(m,u)
        seen={divmod(i,u) for i in range(m)}
        check(len(seen)==m and all(0<=q<cap(w) for q,r in seen),"injection")
        if w:
            short=cap(w-1)*u
            blocked=[i for i in range(m) if divmod(i,u)[0]>=cap(w-1)]
            check(0<short<m and blocked==list(range(short,m)),"short reader")
    check(bill(2,1)==2 and bill(2,2)==0 and bill(3,2)==2,"base fees")
    print("3060 slot/old-question counts checked, including supplemental price zero")


def compare():
    T,d,M=5,3,780
    totals={}
    for i,j in product(Z,repeat=2):
        num=[N[3*n+T][i] for n in range(1,M+1)]
        red=[N[3*n+T-d][j] for n in range(1,M+1)]
        lo,hi=move(i,j)
        for q in (1,2):
            delta=gain=0
            for n,(m,a) in enumerate(zip(num,red),1):
                unit=N[n][j]**q
                w=bill(m,unit)
                delta+=w-bill(m,N[n][i]**q)
                gain+=w-bill(a,unit)
            e1=max(abs(F(delta,M)-q*u) for u in (lo,hi))
            e2=max(abs(F(gain,M)-d*k-u) for k,u in ((LO,lo),(HI,hi)))
            check(max(e1,e2)<=F(1,50),"finite accuracy, not a proof of convergence")
            totals[i,j,q]=(delta,gain)
    check(abs(totals[0,2,1][0]-totals[0,2,2][0])*10>M,"loss with one slot")
    print("nine pairs, T=5 d=3 first 780 exact terms, both differences within 1/50 of their limits")
    for q in (1,2):
        a,b=totals[0,2,q]
        print("a to c, slot exponent",q,"move",F(a,M),"confirmation",F(b,M))


if __name__=='__main__':
    basics()
    compare()
