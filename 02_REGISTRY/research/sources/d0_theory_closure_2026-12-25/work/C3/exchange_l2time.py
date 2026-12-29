"""Exact algebra, powers and adverse concentration tests for (2853)–(2903)."""
from fractions import Fraction as Q
import sympy as s


def powers():
    ell, b, r = 3, Q(3, 2), Q(5, 2)
    alpha, beta, theta = Q(1, 2), Q(7, 8), Q(1, 16)
    assert 0 < theta < 1-beta and 3*(1-beta) < alpha
    assert alpha+b*(beta-1) > 0
    # Uniform *upper* radii. The factors ell/r and r/b are kept separate.
    p = (r-ell+b/2, 3*r/2-ell, 2*r-ell, r+b-ell, b*(1+2*beta)-ell)
    assert min(p) > 0
    assert r-ell+b/2 == Q(1, 4)
    assert Q(2)-ell+b/2 < 0  # the old radius need not work with the 1/2 bound
    assert (2*Q(99, 100)+1, 2*Q(99, 100)+ell) == (Q(149, 50), Q(249, 50))
    print("pole and extension powers", *(str(v) for v in p),
          "old r=h^2 loses", Q(1, 4))


def affine():
    # A genuine time dependent spatial slope in a mixed principal form.
    t, y = s.symbols("t y")
    center, slope = t**2/4, (1+t)**3
    field = t*y+t**2*y**2+y**3
    local = 1+t**2+slope*(y-center)
    test = ((y-center)**2+1+t)**2 * (field-local)
    mixed, spatial = t**2+y, 2+t*y**2
    lhs = slope*(mixed*s.diff(test, t)+spatial*s.diff(test, y))
    div = s.diff(mixed*slope*test, t)+s.diff(spatial*slope*test, y)
    coefficients = s.diff(mixed, t)+s.diff(spatial, y)
    correction = mixed*s.diff(slope, t)*test
    raw = s.expand(div-lhs-coefficients*slope*test)
    assert s.expand(raw-correction) == 0 and raw != 0
    # A moving centroid cancels only in the transported derivative.
    D = s.diff(local, t)+s.diff(center, t)*s.diff(local, y)
    assert s.expand(D-2*t-s.diff(slope, t)*(y-center)) == 0
    assert s.expand(s.diff(local, t)-D) != 0
    print("time dependent slope term and moving projection agree. Omitting either correction fails")


def scales():
    # Exact periodic discrete analogue of (2855),(2856),(2866).
    # Pulse K=N**(1/2) on one cell. For an odd window of 2s+1 cells
    # its squared moving RMS has average exactly one.
    n = 1024
    pulse2 = [0]*n
    pulse2[31] = n
    sums = []
    for j in range(9):
        u = 1 << j
        block = sum(pulse2[k % n] for k in range(-u, u+1))
        avg2 = []
        for k in range(n):
            avg2.append(Q(block, 2*u+1))
            block += pulse2[(k+1+u) % n]-pulse2[(k-u) % n]
        assert sum(avg2) == n
        sums.append(avg2)
    for j in range(9):
        weights = [Q(1, 2**abs(i-j)) for i in range(9)]
        assert sum(weights) < 3
        # Cauchy with the weights, including the two tails in (2866).
        cap = sum(weights)*sum(w*sum(a) for w, a in zip(weights, sums))/n
        assert cap < 9
    # No strong L1 estimate for the maximum of the squared RMS is used.
    loss = sum(max(v) for v in zip(*sums))/n
    assert loss > 3
    print("9 dyadic windows of a unit square pulse. Weighted square bound < 9. Unweighted maximum average > 3")


def concentration():
    for n in (4, 16, 64, 256, 1024):
        # Countertest: small integral and bounded square do not suffice
        # for a product with a pulse of height n and duration n^-2.
        dt = Q(1, n*n)
        f = K = n
        assert f*dt == Q(1, n)
        assert K*K*dt == 1 and f*K*dt == 1
        assert (f-2)**2*dt >= Q(1, 4)  # caught by (2881)
        # A bounded energy on the same interval cannot give an atom.
        assert K*dt == Q(1, n)
        # For p<2, bounded L^p alone allows an unbounded square.
        assert n**3 * Q(1, n**3) == 1  # height n^2, p=3/2
        assert n**4 * Q(1, n**3) == n
    for a in range(-12, 13):
        for q in range(-3, 4):
            clip = max(-3, min(3, a))
            assert (clip-q)**2 <= 6*abs(a-q)
            assert (a-q)**2 <= 2*max(0, abs(a)-3)**2+12*abs(a-q)
    print("L1 flux error 1/n times a speed pulse can cost 1. Clipping inequality checked on 175 pairs")


def test_weight():
    # Direct nonconstant weight calibration and finite Fubini check (2900).
    t, k = s.symbols("t k", positive=True)
    rate = 1+(1+t)**2
    zeta = (1-t)**2
    exp = s.exp(-k*s.integrate(rate, t))
    chi = exp*zeta
    p = -s.diff(chi, t)
    assert s.simplify(p-k*rate*chi+s.diff(zeta, t)*exp) == 0
    w = t*(1+t**2)
    assert s.simplify(s.diff(chi*w*w, t)+p*w*w-2*chi*w*s.diff(w, t)) == 0
    e = [Q((j+1)**2, 50) for j in range(16)]
    weights = [Q(3, 4)**j for j in range(16)]+[0]
    p = [a-b for a, b in zip(weights, weights[1:])]
    left = sum(p[j]*sum(e[:j+1]) for j in range(16))
    assert left == sum(a*b for a, b in zip(weights, e))
    assert left != sum(p[j]*sum(e[j:]) for j in range(16))
    print("variable-time weight and ordered double integral agree. Reversed order fails")


if __name__ == "__main__":
    powers()
    affine()
    scales()
    concentration()
    test_weight()
