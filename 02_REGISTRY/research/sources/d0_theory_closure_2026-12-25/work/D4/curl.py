"""Алгебра к CURL_RU. Лорановы тождества и обе границы точности."""
from collections import Counter
from itertools import combinations, product
import sympy as p


def d(x):
    return (x-1/x)/2


def m(x):
    return x+1/x


def M(x):
    return (1+x)/2


def N(x):
    return (1+1/x)/2


def v(x):
    return (x+1)/(x-1)


def curl(x, y):
    return p.Matrix([[d(x), -d(y)]])


def B(x, y):
    return p.Matrix([[v(y), -v(x)]])


def T(x, y):
    return p.Matrix([[(x-1)*M(y), -(y-1)*M(x)]])


def test_transfer():
    x, y = p.symbols("x y")
    X, Y = x*x, y*y
    R = -(X*Y+1)/((X-1)*(Y-1))
    P = (x*x*y+x*y*y-x-y-4-1/x-1/y+1/(x*y*y)+1/(x*x*y))/4
    F = p.Matrix([[d(x*y), -d(x*y)]])
    c, C = curl(x, y), curl(X, Y)
    eqs = [
        (x-1)*(y-1)*B(x, y)/2-T(x, y),
        (B(x, y)-B(X, Y))*d(x)*d(y)-c,
        (F-B(x, y)-R*C)*d(x)*d(y)-P*c,
        C-(m(x)+m(y)+2)*c+4*N(x)*N(y)*T(x, y)
    ]
    for w in eqs:
        assert all(p.cancel(r) == 0 for r in w)
    assert p.cancel((F-B(x, y)-R*C)[0]) != 0
    a, b = p.symbols("a b")
    G = 1+a+b
    assert p.expand(G*(G*G-6*G+11)-6-a*(a-1)*(a+3*b-2)-b*(b-1)*(b+3*a-2)) == 0
    n = N(x)*M(x)
    assert p.cancel(n*(n-1)-d(x)**2/4) == 0
    print("transfer, endpoint, parity, scalar projection: exact")
    # Norm of (X-1)(Y-1)(R-1)/(d_x d_y M_r), also when r=i.
    for l in (2, 4, 8, 16, 32, 64):
        s = p.Poly(p.cancel((x**l-1)/d(x)), x)
        t = p.Poly(p.cancel((x**l-1)/M(x)), x)
        u = p.Poly(p.cancel((x**l-1)**2/(d(x)*M(x))), x)
        norm = lambda q: sum(map(abs, q.all_coeffs()))
        assert norm(s) == l and norm(t) == 2*l and norm(u) <= 2*l*l
        assert norm(u)*norm(s) <= 2*l**3
        # One factor fails at x=-1 with the wrong parity or multiplicity.
        assert p.denom(p.cancel((x**l-1)/d(x)/M(x))).subs(x, -1) == 0
        assert p.denom(p.cancel((x**(l+1)-1)/d(x))).subs(x, -1) == 0
    print("geometric sums, powers 2..64, two negative controls")


