"""Checks for (2098)-(2135). No numerical solution of the Einstein equations."""

from fractions import Fraction as Q
import sympy as s


def conjugation():
    """Independent noncommuting 2x2 example of (2101)-(2103)."""
    r, t = s.symbols("r t", positive=True)
    T = s.Matrix([[1+1/r, 2/r], [3/r**2, 1+1/r]])
    A = 1+2/r
    B = s.Matrix([[1, 2], [-1, 3]])/r**2
    V = (A*T.diff(r, 2)-B*T.diff(r))*T.inv()
    W = s.Matrix([t**3*r**2+t/r, t*r**3+t**2/r**2])
    def op(z):
        return z.diff(t, 2)-A*z.diff(r, 2)+B*z.diff(r)+V*z
    drift = T.inv()*(B*T-2*A*T.diff(r))
    def filled(z):
        return z.diff(t, 2)-A*z.diff(r, 2)+drift*z.diff(r)
    zero = lambda val: all(s.cancel(v) == 0 for v in val)
    assert zero(op(T))
    assert zero(op(T*W)-T*filled(W))
    assert zero(filled(W).diff(t)-filled(W.diff(t)))
    assert not zero(B*T-T*B)
    assert not zero(op(T*W)-T*(W.diff(t, 2)-W.diff(r, 2)))
    # Deliberately remove the potential. A nonzero zeroth order term returns.
    assert not zero(op(T)-V*T)
    print("stationary matrix and conjugation: exact / flat or omitted potential: fails")


def costs():
    # Dyadic R=L^z. The maxima below are exact, since the prices within
    # each interval are maxima of affine functions of z.
    g = Q(1, 200)
    eps = Q(1, 64)
    th = Q(1, 8)
    e1, e, ep = Q(-3, 2), Q(-5, 2), Q(-3)
    def wave(z):
        return max(e, -2+(-2+th)*z), max(ep, e-z, -2+(-3+th)*z)
    def static(z, low, high):
        return max(3*z-3+high, (1+th)*z-3+low, 2*z-3+low)
    def quadratic(z):
        w1, w2 = wave(z)
        return (max(z-2+max(e, (-2+th)*z+e1), z+w1+e1, -2+e1),
                max(z-2+max(ep, (-2+th)*z+e), z+w1+e,
                    2*z+w2+e, -2+e))
    for z in (0, 1):
        assert static(z, e1, e) <= e and static(z, e, ep) <= ep
        a, b = quadratic(z)
        assert a <= -3 and b <= Q(-7, 2)
        assert a+g < e and b+g < ep
        assert 2*z+wave(z)[1] <= -1
        assert wave(z)[1] <= max(-3, -2-z)
    print("J times H, H_tau:", static(1, e1, e), static(1, e, ep))
    print("two H factors, before and after time derivative:",
          *[max(v) for v in zip(quadratic(0), quadratic(1))])
    half, two_thirds = Q(1, 2), Q(2, 3)
    intervals = ((0, two_thirds, half, 0), (two_thirds, two_thirds, 3*half, 1),
                 (two_thirds, 1, 3*half, 2))
    joint, zz, speed = [], [], []
    for z0, z1, p, q in intervals:
        maxima = []
        for z in (z0, z1):
            b = p-q*z
            c = max(2*z-3, -2, z+e, 2*z+ep)
            new = max(half+b+c-z, b+max(z+ep, (-1+th)*z+e, e),
                      half+2*b+e-z, z+b+e)
            maxima.append((half+b+c, half+2*b+e, new))
        m1, m2, m3 = map(max, zip(*maxima))
        joint.append(m1)
        zz.append(m2)
        speed.append(m3)
    assert joint == [Q(-2, 3), Q(-1, 3), Q(-1)]
    assert max(zz) <= Q(-1, 3) and max(speed) <= -1
    print("Z with known field / two Z / speed, by region:",
          " / ".join(" ".join(map(str, row)) for row in (joint, zz, speed)))
    assert -Q(1, 3)+2*eps < 0 and -1+2*eps+e < ep
    assert max(-1+e+g, -Q(13, 4)+g, -Q(1, 3)+ep+g) < ep
    assert 0 < g < eps < Q(1, 48)
    assert -half+g+Q(1, 12) < -Q(1, 3)
    assert 7-4*g > 3
    for n in range(160, 361):
        assert n-3+2 == n-1
        for i in range(1, n-2):
            # One derivative used on w1 or delta p in (2120).
            k = n-1-i
            assert i+(k+1) == n and k+1 <= n-1
            assert (i+1)+k == n and i+1 <= n-2
        assert (n-3)+1+2 == n
        assert n//2+10+70 <= n
    print("slack in (2114), (2121), (2123), (2130), (2134): positive")
    print("order in (2120), n=160..360: C_h <= n-1, U <= n")


def history():
    for a in (2, 3, 13):
        for j in (1, 2, 5, 17, 80):
            ratio = sum(Q(1, a**(2*k)) for k in range(j+1))
            assert ratio == (1-Q(1, a**(2*j+2)))/(1-Q(1, a*a)) < Q(4, 3)
        assert sum(Q(1) for _ in range(j+1)) > Q(4, 3)
    print("sum of squared budgets, A=2, b=5:",
          sum(Q(1, 4**k) for k in range(6)), "/ equal budgets:", 6)
    H, u, x = s.symbols("H u x", positive=True)
    ans = s.integrate((H-u)/H, (x, 0, u)) + s.integrate(u/H, (x, u, H))
    assert s.factor(ans-2*u*(H-u)/H) == 0
    assert s.factor(2*u-ans) == 2*u**2/H
    assert s.simplify(2*(H-u)-ans-2*(H-u)**2/H) == 0
    print("Dirichlet derivative kernel, L1: 2*u*(H-u)/H")
    # Sharpness of a scalar inference only: A to sqrt(Lambda)
    # exceeds every fixed power along Lambda=4^k when A>1.
    for k in (6, 8, 10, 12):
        assert 2**k > 10*k
    print("countertest A=2, Lambda=4^12: log2(A^sqrt(Lambda))=4096, log2(Lambda^5)=120")


if __name__ == "__main__":
    conjugation()
    costs()
    history()
