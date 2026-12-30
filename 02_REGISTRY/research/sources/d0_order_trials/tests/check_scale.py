#!/usr/bin/env python3
"""First two observations on K(9,11,13). No tabulated probabilities.
Strict sign certificates use rational/integer intervals only. A floating
Newton guess merely proposes two rationals to test and can be discarded.
"""
from bisect import bisect_left
from functools import lru_cache
from itertools import product
from fractions import Fraction as F
from math import exp
from check_carry import bracket,check,log_bounds

Z=(9,11,13)
L=10**30                     # scaled costs, exponentials and sums
R=10**15                     # scale coordinate
DEN=16                       # range reduction for negative exponential


def ceildiv(a,b):
    return -((-a)//b)


def enclosing(bounds):
    a,b=bounds
    return a.numerator*L//a.denominator,ceildiv(b.numerator*L,b.denominator)


def log_pair(uv):
    u,v=uv
    return enclosing((log_bounds(u)[0],log_bounds(v)[1]))


def add(a,b):return (a[0]+b[0],a[1]+b[1])
def sub(a,b):return (a[0]-b[1],a[1]-b[0])
def times(n,a):return (n*a[0],n*a[1])

rho=bracket(lambda x:x**3-359*x-2574,21,22)
phi=bracket(lambda x:x**2-x-1,1,2)
E=log_pair(phi)
K=add(times(4,log_pair((F(2),F(2)))),log_pair(tuple(t/16 for t in rho)))
D=[log_pair(tuple((t+n)/20 for t in rho)) for n in Z]


def children(s):return [i for i in range(3) if i!=s]


def J(s,y):
    j=add(K,sub(D[y],D[s]))
    check(6*E[1] < j[0] <= j[1] < 7*E[0], 'wrong edge range')
    return j


def menu(s,y,mode):
    j=J(s,y)
    if mode=='two':
        return (j,times(7,E),sub(times(14,E),j))
    check(mode=='joint','mode')
    x=sub(times(13,E),j)
    if x[0]>j[1]:
        return (j,x,sub(times(14,E),j))
    check(x[1]<j[0],'ambiguous 13')
    return (j,sub(times(14,E),j))


@lru_cache(maxsize=None)
def groups(n,k):
    # Each count is for named outgoing vertices, not for two unweighted zones.
    if k==1:return ((n,),)
    return tuple((a,*r) for a in range(n+1) for r in groups(n-a,k-1))


def neg(x,y):
    """[floor,ceil] for exp(-u) if x/L <= u <= y/L.
    For 0 <= u/16 <= 1/4, Horner evaluation of the alternating polynomial
    through degree 24, then subtract an upper bound for the first omitted
    term on the lower side. The interval is squared four times.
    """
    check(0<=x<=y<=4*L, 'negative exponential out of range')
    l=r=L
    for i in range(24,0,-1):
        l,r=L-ceildiv(y*r,DEN*i*L),L-(x*l)//(DEN*i*L)
    # (1/4)^25/25! < 10^-30
    l-=1
    check(0<l<=r<=L, 'Taylor enclosure')
    for i in range(4):
        l,r=l*l//L, ceildiv(r*r,L)
    return l,r


def weight(j,lo,hi):
    return neg(lo*j[0]//R,ceildiv(hi*j[1],R))


def signed(a,beta):
    lower=upper=0
    for n,j in a:
        x,y=weight(j,beta,beta)
        lower+=n*x
        upper+=n*y
    return lower-L,upper-L


def isolate(a):
    # All statements below are rechecked with exact integer inequalities.
    # A bad proposal aborts the certificate, it never counts as an exclusion.
    x=1.0
    v=[(n,j[0]/L) for n,j in a]
    for _ in range(7):
        terms=[(n*exp(-x*j),j) for n,j in v]
        x+=(sum(t for t,j in terms)-1)/sum(t*j for t,j in terms)
    m=round(x*R)
    l,r=m-12,m+12
    check(0<l<r<R and signed(a,l)[0]>0 and signed(a,r)[1]<0,'failed rational bracket')
    return l,r


def roots(s,mode):
    y,z=children(s)
    a,b=menu(s,y,mode),menu(s,z,mode)
    for u,v in product(groups(Z[y],len(a)),groups(Z[z],len(b))):
        if u[0]+v[0]==Z[y]+Z[z]:
            continue
        data=[(n,j) for n,j in zip(u+v,a+b) if n]
        high=[k for k,h in ((y,u),(z,v)) if (h[-1] if mode=='two' else sum(h[1:]))]
        low=[k for k,h in ((y,u),(z,v)) if h[1]]
        yield isolate(data), (high[0] if high else low[0]), bool(high)


def no_common_scale(ab,db):
    # Equal-width root intervals, sorted by the lower endpoint.
    a,b=ab
    i=bisect_left(db,(a,b))
    distance=R
    for j in (i-1,i):
        if 0<=j<len(db):
            x,y=db[j]
            distance=min(distance,max(x-b,a-y))
    check(distance>0,'unresolved common root')
    return distance


def next_group(s,y,z,ab):
    # One line crossed on the first observation. The other paid at most
    # six, so it can now cross only with a two-step sum of thirteen.
    j=J(y,z)
    h=sub(times(13,E),add(J(s,y),j))
    rows=(j,times(7,E))
    if h[0]>0:
        rows+=tuple(add(r,h) for r in rows)
    else:
        check(h[1]<0,'ambiguous second edge')
    intervals=[weight(r,*ab) for r in rows]
    return sorted((sum(n*w[0] for n,w in zip(co,intervals)),
                   sum(n*w[1] for n,w in zip(co,intervals)))
                  for co in groups(Z[z],len(rows)))


def one_crossing(s,y,ab):
    l,r=[next_group(s,y,z,ab) for z in children(y)]
    # Per left interval the lowest right lower end above 1-left.lower
    # and the largest right upper end among the others bound *all* pairs.
    pref=[0]
    for a,b in r:pref.append(max(pref[-1],b))
    starts=[a for a,b in r]
    gap=L
    for a,b in l:
        i=bisect_left(starts,L-a)
        if i<len(r):gap=min(gap,a+starts[i]-L)
        if i:gap=min(gap,L-b-pref[i])
    check(gap>0,'a child normalization was not excluded')
    return gap, len(l)*len(r)


def calibration(mode):
    tables=[list(roots(s,mode)) for s in range(3)]
    intervals=[sorted(ab for ab,y,h in t) for t in tables]
    high=low=choices=0
    norm_gap,scale_gap=L,R
    for s,t in enumerate(tables):
        for ab,y,full in t:
            if full:
                scale_gap=min(scale_gap,no_common_scale(ab,intervals[y]))
                high+=1
            else:
                check(mode=='two','missing joint crossing')
                gap,size=one_crossing(s,y,ab)
                norm_gap=min(norm_gap,gap)
                low+=1
                choices+=size
    print(mode,'nonzero root tables',list(map(len,tables)), 'reset',high,'one line',low)
    print('minimum certified separation between scale intervals',scale_gap,'/',R)
    if low:
        print('second tables covered after one line',choices,'normalization gap >=',norm_gap,'/',L)
    return list(map(len,tables)),high,low


def main():
    import math
    check(L<4**25*math.factorial(25),'alternating tail')
    check(all(1<=len(groups(n,k))==math.comb(n+k-1,k-1) for n in Z for k in (2,3,4)),
          'row completeness')
    check(calibration('two')==([8189,5774,4289],17827,425),'two-line count')
    check(calibration('joint')==([167,769,4289],5225,0),'joint count')
    print('The only surviving root has zero correction, hence scale one.')
    # Removing the second test: one positive tax at the first step,
    # price 7 for every result. A uniform distribution is legal at this cut.
    uniform=isolate([(24,times(7,E))])
    check(uniform[1]<R,'one-step control')
    print('one-step wrong-scale interval',uniform,'/',R)


if __name__=='__main__':
    main()
