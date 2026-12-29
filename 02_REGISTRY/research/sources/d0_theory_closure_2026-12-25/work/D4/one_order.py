"""D4. One retained relative order, finite threshold counts and the exterior mass.
Standard library only.  All reported bounds are rounded outwards.
"""
from fractions import Fraction as F
from functools import lru_cache
from math import comb, factorial, isqrt
from itertools import product

R = 8
K = 12
S = F(R, 2**(K+1))
B = R-2*S
D = R-S


def qmul(a, b):
    # signed 1,i,j,k represented by +/- 1,2,3,4
    table = ((1, 2, 3, 4), (2, -1, 4, -3),
             (3, -4, -1, 2), (4, 3, -2, -1))
    return table[abs(a)-1][abs(b)-1]*(1 if a*b > 0 else -1)


def retained_order():
    for a, b, sa, sb, sign, name in product(
            (2, 3, 4), (2, 3, 4), (-1, 1), (-1, 1), (-1, 1), range(1, 5)):
        if a == b:
            continue
        i, j, old = sa*a, sb*b, sign*name
        w0, w1 = (i, -i, j, -j), (i, j, -i, -j)
        assert sorted(w0) == sorted(w1)
        for bit, w in enumerate((w0, w1)):
            y = old
            for step in w:
                y = qmul(y, step)
            assert y == (1-2*bit)*old
    print('Q8: two orders of the same letters, all axes, signs and start names')


