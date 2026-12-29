"""Точный расчёт для Д19. Требуется SymPy."""
from itertools import product
import sympy as s

Q = s.Rational
x, y, z, t = C = s.symbols("x y z t", real=True)
I = range(4)
eta = s.diag(-1, -1, -1, 1)


def val(e):
    out = s.simplify(s.trigsimp(s.expand(e)))
    if out and out.has(s.tan, s.tanh):
        out = s.trigsimp(s.expand(s.expand_trig(out).rewrite(s.sin)))
    return out


def zero(e):
    if isinstance(e, s.MatrixBase):
        for term in e:
            zero(term)
    else:
        assert val(e) == 0, e


def connection(g):
    """Координатная связность и R^a_bij. В обеих метриках g диагональна."""
    assert g.is_diagonal()
    L = {}
    for a, i, j in product(I, repeat=3):
        entry = (s.diff(g[a, j], C[i]) + s.diff(g[a, i], C[j])
                 - s.diff(g[i, j], C[a])) / (2 * g[a, a])
        if entry:
            L[a, i, j] = val(entry)
    def l(a, i, j):
        return L.get((a, i, j), 0)

    curvature = {}
    for a, b, i, j in product(I, repeat=4):
        u = s.diff(l(a, j, b), C[i]) - s.diff(l(a, i, b), C[j])
        u += sum(l(a, i, k)*l(k, j, b)-l(a, j, k)*l(k, i, b) for k in I)
        if u:
            entry = val(u)
            if entry:
                curvature[a, b, i, j] = entry
    def R(a, b, i, j):
        return curvature.get((a, b, i, j), 0)

    Ric = s.Matrix(4, 4, lambda b, j: sum(R(i, b, i, j) for i in I))
    derivative = {}
    for a, b, i, j in product(I, repeat=4):
        zero(R(a, b, i, j) + R(a, i, j, b) + R(a, j, b, i))
        zero(g[a, a]*R(a, b, i, j) - g[i, i]*R(i, j, a, b))
        for k in I:
            u = s.diff(R(a, b, i, j), C[k])
            for m in I:
                u += (l(a, k, m)*R(m, b, i, j) - l(m, k, b)*R(a, m, i, j)
                      - l(m, k, i)*R(a, b, m, j) - l(m, k, j)*R(a, b, i, m))
            if u:
                entry = val(u)
                if entry:
                    derivative[a, b, i, j, k] = entry
    def d(a, b, i, j, k):
        return derivative.get((a, b, i, j, k), 0)
    for a, b, i, j, k in product(I, repeat=5):
        zero(d(a, b, i, j, k) + d(a, b, j, k, i) + d(a, b, k, i, j))
    return l, Ric.applyfunc(val), derivative


def conservation(g, l, D):
    tau = val(sum(D[i, i]/g[i, i] for i in I))
    S = D - g*tau/2
    for b in I:
        current = 0
        for i in I:
            entry = s.diff(S[i, b], C[i])
            entry -= sum(l(a, i, i)*S[a, b] + l(a, i, b)*S[i, a] for a in I)
            current += entry / g[i, i]
        zero(current)
    return tau


def skew(v):
    return s.Matrix([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])


def decode(D):
    p = -D[3, 3]/2
    R = D[:3, :3]/2 + p*s.eye(3)
    j = D[:3, 3]/2
    return (R + s.I*skew(j)).applyfunc(val)


def moment(col):
    P, u = col.applyfunc(s.re), col.applyfunc(s.im)
    zero(P.dot(u))
    W = s.zeros(4)
    W[:3, :3] = 2*(P*P.T + u*u.T - P.dot(P)*s.eye(3))
    W[:3, 3] = 2*P.cross(u)
    W[3, :3] = W[:3, 3].T
    W[3, 3] = -2*P.dot(P)
    return W


def parallel():
    g = s.diag(-1, -1, -s.cosh(y)**2, s.cos(x)**2)
    l, Ric, derivative = connection(g)
    zero(Ric - s.diag(1, -1, -s.cosh(y)**2, -s.cos(x)**2))
    assert not derivative
    zero(conservation(g, l, Ric))
    D = s.diag(1, -1, -1, -1)
    H = decode(D)
    F = s.Matrix([1, 0, 0])
    zero(H - F*F.T)
    zero((moment(F) + moment(s.I*F))/2 - D)
    zero(s.diff(s.cos(x), x, 2) + s.cos(x))
    print("parallel: Bianchi I+II, nabla R=0, tau=0, D=(1,-1,-1,-1), rank H=1")


