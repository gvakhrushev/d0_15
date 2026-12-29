"""Algebraic checks of (601)-(635). No numerical claim about the missing flux."""

import sympy as s


def local_jet():
    # Four variables. Check the singular coefficients by two independent routes:
    # differentiate an explicit polynomial jet in physical variables, then
    # evaluate (609) in the fast variables. The polynomial is local, not periodic.
    z = s.Matrix(s.symbols("t x y z"))
    h, a = s.symbols("h a")
    ids = range(4)
    zero = {x: 0 for x in z}
    theta = s.Matrix(s.symbols("p q r"))
    B = s.eye(3)
    B[0, 1] = a
    A = B*B.T
    lam = s.diag(1, -A)
    for i, b in enumerate((2, -1, 3), start=1):
        lam[0, i] = lam[i, 0] = s.Rational(b, 10)
    u, v, w = B.inv()*theta
    cone = (u*u+v*v+w*w)/6
    cubic = u**3-3*u*v*v+u*v*w
    U = (1+2*a)*(cone+cubic)
    F = s.diag(0, s.hessian(U, theta))
    assert s.expand((A*F[1:, 1:]).trace()) == 1+2*a
    for f in F:
        assert s.expand((A*s.hessian(f, theta)).trace()) == 0
    # At the origin the fast derivatives of F provide the third-order jet.
    V = s.Matrix([1, 2, 3, -1])
    linear = V.dot(z)
    y = linear+z.dot(z)+cubic.subs(a, 0).subs(dict(zip(theta, z[1:, 0])))/h
    slow = y+z[0]+z[1]+5*z[3]
    lam0 = lam.subs(a, 0)
    def phys_lap(f):
        return sum(lam0[i, j]*f.diff(z[i], z[j]).subs(zero) for i in ids for j in ids)
    def nonlinear(d):
        return d[0]*d[1]+d[2]**2+2*d[3]+d[1]*d[3]
    yp = s.Matrix([y.diff(x) for x in z])
    ly = (lam.subs(a, slow)*s.hessian(y, z)).trace()
    eq = nonlinear(yp)-ly  # Hessian of this is the commuted RHS for a cubic jet.
    # No fourth-derivative term survives in the commutator.
    coords = {x: z[i+1]/h for i, x in enumerate(theta)}
    d = s.Matrix(s.symbols("d0:4"))
    Nv = s.Matrix([nonlinear(d).diff(x).subs(dict(zip(d, V))) for x in d])
    slope = s.Matrix([slow.diff(x).subs(zero) for x in z])
    ld = lam.diff(a).subs(a, 0)
    fast = [s.zeros(4)]+[F.diff(x).subs(a, 0) for x in theta]
    mixed = [s.zeros(4)]+[F.diff(x).diff(a).subs(a, 0) for x in theta]
    vals = s.zeros(4)
    for i in ids:
        for j in ids:
            raw = eq.diff(z[i], z[j]).subs(zero)
            raw -= phys_lap(F[i, j].subs(a, slow).subs(coords))
            singular = s.expand(raw).coeff(h, -1)
            assert s.expand(raw).coeff(h, -2) == 0
            lead = sum(Nv[k]*fast[k][i, j] for k in ids)
            lead -= slope[i]*(ld*fast[j]).trace()+slope[j]*(ld*fast[i]).trace()
            lead -= 2*sum(lam0[k, l]*slope[k]*mixed[l][i, j] for k in ids for l in ids)
            vals[i, j] = lead
            assert singular == lead
            correction = -h*lead*cone.subs(a, slow).subs(coords)
            assert s.expand(raw-phys_lap(correction)).coeff(h, -1) == 0
    assert vals[0, 0] == 0 and list(vals[0, :]) == [0, 0, -24, 4] and vals == vals.T
    print("16 commuted jets: all h^-2 and h^-1 terms cancel")
    print("without (610), row t,x,y,z:", *vals[0, :])


def trace_reverse(G, Q):
    Gi = G.inv()
    return Gi*Q*Gi-Gi*(Gi*Q).trace()/2


def clock_and_source():
    psi, sigma = s.symbols("psi sigma", positive=True)
    G = s.diag(-psi**-4, *([psi**4]*3))
    Q = 2*s.pi*sigma*psi**-8*G.diff(psi)
    inverse = G.inv()
    D = s.sqrt(-G.det())
    V = s.Matrix([1, 0, 0, 0])
    L = psi**-2
    predicted = 16*s.pi*sigma*psi*L/(-inverse[0, 0]*D)*(G*V*V.T*G/L**2+G/2)
    assert (Q-predicted).applyfunc(s.simplify) == s.zeros(4)
    B = trace_reverse(G, Q)
    assert B == 16*s.pi*sigma*psi**-5*V*V.T
    M = -D*inverse[0, 0]*B[0, 0]/(16*s.pi)
    assert s.simplify(M*L-sigma*psi) == 0
    print("B19: Q(0)=2*pi*sigma*psi^-8*G0', ML=sigma*psi")
    # A moving frame and a non-diagonal metric. Recover the kernel from (622).
    frame = s.eye(4)
    frame[1, 0], frame[2, 1], frame[3, 2] = s.Rational(1, 5), 1, -1
    G = frame.T*s.diag(-1, 1, 1, 1)*frame
    V = s.Matrix([1, s.Rational(-1, 7), s.Rational(1, 9), 0])
    assert V.dot(G*V) < 0
    C = s.Matrix([[1, 2, 0], [0, -1, 1], [1, 0, 3]])
    J = (-C*V[1:, 0]).row_join(C)
    assert J*V == s.zeros(3, 1)
    Q = s.zeros(4)
    var = s.symbols("q0:10")
    for i, (k, l) in enumerate((k, l) for k in range(4) for l in range(k, 4)):
        Q[k, l] = Q[l, k] = var[i]
    gi = G.inv()
    d = J*gi*Q-(gi*Q).trace()*J/2
    rows = d.reshape(12, 1).jacobian(var)
    assert rows.rank() == 9
    ker, = rows.nullspace()
    B = trace_reverse(G, Q.subs(dict(zip(var, ker))))
    assert B[0, 0] != 0 and B == B[0, 0]*V*V.T
    e = s.eye(4)[:, 1]
    bad = G*e*e.T*G-G[1, 1]*G/2
    assert trace_reverse(G, bad) == e*e.T and J*e != s.zeros(3, 1)
    print("moving axes: 12x10 rank 9, kernel V tensor V after trace reversal")
    print("added spatial stress (635): rejected")


def limits():
    for j in range(3):
        assert sum(w*(-k)**j for k, w in enumerate((6, -8, 3), 1)) == 1
    # Costs h^a r^-b and r^c at the optimal balance.
    pairs = [(1, 5, 3), (1, 6, 1), (s.Rational(1, 2), 3, 1)]
    exponents = [s.Rational(a)*c/(b+c) for a, b, c in pairs]
    assert exponents == [s.Rational(3, 8), s.Rational(1, 7), s.Rational(1, 8)]
    print("reflection up to order two: exact; rates (630), (632), (604):", *exponents)


if __name__ == "__main__":
    local_jet()
    clock_and_source()
    limits()
