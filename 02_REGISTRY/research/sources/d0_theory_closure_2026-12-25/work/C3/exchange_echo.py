"""Finite checks for (3366)-(3444). No simulation of a vacuum evolution."""

from cmath import exp, pi
from fractions import Fraction as Q
from math import isqrt


def powers():
    for n in (2, 3, 5, 8, 21):
        h, delta = Q(1, n**2), Q(1, n)
        ell, rho = h**3, delta*h
        for N in (1, n, n*n):
            D = N*h
            assert ell*N**3/D**2 == D
            assert ell**2*N**3/(rho*D**2)*(N/delta) == D**2
            assert ell**2*rho**2*N**6/(rho*D**2)/rho == D**4
            assert ell*rho**2*N**4/D**2/rho == delta*D**2
            assert ell/D*N/delta == rho
            for s in (ell, rho, h):
                assert ell**2/(s*rho**2) == ell/s
                assert N**3*s*(ell/(s*D))**2 == D*ell/s
                assert s/rho*(N/delta) == D*s/ell
                assert s*(ell/s**3) == ell/s**2
                assert ell/s**2*(s/h)**3*(h/s)**3 == ell/s**2
    print("3390-3401,3422,3431,3444: exact scale identities, rho^2=ell")


def thin_layer(n, axes, shift):
    # In step units N=n^2, width 1/n, coordinates in sixths.
    # Count a whole ellipsoid, independent of the receiver's dyadic bins.
    N = n*n
    den = 6
    lower = ((N*n-1)*den)**2
    upper = ((N*n+1)*den)**2
    count = weight = near = 0
    for i in range(-N-2, N+3):
        x = axes[0]*(i*den+shift[0])
        for j in range(-N-2, N+3):
            y = axes[1]*(j*den+shift[1])
            high = upper//(n*n)-x*x-y*y
            if high < 0:
                continue
            low = (lower+n*n-1)//(n*n)-x*x-y*y
            hi, lo = isqrt(high), 0 if low <= 0 else isqrt(low-1)+1
            if lo > hi:
                continue
            for sign in (-1, 1):
                top = (hi//axes[2]-sign*shift[2])//den
                bottom = -((sign*shift[2]-(lo+axes[2]-1)//axes[2])//den)
                for k in range(bottom, top+1):
                    z = axes[2]*(k*den+sign*shift[2])
                    if not lo <= z <= hi or (z == 0 and sign < 0):
                        continue
                    r2 = x*x+y*y+z*z
                    assert lower <= n*n*r2 <= upper
                    count += 1
                    w = 1
                    # Upper dyadic approximation to the reciprocal sine
                    # in the forward hemisphere, capped at N.
                    if x > 0:
                        while w < N and (y*y+z*z)*w*w < r2:
                            w *= 2
                    w = min(w, N)
                    weight += w
                    if w*w >= n:
                        near += w
    return count, weight, near


def layers():
    for axes, shift in (((1, 1, 1), (0, 0, 0)), ((1, 2, 3), (0, 2, -3))):
        sample = []
        for n in (2, 4, 8, 12):
            count, weight, near = thin_layer(n, axes, shift)
            assert 0 < near <= weight and count <= weight < 100*n**3
            if n <= 4:
                N = n*n
                coords = [[(a*(6*j+d))**2 for j in range(-N-1, N+2)]
                          for a, d in zip(axes, shift)]
                brute = sum(((6*(N*n-1))**2 <= n*n*(x+y+z) <= (6*(N*n+1))**2)
                            for x in coords[0] for y in coords[1] for z in coords[2])
                assert brute == count
            sample.append(f"{count}/{weight}/{near}")
        print("3383,3425:", axes, "count/weight/narrow for n=2,4,8,12", *sample)


def signed_pair():
    # f=max(0,1-|t|/s), C(d)=integral f'(t) f'(t+d) dt.
    # Average C(theta*x) with weight (1-(x/rho)^2)/rho.
    # Evaluate both affine pieces for positive d by exact integration.
    for theta in (Q(1, 9), Q(1, 4), Q(3, 2)):
        rho = Q(1, 16)
        R = rho*theta
        for k in (2, 7, 25):
            s = R/k
            def integrate(intercept, slope, start, end):
                def primitive(x):
                    return (intercept*(x-x**3/(3*R**2))
                            + slope*(x*x/2-x**4/(4*R**2)))/s**2
                return primitive(end)-primitive(start)
            pair = 2/R*(integrate(2*s, -3, Q(0), s)+integrate(-2*s, 1, s, 2*s))
            assert pair == 2*s*s/R**3 and pair <= 2*s/R**2
    print("3423: signed pair of planar triangular pulses = 2*s^2/(rho*theta)^3")


def sampled_alias():
    # Finite Fourier analogue of (3430). A spatial ring with L sites,
    # input samples on a sublattice every h units, packet offset X.
    # q(center,X) need not split into a product.
    L, h = 24, 6
    root = exp(2j*pi/L)
    q = [[(7*x**2+5*x*r+2*r**3+1) % 11 for r in range(L)] for x in range(L)]
    direct = [sum(q[x][(y-x) % L] for x in range(0, L, h)) for y in range(L)]
    transform = [[sum(q[x][r]*root**(-(p*x+k*r))
                      for x in range(L) for r in range(L))/L**2
                  for k in range(L)] for p in range(L)]
    for y, original in enumerate(direct):
        waves = sum(transform[p][k]*root**(k*y) for p in range(L)
                    for k in range(L) if (p-k) % (L//h) == 0)
        assert abs((L//h)*waves-original) < 1.e-9
    print("3430: finite transform, 24 positions, 4 centers, nonseparable data, error < 1e-9")


def paths():
    # Exact collinear emission. Distinct paths can arrive at the same time.
    h = Q(1, 16)
    rho, ell = Q(1, 64), h**3
    nodes = range(-4, 5)
    stop = 16
    def tables():
        return {i: [Q(0)]*(stop+1) for i in nodes}
    direct = tables()
    for i in nodes:
        direct[i][0] = Q(1)
    for t in range(1, stop+1):
        for i in nodes:
            direct[i][t] = sum(ell/(h*abs(j-i))*direct[j][t-abs(j-i)]
                               for j in nodes if 0 < abs(j-i) <= t)
    current = tables()
    total = tables()
    for i in nodes:
        current[i][0] = Q(1)
    for depth in range(stop+1):
        next_step = tables()
        for i in nodes:
            for t, value in enumerate(current[i]):
                total[i][t] += value
                for j in nodes:
                    r = abs(j-i)
                    if value and r and t+r <= stop:
                        next_step[j][t+r] += value*ell/(h*r)
        current = next_step
    assert direct == total and not any(any(row) for row in current.values())
    peak = max(max(row[1:]) for row in total.values())
    assert peak == 2*h**2 and 2*peak <= rho
    print("3397-3403: 9 collinear sites, 16 flights, causal solve = path sum,"
          " peak in rho window", peak)


def hostile_shifts():
    # h=n^-2, rho=n^-3, w=n^-1. Count the exact rounded groups
    # on 1 < r <= 2, at the central receiver. Cauchy on their
    # disjoint temporal supports of width 26*rho, 1/r >= 1/3.
    results = []
    for n in (6, 8, 10):
        def ball(R):
            count = 0
            for x in range(-R, R+1):
                ytop = isqrt(R*R-x*x)
                for y in range(-ytop, ytop+1):
                    count += 2*isqrt(R*R-x*x-y*y)+1
            return count
        balls = [ball(k*n) for k in range(n, 2*n+1)]
        groups = [b-a for a, b in zip(balls, balls[1:])]
        h, rho, w = Q(1, n**2), Q(1, n**3), Q(1, n)
        ell = h**3
        assert w > 26*rho and ell*sum(groups) > 25
        bound = ell**2*sum(m*m for m in groups)/(26*9*rho)
        assert bound >= w/rho
        results.append(bound.numerator//bound.denominator)
    print("3414: floors of squared-norm lower bounds for n=6,8,10", *results)


if __name__ == "__main__":
    powers()
    layers()
    signed_pair()
    sampled_alias()
    paths()
    hostile_shifts()
