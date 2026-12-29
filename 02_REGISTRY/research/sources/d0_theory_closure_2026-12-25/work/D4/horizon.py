"""D4. A smooth transition and an exterior lower bound from trapped spheres.
All intervals below are rational and rounded outwards. No floating tests.
"""
from fractions import Fraction as F
from math import isqrt

c = F(1, 8)
scale = 10**16


def bounds(q):
    x = q*scale
    return F(x//1, scale), -F((-x)//1, scale)


def cutoff(u):
    # z(u) = 1/(1+exp(1/(1-u)-1/u)).
    if u == 0:
        return F(1), F(1)
    if u > F(1, 2):
        lo, hi = cutoff(1-u)
        return 1-hi, 1-lo
    t = 1/u-1/(1-u)
    if t >= 40:
        # e > 8/3. Avoid huge exponents on very thin layers.
        assert F(8, 3)**40 > scale
        return 1-F(1, scale), F(1)
    z = term = F(1)
    for k in range(1, 110):
        term *= t/k
        z += term
    # successive tail ratios <= t/111 < 1/2
    assert t/111 < F(1, 2)
    upper = z+2*term*t/110
    return bounds(z/(1+z))[0], bounds(upper/(1+upper))[1]


def shell(n):
    # Monotone bounds on each interval for z^2+z^4; r^2 integrated exactly.
    values = [cutoff(F(m, n)) for m in range(n+1)]
    assert all(0 <= lo <= hi <= 1 for lo, hi in values)
    assert all(values[m][0] >= values[m+1][0] for m in range(n))
    return [(v*v+v**4, w*w+w**4) for v, w in values]


def mass(b, d, values):
    n = len(values)-1
    low = high = b**3*c*c/2
    radii = [(b+(d-b)*i/n)**3 for i in range(n+1)]
    for m in range(n):
        q = c*c*(radii[m+1]-radii[m])/4
        low += q*values[m+1][0]
        high += q*values[m][1]
    assert c*c*b**3/2 < low < high < c*c*d**3/2
    return low, high


def out(q, dec=8):
    return str(q.numerator//q.denominator) + "." + str(
        int((q-q.numerator//q.denominator)*10**dec)).zfill(dec)


def below_root(q):
    return F(isqrt((q*10**16)//1), 10**8)


def example(b, d, values):
    lo, hi = mass(b, d, values)
    z = 2*(c*b)**2-1
    assert z > 0 and 1-(c*d)**2 > 0
    m2 = z**3/(4*c*c)
    lower = below_root(m2)
    assert lower**2 <= m2 < (lower+F(1, 10**8))**2
    print('radii', b, d, 'A >=', 1-(c*d)**2)
    print('ADM in', out(lo), out(hi+F(1, 10**8)),
          'final Bondi >=', out(lower), 'fraction >=', out(below_root(m2/hi**2)))
    return lo, hi, m2


def main():
    values = shell(4096)
    lo, hi, m2 = example(F(20,3), F(7), values)
    assert m2 == 16*F(7,18)**3
    # One strictly trapped witness, the same local data as mass_trap.py.
    z, w = F(4,5), F(1,8)
    t = 2*z/(1-z*z)
    s, a = 2*w/(1+w*w), (1-w*w)/(1+w*w)
    assert -t*s+a == -F(73,585) and -t*s-a == -F(1207,585)
    assert s*s*(1-z*z)/(1+z*z)/(4*c*c)<m2
    # sin(chi+tau)<5/6, cos(chi+tau)>0.
    assert (s+a*z)**2 < (1+z*z)*F(5,6)**2 and a-s*z>0
    print('trap in the common core, strict null signs OK')
    for k in (4,8,12,20):
        dlt = F(1,2**k)
        b, d = (1-dlt)/c, (1-dlt/2)/c
        _, hi, sq = example(b,d,values)
        f2 = (2*(1-dlt)**2-1)**3/(1-dlt/2)**6
        assert sq/hi**2 >= f2 > (1-6*dlt)**2
        if k==12:
            assert f2>F(9989,10000)**2
    print('D4 horizon and mass checks OK')


if __name__ == '__main__':
    main()
