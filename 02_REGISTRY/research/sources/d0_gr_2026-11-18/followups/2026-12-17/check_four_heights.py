"""Four homogeneous heights per ruler, exact algebra on a rational Lorentz frame.

Checks the two determinants, the projection of the unrestricted affine reader,
the quadratic identity and a one-point differential and right lift. Spatial
gradients are independent fixed jets. No continuum error or admission claim.
"""
from itertools import combinations, permutations

import sympy as sy

I = sy.eye(4)
eta = sy.diag(1, -1, -1, -1)
pairs = list(combinations(range(4), 2))
ordered = list(permutations(range(4), 2))
basis = [eta*(I[:, a]*I[b, :] - I[:, b]*I[a, :]) for a, b in pairs]


def need(condition, label):
    if not condition:
        raise ValueError(label)


def rank(m):
    return m.to_DM().rank()


def flat(m):
    return m.reshape(len(m), 1)


def shifts(e, u):
    """24 coefficients of e_mu u^T eta - u e_mu^T eta in the Lorentz basis."""
    return sy.Matrix([(eta*(e[:, i]*u.T - u*e[:, i].T)*eta)[a, b]
                      for i in range(4) for a, b in pairs])


def determinants(e, A, c):
    """The unchanged reference e participates in every derivative."""
    D = sy.Matrix(4, 4, range(1, 17))/13 - 2*I
    t = sy.Matrix([2, -1, 4, 1])/7
    d = sy.Matrix([-1, 2, 3, -2])/3
    b = e.inv()
    dual = eta*b.T
    wrong = 0
    for i, j in ordered:
        col = D*dual[:, j] + t*d[j]
        M = e.copy()
        M[:, i] = col
        test = ((A*e).T*(A*M)).det()
        need(test == c**2*e.det()*(b[i, :]*col)[0], "mixed determinant")
        moved = c*e
        moved[:, i] = D*(dual[:, j]/c) + (c*t)*(d[j]/c**2)
        need(test == moved.det(), "homogeneous rescaling")
        wrong += (test != ((A*M).T*(A*M)).det())
    need(wrong > 0, "replacing both columns must change the answer")
    # Arbitrary simultaneous frame and calibration perturbations.
    z = sy.Symbol("z")
    de, da = D.T, D + sy.diag(0, 2, 4, 3)
    gain = ((A+z*da).T*(A+z*da)).det()*(e+z*de).det()
    log_c = (A.inv()*da).trace() + (b*de).trace()/2
    need(gain.diff(z).subs(z, 0) == 2*c**2*log_c, "scale derivative")
    need((b*de).trace() != 0, "omitting the old frame must fail")


