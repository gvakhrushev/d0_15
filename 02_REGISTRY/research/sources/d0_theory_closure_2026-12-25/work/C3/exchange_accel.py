"""Exterior moments (1777)-(1795). Algebra, sphere integrals and B19 data only."""

from math import comb, pi
import numpy as np
import sympy as s


def exact():
    # The actual chain rule between observers, including the tilt of z^0.
    S, r, e = s.symbols("S r e", real=True)
    A, m = s.symbols("A m", positive=True)
    grad = s.Matrix(s.symbols("g0:3", real=True))
    a, n = A**2, A**-2
    ell = -2*grad/A**3
    b = ell/a
    c = s.zeros(4)
    c[0, 1:] = b.T
    c[1:, 0] = b
    eta = s.diag(-1, 1, 1, 1)
    assert c.T*eta+eta*c == s.zeros(4)
    # x=p and times scaled by e. At p, dZ=a I exactly.
    def jac(t):
        j = s.diag(n, a, a, a)
        j[0, 1:] = e*(S-t)*ell.T
        j[1:, 0] = n*b*e*(S-t)
        return j

    j0, jr = jac(0), jac(r)
    j = (jr-j0)*j0.subs(e, 0).inv()
    assert (j+e*r*c).applyfunc(s.cancel) == s.zeros(4)
    assert (jr.T*eta*jr).diff(e).subs(e, 0).applyfunc(s.cancel) == s.zeros(4)
    p = s.Matrix([m, 0, 0, 0])
    shift = s.Matrix([e*n*r, *(n*b*(e*r)**2/2)])
    angular = p*shift.T-shift*p.T
    mom = (s.eye(4)+j)*p
    ang = (s.eye(4)+j)*angular*(s.eye(4)+j).T
    accurate = s.eye(4)+j+j**2/2
    second = accurate*angular*accurate.T
    acc = 2*grad/A**9
    for k in range(3):
        error = s.Poly(s.expand(-ang[0, k+1]/(m*a) - (e*r)**2*acc[k]/2), e)
        assert all(error.nth(j) == 0 for j in range(4)) and error.nth(4) != 0
        # The degree-4 term is spurious if only the linear boost is kept.
        assert s.cancel((second[0, k+1]-angular[0, k+1]).expand().coeff(e, 4)) == 0
        assert s.cancel(n*mom[k+1]/(m*a) - e*r*acc[k]) == 0
    print("observer jet, zero linear metric, D/m and P/m jets: F=2*grad(U)/A^9")
    # Verify the surface form for a non-Lorentz linear transformation.
    h = s.Matrix([[3,1,1,0],[0,2,0,1],[1,2,1,0],[0,1,0,2]])
    jdet = h.det()
    assert jdet > 1
    surface = s.Matrix([3, -2, 1, 4])
    t = s.Matrix(4, 4, lambda i, k: 2*i*k+i+k+1)
    old = t*surface
    new = h*t*h.T/jdet**2 * h.cofactor_matrix()*surface
    assert new == h*old/jdet and new != h*old
    print("slice density det", jdet, "exact, missing 1/det rejected")


def displaced():
    # Surface enclosing a translated weak pole, w=m/(2 |Z-d ez|).
    # The linear B is 8w I. Check a sphere NOT centered at the pole.
    u, weights = np.polynomial.legendre.leggauss(48)
    d, m, R = .21, .034, .8
    rho = np.sqrt(d*d+R*R-2*R*d*u)
    B, dn = 4*m/rho, -4*m*(R-d*u)/rho**3
    energy = -R**2*np.dot(weights, dn)/8
    first = -R**2*np.dot(weights, R*u*dn-u*B)/8
    wrong = -R**2*np.dot(weights, R*u*dn)/8
    assert abs(energy-m)+abs(first-m*d) < 1.e-14
    assert abs(wrong/(m*d)-2/3) < 1.e-12
    print(f"translated pole: D/E={first/energy:.6f}, missing B term={wrong/energy:.6f}")


def initial():
    # Exact radial integral of 0.1*(1-r^2)^8 for the smooth comparison field.
    p = .25
    inside = sum((-1)**k*comb(8,k)*p**(2*k+3)/(2*k+3) for k in range(9))
    psi = 1+2*pi*.1*(inside/p + (1-p*p)**9/18)
    grad = -2*pi*.1*inside/p**2
    target = 2*grad/psi**9
    print(f"continuum F_x({p})={target:.9f}")
    errs = []
    for n in (8, 12, 16, 24, 32, 48):
        # One plane at a time. Include all other punctures, no radial replacement.
        u, v = np.mgrid[1-n:n, 1-n:n]
        yz = u*u+v*v
        reg, gx, count = 1., 0., 0
        for j in range(1-n, n):
            good = (j*j+yz < n*n)
            count += int(np.count_nonzero(good))
            dx = j/n-p
            dist2 = dx*dx+yz/n**2
            use = good & (dist2>0)
            alpha = .1/n**3 * (1-(j*j+yz[use])/n**2)**8
            c = alpha/(2*np.sqrt(dist2[use]))
            reg += float(c.sum())
            gx += float((dx*c/dist2[use]).sum())
        finite = 2*gx/reg**9
        errs.append(abs(finite-target))
        print(f"n={n:2d} holes={count:6d} F_x={finite:.9f} n*error={n*errs[-1]:.7f}")
        assert target < 0 and finite < 0 and n*errs[-1] < .1
    assert all(x>y for x,y in zip(errs, errs[1:]))


if __name__ == "__main__":
    exact()
    displaced()
    initial()
