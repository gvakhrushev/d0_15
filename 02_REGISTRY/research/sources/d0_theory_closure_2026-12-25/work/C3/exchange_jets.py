"""Independent checks of (215)-(221), including a nonlinear vacuum jet."""

import sympy as s


def gauge():
    R, nu, q, H, K, dK, G, dG, j, dB = s.symbols("R nu q H K dK G dG j dB")
    f, big = 1-2*q, nu-2+6*q
    w = s.sqrt(f)
    B = f*(R*j/w-R**2*dG/2)
    Hnew = H-2*dB+2*q*B/(R*f)
    Knew, dKnew = K+nu*G/2-2*B/R, dK+nu*dG/2-2*dB/R+2*B/R**2
    rw = Knew+2*f*(Hnew-R*dKnew)/big
    raw = K+nu*G/2+2*(f*H-R*f*dK-nu*w*j)/big
    assert s.simplify(rw-raw) == 0
    assert s.simplify(rw-raw-2*nu*w*j/big) != 0
    print("change of angular and radial gauge cancels in (215); deleting j fails")


def vacuum():
    # Use a single regular solid quadrupole in (197), m=1.
    # Compute ADM acceleration to order two in the amplitude,
    # before any use of the master equation.
    z, w = s.symbols("z w", positive=True)
    Y = (3*z*z-1)/2
    grad = (1-z**2)*Y.diff(z)**2
    T = (1-z*z)*Y.diff(z, 2)/2  # theta-theta component of STF Hess Y

    def integral(a):
        return s.integrate(a, (z, -1, 1))

    assert integral(2*T*T) == 12*integral(Y*Y)
    a = integral(Y**3)/integral(Y*Y)
    b = integral(grad*Y)/integral(Y*Y)
    c = integral(T*T*Y)/integral(T*T)
    d = integral(grad*T)/integral(2*T*T)
    assert b == 3*a
    R = 2/(1-w*w)
    def ds(f):
        return s.diff(f, w)/R**2
    def master(H, j, K, G):
        return s.factor(R/3*(K+3*G+2*(w*w*H-R*w*ds(K)-6*w*j)/(4+6/R)))

    e = R**2*((1+w)/2)**5
    assert s.cancel(ds(ds(e))+2*w*ds(e)/R-6*e/R**2) == 0
    n = ds(w)
    H = s.factor(-4*w*n*ds(e)+4*w*w*ds(ds(e)))
    j = s.factor((-4*w*n*e+4*w*w*(ds(e)-w*e/R))/R)
    K = s.factor(4*w*n*ds(e)+4*w*w*(w*ds(e)/R-3*e/R**2))
    G = 4*w*w*e/R**2
    dd1 = master(H, j, K, G)
    target = w*(1+w)**5*(3*w+5)/(8*(7-3*w*w))
    assert s.cancel(dd1-target) == 0
    H2 = -a*e*H+w*w*(-8*a*ds(e)**2+4*b*e*e/R**2)
    j2 = a*(-e*j-12*w*w*e*ds(e)/R)/2
    K2 = -a*e*K+w*w*(4*a*ds(e)**2-2*b*e*e/R**2)
    G2 = -c*e*G-12*d*w*w*e*e/R**2
    dd2 = master(H2, j2, K2, G2)
    assert dd2.subs(w, s.Rational(1, 2)) != 0
    limits = [s.limit(dd2/(w*R**3), w, p, dir="-") for p in (0, 1)]
    assert limits == [-s.Rational(5, 12544), -s.Rational(4, 3)]
    # Quadratic initial displacement from the full conformal metric.
    d0 = master(6*a*e**2, 0, 6*a*e**2, 0)
    q = 1/R
    W = w**2*q**2*(16*(6+6*q)+36*q*q*(4+2*q))/(4+6*q)**2
    nonlinear = s.factor(dd2-w*ds(w*ds(d0))+W*d0)
    strength = s.limit(nonlinear/R**3, w, 1, dir="-")
    assert strength == s.Rational(8, 3)
    print("quadratic source divided by R^3 at m/R -> 0:", strength)
    print("ADM l=2: linear acceleration = -L(B_2), order two is nonzero")
    print("quadratic acceleration / (w R^3), horizon and infinity:", *limits)


def throat():
    t, m, y = s.symbols("t m y", positive=True)
    theta = s.Function("theta")(t)
    p = y*s.cosh(theta)
    k = -y*s.sinh(theta)
    assert s.simplify(p.diff(t)+theta.diff(t)*k) == 0
    assert s.simplify(k.diff(t)+theta.diff(t)*p) == 0
    assert s.simplify(p*p-k*k-y*y) == 0
    # At the throat: rho=m/2, d rho/ds=1/4, w_s=1/(4m).
    coeff = m*((m/2)**2/(8*m)+2*(m/2)/8)
    assert coeff == 5*m**2/32 and -16*coeff/7 == -5*m**2/14
    print("frozen sphere: (218) exact, gradient and minimal graph factors 5/32, -5/14")
    print("n t_*/h at m=h^3, k=1/(4m), P(0)=m^2, P(t_*)=1 in mass units")
    for n in (8, 16, 32, 64, 128):
        h = s.Rational(1, n)
        time = 4*h**3*s.acosh(h**-6)
        print(n, f"{float(time/h):.8f}")


if __name__ == "__main__":
    gauge()
    vacuum()
    throat()
