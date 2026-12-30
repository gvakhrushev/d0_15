#!/usr/bin/env python3
"""Independent double-order channel. Exact arithmetic through all startup cases."""
from itertools import product
from check_carry import check
from check_scene_price import B, N, price, fib, cap

S = range(3)
CELLS = list(product(S,repeat=2))
RATIO = {1: [18]*3, 2: [410]*3, 3: [9600,9600,9150]}


def mass(x,n):
    return N[n][x[0]] * N[n][x[1]]


def fee(x,n):
    return max(0, B(mass(x,n))-2)


def bases():
    count = 0
    for i,j,u,v in product(range(4,7),range(4,7),S,S):
        check(93*N[i][u]*N[j][v] <= 100*N[i+j][u], "long pair base")
        count += 1
    for i,row in RATIO.items():
        check(max(row) <= min(N[i]), "suffix")
        for j,s,u in product(range(4,7),S,S):
            check(row[s]*N[j][u] <= N[i+j][s], "short prefix")
            count += 1
        for s,t in CELLS:
            top = (12,25,37 if s==t==2 else 38)[i-1]
            check(fee((s,t),i) <= top,"integer threshold")
            for r in (14,15):
                check(fib(r+top) <= row[s]*row[t]*fib(r),"Fibonacci shift")
                count += 1
    check(93**2 * 50 > 43 * 100**2, "product margin")
    print("pair recurrence/shift bases:", count)


def splits():
    through = 148
    f = {x:[fee(x,i) for i in range(2*through+1)] for x in CELLS}
    used, cases = set(),0
    for x in CELLS:
        for i in range(1,2*through+1):
            h = f[x][i]
            used.add(h-price(x[0],i)-price(x[1],i))
            check(cap(h+1)<mass(x,i)<=cap(h+2), "shared raw budget")
            even = h-h%2
            check(cap(even+1)<mass(x,i)<=cap(even+3),"synchronous paired budget")
        for y in CELLS:
            for i in range(1,through+1):
                for j in range(1,through+1):
                    l, r, u = f[x][i], f[y][j], f[x][i+j]
                    check(l+r<=u and l//2+r//2<=u//2, "two grants at a break")
                    cases += 1
    check(used == {0,1,2}, "precision of startup assignment")
    print("all zone pairs and splits through",through,"per part:",cases)
    print("shared minus separate, each account prepares two:", sorted(used))


def handover():
    cases = 0
    for start,x,y in product(S,S,S):
        # One honest stream before the break. All combinations afterwards.
        if start == x or start == y:
            continue
        d=5
        z=[(start,start),(x,x),(y,y) if y!=x else (start,start),
           (start,start) if y!=x else (x,x),(x,x) if y!=x else (start,start),
           (y,y)]
        check(all(all(a!=b for a,b in zip(l,r)) for l,r in zip(z,z[1:])), "past edges")
        for bit in (0,1):
            paid=[fee(z[0],i)+bit*i for i in range(d+1)]
            for e in range(1,d+1):
                check(all(paid[t]+fee(z[t],e-t)<=paid[e] for t in range(e)), "live history")
            for i in range(17):
                charge = max(paid[t]+fee(z[t],d-t+i) for t in range(d+1))
                if bit==0:
                    check(charge==fee(z[0],d+i),"gross fresh continuation")
                for j in range(1,13):
                    later=max(paid[t]+fee(z[t],d-t+i+j) for t in range(d+1))
                    for u in (CELLS if i else [z[-1]]):
                        check(charge+fee(u,j)<=later,"post-break different starts")
                        cases+=1
    print("history retests including independent new starts:",cases)


if __name__ == "__main__":
    bases()
    splits()
    handover()
