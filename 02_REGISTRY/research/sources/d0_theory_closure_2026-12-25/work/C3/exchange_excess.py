"""Finite, exact checks for (4668)-(4708). No spacetime evolution."""

from fractions import Fraction as F
from itertools import combinations, product


def weights(cell, r):
    # One node of quadrature = speed, |spatial gradient|, volume.
    return [(w, v*(w*w+g*g+w/r)) for w, g, v in cell]


def lines(atoms):
    # (X_D,Y_D), even for subsets not sorted by speed.
    return {(sum((w*b for w, b in sub), F(0)),
             sum((b for w, b in sub), F(0)))
            for n in range(len(atoms)+1) for sub in combinations(atoms, n)}


def optimum(cells, r):
    data = [weights(c, r) for c in cells]
    choices = set().union(*(lines(c) for c in data))
    # B is a quadratic plus the upper envelope of lines. Its minimum is at
    # the left edge, a stationary point or a line intersection.
    cuts = {F(1)} | {y/(2*r*r) for x, y in choices}
    cuts |= {(x-z)/(y-v) for (x, y), (z, v) in combinations(choices, 2) if y != v}
    cuts = sorted(k for k in cuts if k >= 1)

    def value(k):
        penalty = max(sum((max(F(0), w-k)*b for w, b in cell), F(0))
                      for cell in data)
        assert penalty == max(x-k*y for x, y in choices)
        return k*k+penalty/(r*r)

    val, k = min((value(a), a) for a in cuts)
    for c in data:
        for a in [k, F(1), max(w for w, b in c)]:
            # Compare positive part with the maximum over all retained subsets.
            assert max(x-a*y for x, y in lines(c)) == sum(max(F(0), w-a)*b for w, b in c)
    # If k0^2 <= val, the positive root for each subset is <= sqrt(val).
    # Compare by squaring nonnegative numbers, no rounded roots.
    assert val >= 1
    assert all(max(F(0), x-r*r*val)**2 <= y*y*val for x, y in choices)
    # Verify val <= 2 k0^2 in the opposite direction.
    assert val <= 2 or any(x >= r*r*val/2 and (x-r*r*val/2)**2 >= y*y*val/2
                           for x, y in choices)
    return val, k


def threshold():
    r = F(1, 3)
    cell = [(F(5), F(1), F(1, 130)), (F(3), F(5), F(1, 200)),
            (F(8), F(2), F(1, 500)), (F(0), F(7), F(1, 7))]
    other = [(F(2), F(7), F(1, 900)), (F(7), F(0), F(1, 170)),
             (F(9), F(3), F(1, 2100))]
    val, k = optimum([cell, other], r)
    assert 1 < k < 9
    assert optimum([list(reversed(other)), list(reversed(cell))], r) == (val, k)
    print("4670-4674: two cells, all subsets; threshold", k, "cost", val,
          "two-sided root bound verified")


def pulses():
    # These are tests of norm inequalities, not vacuum solutions.
    for n in [4, 16, 256, 4096]:
        r = F(1, n)
        mild = [(F(n), F(n), F(1, n**6))]
        heavy = [(F(n), F(n**3), F(1, n**6))]
        b, km = optimum([mild], r)
        big, kl = optimum([heavy], r)
        assert km == 1 and b == 1+F(3*(n-1), n**2)
        # Same mean-square speed alone, different cubic effect.
        assert kl == n and big == n*n
        assert sum(w**2*v for w, g, v in mild) == sum(w**2*v for w, g, v in heavy)
    print("4675-4676: equal speed averages, peak", n, "costs", b, "and", big)


def energy():
    # Scalar component test of (4691) with |z|<=1 and both background
    # derivatives bounded by 1. e here is the sum of squares.
    count = cases = 0
    for K, w, x, d, B, dt in product([1, 3], [0, 1, 2, 5, 9],
                                     range(-3, 4), [-1, 0, 1],
                                     [-13, -2, -1, 0, 1, 2, 13], [-1, 0, 1]):
        v, p = w-dt, x-d-B
        e = 1+v*v+p*p
        excess = max(0, w-K)*(w*w+x*x)
        # v^2<=4 w^2 on {w>K}; (x-d)^2<=2(x^2+1).
        assert (1+w)*e <= 2*K*e+13*excess+2*w*abs(B*p)
        count += 1
        cases += (1+w)*e > 2*K*e+13*excess
    assert cases
    print("4691:", count, "scalar checks;", cases, "fail when the profile cross term is omitted")


def powers():
    # rho, r, S, H are lengths h^exponent. The two endpoints suffice for
    # the positive affine margins, apart from the strict factor 16*nu.
    for nu in [F(1, 100000), F(1, 500)]:
        rho, r, S, H = F(3, 2)+16*nu, F(3, 2)+8*nu, 1+5*nu, 1+nu
        assert rho > r > S > H > 1
        assert 2*r-3 == 16*nu
        assert 3*r/2-rho == F(3, 4)-4*nu > 0
        assert (rho-r)/2 > (H-1)/2 == nu/2
        assert (1-3*nu)/2 > nu/8
        assert 2*r-3*H == 13*nu
        assert 2*r-3-4*nu > nu
    # Integrating |x|^-2 raised to 4/3 on a 3-ball.
    assert 2-2*F(4, 3) == -F(2, 3)
    assert 1/(3-2*F(4, 3)) == 3
    assert F(1, 4)+F(1, 2) == F(3, 4)
    assert 2*F(3, 4)-1 == F(1, 2)
    print("4678, 4686-4687, 4704: 3/4-4nu, 16nu, kernel radial integral 3; L4/3 convolution gives L2")


def stability():
    tested = 0
    for h, r, f in product([F(1, 2), F(1, 64)], [F(1, 8), F(1, 1024)],
                           [F(0), F(1, 17), F(10**20)]):
        b = h*r**3/(1+f)**2
        extra = b*((f+b)**2+(f+b)/r)/(r*r)
        assert extra <= 2*h
        tested += 1
    print("4706-4707:", tested, "exact excess bounds with original L3 norm up to 10^20")


if __name__ == "__main__":
    threshold()
    pulses()
    energy()
    powers()
    stability()
