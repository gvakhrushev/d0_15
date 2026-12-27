"""C3. Checks for scalar-flat slices; no numerical time evolution is assumed."""

from itertools import product
from fractions import Fraction as Q

import sympy as s


def many_scales():
    # A radial density with prescribed integral on R^3; no claim that it is Ric^2.
    # Unit point mass at 0 gives rho=max(delta^2, |x|) using the infimum.
    for power in (1, 4, 12):
        delta = Q(1, 2**power)
        r0 = delta**2
        integral = r0**3/(3*r0**4)+1/r0  # units 4*pi
        assert integral*delta**2 == Q(4, 3)
    # A power-law radial Jacobian verifies the positive-excess Riccati inequality
    # as an identity when m=2/t+c(t), m'+m^2/2 is the positive error.
    t = s.Symbol("t", positive=True)
    J = t**2*(1+t**2)**2
    m = s.factor(s.diff(J, t)/J)
    z = m-2/t
    e = s.diff(m, t)+m**2/2
    assert s.factor(s.diff(z**3*J, t)+(z**4/2+4*z**3/t)*J-3*e*z**2*J) == 0
    M = 2**16
    fraction = Q(8*8*4**4, M)
    assert fraction < Q(1, 2)
    print("1603/1605/1607  point-density model", integral*delta**2,
          "Riccati exact, shifted coefficient", fraction)


def oscillations():
    # F=2+(1+r^2)^(-1/2), q Euclidean; radial moments on an entire ball.
    x = s.Symbol("x", positive=True)
    f = 1/s.sqrt(1+x*x)
    g = -s.diff(x*x*s.diff(f, x), x)/x**2
    assert s.factor(g-3/(1+x*x)**s.Rational(5, 2)) == 0
    m1 = 3*(x*s.sqrt(1+x*x)-s.asinh(x))/(2*x**3)
    m2 = 3*(x-s.atan(x))/x**3
    for p, m in [(1, m1), (2, m2)]:
        assert s.simplify(s.diff(x**3*m, x)-3*x*x*f**p) == 0
    variance = m2-m1*m1
    total = 0
    for i in range(-32, 33):
        v = variance.evalf(45, subs={x:s.Integer(2)**i})
        assert v > 0
        total += float(s.sqrt(v))
    assert 0 < total < 3
    print("1612  rms oscillation, 65 scales", f"{total:.9f}")


def flat_symbol():
    # Compare the linearized Ricci tensor of the full metric velocity with
    # the curl of the gauge-corrected tensor. Gradients of the vector are
    # real amplitudes with sin phase, two derivatives on sin give -k_i*k_j.
    I = s.eye(3)
    A = s.Matrix([[3, 4, -2], [4, 2, 7], [-2, 7, -5]])
    for k in map(s.Matrix, [(1, 0, 0), (2, -1, 3), (-3, 4, 2)]):
        l = k.dot(k)
        def ric(H):
            return l*H-k*k.T*H-H*k*k.T+H.trace()*k*k.T
        w = A*k/l
        sigma = k.dot(w)
        G = k*w.T+w*k.T
        T = A-G+sigma*I/2
        B = T-T.trace()*I/2
        u = -sigma/4
        H = A-2*u*I
        assert T*k == T.trace()*k
        assert ric(G).is_zero_matrix and ric(H).trace() == 0
        assert (ric(I)*B).trace() == 0 and (ric(I)*T).trace() != 0
        C2 = sum((k[i]*T[j, a]-k[j]*T[i, a])**2
                 for i, j, a in product(range(3), repeat=3))/2
        assert C2 == (ric(H)*A).trace() == (ric(T)*T).trace() > 0
        # Pure coordinate gradient with the compensating conformal part.
        P = G-2*sigma*I/3
        w0 = P*k/l
        T0 = P-k*w0.T-w0*k.T+k.dot(w0)*I/2
        assert all(k[i]*T0[j, a] == k[j]*T0[i, a]
                   for i, j, a in product(range(3), repeat=3))
        print("1633/1637  k", *k, "curl^2", C2, "without half trace", (ric(I)*T).trace())


def curved_commutator():
    # q=f^4 I, f harmonic, covector W. Compute div(sym DW)-Delta W-d div W
    # via the connection. The remaining Ricci term is evaluated independently.
    x, y, z = q = s.symbols("x y z")
    o = {x:0, y:0, z:0}
    axes = range(3)
    f = 1+x-2*y+3*z+x*y+y*z+z*x+x*x-y*y
    W = [2+x+y*z, 1+y*y-x, -1+z+x*x]
    put = lambda h: s.sympify(h).xreplace(o)
    d = lambda h, a: h.diff(q[a])
    C = {(k, i, j): 2*(int(i == k)*d(f, j)+int(j == k)*d(f, i)
                         -int(i == j)*d(f, k))/f
         for k, i, j in product(axes, repeat=3)}
    dw = {(i, j): d(W[j], i)-sum(C[k, i, j]*W[k] for k in axes)
          for i, j in product(axes, repeat=2)}
    def h(a, i, j):
        return put(d(dw[i, j], a))-sum(put(C[k, a, i])*put(dw[k, j])
                                     +put(C[k, a, j])*put(dw[i, k]) for k in axes)
    comm = s.Matrix([sum(h(i, j, i)-h(j, i, i) for i in axes) for j in axes])
    grad = s.Matrix([put(d(f, a)) for a in axes])
    P = -2*s.hessian(f, q)+6*grad*grad.T-2*grad.dot(grad)*s.eye(3)
    assert P.trace() == 0 and comm == P*s.Matrix(list(map(put, W)))
    assert comm.norm() != 0
    print("1631  curved div(G)-Delta W-d sigma", *comm)


def time_powers():
    # Both ends of (1653), then the two terms in (1655), R=Z^2/m^2.
    # Entries denote exponents of m,Z,R before inserting the splitting radius.
    exps = [(2, Q(1, 2), Q(1, 4)), (Q(1, 2), Q(3, 2), -Q(1, 4)),
            (Q(1, 2), 2, -Q(1, 2)), (3, 0, 1),
            (0, Q(5, 2), -Q(1, 4)), (0, 3, -Q(1, 2))]
    after = [(a-2*c, b+2*c) for a, b, c in exps]
    assert after == [(Q(3, 2), 1), (1, 1), (Q(3, 2), 1), (1, 2),
                     (Q(1, 2), 2), (1, 2)]
    # In (1663) the norm of the probe time derivative costs at most E_s.
    cost = lambda power: Q(1, 2)+power/3
    assert cost(Q(3, 2)) == 1 < cost(Q(8, 5))
    print("1649/1663  m exponents", *(str(a) for a, _ in after),
          "time loss", cost(Q(3, 2)), "with 8/5", cost(Q(8, 5)))


if __name__ == "__main__":
    many_scales()
    oscillations()
    flat_symbol()
    curved_commutator()
    time_powers()
