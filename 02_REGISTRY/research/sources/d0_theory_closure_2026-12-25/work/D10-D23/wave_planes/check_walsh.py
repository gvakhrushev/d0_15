"""Finite identities for WALSH, WALSH_LIFT and WALSH_BAND. No spatial estimates here."""
from itertools import combinations, product
from math import gcd, prod

from sympy import Matrix, Rational as Q, cancel, chebyshevt, diff, expand, symbols


SIGNS = list(product((1, -1), repeat=3))
AXES = range(3)
PAIRS = list(combinations(AXES, 2))


def zero(expr):
    assert cancel(expr) == 0, expr


def stencil():
    z, w, u, v, f, phi = symbols("z w u v f phi")
    D = lambda z: (z-1/z)/2
    C = lambda z: (z+1/z)/2
    P = lambda z: (1+C(z))/2
    curl = D(z)*u-D(w)*v
    free = D(z)*P(w)*u-D(w)*P(z)*v
    coarse = (D(z**2)*u-D(w**2)*v)/2
    zero(2*free - (1+C(z)+C(w))*curl + coarse)
    # Hostile control: omitting the coarse curl is not an identity.
    assert cancel(2*free - (1+C(z)+C(w))*curl) != 0
    r = symbols("r")
    # Terms of Y other than the two negated F, after b_j U_i = delta_ji.
    y = -(P(w)+P(r))*D(z)*(phi-f)-D(z)*(phi+f)
    zero(2*y.subs(phi, 0) - (C(w)+C(r))*D(z)*f)
    print("central differences at two steps, Y signs, missing coarse term: OK")


def parity():
    x = symbols("x:3")
    t = symbols("t:3")
    d = dict(zip(SIGNS, symbols("d:8")))
    A = {(i, j): sum(a[i]*a[j]*v for a, v in d.items()) for i, j in PAIRS}
    system = Matrix([[x[j] if l == i else x[i] if l == j else 0
                      for i, j in PAIRS] for l in AXES])
    zero(system.det()+2*prod(x))
    for i in AXES:
        rhs = t[i]*sum(a[i]*v*sum(a[j]*x[j] for j in AXES if j != i)
                       for a, v in d.items())
        zero(rhs-t[i]*(system*Matrix(list(A.values())))[i])
    for sign in SIGNS:
        other = tuple(-a for a in sign)
        zero(4*(d[sign]+d[other])-sum(d.values())
             - sum(sign[i]*sign[j]*A[i, j] for i, j in PAIRS))
        for i, j in PAIRS:
            assert sign[i]*sign[j] == other[i]*other[j]
    for eps in (-1, 1):
        keep = [s for s in SIGNS if prod(s) == eps]
        for i in AXES:
            zero(sum((1+sum(s[j]*x[j] for j in AXES))*s[i]*t[i]
                     for s in keep)/2 - 2*t[i]*x[i])
        for i, j in PAIRS:
            assert sum(s[i]*s[j] for s in keep) == 0
    # One small component a=0. The doubled index is first b, then a.
    a, b, c = x
    for eps in (-1, 1):
        mat = Matrix([[a+eps*c, 0], [eps*b, eps*a]])
        zero(mat.det()-eps*a*(a+eps*c))
    parent, child = symbols("parent child")
    # D=2 parent; Z=D-2 child. Check the sign for the +-- child.
    row = a*(2*parent-2*child)+2*c*parent
    zero(row.subs(child, (1+c/a)*parent))
    assert expand(row.subs(child, (1-c/a)*parent)) != 0
    for z in (Q(1, 3), Q(5, 6)):
        assert Q(1, 3) <= 1-z/2 <= Q(5, 6)
    print("8 signs, determinant, opposite pairs, transfer on both parities: OK")
    print("one small coordinate: +-- has factor 1+x_c/x_a, not 1-x_c/x_a")



def geometry():
    z, w, y = symbols("z w y")
    c = lambda z: (z+1/z)/2
    zero(2*(1+c(z)+c(w)+c(z*w))-(1+z)*(1+w)*(1+1/(z*w)))
    zero(c(z)-c(w)-(z-w)*(z*w-1)/(2*z*w))
    for power, U in ((2, lambda x: 2*x), (4, lambda x: 4*x*(2*x*x-1))):
        zero(U(c(z))*(z-1/z)-(z**power-z**(-power)))
        assert cancel((U(y)-U(z))/(y-z)).is_polynomial(y, z)
    print("111 product, cosine difference, common projector on both steps: OK")


