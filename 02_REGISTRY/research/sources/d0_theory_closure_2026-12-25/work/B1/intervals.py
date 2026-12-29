"""Paid return intervals for INTERVAL_RU.md. Pure integer and rational checks."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import gcd


def divisors(n):
    return [k for k in range(1,n+1) if n%k == 0]


def other_period(l,d):
    k = 2
    while l%2 == 0:
        l //= 2
        k *= 2
    while d%2 == 0:
        d //= 2
    return k*d


def coeffs(f):
    l = len(f)-1
    tail = 0
    B = [0]*(2*l+1)
    for j in range(l-1,0,-1):
        B[j] = (l-1-j)*(f[j]+f[l])-2*tail
        tail += f[j]
    return B


def cancel(l):
    assert l >= 5
    v = [int(l%3 == 0)-int(j%3 == 0) if 1 <= j <= 2*l//3 else 0
         for j in range(l+1)]
    f = [0,1,3]
    for j in range(2,l):
        d = v[j-1]-2*v[j]+v[j+1]
        f.append(2*f[-1]-f[-2]+F((l-2)*d,24*(l-j)))
    assert f[3] == 5-F(1,24)
    assert all(F(3,2) <= f[j]-f[j-1] <= F(5,2) for j in range(2,l+1))
    assert all(0 < f[j] <= 3*j for j in range(1,l+1))
    B = coeffs(f)
    assert all(B[j] == F((l-2)*v[j],24) for j in range(1,l+1))
    assert all(B[d] == B[other_period(l,d)] for d in divisors(l))
    return f


def literal(l, g, lens):
    """Complete half. B is either a visited word or contributes a single l.
    The complement is counted separately at every paid length (including AA/BB).
    """
    words = list(product(range(len(g)), repeat=l))
    def length(a):
        return sum(lens[i] for i in a)
    count = Counter(map(length,words))
    hist = Counter()
    periods = Counter()
    for a in words:
        x = a
        hits = {}
        c = length(a)
        for m in range(1,2*l+1):
            x = (g[x[-1]],)+x[:-1]
            assert length(x) == c
            if m < l:
                hits.setdefault(x,[0]).append(m)
            if x == a:
                periods[m] += 1
                break
        assert x == a
        # Continue to the end even when a previous contact has already occurred.
        for j in range(m+1,l):
            x = (g[x[-1]],)+x[:-1]
            hits.setdefault(x,[0]).append(j)
        for k,num in count.items():
            hist[l,4+k+c] += num
        for times in hits.values():
            hist[l,4+2*c] -= 1
            for i,j in zip(times,times[1:]+[l]):
                hist[j-i,4+2*c] += 1
    N = len(words)
    assert sum(periods.values()) == N
    assert sum(hist.values()) == N*N+(l-1)*N
    assert sum(m*v for (m,_),v in hist.items()) == l*N*N
    assert min(hist.values()) >= 0
    return hist, periods


def predicted(l, g):
    n = len(g)
    K = sum(i == a for i,a in enumerate(g))
    assert all(g[g[i]] == i for i in range(n))
    N = n**l
    C = Counter()
    for r in divisors(2*l):
        d = gcd(r,l)
        Z = (K if (r//d)%2 else n)**d
        C[r] = Z-sum(C[t] for t in divisors(r) if t < r)
    hist = {}
    for m in range(1,l):
        hist[m] = 2*(N-sum(C[r] for r in range(1,m)))+(l-1-m)*C[m]
    hist[l] = N*N-(l-1)*N+sum((l-1-r)*C[r] for r in range(1,l-1))
    return hist, C


def price(hist, f, mode):
    return sum(num*f[m]*(D if mode == 'work' else 1)
               for (m,D),num in hist.items())


def check(l):
    a, b = (0,1,2,3), (0,2,1,3)
    old, new = [], []
    for target,g in ((old,a),(new,b)):
        hist, periods = literal(l,g,(2,3,3,4))
        counts, pred = predicted(l,g)
        assert all(periods[j] == pred[j] for j in range(1,2*l+1))
        assert counts == {m: sum(v for (t,_),v in hist.items() if t == m) for m in counts}
        target.extend((hist,periods))
    h, s = old
    k, t = new
    delta = {r:t[r]-s[r] for r in range(1,2*l+1)}
    for r in divisors(2*l):
        if l%r:
            assert delta[r] == -sum(delta[d] for d in divisors(l) if other_period(l,d) == r)
    D = 4+6*l
    R = 2*(l-2)
    zero = cancel(l)
    for f,expected in ((list(range(l+1)),0),([int(i > 1) for i in range(l+1)],R),
                       (zero,0),([i*i for i in range(l+1)],None),
                       ([1+2*(i-1)-F(max(i-2,0),24) for i in range(l+1)],F(R,24))):
        B = coeffs(f)
        summation = sum((B[d]-B[other_period(l,d)])*delta[d] for d in divisors(l))
        assert summation == price(k,f,'count')-price(h,f,'count')
        assert D*summation == price(k,f,'work')-price(h,f,'work')
        if expected is None:
            assert summation < 0
        else:
            assert summation == expected
        if f is zero:
            assert all(sum((k[m,e]-h[m,e])*f[m] for m in range(1,l+1)) == 0
                       for e in {e for _,e in h.keys()|k.keys()})
    print(f'l={l}, all {16**l} pairs by length, K 4 -> 2, fresh +{R}; '
          f'weighted changes: affine=0, increasing null=0, '
          f'concave={F(R*D,24)}, convex<0')


def hostile():
    # Equal number of fixed letters, different number of period-two lists.
    l = 5
    def count(g):
        def step(x):
            return (g[x[-1]],)+x[:-1]
        return sum(step(step(a)) == a for a in product(range(4),repeat=l))
    assert count((1,0,3,2)) == 4
    assert count((1,2,3,0)) == 0


if __name__ == '__main__':
    hostile()
    for l in range(5,8):
        check(l)
    for l in range(5,257):
        cancel(l)
        B = coeffs([i*i for i in range(l+1)])
        assert all(B[d] >= B[other_period(l,d)] for d in divisors(l))
        assert B[1] > B[other_period(l,1)]
    print('l=5..256: rational cancellation and positive increment bounds; '
          'equal K without involution fails the period-two comparison')