def moving():
    A, B = (s.Function(name)(x) for name in ["A", "B"])
    a, b = s.diff(A, x), s.diff(B, x)
    g = s.diag(-1, -1, -s.exp(2*B), s.exp(2*A))
    l, Ric, derivative = connection(g)
    assert derivative
    diag = s.diag(-s.diff(a+b, x)-a*a-b*b, 0,
                  -(s.diff(b, x)+(a+b)*b)*s.exp(2*B),
                  (s.diff(a, x)+(a+b)*a)*s.exp(2*A))
    zero(Ric - diag)
    dPhi = [s.Matrix([0, 1/s.sqrt(6), 0, 0]),
            s.Matrix([s.exp(-A-B)/s.sqrt(2), 0, 0, 0])]
    for v in dPhi:
        zero(sum(s.diff(s.exp(A+B)*v[i]/g[i, i], C[i]) for i in I))
    D = Ric - 3*sum((v*v.T for v in dPhi), s.zeros(4))
    tau = conservation(g, l, D)
    L = -x*x + 2*x**3/3
    h = s.diff(L, x)
    f = -s.diff(h, x) - 3*h*h/4 - Q(1,4) - 3*s.exp(-2*L)/4
    w, dw = s.symbols("w dw", real=True)
    tau_reduced = tau.xreplace({
        s.diff(a, x): s.diff(h,x)/2 + dw, s.diff(b, x): s.diff(h,x)/2 - dw,
        a: h/2+w, b: h/2-w, A: L, B: 0})
    zero(s.expand(tau_reduced).subs(w**2, f))
    zero(f.subs(x, 0) - 1)
    zero(s.diff(f, x).subs(x, 0) + 4)
    jets = {s.diff(a,x): -3, s.diff(b,x): 1, a: 1, b: -1, A: 0, B: 0}
    D0 = D.xreplace(jets)
    zero(D0 - s.diag(-Q(3,2), -Q(1,2), -1, -3))
    R = s.eye(4)
    R[2:, 2:] = s.Matrix([[2, 1], [1, 2]])/s.sqrt(3)
    zero(R.T*eta*R - eta)
    moving_D = R.T*D0*R
    H = decode(moving_D)
    expected = s.Matrix([[Q(17,12), 4*s.I/3, 0],
                         [-4*s.I/3, Q(23,12), 0], [0, 0, 1]])
    zero(H - expected)
    assert [H[:i,:i].det() for i in (1,2,3)] == [Q(17,12), Q(15,16), Q(15,16)]
    r, d, e, j = H[0,0], H[1,1], H[2,2], moving_D[2,3]/2
    columns = [s.Matrix([s.sqrt(r), s.I*j/s.sqrt(r), 0]),
               s.Matrix([0, s.sqrt(d-j*j/r), 0]), s.Matrix([0, 0, s.sqrt(e)])]
    zero(sum((v*v.H for v in columns), s.zeros(3)) - H)
    zero(sum(((moment(v) + moment(s.I*v))/2 for v in columns), s.zeros(4))
         - moving_D)
    k = g*s.Matrix([0,0,Q(1,2),1])
    twist = k[3]*s.diff(k[2],x) - k[2]*s.diff(k[3],x)
    zero(twist.xreplace(jets) - 2)
    # Уравнение длины в координатах x,y,z-t/2,t при произвольных A,B.
    v2 = s.exp(2*A) - s.exp(2*B)/4
    hz = s.exp(2*A + 2*B)/v2
    beta = -s.exp(2*B)/(2*v2)
    dv = s.diff(v2,x)/(2*v2)
    lap = s.diff(dv,x) + dv**2 + dv*s.diff(hz,x)/(2*hz)
    om = v2*s.diff(beta,x)**2/(2*hz)
    Rnn = (Ric[3,3] + Ric[2,2]/4)/v2
    zero(Rnn - lap - om)
    zero(om.xreplace(jets) - Q(32,9))
    zero(lap.xreplace(jets) + Q(71,9))
    print("stationary: Bianchi I+II, two harmonic scalars, div S=0, tau=0")
    print("adapted: D_tz=-8/3, twist=2, leading minors H=(17/12,15/16,15/16)")


def algebra():
    r, q, z, v, j, c = s.symbols("r q z v j c", real=True)
    H = s.Matrix([[r,-s.I*j,0],[s.I*j,q,0],[0,0,z]])
    T = s.diag(-r,-q,-z,0) + (r+q+z)*s.eye(4)/2
    T[2,3] = T[3,2] = -j
    # В адаптированном базисе перекрёстные компоненты R сокращаются.
    T[0,2] = T[2,0] = v
    a, b = s.Matrix([s.sqrt(1-c*c),0,c,1]), s.Matrix([-s.sqrt(1-c*c),0,c,1])
    u = s.Matrix([1,-s.I*c,0])
    zero((a.T*T*b)[0] - (u.H*H*u)[0])
    F = s.Matrix([1,s.I,0])
    zero(F.T*F)
    assert (F*F.H).rank() == 1
    X, Y, Z = s.symbols("X Y Z")
    args = (0, 1, 3)
    pairs = [(0,1), (0,3), (1,3)]
    def dv(p1, p2, p3):
        sign = 1
        ids = []
        for a0, b0 in (p1,p2,p3):
            if a0 == b0:
                return 0
            if a0 > b0:
                a0, b0, sign = b0, a0, -sign
            ids.append(pairs.index((a0,b0)))
        assert len(set(ids)) == 3
        if (ids[1] - ids[0]) % 3 != 1:
            sign = -sign
        return sign*(X,Y,Z)[ids[0]]
    def cyc(last, pair):
        return sum(dv((args[j], args[(j+1)%3]), (args[(j+2)%3],last), pair)
                   for j in range(3))
    zero(-cyc(0,pairs[2]) + cyc(1,pairs[1]) + cyc(3,pairs[0]) - 2*X)
    P = s.Matrix(s.symbols("p0:3"))
    K = skew(P)
    zero(sum(K[i,i]*K[j,j] - K[i,j]*K[j,i]
             for i in range(3) for j in range(i+1,3)) - P.dot(P))
    print("null pairs, rank-one trace obstruction, cyclic contraction: exact")


if __name__ == "__main__":
    algebra()
    parallel()
    moving()
