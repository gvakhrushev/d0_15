"""Checks for the time-function obstruction. No imported exterior solver."""

from fractions import Fraction
import sympy as s


def reduced_wave():
    x, t = s.symbols("x t", positive=True)
    R, F = x+1, (x-1)/(x+1)
    U = s.Function("U")(t, x)
    dz = lambda y: F*y.diff(x)
    V = 2*F/R**3
    lhs = dz(dz(R*U))-V*R*U
    assert s.simplify(lhs-F/R*((x*x-1)*U.diff(x)).diff(x)) == 0
    for solution in (R, R*s.log(F)):
        assert s.simplify(dz(dz(solution))-V*solution) == 0
    assert s.limit(dz(R), x, s.oo) == 1
    assert s.limit(dz(R*s.log(F)), x, s.oo) == 0
    # Energy divergence near x=1, including the freely adjustable log mode.
    # Use w=log(1/F), |dx/dw|/F=2/(1-exp(-w))^2 >= 2.
    w, C, L = s.symbols("w C L", real=True)
    xx = (1+s.exp(-w))/(1-s.exp(-w))
    assert s.simplify(-xx.diff(w)*s.exp(w)-2/(1-s.exp(-w))**2) == 0
    value = s.integrate((1-C*w)**2, (w, 0, L))
    optimum = s.solve(value.diff(C), C)[0]
    assert s.simplify(value.subs(C, optimum)-L/4) == 0
    # Check the sign and factor of the mixed derivative in the Volterra equation.
    p, q = s.symbols("p q")
    Z = s.Function("Z")(p, q)
    dt = lambda u: u.diff(p)-u.diff(q)
    ds = lambda u: u.diff(p)+u.diff(q)
    assert s.expand(ds(ds(Z))-dt(dt(Z))-4*Z.diff(p, q)) == 0
    print("radial reduction and both stationary modes exact; slopes at infinity 1,0")
    print("min_C integral_0^L (1-C*w)^2 dw = L/4; no finite-norm static choice")


def symmetric_identity():
    # One angular variable in an orthonormal coordinate at the observation point.
    t, z, a = x = s.symbols("t z a")
    basis = [s.Function(c)(*x) for c in "abcdef"]
    A = s.Matrix([[basis[0], basis[1], basis[2]],
                  [basis[1], basis[3], basis[4]],
                  [basis[2], basis[4], basis[5]]])
    R = s.Function("R")(z)
    W = s.Function("W")(*x)
    U = W.diff(t)
    T = s.Function("T")(*x)

    def grad(f):
        return s.Matrix([f.diff(u) for u in x])

    def div(v):
        return sum(v[i].diff(u) for i, u in enumerate(x))

    H = -div(A*grad(R))/R

    def op(f):
        return div(A*grad(f))+H*f

    assert s.expand(div(R**2*A*grad(W/R))/R-op(W)) == 0
    comm = op(U)+div(A.diff(t)*grad(W))+H.diff(t)*W
    assert s.expand(op(W).diff(t)-comm) == 0
    flux = U*A*grad(T)-T*A*grad(U)-T*A.diff(t)*grad(W)
    integral = U*op(T)-grad(T).dot(A.diff(t)*grad(W))+T*H.diff(t)*W
    assert s.expand(integral-div(flux)-T*comm) == 0
    wrong = flux+2*T*A.diff(t)*grad(W)
    assert s.expand(integral-div(wrong)-T*comm) != 0
    print("variable matrix, mixed and angular coefficients: (510), (516), (517) exact")
    print("negative control: reversing the boundary commutator sign fails")


def probe():
    # epsilon=1/X, slow z coordinate Z=epsilon*z and fast phase q=t-z.
    # Work with arbitrary angular functions at a point in normal coordinates.
    e, Z, q, u, v = s.symbols("e Z q u v")
    p, l, k, b, V = (s.Function(name)(Z, u, v) for name in "plkbV")
    y = s.Function("Y")(q-p)
    # Angular Laplacian in the expression at a normal-coordinate origin.
    lap = lambda f: f.diff(u, 2)+f.diff(v, 2)
    dz = lambda f: e*f.diff(Z)-f.diff(q)
    B, C, D = (s.Function(name)(Z, u, v) for name in "BCD")
    # B,C,D are the frozen order e^2 part of the two-dimensional block.
    def operator(f):
        r = -(1+8*e*V)*f.diff(q, 2)+dz(dz(f))+e**2*b*lap(f)
        return s.expand(r+e**2*(B*f.diff(q, 2)+2*C*dz(f.diff(q))+D*dz(dz(f))))

    raw = operator(y)
    assert s.simplify(raw.coeff(e, 1).subs(V, p.diff(Z)/4)) == 0
    b1 = -p.diff(Z, 2)-b*lap(p)
    b2 = p.diff(Z)**2+b*(p.diff(u)**2+p.diff(v)**2)+B-2*C+D
    assert s.simplify(raw.coeff(e, 2)-b1*y.diff(q)-b2*y.diff(q, 2)) == 0
    corr = operator(y+e*l*y+e*k*y.diff(q))
    assert corr.coeff(e, 0) == 0
    assert s.simplify(corr.coeff(e, 1).subs(V, p.diff(Z)/4)) == 0
    trial = s.simplify(corr.coeff(e, 2).subs(V, p.diff(Z)/4))
    good = {l.diff(Z): b1/2, k.diff(Z): b2/2}
    assert s.simplify(trial.subs(good)) == 0
    for omitted in good:
        assert s.simplify(trial.subs({**good, omitted: 0})) != 0
    # Check time and angular densitized principal perturbations independently.
    v0 = s.Symbol("v0")
    M = s.diag(-1, 1, 1, 1)+4*v0*s.eye(4)
    assert (s.sqrt(-M.det())*M.inv()).diff(v0).subs(v0, 0) == s.diag(-8, 0, 0, 0)
    print("probe test: linear density variation (-8,0,0,0); orders 0,1,2 vanish")
    print("omitting either amplitude leaves a term of order X^-2")


def summation():
    # Test the four different sizes in the volume integral.
    p = Fraction(1, 2)
    assert 2+p-3 == 3+p-4 == -p
    assert 6-Fraction(9, 2) == Fraction(3, 2)
    # At constant kernel the true double ordering gives 1/(k!)^2.
    x, y, u, v = s.symbols("x y u v")
    f = s.Integer(1)
    for j in range(1, 6):
        f = s.integrate(f.subs({x: u, y: v}), (u, x, 1), (v, y, 1))
        assert f.subs({x: 0, y: 0}) == 1/s.factorial(j)**2
    print("volume error sums as X^(-1/2); double Volterra ordering checked for k=1..5")


if __name__ == "__main__":
    reduced_wave()
    symmetric_identity()
    probe()
    summation()
