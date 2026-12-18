"""Finite calibration of the paid alternating signal, using rational matrices."""
from itertools import product
import sympy as s
from check_affine_algebra import axes, faces, unit, need, zero, generators, curvature
from check_affine_vacuum import boost, eta, wedge, creation


def ext(m):
    return s.Matrix([[m[i, a]*m[j, b]-m[j, a]*m[i, b] for a, b in faces]
                     for i, j in faces])


def perm(cols):
    return unit[:, list(cols)]


def generators4():
    # Role codes are 00, 01, 10, 11. No change of time role in S or T.
    S = perm((0, 2, 1, 3))
    T = perm((0, 3, 1, 2))
    H = unit.copy()
    H[0, 1] = 1
    P = perm((1, 2, 3, 0))
    P[:, 3] *= -1
    a = boost(1)
    zero(T**3-unit, "spatial cycle")
    zero(P**4+unit, "report cycle")
    need(S.det() == -1 and P.det() == H.det() == T.det() == 1, "directions")
    for i in axes:
        j = (i+1) % 4
        m = (P**i)*(H-unit)*(P**(-i))
        need(m == (-1 if i == 3 else 1)*unit[:, i]*unit[j, :], "adjacent shear")
    for i in (0, 1, 2):
        j = (1, 3, 2)[i]
        zero(T**i*a*T**(-i)-boost(j), "single boost")
    J = s.eye(16)
    for i in axes:
        C = creation(i)
        J = J*(C+eta[i, i]*C.T)
    R = wedge(S)
    zero(R*J+J*R, "orientation reversal before readout")
    zero((R*J*R.T)*R-R*J, "transported reader")
    return S, T, a, H, P


def stacked(mats):
    return s.Matrix.vstack(*mats)


def rank(m):
    return s.polys.matrices.DomainMatrix.from_Matrix(m).to_field().rank()


def basis_tests():
    S, T, U, H, P = generators4()
    kron = s.kronecker_product
    # Two separately polarized slots, then the antisymmetric face.
    def label(R):
        return kron(R.T, R.T, ext(R.T)).T-s.eye(96)
    names = stacked([label(H), label(P)])
    eps = s.Matrix([s.LeviCivita(a, b, i, j) for a, b in product(axes, repeat=2)
                    for i, j in faces])
    zero(names*eps, "column rule")
    need(rank(names) == 95, "only complementary slots")
    # Midpoint in each column implies each appears at most once. The
    # diagonal subgroup implies equal total multiplicities in all columns.
    allowed = [(I, i, j) for I in product((0, 1), repeat=4) for i, j in faces
               if len({I[k]+int(k in (i, j)) for k in axes}) == 1]
    need(len(allowed) == 6 and all(sum(I) == 2 for I, _, _ in allowed), "slot degree")
    print("report rows 95/96, allowed pairs", len(allowed))

    def internal(m, kind):
        return {"D": lambda: kron(ext(m), ext(m)),
                "t": lambda: kron(ext(m), m),
                "Dy": lambda: kron(ext(m), ext(m), m),
                "ty": lambda: kron(ext(m), m, m)}[kind]()
    for kind, dim, fixed, odd in (("D", 36, 2, 1), ("t", 24, 0, 0),
                                   ("Dy", 144, 0, 0), ("ty", 96, 2, 1)):
        eq = stacked([internal(g, kind).T-s.eye(dim) for g in (U, T)])
        swap = internal(S, kind).T+s.eye(dim)
        need(dim-rank(eq) == fixed and dim-rank(stacked([eq, swap])) == odd,
             "internal dimensions "+kind)
        if odd:
            pairs = faces if kind == "D" else list(product(axes, repeat=2))
            alt = s.Matrix([s.LeviCivita(i, j, a, b) for i, j in faces for a, b in pairs])
            flat = s.Matrix([eta[i, a]*eta[j, b]-eta[i, b]*eta[j, a]
                             for i, j in faces for a, b in pairs])
            zero(eq*alt, "alternating invariant")
            zero(eq*flat, "metric invariant")
            zero(swap*alt, "odd rule")
            zero(swap*flat-2*flat, "even rule fails")
        print(kind, dim, "proper", fixed, "after exchange", odd)


