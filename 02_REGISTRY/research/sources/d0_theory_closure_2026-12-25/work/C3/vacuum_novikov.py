"""Check the Schwarzschild reference for replacing the normal observers."""

import mpmath as mp
import sympy as sy


def identities():
    # Differentiate on (v, R, R_*, F, E) with the constraints holding.
    v, r, z, f, e = sy.symbols("v R Z F E", positive=True)
    a = (r+3*v*f/2)/z

    def dt(u):
        return u.diff(v)-f*u.diff(r)+u.diff(f)/r**2

    def drho(u):
        return e*u.diff(z)+a*e*u.diff(r)-dt(a)*e*u.diff(f)+u.diff(e)/z**2

    def reduce(u):
        num = sy.fraction(sy.cancel(u))[0]
        num = sy.rem(num, e**2-(1-2/z), e)
        num = sy.rem(num, f**2-(2/r-2/z), f)
        if sy.factor(num) != 0:
            raise AssertionError(sy.factor(num))

    reduce(dt(dt(a))-2*a/r**3)
    reduce(1/z**2+dt(a)*f-a/r**2)
    reduce(e**2-f**2-1+2/r)
    reduce(drho(dt(r))-dt(drho(r)))
    # Vacuum expansion and radial derivative of log a in a unit frame.
    theta = dt(a)/a-2*f/r
    reduce(dt(theta)+(dt(a)/a)**2+2*f**2/r**2)
    w = 1/a
    b = v*w/(z*sy.sqrt(r))
    j = f*sy.sqrt(r)
    pstar = j*w/(2*z)+3*b/(2*r)
    rhs = e*((1-r*w/z)*w/z-3*b*pstar/2-3*b*j*w/(2*z))
    reduce(drho(a)/a**2-rhs)
    print("Exact reference: Ricci equations, radial commutation, focusing and D log(a) OK.")


def label(q):
    root = mp.sqrt(1+q*q)
    rs = 2*(1+q*q)
    rho = 2*(q*root+mp.asinh(q))
    return rs, rho, q/root, (q+root)**2/2


def arrival(q):
    return (1+q*q)**mp.mpf("1.5")*(2*mp.atan(q)+2*q/(1+q*q))


def crossing(q):
    """Evaluate at a new label by solving the parametric time equation."""
    v = arrival(q)
    delta = mp.mpf("1e-13")

    def along(u):
        rs, rho, en, iso = label(u)
        # The reference equation is solved even for a shifted label.
        rhs = v/mp.sqrt(rs**3/8)
        angle = mp.findroot(lambda x: x+mp.sin(x)-rhs, 2*mp.atan(q))
        radius = rs*mp.cos(angle/2)**2
        f = mp.sqrt(2/rs)*mp.tan(angle/2)
        pole = (radius+mp.mpf("1.5")*v*f)/rs
        plus = 2*(en-f)/radius
        minus = -2*(en+f)/radius
        return rho, radius, pole, plus, minus, iso

    rho, radius, a, plus, minus, iso = along(q)
    left, right = along(q-delta), along(q+delta)
    dtheta = (right[3]-left[3])/(a*(right[0]-left[0]))
    speed = (right[0]-left[0])/(arrival(q+delta)-arrival(q-delta))
    if (abs(radius-2) > mp.mpf("1e-45") or abs(plus) > mp.mpf("1e-45") or
            (q and not minus < 0) or abs(dtheta-mp.mpf("0.25")) > mp.mpf("1e-16") or
            abs(a*speed-1) > mp.mpf("1e-16")):
        raise AssertionError((q, v, radius, plus, minus, dtheta, a*speed))

    def cut(u):
        rs = label(u)[0]
        angle = 2*mp.acos(1/mp.sqrt(rs))
        return mp.sqrt(rs**3/8)*(angle+mp.sin(angle))

    rs = label(q)[0]
    end = cut(q)
    coeff = (1+mp.mpf("1.5")*end*mp.sqrt(2-2/rs))/rs
    tilt = abs(cut(q+delta)-cut(q-delta))/((right[0]-left[0])*coeff)
    if tilt >= mp.sqrt(mp.mpf("0.5")) or end-v < 1/mp.sqrt(2):
        raise AssertionError((q, end-v, tilt))
    return [v, iso, minus, dtheta, tilt]


def run():
    identities()
    mp.mp.dps = 65
    print("Schwarzschild m=1; q is the initial radial label. R=2, theta+ = 0.")
    print("  q       t/m          initial r     theta-     D theta+   tilt at R=1")
    for label0 in ("0", "0.125", "0.5", "1", "2", "4", "8", "16"):
        q = mp.mpf(label0)
        row = crossing(q)
        print("%6s   %12.5f    %10.5f    %+.6f   %.6f   %.6f" %
              (label0, *[float(x) for x in row]))
    print("Finite differences: errors in D theta+ and a*d(rho+)/dv < 1e-16.")
    print("The original throat label q=0 reaches R=0 at t/m=pi.")


if __name__ == "__main__":
    run()
