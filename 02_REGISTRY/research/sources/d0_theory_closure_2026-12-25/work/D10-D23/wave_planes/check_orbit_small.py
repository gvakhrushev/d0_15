"""ORBIT_SMALL_RU and THREE_ONE_RU. Exact checks against the C2 angular block."""
from itertools import combinations, product
from sympy import Matrix, Rational as Q, S, cancel, diag, eye, factor, symbols, zeros

from check_wave_planes import (F, G, J, PAIRS, angular_row, column, internal, moments,
                               twice, wedge)


def vanishes(v):
    for x in v:
        assert cancel(x) == 0, factor(x)


def rates():
    a, gamma, lam, r = Q(499, 1000), Q(14, 25), Q(507, 1000), Q(1, 200)
    first, second = Q(1, 8), Q(17, 1000)
    p = (a*(1+first), 1-Q(7, 2)*first)
    q = (a*(1+second), gamma-(Q(7, 2)-gamma)*second, 1-Q(5, 2)*second)
    residual = (a+lam-1-r, 2*a-1+(1-a)*r, 3*a-1-r)
    assert min(p) > gamma and min(q) > lam and min(residual) > 0
    assert 2*a-1 < 0
    print("gaps above gamma, lambda, zero:", min(p)-gamma, min(q)-lam, min(residual))
    a, gamma, lam, r = Q(497, 1000), Q(596, 1000), Q(1033, 2000), Q(1, 80)
    first, second = Q(1, 5), Q(1, 25)
    p = (a*(1+first), 1-2*first)
    q = (a*(1+second), gamma-(Q(5, 2)-gamma)*second, 1-Q(5, 2)*second)
    residual = (a+lam-1-r, 2*a-1+(1-a)*r, 3*a-1-r)
    assert min(p) > gamma and min(q) > lam and min(residual) > 0
    print("sampling gaps at a=497/1000:", min(p)-gamma, min(q)-lam, min(residual))
    x, y, z = symbols("x y z")
    # Two gradient components in (11).
    for u, v in ((x, y), (y, x)):
        assert cancel(u*u-z*z-(u+v)*(u-z)-(x-z)*(z-y)) == 0
        assert cancel(u*u-(u+v)*(1+u)+x+y+x*y) == 0
    f = lambda y: y/2-Q(3, 4)
    det = Matrix([[1, -1, -1], [1, -2*(1+x), -2*(1-x)],
                  [f(2*x*x-1), -x*f(x), x*f(-x)]]).det()
    assert cancel(det**2-x*x*(13-4*x*x)**2/4) == 0
    print("common brackets and axial determinant:", factor(det))


E = eye(3)
e = [E[:, j] for j in J]
rows = list(range(17))+[17+6*i+j for i in J for j in (2, 4, 5)]+[44]


def node(g, tan):
    t = list(tan)+[S.Zero]
    c = [1/(1+x*x) for x in t]
    s = Matrix([2*x*y for x, y in zip(t, c)])
    H = internal(g, s, c, t)
    V = -H[[37, 39, 40], :]/4
    for i, j in product(J, repeat=2):
        if i != j:
            row, sign = angular_row(j, i, j)
            V[i, :] += sign*H[row, :]/4
    h = s[:3, :]
    L = moments(H, c)
    M = H[rows, :].col_join(h.hat()*V).col_join(h.cross(diag(*c[:3])*h).T*L)
    return M, L


def change_frame():
    t = [Q(1, 3), Q(2, 7), Q(-3, 5), S.Zero]
    c = [1/(1+x*x) for x in t]
    s = Matrix([2*x*y for x, y in zip(t, c)])
    H = internal(G, s, c, t)
    for D in F:
        a = D*G
        q = sum(c[j]*a[j, j] for j in range(4))
        v = column([-s[j]*D for j in range(4)], zeros(4, 1))
        h = H*v
        vanishes(h[:17, :])
        for i, j in product(J, repeat=2):
            k, sign = angular_row(j, i, 3)
            assert sign*h[k]+2*(s[i]*a[j, 3]-int(i == j)*s.dot(a[:, 3])) == 0
        assert h[44]+s.dot(a[:, 3]) == 0
        want = diag(*c)*s*a[3, 3]-s*q
        vanishes(moments(H, c)*v-want[:3, :])
    print("W0 gauge change: all six directions and moment L exact")