def intersections():
    norms = [v for v in product((1, -1, 2, -2), repeat=3)
             if v[0] > 0 and sum(map(abs, v)) <= 4]
    assert len(norms) == 16
    observed = set()
    for u, v in combinations(norms, 2):
        cross = Matrix(u).cross(Matrix(v))
        observed.add(tuple(sorted(abs(int(n))//gcd(*cross) for n in cross)))
    table = {
        (0, 1, 1): [(1, -1, 1), (1, 1, -1), (2, -1, 1), (2, 1, -1)],
        (0, 1, 2): [(1, -2, 1), (1, 2, -1)],
        (1, 1, 1): [(1, -2, 1), (1, 1, -2), (2, -1, -1)],
        (1, 1, 3): [(1, 2, -1), (2, 1, -1)],
        (1, 2, 3): [(1, -2, 1), (1, 1, -1)],
        (1, 3, 5): [(1, -2, 1), (2, 1, -1)],
    }
    assert observed == set(table)
    for ray, group in table.items():
        assert set(group) == {v for v in norms if sum(a*b for a, b in zip(ray, v)) == 0}
    bits = list(product((0, 1), repeat=3))[1:]
    alive = lambda n, s: sum(a*b for a, b in zip(n, s)) % 2 == 0
    for v in norms:
        kept = [s for s in bits if alive(v, s)]
        if max(map(abs, v)) == 1:
            assert all(sum(s) == 2 for s in kept) and len(kept) == 3
        else:
            i = list(map(abs, v)).index(2)
            assert sorted(map(sum, kept)) == [1, 2, 3]
            for s in kept:
                assert (s[i] == 1) == (sum(s) != 2)
                cos = [1-2*j for j in s]
                assert 2*(sum(cos)+cos[i]) == (-8 if sum(s) == 3 else 0)
    for ray in ((1, 1, 1), (1, 1, 3), (1, 3, 5)):
        assert [s for s in bits if sum(alive(v, s) for v in table[ray]) > 1] == [(1, 1, 1)]
    mu, nu = table[1, 2, 3]
    assert [s for s in bits if alive(mu, s) and alive(nu, s)] == [(1, 0, 1)]
    assert [s for s in bits if alive(mu, s) and not alive(nu, s)] == [(0, 1, 0), (1, 1, 1)]
    # Equal multipliers at a 113 parent do not imply equal child signs.
    # k=(z,z,3z-2*pi): both normal evaluations are 2*pi.
    first, second = table[1, 1, 3]
    for v in (first, second):
        assert v[0]+v[1]+3*v[2] == 0 and v[2] == -1
    primary = [s for s in bits if s[2] == 0]
    assert {s for s in primary if not alive(first, s)} == {(1, 0, 0), (1, 1, 0)}
    assert {s for s in primary if not alive(second, s)} == {(0, 1, 0), (1, 1, 0)}

    print("16 normals, 120 pairs, shared upper branches: 011 012 111 113 123 135")



def transfer():
    x = symbols("x")
    y = 2*x*x-1
    for line, (nu, mu) in [
        ((1, 2, 3), ((1, 1, 1), (1, 2, 1))),
        ((1, 3, 5), ((1, 2, 1), (2, 1, 1))),
    ]:
        def half(v):
            return expand(int(sum(v) == 3)+sum(w*chebyshevt(n, x) for n, w in zip(line, v)))
        f, g = half(nu), half(mu)
        assert f.subs(x, 1) == g.subs(x, 1) == 4
        assert diff(f-g, x).subs(x, 1) != 0
        if line[1] == 2:
            zero(f-g-(1-y))
            zero(f-f.subs(x, -x)-4*x*y)
            # Telescoping factor at v=2w. x=cos w, y=cos v.
            zero((4*x*y)**2*(1-x*x) - (1-(2*y*y-1)**2))
            assert f.subs(x, -1) == g.subs(x, -1) == 0
        else:
            zero((g/f).subs(x, -x)-g/f)
            zero(g-4*x*y*y)
            zero(f-4*x**3*(4*x*x-3))
        F, G = f.subs(x, y), g.subs(x, y)
        alpha = cancel((F*f-G*g)/(f-g))
        gamma = cancel(F*f-alpha*f)
        zero(G*g-alpha*g-gamma)
        assert (alpha.subs(x, 1), gamma.subs(x, 1)) == (20, -64)
        assert 1-20+64 == 45
        print("transfer", line, "limits 20 -64; residual 45")



def tree():
    words = [s for s in product("+-", repeat=3) if len(set(s)) == 2]
    assert len(words) == 6
    for u in words:
        for v in words:
            for w in "+-":
                path = "".join(u+v)+w
                assert "+"*6 not in path and "-"*6 not in path
    forbidden = (0, Q(1, 3), Q(1, 2), Q(2, 3), 1)
    gap = 1
    for n in range(9):
        for word in product("+-", repeat=n):
            if any(z*6 in "".join(word) for z in "+-"):
                continue
            # Once there are eight steps, only the last eight are needed.
            for lo, hi in ([(Q(0), Q(1))] if n == 8 else
                           [(Q(1, 5), Q(3, 10)), (Q(7, 10), Q(4, 5))]):
                for s in word:
                    lo, hi = (lo/2, hi/2) if s == "+" else (1-hi/2, 1-lo/2)
                for z in forbidden:
                    gap = min(gap, max(lo-z, z-hi))
    assert gap > 0
    b = Q(1, 20000)
    assert 6**5 > 2**12 and 8*Q(2, 5) > 2*(1+8*b)
    assert 48*b-8*b > 0 and Q(2577, 5000)+Q(9999, 20000) > 1
    print("123: uniform distance in units of pi >=", gap, "and terminal exponent positive")


if __name__ == "__main__":
    stencil()
    parity()
    geometry()
    intersections()
    transfer()
    tree()