def test_planes():
    x, z = p.symbols("x z")
    roots = [p.S.One, -p.S.One, x, 1/x]
    f = p.prod(z-y for y in roots)
    assert p.cancel(f-2*z**2*d(z)*(m(z)-m(x))) == 0
    q = []
    for u in roots:
        num = p.prod(z-y for y in roots if y != u)
        c = p.cancel(d(x)**2/num.subs(z, u))
        assert p.denom(c).as_poly(x).is_monomial
        q.append(c*num)
        assert p.cancel((z-u)*q[-1]-c*f) == 0
    assert p.cancel(sum(q)-d(x)**2) == 0

    def orient(u):
        sign = 1 if next(t for t in u if t) > 0 else -1
        return tuple(sign*t for t in u)

    def dot(u, v):
        return sum(a*b for a, b in zip(u, v))

    lines = sorted({orient(u) for u in product((-1, 0, 1), repeat=3) if any(u)})
    normals = sorted({orient(u) for u in product((-2, -1, 1, 2), repeat=3)
                      if sum(map(abs, u)) in (3, 4)})
    assert len(normals) == 16
    groups = Counter()
    for a, b in combinations(lines, 2):
        # Laurent coefficients of the residual cross product on two lines.
        c = tuple(p.Matrix(a).cross(p.Matrix(b)))
        poly = Counter()
        for j in range(3):
            for s in (-1, 1):
                poly[s*a[j], s*b[j]] += s*c[j]
        if any(poly.values()):
            assert any(dot(a, n) == dot(b, n) == 0 for n in normals)
            groups[sum(map(abs, c))] += 1
        else:
            groups[0] += 1
    num = Counter(sum(dot(a, n) == 0 for n in normals) for a in lines)
    assert min(k for k in num if k) == 3 and num[0] == 3
    print("Laurent interpolation: exact. Pair counts", sorted(groups.items()))
    print("perpendicular normals per line", sorted(num.items()))
    assert 5*3 > 3*4 and 2*len(normals) > 6*4
    print("sufficient power of Q", 1+5+2)


def exponents():
    a, g, th = p.symbols("a g th")
    r = g/a-1
    q = 2+a-2*a/(1-a)
    # Before strict inequalities: beta=2a, xi=g, m=h**(-r).
    losses = [2*a*(1+r)-2*r, 2*a+a*(1+r)-2*r,
              a+g*(1+r)-2*r, a+2*a*(1+r)-3*r, (1+th)*(1+r)-3*r]
    numer = [10*a-3*a**2-a**3-4, -a**3+a**2+4*a-2,
             a**3+2*a**2+3*a-2, -a**3-a**2+7*a-3,
             a**3+2*a**2+7*a-4+th*(2-3*a-a**2)]
    mult = [1/(1-a), 2/(1-a), a/(1-a)**2, 2/(1-a), 1/(1-a)]
    for L, w, k in zip(losses, numer, mult):
        assert p.cancel(((L-g)*a).subs(g, q)-w*k) == 0
    assert p.cancel(2*a/(2+a-q)-(1-a)) == 0
    # Proof of positive signs on [12/25,1/2] via polynomial coefficients.
    lo = p.Rational(12, 25)
    u = p.Symbol("u")
    def positive(expr, start=lo):
        test = expr.subs(a, (start+u/2)/(1+u))
        return all(x > 0 for x in p.Poly(p.cancel(test*(1+u)**3), u).all_coeffs())
    for f in numer[1:4]:
        assert positive(f)
    for z in (0, p.Rational(1, 2), 1):
        assert positive(numer[4].subs(th, z).diff(a))
        print("theta", z, "last root %.12f" % p.nsolve(numer[4].subs(th, z), .48))
    assert positive(numer[0].diff(a))
    assert positive(numer[4].subs(th, 1))
    print("first root %.12f" % p.nsolve(numer[0], .48))

    # Explicit iterations. Each uses only rational arithmetic.
    for A, t in [(p.Rational(48028, 100000), p.Rational(1, 2)),
                 (p.Rational(48713, 100000), p.Rational(1, 100000))]:
        assert all(positive(f.subs(th, t), A) for f in numer)
        b = 2*A-p.Rational(1, 1000000)
        z = A
        step = 0
        while z <= q.subs(a, A):
            w = min(2*A/(2+A-b), A*(2+b)/2, A*(2+A)/(2+A-z),
                    A*(3+A)/(3+A-b), 3*A/(2+A-t))
            assert w > z
            z = p.floor((w+z)*10**9/2)/10**9
            step += 1
            assert step <= 50
        lam = 2*A/(2+A-z)
        assert A+lam > 1 and lam < z
        print("alpha", A, "theta", t, "steps", step, "sum %.9f" % (A+lam))


if __name__ == "__main__":
    test_transfer()
    test_planes()
    exponents()