def angular_minor():
    # D4 SIGN, using only W for transmission and the independent local H.
    g = Matrix([[-3, 1, 1, 1], [1, -4, 1, 2], [1, 1, -3, 2], [1, 2, 2, 4]])
    cols = [2, 4, 5]+list(range(6, 28))
    t0 = [Q(1, 3), Q(1, 5), Q(1, 7)]

    def one(t):
        v, = node(g, t)[0][:, cols].nullspace()
        return v[:9, :]

    out = [one([twice(a) for a in t0])]
    for signs in product((1, -1), repeat=3):
        t = [v if s == 1 else -1/v for s, v in zip(signs, t0)]
        x, y = [(1-v*v)/(1+v*v) for v in t[:2]]
        out.append(diag(x*eye(3), y*eye(6))*one(t))
    D = Matrix.hstack(*out)
    p = 1000003
    v = D.applyfunc(lambda t: int(t.p)*pow(int(t.q), -1, p) % p)
    det = v.det(method="domain-ge") % p
    assert det == 837696
    print("torus with no z transmission, angular rows 0..8 mod", p, det)


def alt(u):
    return -u.hat()


def join(P, d):
    return P.row_join(d).col_join((-d.T).row_join(zeros(1)))


def project(A, beta, omega, b, P, Psi):
    H = -alt(omega)*A + b*beta.T-Psi
    B = [(H[:, i]+omega[i]*alt(e[i])*A[:, i])/beta[i] for i in J]
    w = [-B[i]-omega[i]*alt(e[i])*beta for i in J]
    return [P[j]-wedge(e[j], sum((w[i] for i in J if i != j), zeros(3, 1)))
            +wedge(e[j], b-sum(B, zeros(3, 1))) for j in J]


def axial_centers():
    # Independent use of the actual 27 rows, applied before the discarded W_i.
    g = G/G[3, 3]
    beta = g[:3, 3]
    A = beta*beta.T-g[:3, :3]
    D = A+beta*beta.T
    assert all(beta) and all(D[i, j] for i, j in combinations(J, 2))
    assert all(D[i, k]/beta[i] != D[j, k]/beta[j] for i, j, k in
               ((0, 1, 2), (0, 2, 1), (1, 2, 0)))
    for i in J:
        for sign in (1, -1):
            M, L = node(g, sign*e[i])
            cols = [j for j in range(28) if j-6*i not in (0, 1, 3)]
            assert M[:, cols].rank() == 22
            vectors = []
            for b, r in [(e[j], 0) for j in J if j != i]+[(zeros(3, 1), 1)]:
                omega = r*e[i]
                Om = alt(omega)
                d, Z = b-Om*beta, -4*b
                Psi = -Om*A+b*beta.T-Z*e[i].T*beta[i]/2
                P = [wedge(e[j], d+Z/2) if j != i else zeros(3) for j in J]
                W = [join(P[j], Psi[:, j]-P[j]*beta) for j in J]
                z = Z.col_join(Matrix([-beta.dot(Z)]))
                v = column(W+[join(Om, d)], z)
                vanishes(M*v)
                vanishes(e[i].cross(L*v-3*A*Z/4))
                vectors.append(v)
                # Transfer to pi: W_i drops out and (22) kills the image.
                Psi[:, i] = zeros(3, 1)
                vanishes(Matrix.vstack(*project(A, beta, omega, b, P, Psi)))
            assert Matrix.hstack(*vectors).rank() == 3
    print("axial child: dimension 3 from H; (18), (22) and transverse L exact")


