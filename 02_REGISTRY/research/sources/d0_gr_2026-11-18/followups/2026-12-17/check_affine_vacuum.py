"""Exact tests for the calibrated affine sector and the smaller Palatini block."""
from itertools import permutations, combinations_with_replacement
import sympy as s
from check_affine_algebra import axes, faces, unit, creation, generators, curvature, need, zero


grades = [[i for i in range(16) if bin(i).count("1") == k] for k in range(5)]
active = grades[1] + grades[0]
ordered = tuple(permutations(axes, 2))
sym = list(combinations_with_replacement(axes, 2))
eta = s.diag(1, -1, -1, -1)


def boost(i):
    m = s.eye(4)
    m[0, 0] = m[i, i] = s.Rational(5, 4)
    m[i, 0] = m[0, i] = s.Rational(3, 4)
    return m


def wedge(m):
    c = [creation(i) for i in axes]
    ops = [sum((m[i, j]*c[i] for i in axes), s.zeros(16)) for j in axes]
    out = s.zeros(16)
    for mask in range(16):
        x = s.eye(16)[:, 0]
        for j in reversed(axes):
            if mask & (1 << j):
                x = ops[j]*x
        out[:, mask] = x
    return out


def lift(b, extra=0):
    proj = s.diag(*[int(j == 0) + extra*int(j in grades[2]) for j in range(16)])
    return s.eye(16) + sum((b[i]*creation(i) for i in axes), s.zeros(16))*proj


def kronecker_constraints(a, b):
    # Unknown F indexed by output, then input. aF = Fb.
    return s.kronecker_product(a, s.eye(b.rows))-s.kronecker_product(s.eye(a.rows), b.T)


def intertwiners():
    z = s.Symbol("z")
    rel = z**2+z-1
    tests = [s.rem(1-z**d-z**(2*d), rel, z) for d in range(1, 5)]
    need([t == 0 for t in tests] == [True, False, False, False], "golden split")
    pair_rows, first_rows = [], []
    for j in (1, 2, 3):
        B = boost(j)
        zero(B.T*eta*B-eta, "boost")
        ext = wedge(B)
        sym2 = s.Matrix([[B[k, i]*B[l, q]+int(k != l)*B[l, i]*B[k, q]
                          for i, q in sym] for k, l in sym])
        ext2 = ext.extract(grades[2], grades[2])
        pair_rows.append(kronecker_constraints(ext2, sym2))
        first_rows.append(kronecker_constraints(B, B))
        zero(ext*lift(unit[:, 0], 2)-lift(B[:, 0], 2)*ext, "extra high sector")
    sym_rank = s.Matrix.vstack(*pair_rows).rank()
    first = s.Matrix.vstack(*first_rows)
    need(first.rank() == 15 and sym_rank == 60, "intertwiner dimensions")
    zero(first*unit.reshape(16, 1), "identity spans first sector")
    print("golden remainders", tests, "commutant rank", first.rank(),
          "symmetric to exterior rank", sym_rank)


def affine_path():
    B, D = 2*boost(1), boost(3)/3
    b, c = s.Matrix([2, 0, -1, 3])/4, s.Matrix([-1, 4, 1, 1])/3
    def homogeneous(m, u):
        return m.row_join(u).col_join(s.Matrix([[0, 0, 0, 0, 1]]))
    def rep(m, u, k):
        return lift(u, k)*wedge(m)
    for k in (0, 2):
        L, M = rep(B, b, k), rep(D, c, k)
        prod = L*M
        zero(prod-rep(B*D, b+B*c, k), "sixteen-state product")
        zero(rep(B.inv(), -B.inv()*b, k)*L-s.eye(16), "sixteen-state inverse")
        zero(prod[:, active]-s.eye(16)[:, active]*homogeneous(B*D, b+B*c), "five columns")
    need(rep(B, b, 0) != rep(B, b, 2), "higher grades remain distinct")
    # Drop scale compatibility. Conjugate the six-dimensional null extension
    # with a fixed shear of scalar addresses. Vacuum-to-vector tests still pass.
    def shear_shift(x):
        base = s.eye(16)
        for j in axes:
            base[1 << j, 0] = x[j]
            base[15, 1 << j] = (x.T*eta)[j]
        base[15, 0] = (x.T*eta*x)[0]/2
        shear = s.eye(16)
        shear[0, 15] = 1
        return shear*base*shear.inv()
    X, Y = shear_shift(b), shear_shift(c)
    zero(X*Y-shear_shift(b+c), "unsplit translations")
    zero(X.extract(grades[1], [0])-b, "first vacuum reading")
    for j in (1, 2, 3):
        W = wedge(boost(j))
        zero(W*X-shear_shift(boost(j)*b)*W, "unsplit Lorentz covariance")
    scale = wedge(2*unit)
    diff = (X*scale*Y-lift(b)*scale*lift(c)).extract(grades[1], [0])
    need(diff != s.zeros(4, 1), "re-entering higher grade without scale")
    print("two different full lifts, one five-column action, unsplit error", list(diff))