def number(Q):
    return 1 << (Q*(Q-1)//2)


def later(t, Q):
    """Count assignments with X_Q > t by signed carries from the last digit."""
    L = (t*2**Q)//1+1
    if L <= 0:
        return number(Q)
    if L >= 2**Q:
        return 0
    ways = {0: 1}
    for q in range(Q, 1, -1):
        bit = L & 1
        L //= 2
        nxt = {}
        for carry, count in ways.items():
            for a in range(q):
                j = (carry+a-bit)//2
                nxt[j] = nxt.get(j, 0)+count*comb(q-1, a)
        ways = nxt
    assert sum(ways.values()) == number(Q)
    return sum(w for c, w in ways.items() if c >= L)


def nearest(x):
    return (x+F(1, 2))//1


def initial(t, n, bit, a):
    M = n**6
    Q = 2
    while (Q+1)*64*M > 2**Q:
        Q += 1
    # fraction accepted on one address, one or two independent triangular blocks
    numerator = later(t, Q)
    val = F(numerator, number(Q))**(1 if a == 0 else 2)
    return Q, nearest(bit*M*val/2)


@lru_cache(None)
def moment(j):
    if not j:
        return F(1)
    return sum(F(comb(j, a), j-a+1)*moment(a) for a in range(j))/(2**j-1)


@lru_cache(None)
def hval(j, t):
    """Positive part moment divided by j!, exact for dyadic t."""
    if t <= 0:
        return F(0)
    if t >= 1:
        return sum(comb(j, a)*(-1)**a*t**(j-a)*moment(a)
                   for a in range(j+1))/factorial(j)
    assert t.denominator & (t.denominator-1) == 0
    return (hval(j+1, 2*t)-hval(j+1, 2*t-1))/2**j


def deriv(j, t):
    """Derivative of the cumulative distribution."""
    if j == 0:
        return hval(0, t)
    if t <= 0 or t >= 1:
        return F(0)
    return 2**j*(deriv(j-1, 2*t)-deriv(j-1, 2*t-1))


def check_initial():
    for Q in range(2, 7):
        hist = [0]*2**Q
        weights = [2**(Q-q) for q in range(2, Q+1) for _ in range(q-1)]
        for bits in product((0, 1), repeat=len(weights)):
            hist[sum(i*b for i, b in zip(weights, bits))] += 1
        for r in range(-1, 2**Q+1):
            assert later(F(r, 2**Q), Q) == sum(hist[r+1:])
    assert moment(1) == F(1, 2) and moment(2) == F(5, 18)
    for r in range(33):
        t = F(r, 32)
        assert hval(0, t)+hval(0, 1-t) == 1
        if 0 < r < 32:
            assert deriv(1, t) > 0
    for n in (16, 64, 256, 1024):
        M = n**6
        for t in (F(-1), F(0), F(1, 8), F(3, 8), F(1, 2),
                  F(5, 8), F(7, 8), F(1), F(2)):
            for a, p in ((0, 1), (15, 2)):
                Q, y = initial(t, n, 1, a)
                assert abs(F(y, M)-F(1, 2)*(1-hval(0, t))**p) <= F(9, 16*M)
                # empty order can be checked without changing the list of tests
                assert initial(t, n, 0, a)[1] == 0
                if t == F(1, 2):
                    assert y == M//2**(p+1)
        print('n', n, 'Q', Q, 'bits/block', Q*(Q-1)//2, 'errors <= 9/(16 M)')


def mult(a, b):
    c = [F(0)]*(len(a)+len(b)-1)
    for i, y in enumerate(a):
        for j, z in enumerate(b):
            c[i+j] += y*z
    return c


def exact_integral(p, radius):
    return sum(p[j]*2*radius**(j+1)/(j+1) for j in range(0, len(p), 2))


def mass(m=10, cells=256):
    a = F(1, 2*cells)
    eps = F(2**(m*(m+1)//2), factorial(m))*a**m
    assert eps < F(1, 100)
    total = F(0)
    for i in range(cells):
        t = (2*i+1)*a
        p = [-deriv(j, t)/factorial(j) for j in range(m)]
        p[0] += 1
        r = [B+S*t, S]
        r2, p2 = mult(r, r), mult(p, p)
        total += exact_integral(mult(r2, p2), a)
        total += exact_integral(mult(r2, mult(p2, p2)), a)
    center = B**3/(2*R**2)+F(3, 4)*S*total/R**2
    # |z|<=1+eps, so |(z^2+z^4)'|<=7, r^2/R^2<=1
    error = F(21, 4)*S*eps
    return center-error, center+error


def direct_mass(Q):
    """An independent finite address count, without any derivatives or quadrature."""
    L = 2**Q
    hist = [1]
    for q in range(2, Q+1):
        w = L >> q
        nxt = [0]*(len(hist)+(q-1)*w)
        for k in range(q):
            for i, a in enumerate(hist):
                nxt[i+w*k] += a*comb(q-1, k)
        hist = nxt
    assert sum(hist) == number(Q)
    count = number(Q)
    m = F(0)
    for i, a in enumerate(hist):
        after = count-a
        # u/H < (B+S*i/L)/R.  The right endpoint is on this grid.
        H = 2**(K+1)*L
        good = H-2*L+i
        assert F(good,H) == (B+S*F(i,L))/R
        for j in (2, 4):
            m += F((count**j-after**j)*good**3, number(Q)**j*H**3)
        count = after
    assert count == 0
    return R*m/4, 3*S*(Q+1)/(2*L)


def decimal(q, up=False, digits=18):
    n = 10**digits
    x = -((-q*n)//1) if up else (q*n)//1
    return f'{x//n}.{x%n:0{digits}d}'


def rootfloor(q, digits=15):
    return F(isqrt((q*10**(2*digits))//1), 10**digits)


def sqrt_round(q):
    n = isqrt(q//1)
    return n+int(4*q >= (2*n+1)**2)


def check_mass():
    low, high = mass()
    assert B**3/(2*R**2) < low < high < D**3/(2*R**2)
    assert high-low < F(1, 10**19)
    # Small independent mirror of the full threshold count.
    for q in (9, 12, 16):
        val, width = direct_mass(q)
        assert val < low < high < val+width
        print('address count Q', q, decimal(val, digits=10), 'error <=',
              decimal(width, True, 10))
    print('ADM', decimal(low), decimal(high, True))
    for n in (16, 64, 256, 1024):
        M = n**6
        # Exterior sphere r=16, angular and radial frame compared there.
        x, z = [sqrt_round(16*M*M/(16-2*m)) for m in (low, high)]
        assert x == z
        seen = 8*(1-F(M*M, x*x))
        assert max(abs(seen-low), abs(seen-high)) <= F(8, M)
        print('r=16, n', n, 'integer radial reading', x,
              'mass', decimal(seen, digits=14))
    a = F(R**2, 4)*(2*(B/R)**2-1)**3
    bound, ratio = rootfloor(a), rootfloor(a/high**2)
    assert ratio > F(9991, 10000)
    print('final Bondi >=', decimal(bound, digits=15),
          'retained fraction >=', decimal(ratio, digits=15))


if __name__ == '__main__':
    retained_order()
    check_initial()
    check_mass()
    print('D4 one order and two meters OK')
