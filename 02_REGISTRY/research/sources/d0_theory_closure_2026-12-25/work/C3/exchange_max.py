"""Algebra and an independent null-flow check of (859)–(878)."""
import numpy as np
import sympy as s
from scipy.integrate import solve_ivp


def initial():
    # At any regular point of the Brill–Lindquist slice the flat trace is zero.
    f = s.Symbol("f", positive=True)
    b = s.Matrix(s.symbols("b:3", real=True))
    H = s.diag(s.Symbol("x"),s.Symbol("y"),-s.Symbol("x")-s.Symbol("y"))
    w = 1/f
    laplace = s.diff(f**2*w.diff(f),f)*b.dot(b)+f**2*w.diff(f)*s.trace(H)
    assert laplace == 0
    # For Q(N) the flux at a puncture through its sphere points inward.
    r,m,F = s.symbols("r m F",positive=True)
    g = F + m/(2*r)
    flux = 4*s.pi*r**2*g**2*(1/g).diff(r)
    assert s.simplify(flux-2*s.pi*m)==0
    assert s.limit(flux/g,r,0)==0 and s.limit(flux/g,r,s.oo).subs(F,1)==2*s.pi*m
    print("859-869: initial lapse 1/f, Q=2*pi*M, inner boundary term zero")


def angular():
    # Direct solid angle integral (independent beta integrals of monomials).
    x = s.symbols("u:3")
    v = s.Matrix(x)
    c,d,a,b,e,n = s.symbols("c d a b e n")
    K = s.Matrix([[c,a,b],[a,d,e],[b,e,-c-d]])
    D = s.Matrix(s.symbols("l:3"))
    A = v.dot(D)+n*v.dot(K*v)
    terms = s.Poly(A**2,*x).terms()
    mean = 0
    for ex, coeff in terms:
        if any(i%2 for i in ex):
            continue
        mean += coeff*s.prod(s.factorial2(i-1) for i in ex)/s.factorial2(sum(ex)+1)
    assert s.expand(mean-D.dot(D)/3-2*n**2*s.trace(K*K)/15)==0
    assert s.Rational(9,4)*16/3==12
    print("874,876: angle moments 1/3 and 2/15, coefficient 12*pi exact")


def stationary():
    # Local stationary maximal Schwarzschild patch, r>2, M=1.
    # The shift transports the labels. No global lapse boundary values used.
    r,u,c = s.symbols("r u c",positive=True)
    A = s.sqrt(1-2/r+c*c/r**4)
    shift = A*c/r**2
    K1 = s.factor((-2*shift.diff(r)+2*shift*A.diff(r)/A)/(2*A))
    K2 = -shift/(A*r)
    Ksq = K1**2+2*K2**2
    assert s.simplify(K1+2*K2)==0
    # Warped product dr^2/A^2 + r^2 dOmega^2.
    assert s.simplify(2*(1-A*A)/r**2-4*A*A.diff(r)/r-Ksq)==0
    assert s.simplify(A/r**2*s.diff(r**2*A*A.diff(r),r)-A*Ksq)==0
    # In the principal basis D_t K on the diagonal is just -shift*d_r K.
    E1 = (-shift*K1.diff(r)+A*K1**2-A*(A*A.diff(r)).diff(r))/A
    E2 = (-shift*K2.diff(r)+A*K2**2-A**2*A.diff(r)/r)/A
    assert s.simplify(E1-2/r**3)==0 and s.simplify(E2+1/r**3)==0
    print("866,870: maximal slice, R=K^2, lapse, radial +2/r^3 and tangential -1/r^3")

    # Start with the canonical Hamiltonian, not with the redshift formula.
    p,l = s.symbols("p l",real=True)
    en = s.sqrt(A*A*p*p+l*l/r**2)
    ham = A*en-shift*p
    def deriv(f):
        return f.diff(r)*ham.diff(p)-f.diff(p)*ham.diff(r)
    def reduce(f):
        # Substitute p=u/A and l^2=r^2(1-u^2), fixing initial energy to one.
        return s.factor(f.subs({p:u/A,l:r*s.sqrt(1-u*u)}))
    dr = reduce(deriv(r))
    du = reduce(deriv(A*p/en))
    a = A*A.diff(r)*u+A*(K1*u*u+K2*(1-u*u))
    assert s.simplify(reduce(deriv(en))+a)==0
    rho = r*r/A
    assert s.simplify(((rho*dr).diff(r)+(rho*du).diff(u))/rho-3*a)==0
    print("873,875: canonical energy derivative and divergence 3*a exact")
    return r,u,c,A,shift,s.Matrix([dr,du]),rho


def scattering(terms):
    # Check (875) through independently evolved infinitesimal variations.
    # Symmetry rotations preserve Haar measure on the other three angles.
    r,u,c,A,shift,velocity,rho = terms
    H = A-shift*u/A
    coeff = s.lambdify([r,u,c], list(velocity)+list(velocity.jacobian([r,u])), "numpy")
    data = s.lambdify([r,u,c], [H,rho], "numpy")
    for tilt in [-1.1,0.0,1.1]:
        def rhs(t,z):
            v = np.array(coeff(z[0],z[1],tilt))
            return np.r_[v[:2],(v[2:].reshape(2,2)@z[2:].reshape(2,2)).ravel()]
        z0 = np.r_[6.,-0.57,1.,0.,0.,1.]
        z = solve_ivp(rhs,(0.,20.),z0,method="DOP853",rtol=2e-12,atol=2e-13,
                      t_eval=np.linspace(0.,20.,2001))
        assert z.success
        radius,direction = z.y[:2]
        Ht,volume = data(radius,direction,tilt)
        E = Ht[0]/Ht  # conserved Killing energy
        J = volume/volume[0] * np.linalg.det(z.y[2:].T.reshape(-1,2,2))
        assert min(radius)>3 and radius[-1]>radius[0] and min(radius)<5.5
        assert np.max(abs(J*E**3-1))<2e-9
        assert np.max(abs(J*E**2-1))>0.05
        Y = np.sqrt(J)
        var = np.abs(np.diff(np.log(E))).sum()
        delta = np.abs(np.diff(Y)).sum()
        assert delta >= 1-np.exp(-1.5*var)-1e-8
        print(f"tilt={tilt:4.1f} r_min={min(radius):.5f} V={var:.5f} "
              f"TV(sqrt(J))={delta:.5f} |J*E^3-1|<2e-9, power 2 fails")


if __name__ == "__main__":
    initial()
    angular()
    scattering(stationary())