def recovery():
    beta, xi, d, Z, p = [Matrix(symbols(t+"0:3")) for t in ("b", "x", "d", "z", "p")]
    r = symbols("r")
    A = Matrix(3, 3, lambda i, j: symbols("a%d%d" % (min(i, j), max(i, j))))
    D = A+beta*beta.T
    n = [-alt(e[i])*D[:, i]/beta[i] for i in J]
    omega, P = r*xi, alt(p)
    b = d + alt(omega)*beta
    v = 2*b+Z/2
    Psi = -alt(omega)*A+b*beta.T
    forms = [wedge(e[j], d+Z/2)+xi[j]*P for j in J]
    ds = project(A, beta, omega, b, forms, Psi)
    for i in J:
        vanishes(ds[i]-wedge(e[i], v+r*xi[i]*n[i])-xi[i]*P)
        bi = d-e[i]*d[i]
        oi = r*e[i]
        Ti = -alt(oi)*A+bi*beta.T
        Ti[:, i] = zeros(3, 1)
        Pi = [wedge(e[j], -bi-alt(oi)*beta) if j != i else zeros(3) for j in J]
        vanishes(Matrix.vstack(*project(A, beta, oi, bi, Pi, Ti)))
    for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        assert cancel(n[i][j]+n[j][i]+D[i, k]/beta[i]-D[j, k]/beta[j]) == 0
        assert cancel(xi[i]*n[i][k]-xi[j]*n[j][k]
                      -(xi[i]/beta[i]+xi[j]/beta[j])*D[i, j]) == 0

    # The two independent new columns in (24) absorb the lost r at the axis.
    aa, ab = symbols("a1 a2")
    v0, v1, v2, p1, p2, p3 = symbols("v0 v1 v2 p01 p02 p12")
    v0s = Matrix([v0, v1, v2])
    pp = Matrix([[0, p1, p2], [-p1, 0, p3], [-p2, -p3, 0]])
    old = pp-r*wedge(e[0], n[0])
    rhs = [wedge(e[j], v0s+r*xi[j]*n[j])+xi[j]*old for j in J]
    sys = [xi.dot(v0s), v1+xi[0]*p1, v2+xi[0]*p2, xi[0]*p3]
    for i, l, ai in ((1, 2, aa), (2, 1, ab)):
        t = v0-xi[i]*pp[0, i]+ai*(n[0][i]+n[i][0])
        u = v0s[l]+xi[i]*pp[i, l]+ai*n[i][l]
        assert cancel(t.subs(ai, r*xi[i])-rhs[i][i, 0]) == 0
        assert cancel(u.subs(ai, r*xi[i])-rhs[i][i, l]) == 0
        sys += [t, u]
    m = Matrix(sys).jacobian([v0, v1, v2, p1, p2, p3, aa, ab])
    for sign in (1, -1):
        det = factor(m.subs(dict(zip(xi, sign*e[0]))).det())
        target = (n[0][1]+n[1][0])*(n[0][2]+n[2][0])
        assert cancel(det**2-target**2) == 0 and det != 0
    print("projection (21)-(24): symbolic cancellation and both axial determinants")


def three_one():
    s, h = [Matrix(symbols(t+"0:3")) for t in ("s", "h")]
    # h01,h02,h12, C2 contributes +2s wedge D to the three spatial components.
    D = Matrix([0, -h[0]/(2*s[0]), -h[1]/(2*s[0])])
    v = h+2*Matrix([wedge(s, D)[i, j] for i, j in PAIRS if j < 3])
    vanishes(v-Matrix([0, 0, (s[0]*h[2]-s[1]*h[1]+s[2]*h[0])/s[0]]))
    print("3+1 completion: exact")


if __name__ == "__main__":
    rates()
    change_frame()
    angular_minor()
    axial_centers()
    recovery()
    three_one()
