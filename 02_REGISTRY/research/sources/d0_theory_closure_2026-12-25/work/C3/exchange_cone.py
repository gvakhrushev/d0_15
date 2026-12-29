"""Independent exact checks for (573)-(600), not a PDE solver."""

from fractions import Fraction as Q
import sympy as s


def principal_part():
    # Derive both curl blocks from the two differential identities
    # for an antisymmetric pair. Convention (-+++), order 01,02,03,23,31,12.
    n = s.Matrix(s.symbols("n0:3"))
    a = s.symbols("a0:6")
    pairs = [(0, 1), (0, 2), (0, 3), (2, 3), (3, 1), (1, 2)]
    F = s.zeros(4)
    for (i, j), x in zip(pairs, a):
        F[i, j], F[j, i] = x, -x
    div = [-sum(n[k-1]*F[k, i] for k in (1, 2, 3)) for i in (1, 2, 3)]
    curl = [n[i-1]*F[j, 0]+n[j-1]*F[0, i] for i, j in pairs[3:]]
    A = s.Matrix(div+curl).jacobian(a)
    assert A == A.T
    z = s.symbols("z")
    assert s.expand(A.charpoly(z).as_expr()-z**2*(z*z-n.dot(n))**2) == 0
    assert (A**3-n.dot(n)*A).applyfunc(s.expand) == s.zeros(6)
    # Surface velocity 3/4 admits both signs (use outward spatial coordinate).
    vals = A.subs(dict(zip(n, (1, 0, 0))))-s.Rational(3, 4)*s.eye(6)
    spectrum = sorted(vals.eigenvals())
    assert spectrum == [Q(-7, 4), Q(-3, 4), Q(1, 4)]
    print("curl blocks from div and d: symmetric, speeds 0,+-1; inner signs:", *spectrum)


def energy_powers():
    # Compare exact powers of the time-dependent radius. Keep nu symbolic.
    nu = s.Symbol("nu", positive=True)
    y = [Q(7, 2)+nu-j for j in range(4)]
    P, omega = y[0]+2, y[0]+1
    assert P == Q(11, 2)+nu and omega == Q(9, 2)+nu
    for j in range(4):
        surface = 2+2*(2+nu-j)
        assert surface.subs(nu, 0) >= 0
        assert (surface+1)/2 == y[j]
        # Every source power in (587) is smaller by two than y[j].
        costs = [omega-3-j, P-4-j, y[j]-2]
        costs += [y[k]-3-(j-1-k) for k in range(j)]
        assert all(s.expand(p-y[j]+2) == 0 for p in costs)
        # Convert L2 back to fixed scale in (591).
        assert y[j]+2+j-Q(3, 2) == 4+nu
    print("four root energies after subtracting nu:", *(s.expand(v-nu) for v in y))
    # Exact transfer margins. An inner edge fixed to the null cone loses
    # the timelike derivative bound even though its negative flux is smaller.
    assert Q(3, 4)*Q(101, 100) < Q(77, 100) < Q(79, 100)
    assert Q(4, 5) < Q(17, 20) < 1-Q(1, 10) < 1-Q(1, 20)
    print("timelike ratio > 1, cut radius 17/20, retarded margin 1/20")


def small_masses():
    b, nu = s.symbols("beta nu", positive=True)
    # Mixed term in (599) when m = h^k and k may be arbitrarily large.
    k = s.Symbol("k", positive=True)
    ell, D = k*(1-b), k*(2-b*(4+nu))
    zeta = s.expand(D-ell)
    soft = s.expand(k+Q(1, 2)-ell/2)
    assert s.expand(k+Q(3, 2)+soft-3*ell/2) == 2+2*b*k
    assert s.expand(k+Q(3, 2)+zeta-3*ell/2) == s.expand(Q(3, 2)+k/2-k*b*(Q(3, 2)+nu))
    assert s.expand(2*zeta+ell-k*(3-b*(7+2*nu))) == 0
    assert s.expand(2*soft+ell) == 2*k+1
    # Check positive margins for the whole open interval.
    cap = 1/(3+2*nu)
    assert s.factor((zeta/k).subs(b, cap)) == nu/(3+2*nu)
    assert s.factor(7-3*cap*(7+2*nu)) == 8*nu/(3+2*nu)
    for B, V in ((Q(3, 10), Q(1, 20)), (Q(33, 100), Q(1, 100))):
        assert B*(3+2*V) < 1
        rate = 7-3*B*(7+2*V)
        gain = 1-B*(3+V)
        assert rate > 0 and gain > 0
        if B == Q(3, 10):
            assert (rate, gain) == (Q(61, 100), Q(17, 200))
        print(f"beta {B}, nu {V}: m power in zeta {gain}; h power in sum {rate}")
        for K in (3, 300):
            subs = {b: B, nu: V, k: K}
            x0 = min(K+Q(3, 2), (D+ell/2).subs(subs))
            x1 = min(K+Q(1, 2), (D-ell/2).subs(subs))
            e = s.Rational(x0+x1)/2-ell.subs(subs)
            assert e > 0
            print(f"m=h^{K}: power of h for |E|/ell {e}")
    # At the endpoint beta=1/3 these estimates no longer close.
    assert s.expand((7-3*b*(7+2*nu)).subs(b, s.Rational(1, 3))) == -2*nu
    print("endpoint 1/3 at nu>0: h power -2*nu; insufficient")


if __name__ == "__main__":
    principal_part()
    energy_powers()
    small_masses()
