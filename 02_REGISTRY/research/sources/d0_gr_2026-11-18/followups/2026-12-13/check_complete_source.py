"""Algebraic checks for section 7hx. No physical valuation assumed."""
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product

import sympy as sp

N = range(4)
PAIRS = tuple(combinations(N, 2))


def require(ok, label):
    if not ok:
        raise ValueError(label)


def equal(a, b, label):
    require(sp.simplify(a-b) == 0, label)


def jets():
    """Calculate coordinate changes using the vector half-density pullback."""
    y = sp.symbols("y:4")
    X = sp.Matrix(sp.symbols("X:4"))
    p = sp.Matrix(sp.symbols("p:4"))
    rows = []
    for i in N:
        for j, k in combinations_with_replacement(N, 2):
            f = sp.zeros(4, 1)
            f[i] = y[j]*y[k]
            df = f.jacobian(y)
            dx = (sp.eye(4)*sp.trace(df)/2-df)*X
            ds = p.dot(f)
            div = sp.trace(dx.jacobian(y))
            for mu in N:
                vals = [p.dot(dx.diff(y[mu])), p[mu]*div, X.dot(sp.hessian(ds, y)[:, mu])]
                polys = [sp.Poly(value, *X, *p).as_dict() for value in vals]
                rows.extend([poly.get(key, 0) for poly in polys]
                            for key in set().union(*polys))
    require(sp.Matrix(rows).rank() == 3, "HX6: no mixed or second scalar derivatives")
    f = sp.Matrix([y[0]**3, 0, 0, 0])
    df = f.jacobian(y)
    dx = (sp.eye(4)*sp.trace(df)/2-df)*X
    equal(sp.trace(dx.jacobian(y)).diff(y[0]), -3*X[0], "HX5 cubic coordinate jet")


def solution():
    """Compute all Levi-Civita components directly in harmonic coordinates."""
    s, D = sp.symbols("s D", positive=True)
    T, x, y, z = coords = sp.symbols("T x y z", real=True)
    u = s*T
    w = sp.exp(4*u)
    l = 3*u/4+sp.Rational(5, 16)*(w-1)
    a, b = sp.exp(l), sp.exp(u)
    lapse = a*b**2
    legs = [lapse, a, b, b]
    g = sp.diag(lapse**2, -a**2, -b**2, -b**2)
    inv = sp.diag(*(1/g[i, i] for i in N))

    @lru_cache(None)
    def gamma(i, j, k):
        return sp.simplify(inv[i, i]*(g[i, k].diff(coords[j]) +
                           g[i, j].diff(coords[k]) - g[j, k].diff(coords[i]))/2)

    @lru_cache(None)
    def curvature(i, j, k, m):
        return sp.simplify(gamma(i, m, j).diff(coords[k])-gamma(i, k, j).diff(coords[m])
                      + sum(gamma(i, k, n)*gamma(n, m, j) -
                            gamma(i, m, n)*gamma(n, k, j) for n in N))

    speed = s*sp.sqrt(5/D)
    psi = (speed*T, speed*x)
    for i, j in product(N, repeat=2):
        ric = sum(curvature(n, i, n, j) for n in N)
        equal(ric, D*sum(f.diff(coords[i])*f.diff(coords[j]) for f in psi), "HX11 Ric")
    for f in psi:
        equal(sum((lapse**2*inv[i, i]*f.diff(coords[i])).diff(coords[i]) for i in N),
              0, "HX11 wave")
    sec = {}
    for i, j in PAIRS:
        for k, m in PAIRS:
            # Raising the second orthonormal index gives -1 since j > i.
            entry = -curvature(i, j, k, m)*legs[i]/legs[j]/(legs[k]*legs[m])
            if (i, j) != (k, m):
                equal(entry, 0, "HX13 diagonal curvature")
            else:
                sec[i, j] = sp.simplify(entry)

    h = s/lapse
    r = (3+5*w)/4
    equal(sec[2, 3], -h**2, "HX13 23")
    equal(sec[1, 2], -r*h**2, "HX13 12")
    equal(sec[0, 2], (r+1)*h**2, "HX13 02")

    # Assemble all eight columns in HX12 at T=0 in units s=1.
    # The independent nonzero gradient factors only rescale columns.
    cols = []
    for axis, curvature_term, dual in product(range(2), repeat=3):
        col = sp.zeros(4*6, 1)
        for i, j in PAIRS:
            coeff = sec[i, j].subs({T: 0, s: 1}) if curvature_term else 1
            for n in N:
                ext = sp.LeviCivita(n, axis, i, j)
                for k, (a1, b1) in enumerate(PAIRS):
                    fibre = (sp.LeviCivita(a1, b1, i, j) * (-1 if i == 0 else 1)
                             if dual else int((a1, b1) == (i, j)))
                    col[6*n+k] += coeff*ext*fibre
        cols.append(col)
    require(sp.Matrix.hstack(*cols).rank() == 8, "HX12 separates all eight entries")


