"""Gauss curvature on a small sphere, exact variation and direct finite BL sums."""

import mpmath as mp
import numpy as np
import sympy as sy

from vacuum_cells import proper_mass, rods, tangential
from vacuum_spheres import reference, sites


def exact():
    # x=cos(theta).  Metric on the perturbed surface is E dx^2 + G dphi^2.
    # A scale factor multiplying (3*x^2-1)/2 represents one quadrupole.
    x, a, u = sy.symbols("x a u", real=True)
    y = (3*x**2-1)/2
    r = sy.Rational(1, 2)+u*a*y
    phi = 1+1/(2*r)+a*r**2*y
    # Area density normalized by the reference density 4.
    rel = phi**4*r**2*sy.sqrt(1+(1-x**2)*r.diff(x)**2/r**2)/4
    coeff = sy.factor(rel.diff(a, 2).subs(a, 0)/2)
    mean = sy.factor(sy.integrate(coeff, (x, -1, 1))/2)
    opt = sy.solve(mean.diff(u), u)[0]
    if opt != -sy.Rational(5, 56) or mean.subs(u, opt) != -sy.Rational(1, 280):
        raise AssertionError((mean, opt))
    # K = -d_x(G_x/sqrt(EG))/(2 sqrt(EG)).
    root = 4+a*sy.factor(4*rel.diff(a).subs(a, 0))
    g = (1-x**2)*(4+a*sy.factor((phi**4*r**2).diff(a).subs(a, 0)))
    k = -sy.diff(g.diff(x)/root, x)/(2*root)
    if sy.factor(4*k.diff(a).subs(a, 0)-y) != 0:
        raise AssertionError("curvature variation")
    # The Hessian of r^2 Y has norm squared 6.  It equals -m^2 Ric^o/2.
    mass_coeff = sy.factor(mean.subs(u, opt)/(2*6*4))
    if mass_coeff != -sy.Rational(1, 13440):
        raise AssertionError(mass_coeff)
    print("Quadrupole: radius response", opt, "area coefficient", mean.subs(u, opt),
          "d(4*K)/da=Y, mass coefficient", mass_coeff)


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def curvature(n):
    # Due to the inverse special conformal map the image of r=1/2
    # is an ordinary Euclidean sphere with a small shift of centre.
    mp.mp.dps = 45
    points, alpha, _ = sites(n)
    p = np.array([0.25, 0.25, 0.5])
    own, a_np = proper_mass(points, alpha, p)
    center = tuple(int(x*n) for x in p)
    others = []
    grad = [mp.mpf(0)]*3
    a = mp.mpf(1)
    for row in np.rint(points*n).astype(int):
        xyz = tuple(int(i) for i in row)
        w = 3/(4*mp.pi*n**3*(1+mp.mpf(dot(xyz, xyz))/n**2)**mp.mpf("2.5"))
        offset = tuple(mp.mpf(i-j)/n for i, j in zip(center, xyz))
        if xyz == center:
            m0 = w
            continue
        others.append((w, offset))
        s2 = dot(offset, offset)
        term = w/(2*mp.sqrt(s2))
        a += term
        for i in range(3):
            grad[i] -= term*offset[i]/s2
    m = m0*a
    if abs(float(m)/(own*a_np)-1) > 1e-12:
        raise AssertionError("mass")
    b = m0/a
    beta = [-b*u/a for u in grad]
    den = 1-dot(beta, beta)/4
    shift = [b*u/(4*den) for u in beta]
    radius = b/(2*den)

    def intrinsic(direction):
        unit = [i/mp.sqrt(dot(direction, direction)) for i in direction]
        dx = [u+radius*v for u, v in zip(shift, unit)]
        # Direct first and second normal derivatives of psi on that sphere.
        value, first, second = mp.mpf(1), mp.mpf(0), mp.mpf(0)
        g = [mp.mpf(0)]*3
        for wt, offset in others+[(m0, (0, 0, 0))]:
            v = [u+w for u, w in zip(dx, offset)]
            rr = dot(v, v)
            proj = dot(v, unit)
            c = wt/(2*mp.sqrt(rr))
            value += c
            first -= c*proj/rr
            second += c*(3*proj*proj/rr-1)/rr
            for j in range(3):
                g[j] -= c*v[j]/rr
        # Surface Laplacian = -psi_nn - 2*psi_n/r, as psi is harmonic.
        laplog = (-second-2*first/radius)/value-(dot(g, g)-first**2)/value**2
        return (1/radius**2-2*laplog)/value**4 - 1/(4*m*m)

    long = intrinsic((1, 1, 2))
    cross = intrinsic((1, -1, 0))
    # No fit to the continuum in either area or curvature.
    r = np.linalg.norm(p)
    r0, acc, _, psi = reference(r)
    rho = float(m0)*n**3/psi**5
    # Use finite initial lengths and mass in the curvature prediction.
    g, g2 = rods(points, alpha, p-0.5/n, 1/n)
    scale, scale2 = tangential(g, g2, p)
    finite_rho = float(m)*n**3/np.sqrt(np.linalg.det(g))
    estimate = 16*float(cross)-4*np.pi*finite_rho/3
    target = (acc/r0+4*np.pi*rho/3)/16
    return np.array([float(long), float(cross), target, estimate, scale2/scale, acc/r0])


def run():
    exact()
    print("45 digits; k=K-1/(4*m^2) on the image of the reference sphere.")
    print(" n    k_parallel    k_perp       limit_perp   acc/R(curv)  acc/R(rods)  dust")
    rows = []
    for n in (4, 8, 12, 16):
        row = curvature(n)
        rows.append(row)
        print("%2d    %+.7f   %+.7f   %+.7f   %+.7f   %+.7f   %+.7f" %
              (n, *row), flush=True)
    def errors(row):
        a, b, c, d, e, f = row
        return np.abs([a+2*c, b-c, d-f, e-f])
    if not np.all(errors(rows[-1]) < errors(rows[0])):
        raise AssertionError("curvature comparison")


if __name__ == "__main__":
    run()