def readout():
    from functools import reduce
    from operator import mul
    single = s.eye(16)[:, grades[1]]
    gamma = [creation(i) + eta[i, i]*creation(i).T for i in axes]
    J = reduce(mul, gamma)
    zero(J*J+s.eye(16), "volume square")
    zero(J.T+J, "orthogonal volume")
    zero(J[:, 0]-s.eye(16)[:, 15], "volume orientation")
    zero(J*single*single.T*J.T-s.diag(*[int(i in grades[3]) for i in range(16)]),
         "volume sends singles to triples")
    for j in (1, 2, 3):
        ext = wedge(boost(j))
        zero(ext*J-J*ext, "proper covariance")
    # Classify signed words and simultaneous scalar and four-vector readings.
    words = set()
    todo = [s.ImmutableMatrix(s.eye(16))]
    while todo:
        D = todo.pop()
        if D in words:
            continue
        words.add(D)
        todo.extend(s.ImmutableMatrix(op*D) for op in gamma)
    need(len(words) == 32, "complete signed word group")
    frames = [wedge(boost(i)) for i in (1, 2, 3)]
    good = [D for D in words if all((D*U)[0, :] == D[0, :] for U in frames)]
    need(set(good) == set(map(s.ImmutableMatrix, (J, -J, s.eye(16), -s.eye(16)))),
         "two signed representatives")
    r, f, a, b, t = s.symbols("r f a b t")
    u = s.Matrix(s.symbols("u:4"))
    v = s.Matrix(s.symbols("v:4"))
    other = s.eye(16)[:, [5, 6, 9, 10]]*s.Matrix(s.symbols("z:4"))
    x = (r*s.eye(16)[:, 3]+f*s.eye(16)[:, 12]+a*s.eye(16)[:, 0] +
         b*s.eye(16)[:, 15]+t*(single*u+J*single*v)+other)
    for D, mass, y in ((s.eye(16), a, u), (-J, b, v)):
        y0 = D*x
        need(s.expand((D[:, 3].T*y0)[0]) == r and y0[0] == mass, "routed scalar")
        zero(single.T*y0-t*y, "routed tangent")
        for sign in (1, -1):
            amp = ((D[:, 3]+sign*s.eye(16)[:, 0]).T*y0)[0]
            need(s.expand(amp**2-(r+sign*mass)**2) == 0, "masses")
    # If the reference stays at 1 instead, its J-partner is the reserve at 14.
    need(abs(J[1, 14]) == 1 and J[1, 1] == 0, "old reference is moved")
    print("signed words", len(words), "invariant", len(good), "two paired readings")