def algebra(e):
    """Build H, T and ordered torsion directly from the Lorentz generators."""
    b, E, g = e.inv(), e.det(), e.T*eta*e
    dual = eta*b.T
    H, T, L = sy.zeros(24), sy.zeros(4, 24), sy.zeros(48, 24)
    Y = sy.zeros(48, 4)
    for i, j in pairs:
        for a, X in enumerate(basis):
            for k, Z in enumerate(basis):
                val = (b[i, :]*(X*Z-Z*X)*dual[:, j])[0]
                H[6*i+a, 6*j+k] = H[6*j+k, 6*i+a] = val
    for i in range(4):
        for a, X in enumerate(basis):
            T[:, 6*i+a] = (b[i, :]*X*e).T
    for k, (i, j) in enumerate(ordered):
        rows = slice(4*k, 4*k+4)
        Y[rows, j] = E*b[i, :].T
        for a, X in enumerate(basis):
            L[rows, 6*i+a] = X*e[:, j]
            L[rows, 6*j+a] = -X*e[:, i]
    C = sy.Matrix.hstack(*(shifts(e, dual[:, i]) for i in range(4)))
    P = L.T/(2*E)
    need(rank(sy.diag(P, P)) == 48, "96 reader rows have 48 effective directions")
    need(P*Y == T.T/2 and rank(P*Y) == 4, "common height projection")
    need(T*C == 3*I and H*C == -2*T.T*g.inv(), "trace and polarization")
    need(rank(H) == 24 and C.T*H*C == -6*g.inv(), "nondegeneracy")
    J = -C*g/4
    need(H*J == P*Y, "height shift")
    # A general reader need not be a height. Even one face can go outside.
    need(rank((P*Y).row_join(P[:, 0])) == 5, "independent reader control")

    # Coordinates are B0,B15,d0,d15,w0,w15. Compare both quadratic forms
    # as full Hessians, without imposing any relation on these 64 variables.
    ident = sy.eye(64)
    raw = sy.zeros(64)
    normal = sy.zeros(64)
    shifted = []
    for a in range(2):
        B = ident[24*a:24*a+24, :]
        d = ident[48+4*a:52+4*a, :]
        w = ident[56+4*a:60+4*a, :]
        cross = d.T*Y.T*L*(B-C*w)/(2*E)
        raw += (B.T*H*B + cross + cross.T)/2
        shifted.append(B+J*d)
        residual = w-g*d/4
        normal += 3*(residual.T*g.inv()*residual - w.T*g.inv()*w)
    om, x = (shifted[0]+shifted[1])/2, (shifted[0]-shifted[1])/2
    normal += om.T*H*om + x.T*H*x
    need(raw == normal, "full quadratic identity")
    need(rank(sy.diag(H, 3*g/16, 3*g/16)) == 32, "internal Hessian")
    # On X=Z=0 the original independent B/d rows are the pullback
    # of a generally nonzero Omega row, including the height dependence.
    start = sy.eye(32)
    omega = start[:24, :]
    section = []
    heights = []
    for a in range(2):
        w = start[24+4*a:28+4*a, :]
        section.append(omega+C*w)
        heights.append(4*g.inv()*w)
    R = sy.Matrix.vstack(*section, *heights, start[24:, :])
    need(om*R == omega and x*R == sy.zeros(24, 32), "off-shell section")
    need(raw[:56, :]*R == om[:, :56].T*H*omega, "all 56 independent rows")
    need(raw[48:56, :]*R != sy.zeros(8, 32), "height rows cannot be dropped")
    print("projection 96 -> 48, heights 8 -> 8, exact 64-variable identity, internal rank 32")
    return C, H, T


def projection(e, c, d):
    """Inputs e, ell, V0,V15, d. Outputs e',Phi',Omega, X,d'."""
    h = sy.Rational(1, 7)
    ell = sy.diag(sy.Rational(4, 9), sy.Rational(9, 4))
    raw = sy.eye(74)
    de, dl, dd = raw[:16, :], raw[16:18, :], raw[66:, :]
    ds = flat(e.inv().T).T*de/2
    ep = c*(de+flat(e)*ds)
    phi = ell.inv()*dl - sy.ones(2, 1)*ds
    dp = (dd-2*d*ds)/c**2
    # Differentiate -C_e(gd)/4 = -(e_mu wedge e*d)/4, including both e's.
    u, v = sy.Matrix(sy.symbols("u:16")), sy.Matrix(sy.symbols("v:4"))
    f = u.reshape(4, 4)
    jac = (-shifts(f, f*v)/4).jacobian(u.col_join(v))
    shifts_jac = []
    for a in range(2):
        start = 4*a
        values = flat(e).col_join(d[start:start+4, :])
        block = jac.xreplace(dict(zip(u.col_join(v), values)))
        shifts_jac.append(block*de.col_join(dd[start:start+4, :]))
    s0, s1 = shifts_jac
    om = (raw[18:42, :]+raw[42:66, :])/(2*h) + (s0+s1)/2
    x = (raw[18:42, :]-raw[42:66, :])/(2*h) + (s0-s1)/2
    field = sy.Matrix.vstack(ep, phi, om)
    need(rank(sy.Matrix.vstack(field, x, dp)) == 74, "all independent axes")

    # tr(e'^{-1} delta e') = 6 delta log c for fixed calibration A.
    out = sy.eye(42)
    ds_up = flat((c*e).inv().T).T*out[:16, :]/6
    lift = sy.zeros(74, 42)
    lift[:16, :] = out[:16, :]/c - flat(e)*ds_up
    lift[16:18, :] = ell*(out[16:18, :]+sy.ones(2, 1)*ds_up)
    lift[66:, :] = 2*d*ds_up
    for a, sj in enumerate(shifts_jac):
        lift[18+24*a:42+24*a, :] = h*(out[18:, :]-sj*lift)
    need(field*lift == out and rank(field) == 42, "exact right lift")
    need(x*lift == sy.zeros(24, 42) and dp*lift == sy.zeros(8, 42), "fixed X,d'")
    bad = lift.copy()
    bad[:16, :] = out[:16, :]/c
    need(ep*bad != out[:16, :], "frozen determinant control")
    need((om-(s0+s1)/2)*lift != out[18:, :], "missing frame derivative control")
    print("true Jacobian rank 74, field rank 42, exact right inverse at fixed X,d'")
    return field, h


