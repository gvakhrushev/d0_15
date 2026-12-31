#!/usr/bin/env python3
"""Exact packet counts with two counters. No assumed path probabilities.
Use integer convolution and cross-check the small case on named vertices.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb
from check_carry import check
from check_joint import ZONES, P, P1, R, R1, cap
from check_scene_price import N, price

Z = range(3)
M = [[s if x != y else 0 for y, s in enumerate(ZONES)] for x in Z]


def mul(a,b):
    return [[sum(a[i][j]*b[j][k] for j in Z) for k in Z] for i in Z]


def power(n):
    result = [[int(i == j) for j in Z] for i in Z]
    for _ in range(n):
        result = mul(result, M)
    return result


def two_words(z,x,m,t,start):
    # The transfer entry counts both tagged words. Track the number
    # of marked positions; their orientations will be counted separately.
    matrix = [row[:] for row in t]
    check(matrix[z][x] >= 2, "distinct marks")
    matrix[z][x] -= 2
    a,b,c = matrix
    dp = [[int(start == j) for j in Z]]
    for _ in range(m):
        grow = [[0,0,0] for _ in range(len(dp)+1)]
        for k,(i,j,l) in enumerate(dp):
            grow[k][0] += a[0]*i + b[0]*j + c[0]*l
            grow[k][1] += a[1]*i + b[1]*j + c[1]*l
            grow[k][2] += a[2]*i + b[2]*j + c[2]*l
            grow[k+1][x] += dp[k][z]
        dp = grow
    return dp


def direct(start, u, v):
    # Two groups of two steps. The mark includes the initial zone.
    def visit(zone):
        for j in Z:
            if zone != j:
                for h in range(ZONES[j]):
                    for k in Z:
                        if j != k:
                            for w in range(ZONES[k]):
                                word = (zone,j,h,k,w)
                                yield k, (word==u)-(word==v)
    table = [list(visit(z)) for z in Z]
    return Counter((x,i+j) for z,i in table[start] for x,j in table[z])


def cases():
    t = power(2)
    check(sum(ZONES[i]*sum(M[i]) for i in Z)==718, "edges")
    for z, x, s in product(Z,repeat=3):
        m = 2
        poly = two_words(z,x,m,t,s)
        ways = Counter()
        for j,row in enumerate(poly):
            for y,count in enumerate(row):
                for i in range(j+1):
                    ways[y,2*i-j]+=comb(j,i)*count
        j = next(k for k in Z if k!=z and k!=x)
        u = (z,j,0,x,0)
        v = (z,j,1,x,0)
        check(ways==direct(s,u,v),"named enumeration")
    print("all 27 start/marked origin/end triples matched independent enumeration at d=m=2")


def tails(L,m):
    # Number of sign strings for a fixed set of j tagged positions.
    cut = (2*m+L-1)//L
    t = []
    for j in range(m+1):
        if j < cut:
            t.append(0)
        else:
            upper = (j-cut)//2
            t.append(2*sum(comb(j,a) for a in range(upper+1)))
    return t


def test():
    check(F('21.83') < R < R1 < F('21.84'), "cubic")
    count = 0
    for L in range(1,6):
        m = L*L << L
        tail = tails(L,m)
        d = 2
        n = m*d
        t = power(d)
        lower = F(2183,100)**n
        upper = F(2184,100)**n
        # Exact rational root bracket sharpened to avoid exponential drift.
        if n>32:
            lower = F('21.83')
            while (lower+F(1,10000))**3-359*(lower+F(1,10000))<2574:
                lower+=F(1,10000)
            check(lower < R < R1 < lower+F(1,10000),"refined bracket")
            lower,upper = lower**n, (lower+F(1,10000))**n
        short = []
        for z,x,s in (product(Z,repeat=3) if L<5 else [(0,0,0)]):
            poly = two_words(z,x,m,t,s)
            total = sum(sum(row)<<j for j,row in enumerate(poly))
            rare = sum(sum(row)*tail[j] for j,row in enumerate(poly))
            second = sum(j*sum(row)*(1<<j) for j,row in enumerate(poly))
            check(total==N[n][s],"all packets")
            check(second<=m*total and 4*m*m*rare<=L*L*second,"unweighted second moment")
            if L==1 or x!=z and L<=3 or s!=z and L==2:
                check(not rare,"incompatible short marks")
            if z==x==s and L>=2:
                check(rare>=2,"both constant signs")
            check(total<=2*lower and rare*(1<<L)<=2*lower,"mass")
            H=price(s,n)+6
            check(cap(H)>=4*upper and H>=L, "full budget")
            check(rare<=cap(H-L) and total+rare*(cap(L)-1)<=cap(H),"shared table")
            check(cap(H-L-1)*cap(L+1)<=cap(H), "tree product")
            count+=1
            short.append(rare)
        print(f"L={L} m={m} N={n} H_a={price(0,n)+6} max short bits among {len(short)} cases={max(short).bit_length()}")
    print(count,"packet tests")


def falsify():
    # Compare two fixed named returns. Neither the weights nor their
    # equality are programmed into the classifier.
    b = F(1,24*22)
    c = F(1,24*20)
    check(b != c and c-b==F(1,5280), "uniform outgoing alternative")
    pi = F(ZONES[0]*24,718)
    delta=pi*(c-b)
    L=18//delta+1
    check(18 < L*delta and (L-1)*delta<=18,"theoretical exclusion")
    # Extremal distributions with a common overlap of 1/4.
    for a,b,c in product(range(-3,4),repeat=3):
        span=max(a,b,c)-min(a,b,c)
        out=[j+3*k for j in (a,b,c) for k in (a,b,c)]
        for i in range(0,9,3):
            check(max(out[i:i+3])-min(out[i:i+3])<=3*span,"oscillation")
    check((P-1)*P<1<(P1-1)*P1,"tag price root")
    print("uniform outgoing refuted: joint gap",delta,"first L excluded by 18/L bound",L)


if __name__=="__main__":
    cases()
    test()
    falsify()
