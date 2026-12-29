"""C8. Exact quotient, stability and exponent checks for RATE_RU."""
from fractions import Fraction as F
import numpy as np
import sympy as sp


def factors():
    x, y = sp.symbols("x y")
    chi = lambda v: (v+1/v)/2
    cen = lambda v: (v-1/v)/2
    P = lambda a, b: (a-1)*(b-1)*(chi(a)-chi(b))
    assert sp.cancel(2*x*y*P(x, y)-(x-1)*(y-1)*(x-y)*(x*y-1)) == 0
    # Quotients as products of short polynomials, no division on a frequency.
    for m in (2, 4, 8, 16, 32, 64, 128):
        alt = 2*sum((-1)**(1+k)*x**k for k in range(m))
        assert sp.expand((x+1)*alt/2-x**m+1) == 0
        assert sum(abs(a) for a in sp.Poly(alt, x).all_coeffs()) == 2*m
        assert sp.expand((x-y)*sum(x**k*y**(m-1-k) for k in range(m))-x**m+y**m) == 0
        assert sp.expand((x*y-1)*sum((x*y)**k for k in range(m))-(x*y)**m+1) == 0
    # (I+d_y/2)=M_y. Formula for delta_x^3 at an unobserved y row.
    mx, my = (1+x)/2, (1+y)/2
    z = cen(x)
    remaining = (my*z**3 - (y-1)*z*(chi(x)-1)*(1+chi(y))/2
                 - P(x, y)*(1+1/x)*(chi(x)-1)/4)
    assert sp.cancel(z**3-remaining) == 0
    assert sp.cancel((1+chi(y))-2*my**2/y) == 0
    assert sp.cancel(z**3-(x*x-1)**3/(8*x**3)) == 0
    assert sp.cancel(2*z-(x-1)*(1+1/x)) == 0
    assert sp.cancel(chi(x**2)-chi(y**2)-2*(chi(x)+chi(y))*(chi(x)-chi(y))) == 0
    assert sp.cancel(2*mx-1-x) == 0
    print("Exact: P factorization, even steps 2..128, cubic identity with boundary factors")


def local_paths():
    # Exact integer curl and diagonal comparison without assuming zero errors.
    rnd = np.random.default_rng(99123)
    cases = 0
    for n in (4, 8, 16, 32):
        size = 4*n+1
        # Fixed lookup table on a fine grid. The field is stored exactly.
        u = rnd.integers(-90, 91, size=(size, size, 2))*16
        for stride in (1, 2):
            a = u[::stride, ::stride]
            w = np.zeros(a.shape[:2], dtype=np.int64)
            # First coordinate then second, on each of four parity classes.
            for i in range(2, len(a)):
                w[i, :2] = w[i-2, :2]+2*stride*a[i-1, :2, 0]
            for j in range(2, len(a)):
                w[:, j] = w[:, j-2]+2*stride*a[:, j-1, 1]
            curl2 = (a[2:, 1:-1, 1]-a[:-2, 1:-1, 1]
                     -a[1:-1, 2:, 0]+a[1:-1, :-2, 0])
            err = (w[2:, :]-w[:-2, :])-2*stride*a[1:-1, :, 0]
            assert not err[:, :2].any()
            assert np.array_equal(err[:, 2:]-err[:, :-2], 2*stride*curl2)
            assert np.abs(err).max() <= 2*stride*len(a)*np.abs(curl2).max()
            if stride == 1:
                fine = w
            else:
                coarse = w
        # The difference of each additive defect is exactly the difference
        # of the two potential errors, in units of twice the fine spacing.
        for r in range(2):
            a = np.swapaxes(u, 0, r)[::2, ::2, r]
            v = np.swapaxes(fine, 0, r)[1::2, ::2]
            w = np.swapaxes(coarse, 0, r)
            c2 = 2*v-w[1:]-w[:-1]
            assert np.array_equal(c2[1:]-c2[:-1], 2*(v[1:]-v[:-1]-2*a[1:-1])
                                  -(w[2:]-w[:-2]-4*a[1:-1]))
            cases += a[1:-1].size
    print("Exact: integer path error and comparison of nested midpoints at", cases, "sites")


def powers():
    a, b = sp.symbols("a b", positive=True)
    m = (b-a)/(4+a)
    s1 = a*m
    n = s1/(9+a)
    s2 = a*n
    s3 = s2/36
    ell = s3/(3*(2-a))
    eta = (1-a)*ell
    assert sp.simplify(b-4*m-(a+s1)) == 0
    assert sp.simplify(a+s1-9*n-(a+s2)) == 0
    assert sp.simplify(a+s3/3-ell-(a+eta)) == 0
    for i in range(1, 100):
        u = F(i, 100)
        v = (u+min(1, 2*u))/2
        l, gain = [F(str(z.subs({a:u, b:v}))) for z in [ell, eta]]
        assert 0 < gain < v-u and 0 < l < 1
        assert 2*u-u*l > u+gain
    print("Exact: exponent balances (48)-(51), gain at alpha=1/2 beta=3/4:",
          sp.simplify(eta.subs({a: F(1, 2), b: F(3, 4)})))


if __name__ == "__main__":
    factors()
    local_paths()
    powers()