def cofactor_check():
    # Symbolic e and independently chosen full matrices on each face.
    e = s.Matrix(4, 4, s.symbols("e:16"))
    adj, det = e.adjugate(), e.det()
    for i, j in faces:
        k, l = complement(i, j)
        for a, b in faces:
            minor = e.extract([x for x in axes if x not in (a,b)], [k, l]).det()
            sign = s.LeviCivita(*[x for x in axes if x not in (a,b)], a, b)
            expr = adj[i, a]*adj[j, b]-adj[j, a]*adj[i, b]-sign*det*minor
            need(s.expand(expr) == 0, "two complementary minors")
    print("all 36 complementary minors on 16 free entries")


def complement(i, j):
    k, l = [x for x in axes if x not in (i, j)]
    return (k, l) if s.LeviCivita(i, j, k, l) == 1 else (l, k)




def physical_links():
    # Signed first jets of products, not independently injected responses.
    # Use actual forward edges, invert the stored positive edge on a minus step.
    variables = s.Matrix(s.symbols("b:24"))
    z = s.Matrix(s.symbols("z:36"))
    omega = generators(eta, variables)
    targets = [generators(eta, list(z[6*k:6*k+6, 0])+[0]*18)[0] for k in range(6)]
    e = s.Matrix([[2, 1, 0, 0], [1, 1, 0, 0], [0, 2, 1, 3], [1, 0, 0, 1]])
    need(e.det() == 1, "non-orthogonal frame")
    def times(P, Q):
        a, da = P
        b, db = Q
        return a*b, da*b+a*db
    def inverse(P):
        a, da = P
        b = a.inv()
        return b, -b*da*b
    def edge(i, d, h):
        a, da = s.eye(5), s.zeros(5)
        a[:4, 4] = h*e[:, i]
        da[:4, :4] = d
        da[:4, 4] = h*d*e[:, i]/2
        if h < 0:
            pos, dpos = s.eye(5), s.zeros(5)
            pos[:4, 4] = -h*e[:, i]
            dpos[:4, :4] = -d
            dpos[:4, 4] = h*d*e[:, i]/2
            b, db = inverse((pos, dpos))
            zero(b-a, "negative edge")
            zero(db-da, "negative edge derivative")
            return b, db
        return a, da
    for sign in (-1, 1):
        h = s.Rational(sign, 16)
        p, q = [], []
        for (i, j), D in zip(faces, targets):
            M = times(edge(i, h*omega[i], h), edge(j, h*omega[j]+h*h*D/2, h))
            N = times(edge(j, h*omega[j], h), edge(i, h*omega[i]-h*h*D/2, h))
            R, dR = times(M, inverse(N))
            S, dS = times(N, inverse(M))
            zero(R-S, "flat zero")
            d = (dR-dS)/(2*h*h)
            zero(d[:4, :4]-D, "independent rotations")
            chord = omega[i]*e[:, j]-omega[j]*e[:, i]
            zero(d[:4, 4]-chord+3*h*D*(e[:, i]+e[:, j])/4, "three quarters")
            p.extend([(eta*d[:4, :4])[a, b] for a, b in faces])
            q.extend(list(d[:4, 4]))
        jac = s.Matrix(p+q).jacobian(z.col_join(variables))
        need(jac[:36, :36] == s.eye(36) and rank(jac) == 60, "full local calibration")
        zero(jac*jac.inv()-s.eye(60), "actual right inverse")
        print("signed step", h, "calibration rank", rank(jac), "of 60")

