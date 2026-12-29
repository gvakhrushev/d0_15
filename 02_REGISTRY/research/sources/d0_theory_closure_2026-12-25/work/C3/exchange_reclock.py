"""C3 (3321)–(3365). Rational jet checks and independent power counts."""
from fractions import Fraction as Q
from itertools import product

import sympy as s


def metric_jets(M, variables, point):
    v = M.subs(point)
    vi = v.inv()
    order = range(len(variables))
    dg = [M.diff(q).subs(point) for q in variables]
    gamma = [[[sum(vi[k, l]*(dg[i][j, l]+dg[j][i, l]-dg[l][i, j])/2
                   for l in order) for j in order] for i in order] for k in order]
    trace = s.Matrix([sum(vi[i, j]*gamma[k][i][j]
                          for i, j in product(order, repeat=2)) for k in order])
    return v, vi, dg, gamma, trace


def test_two_lapses():
    x, y, z = xyz = s.symbols("x y z")
    J = s.Matrix([[1, x+y, z], [0, 1, 2*x-y], [0, 0, 1]])
    M = J.T*s.diag(3, 2, 5)*J
    N, p = 3+x*z+y**2, 2+x*y-y*z+z**2
    # The Ricci contribution cancels for every symmetric tensor.
    ric = s.Matrix([[7, -2, 1], [-2, -3, 5], [1, 5, 2]])
    grad = lambda w: s.Matrix([w.diff(q) for q in xyz])
    A = N**2*p*M.inv()*grad(p)
    dA = A.jacobian(xyz)
    lie = dA.T*M+M*dA+sum((M.diff(q)*c for q, c in zip(xyz, A)), s.zeros(3))
    count = 0
    for t in (1, 2, 3):
        point = {x: s.Rational(1, t+1), y: s.Rational(-1, t+2), z: t}
        m, _, _, gamma, _ = metric_jets(M, xyz, point)
        dp = grad(p).subs(point)
        n = N.subs(point)
        scale = p.subs(point)

        def acc(w):
            dw = grad(w).subs(point)
            H = s.hessian(w, xyz).subs(point)
            for i, j, k in product(range(3), repeat=3):
                H[i, j] -= gamma[k][i][j]*dw[k]
            return 2*w.subs(point)*(H-w.subs(point)*ric)

        residual = scale**2*acc(N)+lie.subs(point)-acc(N*p)
        assert residual == 2*n**2*dp*dp.T
        assert residual != s.zeros(3)
        assert m*A.subs(point) == n**2*scale*dp
        count += 9
    print(f"3334: {count} matrix entries agree; missing dp squared rejected at every point")


def test_wave_coordinates():
    t, x, y, z = X = s.symbols("t x y z")
    u, a, b, c = Y = s.symbols("u a b c")
    e = s.Rational(1, 37)
    # Map is the identity on the initial hypersurface. Shift and lapse vary.
    F = s.Matrix([t*(2+x)+e*t*t*y, x+e*(3*t+t*t*x), y+e*t*z, z+e*t*y])
    A = F.jacobian(X)
    G = s.diag(-(2+a*b)**2, 3+c**2, 2+a**2, 1+b**2)
    G[0, 2] = G[2, 0] = e*u
    G[1, 3] = G[3, 1] = e*b
    pull = A.T*G.subs(dict(zip(Y, F)))*A
    for time in (0, s.Rational(1, 7)):
        point = {t: time, x: 1, y: -1, z: 2}
        image = dict(zip(Y, F.subs(point)))
        v, vi, _, _, H = metric_jets(pull, X, point)
        g, gi, _, _, h = metric_jets(G, Y, image)
        d = A.subs(point)
        assert d*vi*d.T == gi
        diff = s.Matrix([s.trace(vi*s.hessian(w, X).subs(point)) for w in F])
        assert diff-d*H == -h
        assert diff+d*H != -h
        if not time:
            shift = v[1:, 1:].inv()*v[1:, 0]
            assert shift == d[1:, 0] and shift != -d[1:, 0]
            assert (gi[0, 0]/vi[0, 0]) == d[0, 0]**2
    print("3343/3346: 8 wave identities, inverse contractions, lapse and shift agree")


def estimates():
    # Positive exponents are gains as h decreases. eta = h^(1/2).
    eta, nu = Q(1, 2), Q(1, 100)
    radial = lambda k: eta*min(0, Q(3, 2)-k)
    source = [min(4+radial(2+j), 5-eta*j, 3 if j == 3 else 5)
              for j in range(4)]
    energy = min([4]+[a+j*eta for j, a in enumerate(source)])
    assert energy == Q(15, 4)
    comm = [(l, j, eta*j+1+(1-l)*eta+energy-(j+1-l)*eta)
            for j in range(1, 4) for l in range(1, j+1)]
    assert all(a == 1+energy for _, _, a in comm)
    mixed = min(4+radial(3), 1+energy-3*eta, 4+radial(2))
    assert mixed == Q(13, 4)
    volume_loss = eta/2
    assert mixed-nu-volume_loss < 3
    # D^4 Z is assigned the local mixed bound. Lower products use sup time.
    bounds = [mixed, 1+energy-2*eta-volume_loss,
              Q(1, 2)+energy-eta-volume_loss,
              -eta+energy-eta+eta, energy-2*eta+eta,
              Q(3, 2)+energy-2*eta-volume_loss,
              1+energy-3*eta+eta, eta+energy-2*eta+eta,
              2+2-volume_loss, 4-2*eta+eta, 3+eta]
    assert min(bounds) == Q(13, 4)
    # h^-3 for three derivatives, h for time, eta^-3 for averaging,
    # eta for local energy. B-powers require epsilon sufficiently small.
    loss = -6+1-3*eta+eta
    err = 2*(min(bounds)-2*nu)+loss
    assert loss == -6 and err == Q(23, 50)
    print("3345/3353: source", " ".join(map(str, source)), "weighted energy", energy)
    print("3356/3365: mixed", mixed, "squared error exponent", err,
          "before fixed powers of B; sup-time estimate alone insufficient")


if __name__ == "__main__":
    test_two_lapses()
    test_wave_coordinates()
    estimates()
