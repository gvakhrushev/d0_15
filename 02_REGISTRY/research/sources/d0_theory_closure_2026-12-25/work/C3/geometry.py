"""Independent algebra checks for C3. Construct the four-dimensional tensor directly."""

from functools import lru_cache
from itertools import product

import sympy as sy


def equal(actual, expected=0):
    residue = sy.factor(sy.trigsimp(sy.cancel(actual - expected)))
    if residue != 0:
        raise AssertionError(residue)


def einstein(x, g, expected):
    """All 16 covariant components, without using dust or vacuum evolution."""
    indices = range(4)
    inv = g.inv()

    @lru_cache(None)
    def christ(i, j, k):
        return sy.cancel(sum(inv[i, a] * (
            g[a, j].diff(x[k]) + g[a, k].diff(x[j]) - g[j, k].diff(x[a])
        ) for a in indices if inv[i, a] != 0) / 2)

    def ricci(i, j):
        d = sum(christ(k, i, j).diff(x[k]) - christ(k, i, k).diff(x[j])
                for k in indices)
        c = sum(christ(k, i, j)*christ(l, k, l) - christ(k, i, l)*christ(l, j, k)
                for k, l in product(indices, repeat=2))
        return sy.cancel(sy.trigsimp(d + c))

    ric = sy.Matrix(4, 4, ricci)
    scalar = sy.cancel((inv * ric).trace())
    for i, j in product(indices, repeat=2):
        equal(ric[i, j] - scalar*g[i, j]/2, expected[i, j])
    return christ


def spherical():
    t, z, th, ph = sy.symbols("t z theta phi")
    radius = sy.Function("R")(t, z)
    d = sy.Function("D")(z)
    u, rz = radius.diff(t), radius.diff(z)
    g = sy.diag(-1, rz**2/d, radius**2, radius**2*sy.sin(th)**2)
    mass2 = radius*(1 + u**2 - d)
    pressure = 2*radius*u.diff(t) + 1 + u**2 - d
    theta = -pressure.diff(z)/(2*radius*rz)
    target = sy.diag(mass2.diff(z)/(radius**2*rz), -g[1, 1]*pressure/radius**2,
                     theta*g[2, 2], theta*g[3, 3])
    conn = einstein((t, z, th, ph), g, target)
    # Outward normal covector R_z dz / sqrt(D).
    for i, j in product((0, 2, 3), repeat=2):
        equal(-conn(1, i, j)*rz/sy.sqrt(d),
              g[i, j]*sy.sqrt(d)/radius if i == j and i != 0 else 0)
    print("LTB  G_ab 16/16   K_ij 9/9   arbitrary R(t,z), D(z)")


def vacuum_and_boundary():
    v, s, th, ph, m = sy.symbols("v s theta phi m", positive=True)
    f = 1 - 2*m/s
    g = sy.diag(-f, 0, s**2, s**2*sy.sin(th)**2)
    g[0, 1] = g[1, 0] = 1
    conn = einstein((v, s, th, ph), g, sy.zeros(4))
    energy = sy.Symbol("E", positive=True)
    w = sy.Symbol("w", real=True)
    replace = {m: s*(1 - energy**2 + w**2)/2}
    vb = 1/(energy - w)
    p = vb/energy
    jac = sy.eye(4)
    jac[0, 0], jac[0, 1] = 1/energy, p
    outer = sy.diag(-1 + w**2/energy**2, 1/energy**2, s**2,
                    s**2*sy.sin(th)**2)
    outer[0, 1] = outer[1, 0] = -w/energy**2
    for x in (jac.T*g*jac - outer).subs(replace):
        equal(x)
    vel = sy.Matrix([vb, w, 0, 0])
    norm_cov = sy.Matrix([-w, vb, 0, 0])
    equal((norm_cov.T*vel)[0])
    equal((norm_cov.T*g.inv()*norm_cov)[0].subs(replace), 1)
    equal((g.inv()*norm_cov)[1].subs(replace), energy)
    acc = vel.diff(w)*(-m/s**2)
    basis = [vel, sy.eye(4)[:, 2], sy.eye(4)[:, 3]]
    for i, j in product(range(3), repeat=2):
        deriv = sy.Matrix([sum(conn(k, a, b)*basis[i][a]*basis[j][b]
                               for a, b in product(range(4), repeat=2))
                           for k in range(4)])
        if i == j == 0:
            deriv += acc
            for x in deriv:
                equal(x.subs(replace))
        k_expected = energy*s*[0, 1, sy.sin(th)**2][i] if i == j else 0
        equal(-(norm_cov.T*deriv)[0].subs(replace), k_expected)
    # Wrong mass at the same S,w cannot keep the angular curvature.
    dm = sy.Symbol("dm")
    equal((s**2*(f.subs(m, m + dm) + w**2 - energy**2)).subs(replace), -2*s*dm)
    print("EF   G_ab 16/16   K_ij 9/9   metric 16/16   acceleration 4/4")
    print("Changing m by dm at fixed S,w: jump in (K_theta theta)^2 = -2*S*dm")


def slice():
    x = sy.Symbol("x", positive=True)
    psi = sy.Function("psi")(x)
    sigma = sy.Symbol("sigma")
    rad = x*psi**2
    gamma = rad.diff(x)/psi**2
    mass = rad*(1 - gamma**2)/2
    laplace = {psi.diff(x, 2): -2*psi.diff(x)/x - 2*sy.pi*sigma}
    equal(mass.diff(x).subs(laplace), 4*sy.pi*sigma*psi**(-5)*rad**2*rad.diff(x))
    equal(mass.diff(x).subs(laplace)/gamma, 4*sy.pi*sigma*psi*x**2)
    mu = sy.Symbol("mu", positive=True)
    equal(mass.subs(psi, 1 + mu/(2*x)).doit(), mu)
    print("B19  dM/dR, dM/Gamma and exterior mass: 3/3")


if __name__ == "__main__":
    spherical()
    vacuum_and_boundary()
    slice()
