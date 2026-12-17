"""Exact local algebra of the affine-order comparison in four dimensions.

The two frames have the same Lorentz signature. All 24 generators and all
24 comparator coordinates are independent. This test does not identify a
physical carrier or establish a continuum limit.
"""
from itertools import combinations, product

import sympy as sy


axes = range(4)
faces = tuple(combinations(axes, 2))
unit = sy.eye(4)


def need(ok, what):
    if not ok:
        raise ArithmeticError(what)


def zero(mat, what):
    need(all(sy.expand(v) == 0 for v in mat), what)


def generators(ginv, coeff):
    # coeff[6*mu + i] = (g B_mu)_{jk}, (j,k) = faces[i], j<k.
    out = []
    for mu in axes:
        a = sy.zeros(4)
        for j, (u, v) in enumerate(faces):
            a[u, v] = coeff[6*mu+j]
            a[v, u] = -a[u, v]
        out.append(ginv*a)
    return out


def chord(mats):
    return sy.Matrix.vstack(*[mats[i][:, j]-mats[j][:, i] for i, j in faces])


def curvature(mats, ginv):
    return sum(((mats[i]*mats[j]-mats[j]*mats[i])*ginv)[i, j]
               for i, j in faces)


def creation(i):
    # Exterior basis e_S in binary subset order, including vacuum and top form.
    a = sy.zeros(16)
    for mask in range(16):
        if not (mask & (1 << i)):
            sign = (-1)**bin(mask & ((1 << i)-1)).count("1")
            a[mask | (1 << i), mask] = sign
    return a


def exterior(g, mats, w, torsion):
    ident = sy.eye(16)
    a = [creation(i) for i in axes]
    gamma = [a[i]+sum((g[i, j]*a[j].T for j in axes), sy.zeros(16))
             for i in axes]
    for i, j in product(axes, repeat=2):
        zero(a[i]*a[j].T+a[j].T*a[i]-int(i == j)*ident, "CAR")
        zero(gamma[i]*gamma[j]+gamma[j]*gamma[i]-2*g[i, j]*ident,
             "Clifford signature")
    # Affine frame action on all exterior powers, not just degree one.
    def lift(m):
        return sum((m[i, j]*a[i]*a[j].T for i, j in product(axes, repeat=2)),
                   sy.zeros(16))

    def comm(m, n):
        return m*n-n*m
    lifted = [lift(b) for b in mats]
    for i, j in product(axes, repeat=2):
        rhs = sum((mats[i][k, j]*gamma[k] for k in axes), sy.zeros(16))
        zero(comm(lifted[i], gamma[j])-rhs, "Lorentz action on Clifford vector")
    shifted = [lifted[i]+w[i]*lift(unit) for i in axes]
    for index, (i, j) in enumerate(faces):
        action = comm(shifted[i], a[j])-comm(shifted[j], a[i])
        rhs = sum((torsion[4*index+k]*a[k] for k in axes), sy.zeros(16))
        zero(action-rhs, "affine order on the whole exterior algebra")