def curvature(e, b, coeff):
    B = [sum((coeff[6*i+a]*m for a, m in enumerate(basis)), sy.zeros(4))
         for i in range(4)]
    q = sum((b[i, :]*(B[i]*B[j]-B[j]*B[i])*eta*b[j, :].T)[0, 0]
            for i, j in pairs)
    tr = sum((b[i, :]*B[i]*e for i in range(4)), sy.zeros(1, 4))
    return q, tr


def pullback(e, c, C, H, T):
    """Compare the 74 original rows with pullback from 42 at X=Z=0.

    Test the local algebraic part only. Use log gradients w as fixed jets
    and the connection relative to its compatible origin, so Phi has no
    explicit term. In particular the height rows are generally nonzero.
    """
    g = e.T*eta*e
    w = [sy.Matrix([1, -2, 4, 3])/7, sy.Matrix([-2, 5, 1, 3])/11]
    omega = sy.Matrix([i % 7 - 3 for i in range(24)])/17
    d = sy.Matrix.vstack(*(4*g.inv()*a for a in w))
    field, h = projection(e, c, d)
    z = sy.Symbol("z")
    de = sy.Matrix(4, 4, sy.symbols("de:16"))
    b = e.inv()
    # Exact first jets of the frame, its inverse and its determinant.
    f, inv = e+z*de, b-z*b*de*b
    vol = e.det()*(1+z*(b*de).trace())
    # Height and link gradients from ordered contractions. Frame rows
    # differentiate both the old reference and the replaced frame.
    raw = sy.zeros(74, 1)
    target = sy.zeros(42, 1)
    weight = c**2*e.det()
    target[18:, :] = weight*H*omega
    total = 0
    for a in range(2):
        B = omega+C*w[a]
        da = d[4*a:4*a+4, :]
        raw[18+24*a:42+24*a, :] = weight*(H*B+T.T*da/2)/(2*h)
        q, tr = curvature(f, inv, B)
        raw[66+4*a:70+4*a, :] = weight*(tr.T.subs(z, 0)-3*w[a])/4
        total += (q+((tr-3*w[a].T)*da)[0]/2)/2
    old = (c**2/e.det())*vol**2*total
    ip = b/c-z*b*de*b/c**2
    ep = c**4*e.det()*(1+z*(b*de).trace()/c)
    new = ep*(curvature(c*e+z*de, ip, omega)[0] - 3*sum(
        (v.T*ip*eta*ip.T*v)[0] for v in w)/2)
    for value, column in ((old, raw), (new, target)):
        first = value.diff(z).subs(z, 0).expand()
        column[:16, :] = sy.Matrix([first.coeff(x) for x in de])
    need(raw == field.T*target, "full off-shell pullback")
    need(any(raw[66:, :]) and any(raw[:16, :]), "off-shell control")
    print("off-shell pullback of algebraic density on 74 inputs at fixed scalar jets")


def main():
    e = sy.Matrix([[5, 1, -1, 2], [1, 4, 2, -1],
                   [1, -1, 4, 1], [-2, 1, 1, 3]])/4
    e[:, 0] *= sy.Rational(9, 4)/e.det()
    A = sy.Matrix([[1, 2, 1, 1], [0, 1, -1, 2], [0, 0, 1, -1], [0, 0, 0, 2]])
    c = sy.sqrt((A.T*A).det()*e.det())
    need(c == 3, "positive rational scale")
    determinants(e, A, c)
    pullback(e, c, *algebra(e))


if __name__ == "__main__":
    main()
