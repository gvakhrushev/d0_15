"""Smooth matching: a symbolic identity and a sampled transition through rest."""

import numpy as np
from scipy.integrate import cumulative_trapezoid, trapezoid
from scipy.optimize import brentq
import sympy as sy

from refinement import LAM, require


def identity():
    e, w, es, ws, load, de = sy.symbols("E w E_s w_s m_s2 error")
    a = 1/e
    b = 1/(e*(e-w))
    # Differentiate at fixed s. Perturb the equation for w_t as a control.
    dt_b = b.diff(e)*(-w*es) + b.diff(w)*(-w*ws-load+de)
    ds_a = a.diff(e)*es
    curl = sy.factor((dt_b-ds_a).subs(load, e*es-w*ws))
    require(curl.subs(de, 0) == 0 and sy.cancel(curl-de/(e*(e-w)**2)) == 0,
            "integrability")
    jac = sy.Matrix([[a, b], [0, 1]])
    ef = sy.Matrix([[-e**2+w**2, 1], [1, 0]])
    ltb = sy.Matrix([[-1+w**2/e**2, -w/e**2], [-w/e**2, 1/e**2]])
    require((jac.T*ef*jac-ltb).applyfunc(sy.cancel) == sy.zeros(2), "pullback")
    print("Vacuum collar: exact metric and curl=0. Perturbing w_t gives", curl)


def orbit(t, p):
    """a(0,p)=1.2+p, a_t(0,p)=0. Derivatives in t and p."""
    initial = 1.2+p
    tau = t*np.sqrt(8*LAM/initial**3)
    theta = tau/2
    for _ in range(8):
        theta -= (theta+np.sin(theta)-tau)/(1+np.cos(theta))
    a = initial*(1+np.cos(theta))/2
    speed = -np.sqrt(2*LAM/initial)*np.tan(theta/2)
    return a, speed, (a-1.5*t*speed)/initial


def vacuum_derivative(t, q, p):
    s = q*orbit(t, p)[0]
    energy = np.sqrt(1-2*LAM*q*q/(1.2+p))
    es = LAM*q/(energy*(1.2+p)**2*orbit(t, p)[2])

    def B(time):
        label = brentq(lambda y: q*orbit(time, y)[0]-s, -0.25, 0., xtol=2e-14)
        e = np.sqrt(1-2*LAM*q*q/(1.2+label))
        w = q*orbit(time, label)[1]
        return 1/(e*(e-w))

    dt = 2e-5
    return abs((B(t+dt)-B(t-dt))/(2*dt) + es/energy**2)


def smooth():
    # A flat-ended smooth transition. The half-widths on either side agree.
    x = np.linspace(0, 1, 2049)
    y = 2*x-0.5
    chi = np.zeros_like(x)
    chi[y >= 1] = 1.
    inside = (y > 0) & (y < 1)
    right, left = np.exp(-1/y[inside]), np.exp(-1/(1-y[inside]))
    chi[inside] = right/(right+left)
    integral = cumulative_trapezoid(chi, x, initial=0)
    require(abs(integral[-1]-0.5) < 2e-14, "cutoff")
    b = 0.1
    print("    eta     m_inner/m    mu_collar/m    min(s_u/b)    fixed-s curl <")
    for eta in (0.1, 0.02, 0.004):
        q = 1-eta/2+eta*integral
        p = -eta/2+eta*(x-integral)
        energy = np.sqrt(1-2*LAM*(b*q)**2/(1.2+p))
        ratio = q[0]**3
        rest = 3*eta*trapezoid(q*q*chi/energy, x)
        require(abs(p[-1]) < 1e-12 and abs(q[-1]-1) < 1e-12, "outer")
        require((1-ratio)-1e-8 < rest < 2*eta, "collar mass")
        minimum = np.inf
        for t in (-1., 0., 1.):
            a, v, ap = orbit(t, p)
            radial = chi*a+q*(1-chi)*ap
            s, w = b*q*a, b*q*v
            minimum = min(minimum, radial.min())
            require(minimum > 0 and np.all((s > 0) & (energy > np.abs(w))), "regular")
            require(np.max(np.abs(energy**2-w**2 - (1-2*LAM*(b*q)**3/s))) < 1e-13,
                    "geometric mass")
        err = max(vacuum_derivative(t, b*q[0], -0.125) for t in (-1., 0., 1.))
        require(err < 1e-8, "fixed-s derivative")
        print("%8.3f   %11.8f   %11.8f     %10.7f    1e-8" %
              (eta, ratio, rest, minimum))


if __name__ == "__main__":
    identity()
    smooth()
