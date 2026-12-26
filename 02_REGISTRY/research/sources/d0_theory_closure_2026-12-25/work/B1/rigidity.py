"""Exact arithmetic for B1. Only standard Python is used."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import log, sqrt

pairs = list(combinations(range(4), 2))
axes = [(a,r,t) for a in (0,15) for r,t in pairs]


# (a,b) denotes a + b*p in Z[p] with p^2 = 1-p.
def mul(x,y):
    a,b = x
    c,d = y
    return a*c+b*d, a*d+b*c-b*d


def pp(n):
    a,b = 1,0
    for _ in range(n):
        a,b = b,a-b
    return a,b


def histories():
    for r,t in [(1,2),(2,1)]:
        # Complete up to k loops PLUS the exact mass of the pending class.
        x,y = 0,0
        for k in range(129):
            u,v = pp(t+r*k)
            x,y = x+u,y+v
            a,b = pp((k+1)*r)
            assert (x+a,y+b) == (1,0)
            assert mul(pp(r*k),pp(r)) == pp(r*(k+1))
    p = (sqrt(5)-1)/2
    beta = -log(p)
    print('two terminal labels: Z1=Z2=2, delta log(Z)/beta=0, delta B=1-beta=%.9f' % (1-beta))
    # p+p^4=2p^2 is exactly the critical-point equation for B.
    assert (pp(4)[0],pp(4)[1]+1) == tuple(2*y for y in pp(2))
    print("smooth point x=p^2: B'=0, A'=1-1/beta=%.9f" % (1-1/beta))
    # Hadamard: each row dot product measured in units of 1/2.
    def moment(rows):
        return Q(sum(sum(a*b for a,b in zip(x,y))**2
                     for x in rows for y in rows),4)
    assert moment([(1,1),(1,-1)]) == 2 and moment([(1,1)]*2) == 4
    # Overlaps of the first two archived birth rows after removing signs.
    # Contributions by AA, AB, BA, BB are p^(7/2), p^(7/2), 0, 0.
    # The signed products cancel. The two ordered pairs of rows contribute.
    assert pp(7) == (-8,13)
    print('Tr F^2 vs unsigned histories: 2 vs 4; birth-pair gap 8p^7=%.9f' % (8*p**7))


def moved(x,i,d):
    return x[:i]+(x[i]+d,)+x[i+1:]


def cube(A,B):
    # k is the upper triangle of the metric-raised variation on a t edge.
    words = [A,B,tuple(-a-b for a,b in zip(A,B))]
    target = {x:words[sum(i//2 for i in x)%3] for x in product(range(6),repeat=4)}
    zero = (0,)*12
    assert Counter(target.values()) == Counter({v:432 for v in words})
    out = defaultdict(lambda:[0]*12)
    hops,peak = 0,0
    for c,(_,r,t) in enumerate(axes):
        k = defaultdict(int)
        for x in sorted(target):
            if x[t]%2 == 0:
                k[moved(x,r,1)] = target[x][c]+k[moved(x,r,-1)]
        for x,v in k.items():
            if not v:
                continue
            assert all(0 <= j < 6 for j in x)
            hops += abs(v)
            peak = max(peak,abs(v))
            # Forward propagation, not application of the inverse recurrence.
            # A t-edge participates in the two t-ends for each r-direction.
            for u in (0,1):
                for s in (-1,1):
                    out[moved(moved(x,t,u),r,-s)][c] += s*v
    for x in set(out)|set(target):
        assert tuple(out[x]) == target.get(x,zero)
    print('block: sites=%d, each profile=432, signed unit changes=%d, max |k|=%d' %
          (len(target),hops,peak))
    # A nonlinear symmetric rule on the two sector sums fails even at flatness.
    def difference(w):
        return abs(sum(w[:6])-sum(w[6:]))
    assert sum(difference(w) for w in out.values()) == 432*sum(map(difference,words))
    assert sum(difference(w) for w in out.values()) > 0


def rank(rows):
    a = [list(map(Q,row)) for row in rows]
    n = 0
    for j in range(12):
        p = next((i for i in range(n,len(a)) if a[i][j]),None)
        if p is None:
            continue
        a[n],a[p] = a[p],a[n]
        a[n] = [x/a[n][j] for x in a[n]]
        for i in range(n+1,len(a)):
            a[i] = [x-a[i][j]*y for x,y in zip(a[i],a[n])]
        n += 1
    return n


def coefficient_tests():
    rows = []
    for a in (0,15):
        for j in (1,2,3):
            for i in (1,2,3):
                if i == j:
                    continue
                row = [0]*12
                row[axes.index((a,0,i))] = 1
                row[axes.index((a,min(i,j),max(i,j)))] = -1
                rows.append(row)
    assert rank(rows) == 10
    # At this stage there is one weight per sector. Since their sum is two
    # after common calibration, unequal matter slopes fix the difference.
    assert Q(3,2)*(Q(7,15)**2-Q(1,15)**2) == Q(8,25)
    rows.append([1]+[0]*5+[-1]+[0]*5)
    assert rank(rows) == 11
    rows.append([1]*12)
    assert rank(rows) == 12
    print('reduced ranks: Milne=10, unequal slopes=11, common unit=12')
    # Verify the normalized e00 source for both nontrivial centres exactly
    # as rational functions of the weight gap, at a rational test value.
    for d in (Q(0),Q(1,7),Q(1,4),Q(-1,3)):
        def E(scale2,delta):
            return Q(1,3)-scale2*Q(3,2)*((1+delta)*Q(1,225)+(1-delta)*Q(49,225))
        assert E(1,d) == Q(8,25)*d
        assert E(1/(1-Q(24,25)*d),d) == 0
    print('E00*t^2=8 delta/25; inverse solution scale^2=1/(1-24 delta/25)')


if __name__ == '__main__':
    histories()
    cube(tuple(range(1,13)),tuple(3*(-1)**i for i in range(12)))
    cube((1,)+(0,)*11,(0,)*6+(1,)+(0,)*5)
    coefficient_tests()
