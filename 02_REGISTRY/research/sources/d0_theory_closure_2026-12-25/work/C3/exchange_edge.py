"""C3. Identities for the sharp edge, the second slice and its gauge."""
from fractions import Fraction as Q
from itertools import product
from math import fsum, sqrt

import sympy as s


def cap():
    x, l, u, c, r = s.symbols("x l u c r", positive=True)
    along = s.integrate(3*u**2-1, (u, -1, c))
    across = s.integrate(3*(1-u**2)/2-1, (u, -1, c))
    assert along == c**3-c and s.expand(along+2*across) == 0
    assert along.subs(c, 0) == 0
    # Untruncated ball just inside the edge. The punctured constant
    # density integral has zero Hessian in the interior, with PV convention.
    z = (l**2-x**2-r**2)/(2*x*r)
    primitive = s.integrate(s.expand((z**3-z)/r), r)
    value = primitive.subs(r, x+l)-primitive.subs(r, l-x)
    assert s.simplify(value) == 0
    exterior = primitive.subs(r, x+l)-primitive.subs(r, x-l)
    assert s.simplify(exterior-4*l**3/(3*x**3)) == 0
    print("cap eigenvalues verified. Full punctured ball gives 0 inside and 4*l^3/(3*x^3) outside in axial units")


def lattice(n):
    # Unit ball, all centers strictly inside. Positive radial weights up to the edge.
    # Show a true signed sum and absolute prices at a center one step from the edge.
    def terms():
        for i in range(1-n, n):
            for j in range(1-n, n):
                kmax = int(sqrt(max(0, n*n-i*i-j*j-1)))
                for k in range(-kmax, kmax+1):
                    dist2 = i*i+j*j+k*k
                    if dist2 >= n*n:
                        continue
                    x = i-n+1
                    r2 = x*x+j*j+k*k
                    if r2:
                        yield (2-dist2/(n*n))*(3*x*x-r2)/(r2*r2*sqrt(r2))

    positive, negative = [], []
    for value in terms():
        (positive if value >= 0 else negative).append(value)
    return (round(fsum(positive+negative), 5), round(fsum(positive)-fsum(negative), 5))


def matching():
    # Evaluate by pulling back both components first and differentiating the result.
    # A and B denote the exterior and interior radial factors on the seam.
    t, z, A, B, da, db, ax, bx, gamma, R, p = s.symbols("t z A B da db ax bx G R p")
    lam = (B+db*t)/(A+da*t)
    kappa, mu = s.symbols("kappa mu")
    tau = t+kappa*z**2/2
    x = lam*z+mu*z**2/2
    factor = A+da*tau+ax*x
    radius = R+p*tau+gamma*A*x
    jac = s.Matrix([tau, x]).jacobian([t, z])
    pulled = jac.T*s.diag(-1, factor**2)*jac
    axial = s.diag(pulled, radius**2)
    start = {z: 0, t: 0}
    assert s.simplify(axial.subs(start)-s.diag(-1, B**2, R**2)) == s.zeros(3)
    jump = axial.diff(z).subs(start) - s.diag(0, 2*B*bx, 2*R*gamma*B)
    sol = s.solve([jump[0, 1], jump[1, 1]], [kappa, mu], dict=True)[0]
    assert s.simplify(sol[kappa]-A**2*(B/A)*lam.diff(t).subs(t, 0)) == 0
    assert s.simplify(sol[mu]-(bx-ax*(B/A)**2)/A) == 0
    assert s.simplify(jump.subs(sol)) == s.zeros(3)
    assert s.simplify(jump[0, 1].subs(kappa, 0)) != 0
    # Second time derivative of the ratio at rest.
    hess, density, mass = s.symbols("hess density mass")
    outer = A+mass*A*t**2/R**3
    inner = outer-hess*t**2/(2*gamma*R**2)
    acc = s.diff(inner/outer, t, 2).subs(t, 0)
    assert s.simplify(acc.subs(hess, 4*s.pi*density*gamma*R**2*A)+4*s.pi*density) == 0
    print("seam. All 9 values and normal derivatives agree. Omitting time correction fails. Relative acceleration -4*pi*rho")


def gauge():
    # Independent Christoffel computation on exact non-diagonal data.
    g = s.Matrix([[-5, 1, 0, 2], [1, 4, 1, 0], [0, 1, 5, 1], [2, 0, 1, 3]])
    indices = range(4)
    f = [s.Matrix(4, 4, lambda i, j: (1+k)*(1+i+j)-i*j) for k in indices]

    def contracted(v, dv):
        a = v.inv()
        return a*s.Matrix([sum(a[i, j]*(dv[i][j, k]+dv[j][i, k]-dv[k][i, j])/2
                               for i, j in product(indices, repeat=2)) for k in indices])

    p = s.Matrix([0, s.Rational(1, 5), -s.Rational(1, 7), s.Rational(1, 3)])
    h = s.Matrix(4, 4, lambda i, j: (i+j+1 if i*j else 0))
    J = s.eye(4)
    J[0, :] += p.T
    v = J.T*g*J
    df = []
    for k in indices:
        dj = s.zeros(4)
        dj[0, :] = h[k, :]
        df.append(dj.T*g*J+J.T*g*dj+J.T*(f[k]+p[k]*f[0])*J)
    chart = J.inv()*contracted(g, f)
    chart[0] += (g.inv()*h).trace()
    assert contracted(v, df) == chart
    goal = s.Matrix([2, -1, 1, 5])
    adjust = (goal-chart)/v.inv()[0, 0]
    t = s.eye(4)[:, 0]
    push = t*(v*adjust).T+(v*adjust)*t.T
    assert push[1:, 1:] == s.zeros(3)
    assert contracted(v, [df[0]+push, *df[1:]]) == goal
    assert contracted(v, [df[0]-push, *df[1:]]) != goal
    print("tilted slice and all four gauge components verified. Spatial velocity unchanged, wrong sign fails")


def scales():
    nu = Q(1, 100)
    ell, split = Q(3), Q(5, 3)
    core = 4-nu
    outer = Q(10, 3)-nu + 2*(ell-split)
    weak = Q(11, 2)-nu
    assert min(core, outer, weak) == ell+1-nu
    assert Q(10, 3)-nu-ell < 1-nu
    assert ell-2 == 1
    print("fixed powers after subtracting the stationary field. First derivative", core-ell, "slice energy", ell-2)


if __name__ == "__main__":
    cap()
    pairs = [lattice(n) for n in (8, 16, 32, 48)]
    assert all(abs(a) < b for a, b in pairs)
    print("finite axial sums (signed, absolute), n=8,16,32,48", pairs)
    matching()
    gauge()
    scales()
