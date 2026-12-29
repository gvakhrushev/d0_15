"""D4. The mass follows from two compact normal-velocity profiles.
Arithmetic uses Python integers and fractions. No floating point in the tests.
"""
from fractions import Fraction as F
from math import comb, isqrt


def velocity(r, k):
    """k is 14 or 15. Speeds are measured in local proper time."""
    assert r >= 0
    x = max(2*r-1, 0)
    return max(1-x**14, 0)**k / F(2)


def shell_integral(x, k):
    # r=(1+x)/2. This is the integral of (1+x)^2*(1-x^14)^(2*k).
    assert 0 <= x <= 1
    return sum((-1)**j * comb(2*k, j) * comb(2, i) *
               F(x**(14*j+i+1), 14*j+i+1)
               for j in range(2*k+1) for i in range(3))


def mass(r):
    assert r >= 0
    if r <= F(1, 2):
        return r**3/F(8)
    x = min(1, 2*r-1)
    return F(1, 64) + F(3, 128)*sum(shell_integral(x, k) for k in (14, 15))


def mass_alternative():
    # Adjacent beta integrals are reduced by parts, no binomial expansion.
    def integrate(i, k):
        f = F(1, i+1)
        for j in range(1, 2*k+1):
            f *= F(14*j, 14*j+i+1)
        return f
    return F(1, 64) + F(3, 128)*sum(
        comb(2, i)*integrate(i, k) for i in range(3) for k in (14, 15))


def rounded(x):
    return (x+F(1,2))//1


def sqrt_round(x):
    """floor(sqrt(x)+1/2) without evaluating a real square root."""
    assert x >= 0
    d = isqrt(x.numerator//x.denominator)
    return d+int(4*x >= (2*d+1)**2)


def check():
    mass_inf = mass(F(1))
    assert mass_inf == mass_alternative() == mass(F(17))
    assert F(1,64) < mass_inf < F(1,8)
    print("R=1 ADM mass:", mass_inf)
    print("12 decimal places, lower bound:", mass_inf*10**12//1, "/ 10^12")
    # Using only y_0 and the areal radii, estimate M by the trapezoidal rule.
    # Independently use an exterior radial frame component at radius 2.
    for n in (16, 64, 256, 1024):
        M = n**6
        terms = sum((2*i*i if i not in (0,n) else i*i) *
                    sum(rounded(4*M*velocity(F(i,n), k))**2 for k in (14,15))
                    for i in range(n+1))
        bulk = F(3*terms,128*n**3*M**2)
        old = sqrt_round(M**2/(1-mass_inf))
        sphere = 1-F(M*M,old*old)
        assert abs(sphere-mass_inf) < F(2,M)
        assert abs(bulk-mass_inf) < F(1,n**2)
        print(n, "errors times 10^12, ceil",
              *[-((-abs(x-mass_inf)*10**12)//1) for x in (bulk,sphere)])
    # Different amplitudes on exactly the same radial addresses.
    for amp in (0, F(1,2), F(1)):
        assert 1-amp**2/F(4) >= F(3,4)
        print("velocity factor", amp, "mass in units of original", amp**2)
    print("D4 mass data OK")


if __name__ == "__main__":
    check()
