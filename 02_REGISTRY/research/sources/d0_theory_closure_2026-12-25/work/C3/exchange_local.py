"""Independent symbolic checks for the local curvature estimate (280)-(302)."""

from fractions import Fraction as F
from itertools import product

import sympy as sy


def gauge():
    # A genuine change x -> x+epsilon*xi in Minkowski space.
    # Test a quadratic jet at the origin in 4 dimensions, including boosts.
    x = sy.symbols("x0:4")
    indices = range(4)
    eta = sy.diag(-1, 1, 1, 1)
    pairs = [(i, j) for i in indices for j in indices if i < j]
    jet = lambda k, i, j: (7*k+11*min(i, j)+13*max(i, j)+k*i*j+1) % 17 - 8
    xi = sy.Matrix([sum(jet(k, i, j)*x[i]*x[j]/2
                        for i, j in product(indices, repeat=2)) for k in indices])
    B = xi.jacobian(x)
    H = eta*B+B.T*eta
    Q = B.T*eta*B
    C = {(i, a, b): eta[i, i]*(H[i, b].diff(x[a])+H[i, a].diff(x[b])
                                -H[a, b].diff(x[i]))/2
         for i, a, b in product(indices, repeat=3)}
    assert all(C[i, a, b] == jet(i, a, b) for i, a, b in C)

    def curv(V, a, b, c, d):
        return (V[a, d].diff(x[b], x[c])+V[b, c].diff(x[a], x[d])
                -V[a, c].diff(x[b], x[d])-V[b, d].diff(x[a], x[c]))/2

    def quadratic(a, b, c, d):
        return sum(eta[i, i]*(C[i, b, c]*C[i, a, d]
                              -C[i, b, d]*C[i, a, c]) for i in indices)

    tested = 0
    for (a, b), (c, d) in product(pairs, repeat=2):
        assert curv(H, a, b, c, d) == 0
        assert curv(Q, a, b, c, d)+quadratic(a, b, c, d) == 0
        tested += 1
    # At n=e1 the first and second flat projections use exactly these components.
    raw = (-curv(Q, 2, 3, 2, 3), curv(Q, 2, 3, 1, 0))
    assert all(value != 0 for value in raw)
    print("pure coordinate jet:", tested, "component pairs cancel, raw sectional/mixed =", raw)


def pressure():
    R, nu = sy.symbols("R nu", positive=True)
    A, b, c, S, Z = sy.symbols("A beta c S Z")
    mu, weight = nu-2, nu*(nu-2)
    k = -weight/4
    w, x, u = A/k, nu*b/(R*k), -nu*c/(R*k)
    p, y = nu*(mu*S/2-A/2-b)/(R**2*k), nu*(c-mu*Z/2)/(R**2*k)
    D = (x*x+u*u)/R+nu*w*x/R**2+nu*w*w/(2*R**3)
    C = u*(2*x/R+nu*w/R**2)
    dt = sum(C.diff(a)*v/R for a, v in
             zip((A, b, c), (-nu*c, c-mu*Z/2, A/2+b-mu*S/2)))
    normal = (-A*A+weight*(S*S+Z*Z))/(2*R**4)
    pi = (p*p+y*y-nu*u*u/R**2)/2
    err = normal-weight*(pi+(dt+D/R)/2)/4
    assert sy.cancel(err) == 0
    assert sy.cancel(normal-weight*(pi+dt/2)/4) != 0
    assert sy.cancel(normal-weight*(pi+D/(2*R))/4) != 0
    print("all l>=2 radial pressure: time derivative and D/R have coefficient +1/8")

    t = sy.Symbol("t")
    f, V, Fw = [sy.Function(z)(R) for z in ("f", "V", "Fw")]
    phi = sy.Function("phi")(R, t)
    u = phi.diff(t)
    p = u.diff(t)
    y = f*u.diff(R)
    source = p.diff(t)/f-y.diff(R)+V*u
    e = ((p*p+y*y)/f+V*u*u)/2
    j = -p*y
    pi = (p*p+y*y-f*V*u*u)/2
    div = (e+Fw*p*y/f).diff(t)+(j-Fw*pi).diff(R)
    bulk = Fw.diff(R)*pi-Fw*(f*V).diff(R)*u*u/2
    assert sy.expand(div+bulk-(p+Fw*y)*source) == 0
    flat = {V: nu/R**2, f: 1, Fw: R}
    assert sy.simplify((bulk-e).subs(flat).doit()) == 0
    print("master radial multiplier exact including source, flat F=R gives bulk=e")


def powers():
    # All exponents below refer to h. Direct substitutions include the h in (281).
    s, d = F(7, 5), F(13, 5)
    gain, shells, theta = 1-s, s-3, F(1, 3)
    price = {
        "outer": 1+3-3*s-gain,
        "core": 1+gain-3+d,
        "overlap_m": 1-gain+shells+2*(3-2*s),
        "overlap_neighbours": 1-gain+shells+2*(s-1),
        "no_calibration": 1-gain+shells,
        "interpolation": 1-gain+shells*(1-theta)-(1+gain)*theta,
    }
    price["absorbed"] = price["interpolation"]/(1-theta)
    assert price["outer"] == price["core"] == price["overlap_m"] == price["absorbed"] == F(1, 5)
    assert price["overlap_neighbours"] > price["absorbed"]
    assert price["no_calibration"] < 0 < price["interpolation"]
    print("h-weighted exponents:", ", ".join(f"{k}={v}" for k, v in price.items()))


if __name__ == "__main__":
    gauge()
    pressure()
    powers()
