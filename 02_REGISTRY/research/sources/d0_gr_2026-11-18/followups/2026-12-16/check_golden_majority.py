"""Exact hostile controls for KX. Q(p) is represented by integer pairs a+b*p."""
from fractions import Fraction as F
from itertools import product
from math import isqrt


def check(test, label):
    if not test:
        raise ArithmeticError(label)


def power(n):
    a, b = 1, 0
    for _ in range(n):
        a, b = b, a-b
    return a, b


def sign(a, b):
    x = 2*a-b
    if x*b >= 0:
        return (x+b > 0) - (x+b < 0)
    return (1 if x > 0 else -1) * (1 if x*x > 5*b*b else -1)


def sizes(n):
    a, b = 1, 0
    for _ in range(n):
        a, b = a+b, a
    return a, b


def grid(n):
    a, b = sizes(n)
    m = a+b
    u, v = power(n)
    x, y = power(n+1)
    check((a*u+b*x, a*v+b*y) == (1, 0), "KX3 normalization")
    check(sign(m*x, m*y-1) >= 0 and sign(1-m*x, -m*y) >= 0, "KX3 bounds")
    d, other = 1, 1
    while d+other <= m//256:
        d, other = d+other, d
    check(d*1024 > m, "KX4 denominator")
    check(sign(8189*d-3*m*m*u, -3*m*m*v) > 0, "KX4 overshoot")
    # Check every circular gap by finding a point clockwise within 3/d.
    for i in range(d):
        found = False
        for j in range(d):
            if i == j:
                continue
            h = j-i
            # Integer division via an exact square root and correction for h<0.
            floor = (isqrt(5*h*h)-h)//2 if h > 0 else -((isqrt(5*h*h)+h)//2)-1
            if sign(-floor, h) > 0 and sign(3+floor*d, -d*h) > 0:
                found = True
                break
        check(found, "KX4 circular gap")
    # Four questions at either type, plus the opposite contrasts of the two types.
    for da, db in ((0, 0), (1, 0), (0, 1)):
        aa, bb = a-da, b-db
        g, h = da*u+db*x, da*v+db*y
        for f in ([F(0), F(1), F(2, 5), F(3, 5)] if da+db else [F(0)]):
            for orient in ([0] if da+db else [-1, 1]):
                # Use a separate interior starting point for the finite control.
                start = bb//2 if not orient else bb*(4-orient)//8
                best = None
                for l in range(start, start+d):
                    left, right = 0, aa
                    while left < right:
                        k = (left+right)//2
                        if sign(f*g+k*u+l*x-F(1, 2)-F(2, m*m), f*h+k*v+l*y) < 0:
                            left = k+1
                        else:
                            right = k
                    k = left
                    s, t = f*g+k*u+l*x-F(1, 2), f*h+k*v+l*y
                    if sign(s-F(1, m*m), t) < 0 or sign(s-F(8192, m*m), t) > 0:
                        continue
                    check(aa <= 4*k <= 3*aa and bb <= 4*l <= 3*bb, "KX5 fractions")
                    if orient:
                        check(orient*(F(k, aa)-F(l, bb)) >= F(1, 16), "KX5 contrast")
                    best = k, l
                    break
                check(best is not None, "no valid fill")


def shifts(a, b, k, l):
    ends = sorted({F(i, n) for n in (a, b) for i in range(n+1)})
    for size, count in ((a, k), (b, l)):
        diff = [F(0)]*(size+1)
        for x, y in zip(ends, ends[1:]):
            i = int(size*x)
            diff[i] += y-x
            if i+count <= size:
                diff[i+count] -= y-x
            else:
                diff[0] += y-x
                diff[i+count-size] -= y-x
        value = F(0)
        for add in diff[:-1]:
            value += add
            check(value == F(count, size), "cyclic mean")


def votes():
    for m in (4, 6, 8):
        # All strict majorities survive despite loss of two atoms.
        for bits in product((0, 1), repeat=m):
            check(2*sum(bits) <= m or 2*sum(bits[2:]) >= m-2, "KX2 ties")
        check((F(1, 2)-F(1, m))*F(2, m) <= F(1, m), "TV estimate")
    # KX6. Every subset has four counts. Transfer 1/(1000 M^2) inside one address.
    a, b = sizes(4)
    m = a+b
    def majority(i, j, k, l, exp=6):
        # At either weight p^n the mass is j*p^n + (i-j)*(p^(n+2)+p^(n+exp)).
        def term(n, c, d, axis):
            return d*power(n)[axis]+(c-d)*(power(n+2)[axis]+power(n+exp)[axis])
        return tuple(term(4, i, j, h)+term(5, k, l, h)-F(1-h, 2) for h in (0, 1))
    step = F(1, 1000*m*m)
    for i, j, k, l in product(range(a+1), range(a+1), range(b+1), range(b+1)):
        s, t = majority(i, j, k, l)
        check(sign(s-step, t)*sign(s+step, t) == 1, "KX6 interval")
    check(any(sign(*majority(a, j, b, l, 6)) > 0 and sign(*majority(a, j, b, l, 8)) < 0
              for j in range(a+1) for l in range(b+1)), "support need not determine the vote")


def effects():
    for u, x, y in product((F(1, 5), F(1, 8)), (F(0), F(1, 9)), (F(0), F(1, 7))):
        ref = F(2, 5)
        err = abs(u*ref-x)+abs(u*(1-ref)-y)
        actual = x/(x+y) if x+y else F(0)
        check(u*abs(actual-ref) <= err, "KX8 conditional estimate")
        check(u*int(y == 0) <= 2*err, "rank loss")
    z, c, d = F(1, 2**20), F(2, 5), F(1, 20)
    check((1-z*(c+d))*(1-z*(c-d)) < (1-z*c)**2, "mixture hides spectrum")
    # KX9. In a C eigenbasis sqrt(T) = [[s,b],[b,t]]. Include loss of rank.
    for s, b, t in ((2, 1, 1), (1, 0, 0), (3, -1, 2)):
        for c, other in ((F(1, 7), F(3, 5)), (F(1), F(0))):
            if t == 0:
                other = F(0)
            mu, ref = F(4, 9), F(2, 5)
            for a, x, y in ((s, c, other), (t, other, c)):
                n = a*a*x + b*b*y
                h = n-mu*ref
                g = a*a+b*b-n-mu*(1-ref)
                check(mu*(x-ref) == (1-x)*h-x*g-b*b*(y-x), "KX9")


if __name__ == "__main__":
    votes()
    effects()
    for level in (17, 18, 21, 24):
        grid(level)
    for level in (5, 10, 17):
        a, b = sizes(level)
        shifts(a, b, a//2, b//3)
        shifts(a-1, b, a//3, b//2)
        shifts(a, b-1, a//2, b//2)
    print("KX exact controls: Fibonacci grid, cyclic averaging, votes, ranks, matrix identity")