def check(name, g):
    ginv = g.inv()
    B = sy.Matrix(sy.symbols("b:24"))
    y = sy.Matrix(sy.symbols("y:24"))
    w = sy.Matrix(sy.symbols("w:4"))
    mats = generators(ginv, B)
    desired = [unit[:, i]*w.T-ginv*w*unit[:, i].T*g for i in axes]
    C = sy.Matrix([(g*m)[j, k] for m in desired for j, k in faces])
    for m in mats+desired:
        zero(m.T*g+g*m, "Lorentz generator")
    for computed, direct in zip(generators(ginv, C), desired):
        zero(computed-direct, "24 coefficients of C(w)")

    L = chord(mats).jacobian(B)
    torsion = chord([mats[i]+w[i]*unit for i in axes])
    zero(torsion-L*(B-C), "inhomogeneous chord")
    need(L.rank() == 24 and abs(L.det()) == 16, "invertible torsion map")
    T = sy.Matrix([sum(mats[i][i, j] for i in axes) for j in axes]).jacobian(B)
    zero(T*C-3*w, "trace vector")

    Q = curvature(mats, ginv)
    H = sy.hessian(Q, B)
    inv = H.inv()
    need(H.rank() == 24 and H.det() == 256, "Palatini Hessian")
    zero(H*inv-sy.eye(24), "Palatini inverse")
    zero(H*C+2*T.T*ginv*w, "trace derivative")
    zero(T*inv*T.T+sy.Rational(3, 2)*g, "trace Schur complement")

    def q(v):
        return (v.T*H*v)[0]/2
    need(sy.expand(Q-q(B)) == 0, "direct quadratic response")
    need(sy.expand(q(C)+3*(w.T*ginv*w)[0]) == 0, "sign and factor")
    need(sy.expand(curvature(desired, ginv)-q(C)) == 0, "direct C response")

    # A nonsingular change y -> lam = L^t y does not tie any rows together.
    lam = L.T*y
    X = B+inv*lam
    Y = inv*lam+C
    full = Q+(y.T*torsion)[0]
    need(sy.expand(full-Q-(lam.T*(B-C))[0]) == 0, "translation to dual coordinates")
    need(sy.expand(full-q(X)+q(Y)-q(C)) == 0, "affine normal form")
    variables = B.col_join(y)
    jac = X.col_join(Y).jacobian(variables)
    raw = H.row_join(L.T).col_join(L.row_join(sy.zeros(24)))
    diag = sy.diag(H, -H)
    zero(jac.T*diag*jac-raw, "pullback of 48 independent rows")
    need(jac.rank() == diag.rank() == raw.rank() == 48, "joint invertibility")
    need(raw.det(method="domain-ge") == L.det()**2, "joint determinant")
    critical = C.col_join(-L.T.inv()*H*C)
    gradient = sy.Matrix([sy.diff(full, v) for v in variables])
    zero(gradient-raw*(variables-critical), "all stationary equations")
    zero((gradient.jacobian(w).T*critical)+6*ginv*w, "reduced ruler derivative")

    # If y is held at zero, B=0 is stationary for every w and the entire
    # kinetic response is absent. Its omitted y row is nevertheless nonzero.
    w0 = sy.Matrix([1, g[0, 1]/2, 0, 0])
    c0 = C.subs(dict(zip(w, w0)))
    need(q(c0) == -3, "timelike witness")
    dropped = gradient.subs(dict.fromkeys(variables, 0)).subs(dict(zip(w, w0)))
    zero(dropped[:24, :], "spurious solution without the comparator")
    need(dropped[24:, :] == -L*c0 != sy.zeros(24, 1), "missing y equation")
    # Pure axial freedom preserves every longitudinal observation and T.
    # In Lorentz signature it can even cancel the entire kinetic term.
    dual = ginv*w
    axial = sy.Matrix([sum(sy.LeviCivita(i, j, k, l)*dual[l] for l in axes)
                       for i in axes for j, k in faces])
    zero(T*axial, "axial trace")
    z = sy.Matrix(sy.symbols("z:4"))
    ax = generators(ginv, axial)
    zero(sum((z[i]*ax[i]*z for i in axes), sy.zeros(4, 1)), "axial longitudinal")
    need(sy.expand(q(C+axial)) == 0, "axial erasure")
    exterior(g, mats, w, torsion)
    print(name, "det L", L.det(), "det H", H.det(),
          "joint rank 48, det", L.det()**2, "Clifford dimension 16")


if __name__ == "__main__":
    check("orthogonal", sy.diag(1, -1, -1, -1))
    check("null", sy.Matrix([[0, 1, 0, 0], [1, 0, 0, 0],
                             [0, 0, -1, 0], [0, 0, 0, -1]]))
    print("B, y and w identities, missing y and axial counterexamples verified")
