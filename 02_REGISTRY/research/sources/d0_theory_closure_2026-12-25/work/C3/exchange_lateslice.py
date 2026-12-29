"""C3 (3029)–(3043). Rational checks for the late slice and a trace obstruction."""
from fractions import Fraction as Q

import sympy as s


def scales():
    # L_s=h^{-x}; the gain for the chosen branch of (3034)
    # is bounded below by testing endpoints of affine functions on [0,1], [1,2].
    nu, eps, eta = Q(1, 100), Q(1, 200), Q(49, 50)
    verified = []
    for j in (2, 3):
        for lo, hi in [(0, 1), (1, 2)]:
            for x in (Q(lo), Q(hi)):
                size = 1-2*eps-x
                # Exponents of |J|A'/A, one per summand on that branch.
                if lo == 0:
                    terms = [size]
                else:
                    terms = [size+1, size-2+(j+Q(1, 2))*x, size-3+(j+Q(3, 2))*x]
                assert min(terms) >= -2*eps
                weight = -3+(Q(5, 2)-j)*x
                w = 5-nu+min(0, *terms)/2+weight
                filled = 5-nu+min(0, size+1)/2+weight
                weak = (5+min(0, size+1)/2 if j == 2 else 6+min(0, size)/2)-nu+weight
                assert min(w, weak, filled) > eta
                verified.extend([w, weak, filled])
    assert min(verified) == 1-nu-eps
    # For j=3 at x=2 charging only the unspecialized next order loses half a power.
    wrong = 5-nu+(-1-2*eps)/2-4
    assert wrong < eta
    print("lower exponent after (3032)", min(verified),
          "requested", eta, "crude tilted trace without velocity split", wrong)
    # (3036) tests for the enlarged transition at s=h^(5/3).
    for exp in (Q(1), Q(5, 3), Q(3)):
        amp = 4 if exp > Q(5, 3) else Q(10, 3)
        assert amp-nu-exp >= eta
        assert min(2*exp, amp-nu)+min(0, 3-2*exp) >= eta
    tau = Q(2)
    assert tau+2*eta == Q(99, 25) < 6-tau
    assert 4-nu+3*(1-3)-1 == -3-nu
    print("tau=2, time integral powers", tau+2*eta, 6-tau,
          "oscillatory norm power with only (2806)", -3-nu)


def tilted_test():
    # On x in [0,1]^3 take an L^2-normalized slab centered at t=D*x_1.
    # phi compactly supported in [-1,1], C^1 enough for (3031).
    x, D = s.symbols("x D", positive=True)
    phi = (1-x*x)**2
    a2 = s.integrate(phi**2, (x, -1, 1))
    ap2 = s.integrate(phi.diff(x)**2, (x, -1, 1))
    # F=sqrt(D) phi(t-D*x_1). At t=D/2 and D>=2 both norms are attained.
    graph = s.integrate(D*phi.subs(x, 0)**2, (x, 0, 1))
    assert graph == D and a2 < 1 and 2*s.sqrt(a2*ap2) > 1
    print("moving trace test: graph norm squared D, fixed-time maxima squared", a2, ap2)


def slice():
    # Nonzero shift, spatially varying cutoff. The correction in (2814) is
    # verified via the full Christoffel formula for the second fundamental form.
    x, y, z = s.symbols("x y z")
    axes = [x, y, z]
    at = {x: 0, y: 0, z: 0}
    gamma = s.Matrix([[3+x, z+1, y], [z+1, 4+y, x], [y, x, 2+z]])
    beta = s.Matrix([x+1, y+2, z-1])/5
    eta = (1+x-2*y+z)/2
    cov = gamma*beta
    lie = sum((beta[i]*gamma.diff(a) for i, a in enumerate(axes)), s.zeros(3))
    lie += gamma*beta.jacobian(axes)+beta.jacobian(axes).T*gamma
    da = s.Matrix([eta.diff(a) for a in axes])
    jump = cov*da.T+da*cov.T
    shift = eta*beta
    lapse = 2+x
    g = s.Matrix.vstack(s.Matrix([[shift.dot(gamma*shift)-lapse**2, *(gamma*shift)]]),
                        s.Matrix.hstack(gamma*shift, gamma))
    inv = g.subs(at).inv()
    spatial = [g.diff(a).subs(at) for a in axes]
    def second(speed):
        first = s.zeros(4)
        first[1:, 1:] = speed.subs(at)
        # Changing these four free entries must not change K.
        first[:, 0] = s.Matrix([4, -1, 7, 3])
        first[0, :] = first[:, 0].T
        ds = [first, *spatial]
        return s.Matrix(3, 3, lambda i, j: lapse.subs(at)*sum(
            inv[0, k]*(ds[i+1][j+1, k]+ds[j+1][i+1, k]-ds[k][i+1, j+1])/2
            for k in range(4)))
    assert second(eta*lie+jump) == s.zeros(3)
    assert second(eta*lie) == -jump.subs(at)/4 != s.zeros(3)
    normal = s.Matrix([1, *(-shift)])/lapse
    assert s.simplify(normal.dot(g*normal)) == -1
    assert s.simplify((g*normal)[1:, :]) == s.zeros(3, 1)
    print("9 entries of the second form and the future normal agree. Omitting both product terms fails")


def cone():
    # Half the remaining width at each step: no fixed-time extension by subdivision.
    for k in range(1, 81):
        assert sum(Q(1, 2**j) for j in range(1, k+1)) == 1-Q(1, 2**k) < 1
    print("nested cone check up to 80 cuts. Total paid time stays below the available width at unit speed")


if __name__ == "__main__":
    scales()
    tilted_test()
    slice()
    cone()
