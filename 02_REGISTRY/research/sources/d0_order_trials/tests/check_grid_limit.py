#!/usr/bin/env python3
"""Sharp size of a layer with two surviving unilateral rivals."""
from itertools import product
from collections import Counter
from check_carry import check
from check_scene_price import cap,N

X,Y = N[13][1:]
T = N[14][0]
ALL = set(product(range(24), repeat=2))
BB = sorted((i,j) for i,j in ALL if max(i,j) < 11)
WEIGHTS = [X]*11+[Y]*13
COST = cap(180)


def score(G):
    u = Counter(x for x,y in G)
    v = Counter(y for x,y in G)
    live = {(x,y) for x,y in G if u[x] > 1 and v[y] > 1}
    w = sum(WEIGHTS[x]*WEIGHTS[y] for x,y in live)
    return len(live), w


def guaranteed(h):
    # Bound only for 69..87 missing cells.
    check(69 <= h <= 87, "range")
    bound = T*T-h*X*X-3*X*(13*Y-12*X)
    check(13*Y>12*X>0 and T==11*X+13*Y, "weights")
    for r,c in product(range(4),repeat=2):
        a = (24-r)*(24-c)
        l = 576-h-r-c
        if l>a:
            continue
        check(r+c<=3, "no four marked lines")
        U = (T-r*X)*(T-c*X) - (a-l)*X*X
        check(U >= bound,"worst weighted loss")
    # Three B rows have a single survivor. All other missing cells
    # in the unmarked rectangle may be among its B×B cells.
    rows = {(i,j) for i,j in ALL if i<3 and j!=23}
    rest = [(i,j) for i,j in BB if i>=3]
    G = ALL-rows-set(rest[:h-69])
    check(len(G) == 576-h and score(G) == (576-h-3,bound),"sharp constructed layer")
    return bound


def main():
    for h in range(69,88):
        u = guaranteed(h)
        check(u > COST,"one reader can be forced")
        if h in (73,87):
            print("size",576-h,"sharp live mass",u,"margin",u-COST)
    # Exactly 488 cells: discard 88 heavy pairs at each of 89 addresses.
    G = ALL-set(BB[:88])
    count,U = score(G)
    check(len(G)==count==488 and U <= COST,"capacity counterexample")
    check(89*488+1==43433 and 91*488<44760<=92*488,"catalog threshold")
    check(1000*(guaranteed(73)-COST)>30*guaranteed(73),"at least three per cent hard")
    print("488-cell layer",U,"spare slots",COST-U)
    print("89-address threshold: 43433. At 44760 labels: 91 versus 92 addresses.")
    print("tightness concerns only the 180-tick leaf count including both rivals")


if __name__=="__main__":
    main()
