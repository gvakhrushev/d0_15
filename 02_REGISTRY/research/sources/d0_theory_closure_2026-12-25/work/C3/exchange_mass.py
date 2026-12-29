"""Identities for (332)-(355), with off-shell and distorted-sphere controls."""

import sympy as s


def balance():
    r, z, y, a, b, k = s.symbols("r Z Y A B k")
    u = a*z-b*y
    c = 1/r**2+z*y/2
    dr, dz, dy = r*u/2, k*z-z*u/2+b*c, -k*y-y*u/2-a*c
    energy = r*(1+r**2*z*y/2)/2
    variation = sum(energy.diff(x)*dx for x, dx in ((r, dr), (z, dz), (y, dy)))
    assert s.cancel(variation) == 0
    lapse = s.solve((dy-2*dr/r**2).subs(y, -2/r), k)[0]
    assert s.cancel(lapse-a*energy.subs(y, -2/r)/r**2) == 0
    # Hostile control. Drop the ingoing cross-focusing term in (342).
    assert s.cancel(variation+energy.diff(y)*a*c) != 0
    print("all normal directions: leading d(mass)=0, k=A*mass/r^2; missing term detected")


def christoffel(coords, g):
    d = range(len(coords))
    ig = g.inv()
    return [[[s.cancel(sum(ig[i, a]*(g[j, a].diff(coords[k])+g[k, a].diff(coords[j])
                                    -g[j, k].diff(coords[a]))/2 for a in d))
              for k in d] for j in d] for i in d]


def variable_mass():
    # Coordinates (advanced time, areal radius, cosine of polar angle, azimuth).
    v, r, x, phi = q = s.symbols("v r x phi")
    mass = s.Function("M")(v, r)
    f = 1-2*mass/r
    g = s.diag(-f, 0, r**2/(1-x*x), r**2*(1-x*x))
    g[0, 1] = g[1, 0] = 1
    ch = christoffel(q, g)

    def ric(i, j):
        return s.cancel(sum(ch[a][i][j].diff(q[a])-ch[a][i][a].diff(q[j])
                            + sum(ch[a][a][b]*ch[b][i][j]-ch[a][j][b]*ch[b][i][a]
                                  for b in range(4)) for a in range(4)))

    # These metric coefficients pass (333) for arbitrary smooth bounded M/r.
    assert s.cancel(ric(0, 0)+f*ric(0, 1)-2*mass.diff(v)/r**2) == 0
    assert s.cancel(ric(2, 2)*(1-x*x)-2*mass.diff(r)) == 0
    print("variable M(v,r): Ric_vv+f Ric_vr=2 M_v/r^2; (1-x^2) Ric_xx=2 M_r")

    # Independent computation on a non-round cut v=const, r=u(cos theta).
    m = s.symbols("m", positive=True)
    t, radius = s.symbols("t R", positive=True)
    harmonic = (3*x**2-1)/2
    u = radius+t*harmonic
    grad_sq = (1-x*x)*u.diff(x)**2
    change = {mass: m}
    metric = g.subs(change)
    fo = f.subs(change)
    n = s.Matrix([0, -1, 0, 0])
    ell = s.Matrix([1, (fo-grad_sq/r**2)/2, -(1-x*x)*u.diff(x)/r**2, 0])
    dirs = (s.Matrix([0, u.diff(x), 1, 0]), s.Matrix([0, 0, 0, 1]))
    assert s.cancel((ell.T*metric*n)[0]+1) == 0
    assert s.cancel((ell.T*metric*ell)[0]) == 0
    for tangent in dirs:
        assert s.cancel((tangent.T*metric*ell)[0]) == 0
        assert s.cancel((tangent.T*metric*n)[0]) == 0

    def expansion(normal):
        trace = 0
        for tangent in dirs:
            dav = s.Matrix([sum(tangent[j]*(normal[i].diff(q[j])+sum(
                ch[i][j][k].subs(change).doit()*normal[k] for k in range(4)))
                for j in range(4)) for i in range(4)])
            trace += (tangent.T*metric*dav)[0]/(tangent.T*metric*tangent)[0]
        return s.cancel(trace)

    y, z = expansion(n), expansion(ell)
    assert s.cancel(y+2/r) == 0
    assert s.cancel(z-fo/r+((1-x*x)*u.diff(x)).diff(x)/r**2-grad_sq/r**3) == 0

    def jet(expr):
        return sum(expr.diff(t, j).subs(t, 0)*t**j/s.factorial(j) for j in range(3))

    def sphere(expr):
        return s.integrate(s.expand(jet(s.cancel(expr).subs(r, u))), (x, -1, 1))/2

    r2 = sphere(r**2)
    meas = jet(s.sqrt(r2)/2*(1+r2/2*sphere(r**2*y)*sphere(r**2*z)/r2**2))
    hawk = jet(s.sqrt(r2)/2*(1+sphere(r**2*y*z)/2))
    assert s.cancel(meas-m+t**2*(5*radius+m)/(10*radius**2)) == 0
    assert s.cancel(hawk-m-3*t**2*m/(10*radius**2)) == 0
    print("r=R+t*P2(x): mass=m-(5R+m)t^2/(10R^2), Hawking=m+3m t^2/(10R^2) to order 2")


def clock():
    # Exact Schwarzschild under an arbitrary regular change V=V(v,r).
    v, r, m = s.symbols("v r m")
    advanced = s.Function("V")(v, r)
    dv, dr = advanced.diff(v), advanced.diff(r)
    f = 1-2*m/r
    p, q, j = dr/dv, -f*dv**2/2, dv*(1-f*dr/2)
    assert s.cancel(j-p*q-dv) == 0
    kv = s.cancel((j.diff(v)-q.diff(r)+q*p.diff(v))/(j-p*q))
    kr = p.diff(v)+p*kv
    factor = 1/dv
    for x, k in ((v, kv), (r, kr)):
        assert s.cancel(k+factor.diff(x)/factor-m*advanced.diff(x)/r**2) == 0
    assert s.cancel(1/factor-dv) == 0 and s.cancel(p/factor-dr) == 0
    print("arbitrary V(v,r): normalized A=dV, kappa=(m/r^2)dV, all second derivatives cancel")


if __name__ == "__main__":
    balance()
    variable_mass()
    clock()