def hostile_controls():
    # When the exchange constraint is removed keep the angular rule exact.
    B = s.Matrix(s.symbols("b:24"))
    w = s.Matrix(s.symbols("w:4"))
    R = generators(eta, B)
    H = s.hessian(curvature(R, eta), B)
    def t(i, j):
        return R[i][:, j]-R[j][:, i]+w[i]*unit[:, j]-w[j]*unit[:, i]
    def pair(y):
        alt, flat = 0, 0
        for i, j in faces:
            k, l = complement(i, j)
            z = t(i, j)
            a, b = unit[:, k], unit[:, l]
            alt += s.Matrix.hstack(a, b, z, y).det()
            flat += (a.T*eta*z)[0]*(b.T*eta*y)[0]-(a.T*eta*y)[0]*(b.T*eta*z)[0]
        return s.Matrix([alt, flat])
    linear = s.Matrix.hstack(*(pair(unit[:, j]) for j in axes)).T
    T = linear[:, 0].jacobian(B)
    K = linear[:, 1].jacobian(B)
    zero(linear[:, 0]-T*B+3*w, "trace")
    zero(linear[:, 1]-K*B, "axial, no ruler drive")
    C = s.Matrix([(eta[i, j]*w[k]-eta[i, k]*w[j]) for i in axes
                  for j, k in faces]).jacobian(w)
    A = s.Matrix([sum(s.LeviCivita(i, j, k, l)*(eta*w)[l] for l in axes)
                  for i in axes for j, k in faces]).jacobian(w)
    zero(T*C-3*unit, "trace coefficient")
    zero(T*A, "trace of axial")
    zero(K*C, "axial of trace")
    zero(K*A+6*unit, "axial coefficient")
    zero(H*C+2*T.T*eta, "trace slope")
    zero(H*A+K.T*eta, "axial slope")
    d = s.Symbol("d")
    M = T+d*K
    den = 1-4*d**2
    zero(M*H.inv()*M.T+s.Rational(3, 2)*den*eta, "Schur complement")
    sol = C+2*d*A
    zero(M*sol-3*den*unit, "translation row")
    zero(H*sol+2*M.T*eta, "connection row")
    zero(sol.T*H*sol/2+3*den*eta, "reduced numerator")
    block = H.row_join(M.T/2).col_join((M/2).row_join(s.zeros(4)))
    for val in (0, s.Rational(1, 4), s.Rational(1, 2), 1):
        mat = block.subs(d, val)
        if 2*val == 1:
            rhs = s.zeros(24, 1).col_join(unit[:, 0])
            need(rank(mat) == 24 and rank(mat.row_join(rhs)) == 25,
                 "failed lift with nonzero w")
        else:
            need(rank(mat) == 28, "regular response")
        print("uncontrolled even part", val, "rank", rank(mat),
              "kinetic", -3/den.subs(d, val) if 2*val != 1 else "singular")

    # Signed report cycles alone do not force the complementary labels.
    L = s.diag(1, -1, -1, -1)
    D = unit[:, 0]*unit[1, :]+unit[:, 1]*unit[0, :]
    S, T, U, Hs, P = generators4()
    m = s.diag(2, 3, 4, 5)
    def witness(e, X):
        return sum(X[i, j]*(e[:, i].T*L*D*e[:, j])[0] for i, j in product(axes, repeat=2))
    X = unit[:, 0]*unit[1, :]-unit[:, 1]*unit[0, :]
    # This elementary transvection adds the first slot into the second.
    X += unit[:, 0]*unit[2, :]-unit[:, 2]*unit[0, :]
    first = witness(m, X)
    need(first == witness(m*P, P.T*X*P), "signed cycle alone")
    # The shear can expose an otherwise invisible second placement.
    n = m.copy()
    n[:, 2] = m[:, 2]+unit[:, 1]
    need(witness(n, X) != witness(n*Hs, Hs.T*X*Hs), "shear obstruction")
    print("direct placement passes cycle but fails shear")

if __name__ == "__main__":
    basis_tests()
    cofactor_check()
    physical_links()
    hostile_controls()
    print("GR_closed=false")
