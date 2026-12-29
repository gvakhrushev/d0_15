"""D4. Проверка самосогласованных масс и разных внутренних энергий."""
from fractions import Fraction as F
from math import isqrt
from itertools import product

from one_order import mass, B, D, S, R


def bounds(x, digits=66):
    n = 10**digits
    k = isqrt(x*n*n // 1)
    assert k*k <= x*n*n < (k+1)*(k+1)
    return F(k, n), F(k+1, n)


def interval(x, y, digits=12):
    assert 0 < x <= y
    n = 10**digits
    i = x*n // 1
    j = -(-y*n // 1)
    return ' '.join('{}.{:0{prec}d}'.format(v//n, v%n, prec=digits) for v in (i, j))


def pi_range():
    # 16 arctan(1/5) - 4 arctan(1/239), alternating partial sums.
    def atan(q, n):
        return sum(F((-1)**i, (2*i+1)*q**(2*i+1)) for i in range(n))
    return 16*atan(5, 28)-4*atan(239, 29), 16*atan(5, 29)-4*atan(239, 28)


def proper_energy(M0, M1):
    # Integral of the exact core and of the largest possible filled ball.
    x, z = B/R, D/R
    p0, p1 = pi_range()
    y1 = bounds(1-x*x)[1]
    y0 = bounds(1-z*z)[0]
    lo = 6*(p0/2-y1/x-x*y1)/M1
    hi = 6*(p1/2-y0-z*y0)/M0
    assert F(229, 100) < lo < hi < F(232, 100)
    print('compact proper energy / rest mass', interval(lo, hi))
    print('compact focusing / dust focusing', interval(4*lo, 4*hi))
    for n in (2, 256, 2**24):
        # lambda=n, 2m(r)/r <= 1/n
        upper = bounds(F(n, n-1))[1]
        print('wide, n', n, 'proper energy / rest mass', interval(1, upper))
    # A single strictly interior sphere with the stated area bound.
    # tau, chi are chosen via tangent and half-angle tangent.
    u, v = F(2211, 100000), F(95674, 100000)
    sin_c, cos_c = 2*v/(1+v*v), (1-v*v)/(1+v*v)
    sin_t, cos_t = 2*u/(1+u*u), (1-u*u)/(1+u*u)
    assert cos_c > u*sin_c and (sin_c+u*cos_c)**2 < x*x*(1+u*u)
    assert sin_t*sin_c > cos_t*cos_c
    ratio2 = F(R, 2)**2*cos_t*sin_c**2/M1**2
    print('strictly trapped, area radius / (2m) >=', interval(*bounds(ratio2)))
    assert ratio2 > F(9991, 10000)**2


def cutoffs():
    assert S == F(1, 1024)
    gap = S/64
    assert gap == F(1, 2**16)
    d1, d2 = 2/gap, 8/gap**2
    assert 8*(d2+4*d1)+2*d1 < 2**40
    assert F(3, 8)*(F(1, R)*F(1, 2))**2 > F(1, 2**10)
    for L, N in ((8, 2**44), (30, 2)):
        a = F(1, N)
        scale0 = F(1, 2**L)
        grad = 208*scale0
        assert 8*scale0*a**2 < a/4
        assert 2**40 * grad*scale0*a < F(1, 2**11)
        print('L', L, 'N >=', N, 'separation OK, perturbation / q < 1/2')


def eight(M0, M1):
    # Positions at centers of octants of unit cube. All row sums coincide.
    vertices = list(product((1, 3), repeat=3))
    for v in vertices:
        ds = sorted(sum((x-y)**2 for x, y in zip(v, w))//4 for w in vertices if w != v)
        assert ds == [1, 1, 1, 2, 2, 2, 3]
    r2, s2 = bounds(F(1, 2))
    r3, s3 = bounds(F(1, 3))
    lo, hi = 3+3*r2+r3, 3+3*s2+s3
    m0, m1 = M0/2**33, M1/2**33

    def solve(m, c, side):
        ans = 2*m/(1+bounds(1+4*c*m)[1-side])
        assert (ans*(1+c*ans)-m)*(-1 if side == 0 else 1) >= 0
        return ans

    u, v = solve(m0, hi, 0), solve(m1, lo, 1)
    assert 0 < u < v < m0
    assert m0 < v*(1+hi*v) and u*(1+lo*u) < m1
    print('8 centers ADM * 2^30', interval(8*u*2**30, 8*v*2**30, 16))
    print('8 centers binding * 2^60', interval(8*lo*u*u*2**60, 8*hi*v*v*2**60, 15))
    assert 0 < 8*(m0-v) < 8*(m1-u)
    assert m0-v <= hi*v*v and m1-u >= lo*u*u
    # q_i=(1+2*c*alpha)^(-1) from the symmetric derivative system.
    print('8 centers response to a change in rest mass',
          interval(1/(1+2*hi*v), 1/(1+2*lo*u), 17))
    assert (1+lo*m0)*m0 > m1  # same bare and assigned masses fail the constraint


if __name__ == '__main__':
    lower, upper = mass()
    proper_energy(lower, upper)
    cutoffs()
    eight(lower, upper)
    print('D4 cloud OK')
