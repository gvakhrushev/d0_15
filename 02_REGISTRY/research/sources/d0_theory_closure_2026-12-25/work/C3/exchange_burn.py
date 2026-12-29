"""C3, (3706)-(3742). Exact algebraic checks, not a PDE existence test."""

from fractions import Fraction as Q

import sympy as s


def product():
    t, x, y, z = s.symbols("t x y z")
    space = x, y, z
    # The transition functions overlap, including spatial derivatives.
    nu = (x + y*y)*z
    a = 1 + t**2*(1+x*z) - y*t**3
    u = 2 + y**2*z + t*(1+z) + x*t**3
    def wave(f):
        return f.diff(t, 2) - sum(f.diff(w, 2) for w in space)

    def comm(f, g):
        return (wave(f)*g + 2*f.diff(t)*g.diff(t)
                - 2*sum(f.diff(w)*g.diff(w) for w in space))

    cut = nu*a*wave(u) + comm(nu, a*u) + nu*comm(a, u)
    assert s.expand(wave(nu*a*u) - cut) == 0
    assert s.expand(comm(nu, a*u) - a*comm(nu, u)) != 0
    assert s.expand(comm(nu, a*u) - a*comm(nu, u)
                    + 2*u*sum(nu.diff(w)*a.diff(w) for w in space)) == 0
    assert all(((a-1)*u).diff(t, j).subs(t, 0) == 0 for j in [0, 1])
    print("3709/3735: product residual 0, dropping the spatial cross term fails")


def sharp():
    # Integrate the actual retarded kernel for a mode |k| = 2.
    t, r, b = s.symbols("t r b", positive=True)
    k = 2
    kernel = s.sin(k*(t-r))/k
    src = 1-r+3*r*r
    pulse = lambda arg: (kernel*src).subs(r, arg)
    direct = s.integrate(kernel*src, (r, 0, b))
    volume = s.integrate(kernel*src.diff(r), (r, 0, b))
    residual = s.trigsimp(direct.diff(t)-volume-pulse(0)+pulse(b))
    assert residual == 0
    assert s.trigsimp((direct.diff(t)-volume-pulse(0)).subs(b, 1)) != 0
    # On the interval before the cut check all initial traces from (3737).
    early = direct.subs(b, t)
    for j in range(1, 8):
        regular = s.integrate(kernel*src.diff(r, j), (r, 0, t))
        start = sum(kernel.diff(t, j-i-1).subs(r, 0)*src.diff(r, i).subs(r, 0)
                    for i in range(j))
        assert s.trigsimp(early.diff(t, j) - regular - start) == 0
    def free(f, g, dt):
        return f*s.cos(k*dt) + g*s.sin(k*dt)/k
    full = early + free(4, -3, t)
    restart = free(full.subs(t, b), full.diff(t).subs(t, b), t-b)
    assert s.trigsimp(s.expand_trig(restart - free(4, -3, t) - direct)) == 0
    assert s.trigsimp((restart-full).diff(t).subs(t, b)) == 0
    print("3730/3733/3737: exact mode k=2, end sign -1, restart residual 0, traces 1..7")


def orders():
    # Powers of h, suppressing the common loss and the final log.
    # b = h^(-p), 0 <= p <= 2. Affine pieces suffice at both endpoints.
    regimes = [(Q(0), Q(4, 3), Q(4)), (Q(4, 3), Q(4, 3), Q(10, 3)),
               (Q(4, 3), Q(2), Q(4))]
    for lo, hi, slow in regimes:
        for p in {lo, hi}:
            s_power = 3-p
            raw = 4 if not lo else (2+p if lo == hi else 2+2*p)
            assert raw >= slow
            # Regular part with averages removed, bound every product term.
            price = [5-2*p, 5-p, 5, 5]
            for j in (1, 2, 3):
                exponent = min(price[a]+p*(j-a) for a in range(j+1)) + 3-3*j
                assert exponent >= [0, 3, 2, -1][j]
            assert slow-3 >= Q(1, 3)
            assert slow-Q(3, 2)-s_power/2 >= Q(1, 3)
            assert slow-Q(3, 2)+s_power/2 >= Q(7, 3)
    assert (Q(2)-1)/2 == Q(1, 2)
    # Without subtracting the slowly varying part, this Sobolev bound fails.
    assert (Q(4-3)+Q(4-6))/2 < 0
    delta, eps = Q(1, 100), Q(1, 100)
    q12 = min(5-delta-1-eps, 4-delta)-Q(3, 2)
    assert q12-Q(3, 2) > Q(1, 4)
    assert q12 > Q(5, 2)-Q(1, 20)
    assert Q(1, 3)-delta > Q(1, 4) and Q(7, 3)-delta > Q(9, 4)
    print("3718/3724/3727: regular (3,2,-1), slow worst 1/3, direct Sobolev loss -1/2")
    print(f"3732/3738: Q1,Q2 and summed collar exponent >= {q12} > 49/20")


def masses():
    # Include the final partly occupied dyadic layer and a non-dyadic radius.
    upper = 33
    loss = Q(0)
    for n in range(121):
        mu = Q(3, 2**n)
        d, cost, wrong = 1, Q(0), Q(0)
        while mu*d <= upper:
            terms = (mu*d)**2*(1+mu**-2*Q(1, d**3))
            assert terms == (mu*d)**2+Q(1, d)
            cost += terms
            wrong += terms/mu
            d *= 2
        assert cost < Q(4, 3)*upper**2 + 2
        loss = max(loss, wrong)
    assert loss > 2**120
    print("3740: 121 mass scales, sum < 1454, spurious 1/mu cost exceeds 2^120")


if __name__ == "__main__":
    product()
    sharp()
    orders()
    masses()