def transverse_failure(H, T, C):
    # Orthogonal physical frame. Two transverse null vectors with unit pairing.
    time, space = unit[:, 0], unit[:, 1]
    def axial(v):
        return s.Matrix([sum(s.LeviCivita(i, j, k, l)*(eta*v)[l] for l in axes)
                         for i in axes for j, k in faces])
    r, n = axial(time+space), axial(time-space)/12
    pair = r.row_join(n)
    zero(T*pair, "transverse")
    zero(C.T*H*pair, "no trace coupling")
    zero(pair.T*H*pair-s.Matrix([[0, 1], [1, 0]]), "dual null frame")
    a = time+space
    e = unit
    for i, j in permutations(axes, 2):
        e = e+s.Rational((2*i+3*j) % 4-2, 100)*unit[:, i]*unit[j, :]
    def test(frame):
        g = frame.T*eta*frame
        gi = g.inv()
        vars_ = s.Matrix(s.symbols("b:24"))
        Q = curvature(generators(gi, vars_), gi)
        Hf = s.hessian(Q, vars_)
        Tf = s.Matrix([sum(m[i, j] for i, m in enumerate(generators(gi, vars_)))
                       for j in axes]).jacobian(vars_)
        def transported(column):
            mats = generators(eta, column)
            w = [frame.T*eta*sum((frame[k, i]*mats[k] for k in axes), s.zeros(4))*frame
                 for i in axes]
            return s.Matrix([m[u, v] for m in w for u, v in faces])
        null_norm = (a.T*gi*a)[0]
        h = transported(r)-3*null_norm*transported(n)
        zero(Tf*h, "transverse, changed frame")
        need((h.T*Hf*h)[0]/2 == -3*null_norm, "false section cancels kinetic term")
        return (h.T*Hf*h)[0]
    need(test(unit) == 0 and test(e) != 0, "transverse rank drop")
    need((a.T*eta*a)[0] == 0 and 2*a[0]**2 != 0, "null Einstein source")
    print("rank-changing extra column, flat spurious null scalar verified")

def reduction(g):
    gi = g.inv()
    B = s.Matrix(s.symbols("b:24"))
    omega = generators(gi, B)
    w = s.Matrix(s.symbols("w:4"))
    ideal = [unit[:, i]*w.T-gi*w*unit[:, i].T*g for i in axes]
    C = s.Matrix([(g*m)[j, k] for m in ideal for j, k in faces]).jacobian(w)
    T = s.Matrix([sum(omega[i][i, j] for i in axes) for j in axes]).jacobian(B)
    H = s.hessian(curvature(omega, gi), B)
    # Build the four common vacuum settings from all ordered faces.
    alpha = s.Matrix(s.symbols("a:4"))
    extra = sum(alpha[j]*(omega[i][i, j]-omega[j][i, i] +
                w[i]*int(i == j)-w[j]) for i, j in ordered)/2
    need(s.expand(extra-(alpha.T*(T*B-3*w))[0]/2) == 0, "determinant trace")
    if g == eta:
        transverse_failure(H, T, C)
    zero(H*C+2*T.T*gi, "owned cross term")
    zero(T*C-3*unit, "C trace")
    block = H.row_join(T.T/2).col_join((T/2).row_join(s.zeros(4)))
    rhs = s.zeros(24, 4).col_join(3*unit/2)
    critical = C.col_join(4*gi)
    zero(block*critical-rhs, "all stationary rows")
    need(block.det(method="domain-ge") == s.Rational(81, 16)*g.det(),
         "nonsingular reduced block")
    zero(critical.T*block*critical-2*critical.T*rhs+6*gi, "full reduced Hessian")
    # Retain an unconstrained physical connection (first 24 coordinates).
    change = s.eye(24).row_join(-C*g/4).col_join(s.zeros(4, 24).row_join(-g/4))
    zero(change.T*s.diag(H, 6*gi)*change-block, "off-shell normal form")
    zero(block.inv()*rhs-critical, "unique recovery")
    # An explicitly null dPhi must still supply a nonzero derivative.
    null = s.Matrix([1, 1, 0, 0]) if g == eta else unit[:, 0]
    need((null.T*gi*null)[0] == 0 and rhs.T*critical*null != s.zeros(4, 1),
         "null gradient has response")
    both = s.diag(block, block)
    force = s.diag(rhs, rhs)
    need(both.rank() == 56 and force.rank() == 8, "joint two-ruler rank")
    tied = s.zeros(56, 52)
    tied[:28, :28] = s.eye(28)
    tied[28:52, 28:52] = s.eye(24)
    tied[52:, 24:28] = unit
    reduced = -force.T*tied*(tied.T*both*tied).inv()*tied.T*force/2
    zero(reduced+s.Rational(3, 2)*s.Matrix.vstack(gi.row_join(gi), gi.row_join(gi)),
         "shared setting detects only the mean")
    need(reduced.rank() == 4, "shared rank")
    print("det g", g.det(), "det per ruler", block.det(method="domain-ge"),
          "joint 56, kinetic rank 8, shared rank", reduced.rank())


if __name__ == "__main__":
    intertwiners()
    affine_path()
    readout()
    reduction(eta)
    reduction(s.Matrix([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]]))
    print("GR_closed=false")