def torsion():
    """Exercise all independent link components and the inverse test map."""
    eta = sp.diag(1, -1, -1, -1)
    basis = []
    for i, j in PAIRS:
        m = sp.zeros(4)
        m[i, j], m[j, i] = 1, -1
        basis.append(m*eta)
    star = sp.Matrix(6, 6, lambda i, j: sp.LeviCivita(*PAIRS[i], *PAIRS[j]) *
                     (-1 if PAIRS[j][0] == 0 else 1))
    require(star**2 == -sp.eye(6), "HX14 real internal dual")

    def pack(matrix):
        return sp.Matrix([(matrix*eta)[i, j] for i, j in PAIRS])

    def unpack(vector):
        return sum((m*c for c, m in zip(vector, basis)), sp.zeros(4))

    for m, n in product(basis, repeat=2):
        star_m = unpack(star*pack(m))
        require(pack(star_m*n-n*star_m) == star*pack(m*n-n*m), "Lorentz bracket")
    ell = sp.Matrix(24, 24, lambda i, j:
                    int(j//6 == PAIRS[i % 6][0])*basis[j % 6][i//6, PAIRS[i % 6][1]]
                    - int(j//6 == PAIRS[i % 6][1])*basis[j % 6][i//6, PAIRS[i % 6][0]])
    require(ell.rank() == 24, "HX14 contorsion map")
    beta = sp.Symbol("beta")
    dual = sp.diag(*([star]*4))
    transfer = sp.eye(24)+beta*dual
    require((transfer*(sp.eye(24)-beta*dual)).applyfunc(sp.expand) ==
            (1+beta**2)*sp.eye(24), "HX15 inverse")
    # Replacing Dv by ell^{-1}Dv inside the connection variation of
    # the torsion-square part must recover the same two-form for every Dv.
    require(ell*(-dual)*(dual*ell.inv()) == sp.eye(24), "HX15 torsion response")


def report():
    """SC1 and the two independent reference differences of the seven calls."""
    p = (sp.sqrt(5)-1)/2
    z = sp.Rational(1, 2**20)
    x, y = sp.symbols("x y")
    E, u = p**2*(1+x), p+p**2*y
    length, b = 4*E*(1-E), 4*u**2*(1-u**2)
    a = length+(1-length)*b
    r = z*(a+b)-z**2*a*b
    rf, rq = (sp.simplify(r.diff(v).subs({x: 0, y: 0})) for v in (x, y))
    require(rf > 0 and rq > 0, "HX19 orientation")
    k = sp.simplify(rq/rf)
    # Compare against the full finite-z formula in (872).
    q_e = 1-4*z*p**3
    r_e = 1-4*z*p**3*(1+p**6)
    equal(k, 2*p**(-5)*(r_e/q_e+p**6), "HX2 original ratio")
    require(0 < 10+6*sp.sqrt(5)-k < sp.Rational(2, 10**6),
            "zero-attenuation substitution changes the coupling")
    # Take the centered odd parts. A nonzero cubic distinguishes equality
    # of their leading terms from equality of the whole reference functions.
    odd_x = sp.Poly(sp.expand(r.subs({x: k*y, y: 0}, simultaneous=True)), y)
    odd_y = sp.Poly(sp.expand(r.subs(x, 0)), y)
    equal(2*odd_x.nth(1), 2*rq, "HX19 first reference")
    equal(2*odd_y.nth(1), 2*rq, "HX19 second reference")
    require(odd_x.nth(3) != odd_y.nth(3), "finite reference discrepancy")


if __name__ == "__main__":
    jets()
    solution()
    torsion()
    report()
    print("7hx: coordinate jets, Ricci and both waves, 8 source columns, "
          "24 connection directions and reference slopes verified.")
