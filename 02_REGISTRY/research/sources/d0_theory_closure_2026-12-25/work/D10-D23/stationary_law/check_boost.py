"""Exact checks for BOOST_RU.md. Python 3 and SymPy, no data files."""
from itertools import product
from sympy import Matrix, Rational as Q, diag, expand, eye, factor, sqrt, symbols, zeros

J, ALL = range(3), range(4)
e = [eye(4)[:, j] for j in ALL]
v3 = [eye(3)[:, j] for j in J]


def wedge(a, b):
    return a*b.T-b*a.T


def skew(P, b):
    return P.row_join(b).col_join((-b.T).row_join(zeros(1)))


def cross(a):
    x, y, z = a
    return Matrix([[0, z, -y], [-z, 0, x], [y, -x, 0]])


def zero(x):
    if isinstance(x, Matrix):
        return all(expand(y) == 0 for y in x)
    return expand(x) == 0


def symmetric(n, name):
    return Matrix(n, n, lambda i, j: symbols(f"{name}{min(i,j)}{max(i,j)}"))


def angular(g, W, z, s, r, t, j, F):
    # C2, blocks 2 and 3. W already contains the initial-edge multiplier.
    D = F*g
    return sum(2*(D*W[k]-W[k]*g*F)[j, k]
               + r[k]*(D[j, k]*z[k]-D[k, k]*z[j])
               - t[j]*s[k]*(D[j, j]*z[k]-D[k, j]*z[j])/2 for k in ALL)


def reading(g, W, s, r, t):
    return Matrix([sum(r[i]*(W[j]*g)[j, i]-r[j]*(W[i]*g)[j, j]
                       - s[i]*t[j]*(W[j]*g)[j, j]/2
                       + t[i]*s[j]*(W[i]*g)[j, i]/2 for j in ALL)
                   for i in ALL])


def odd():
    G = symbols("G", nonzero=True)
    H = symmetric(3, "g")
    g = diag(H, G)
    r = [*symbols("r0:3"), 1]
    s = [*symbols("s0:3"), 0]
    t = [*symbols("t0:3"), 0]
    z = Matrix(symbols("z0:4"))
    O = cross(symbols("a0:3"))
    W = [skew(cross(symbols(f"p{i}_0:3")), Matrix(symbols(f"b{i}_0:3")))
         for i in J]+[skew(O, Matrix(symbols("d0:3")))]
    U = Matrix.hstack(*[W[j][:3, 3] for j in J])
    R = diag(*r[:3])
    for i, m in product(J, repeat=2):
        actual = angular(g, W, z, s, r, t, i, wedge(e[m], e[3]))
        assert zero(actual-2*G*U[i,m]+2*(O*H)[i,m]
                    + (2*G*U.trace()-G*z[3])*int(i == m))
        if i < m:
            actual = angular(g, W, z, s, r, t, 3, wedge(e[i], e[m]))
            assert zero(actual-2*((H*U)[i,m]-(H*U)[m,i])
                        +(r[i]-r[m])*H[i,m]*z[3])
    assert zero(reading(g, W, s, r, t)[3]-G*U.trace()+(R*O*H).trace())
    H = -Matrix([[1, sqrt(3)/2, 0], [sqrt(3)/2, 1, 0], [0, 0, 1]])
    R = diag(-Q(1,2), Q(1,2), 0)
    O = H.inv()*(R*H-H*R)*H.inv()/4
    U = O*H+eye(3)/4
    assert (R*O*H).trace() == Q(3,4) and O != zeros(3)
    assert zero(2*(H*U-U.T*H)-(R*H-H*R))
    # If each column satisfies the transmitted scalar identity, the
    # weighted diagonal sum is scalar, so the commutator vanishes.
    x, y, zeta = symbols("x y zeta")
    D = diag(x, y, zeta)
    assert zero((D*H-H*D).subs({x: zeta, y: zeta}))
    assert not zero((D*H-H*D).subs({x: 0, y: 1, zeta: 1}))
    print("13 odd rows, one-level resonance, weighted commutator")


def depth():
    # Exact local labels only. Once a coordinate leaves 0 it never
    # returns to 0 in the subtree, and pi cannot repeat on a path.
    def need(mask):
        used = 0
        for a, b in zip(mask, mask[1:]):
            used += 1
            if not a and not b:
                return used
        raise AssertionError("depth too short")
    patterns = [p for p in product((False, True), repeat=8) if sum(p) <= 3]
    assert max(need(p) for p in patterns) == 7
    assert 1+max(need(p) for p in patterns) == 8
    # The all-pi z_3 mode is invisible to the one-level angular rows.
    g = diag(symmetric(3, "g"), 2)
    W = [zeros(4) for _ in ALL]
    for i, j, k in product(ALL, repeat=3):
        if j < k:
            assert zero(int(i == 3)*angular(g, W, e[3], [0]*4, [-1,-1,-1,1],
                                [0]*4, i, wedge(e[j], e[k])))
    print("depth 7 + 1, all-pi temporal reading")


def even():
    H = symmetric(3, "g")
    g = diag(H, 2)
    p, u, c = [Matrix(symbols(f"{x}0:3")) for x in "puc"]
    r, s, t = [Matrix(symbols(f"{x}0:3")) for x in "rst"]
    R, C = diag(*r), diag(*[(a+1)/2 for a in r])
    W = [skew(wedge(v3[i], u)+s[i]*cross(p), zeros(3,1)) for i in J]
    W.append(skew(zeros(3), u-C*c/2))
    z = c.col_join(zeros(1))
    ss, rr, tt = [*s,0], [*r,1], [*t,0]

    def row(j, F):
        # Remove the term proportional to s.c, zero by N and F.
        return angular(g,W,z,ss,rr,tt,j,F)+tt[j]*(F*g)[j,j]*s.dot(c)/2

    P = Matrix([row(3, wedge(e[a], e[3])) for a in J])
    A = Matrix([sum(row(j, wedge(e[j], e[a])) for j in J) for a in J])
    Y = reading(g,W,ss,rr,tt)[:3,:]-C*P/2
    actual = P+A
    expected = 4*H*u+R*H*c-H*(eye(3)+3*R)*c/2
    expected -= s*sum(t[j]*H[j,j]*c[j] for j in J)/2
    assert zero((actual-expected).applyfunc(
        lambda h: expand(h).subs({s[j]*t[j]: 1-r[j] for j in J})))
    assert zero(P.subs(dict.fromkeys(p, 0))-4*H*u+H*R*c)
    # Test the cancellation in the curl including all rotational
    # variables on a nonsymmetric ordinary frequency.
    q = [Q(1,2), -Q(2,3), Q(3,4)]
    sub = {}
    for i, h in enumerate(q):
        sub.update({t[i]: h, s[i]: 2*h/(1+h*h), r[i]: (1-h*h)/(1+h*h)})
    assert zero(s.cross(Y-Y.subs(dict.fromkeys(p, 0))).subs(sub))
    print("real boost and active contractions, rotational cancellation")

    v, q, n = v3[1]-v3[2], v3[1]+v3[2], v3[0]
    a, f, w = symbols("a f w")
    sub = {**dict(zip(c, a*n+f*v)), **dict(zip(u, w*v)),
           **dict(zip(r,[1,-Q(1,2),-Q(1,2)])), **dict(zip(s, sqrt(3)*q/2)),
           **dict(zip(t, sqrt(3)*q))}
    x, b, h = H[0,0], n.dot(H*v), v.dot(H*v)
    bp, hp = n.dot(H*q), q.dot(H*v)
    E = Matrix([-x*a+b*(4*w+5*f/4),
                -5*b*a/2+h*(4*w-f/4),
                -5*bp*a/2+hp*(4*w-7*f/4)])
    assert zero(n.row_join(v).row_join(q).T*actual.subs(sub)-E)
    assert zero(v.dot(Y+actual/16).subs(sub)+9*(2*b*a+h*f)/64)
    det = E.jacobian([a,f,w]).det()
    assert zero(det+3*(2*x*h*hp-5*b*(2*b*hp-bp*h)))
    assert factor((h*E[0]-b*E[1]).subs({f: -2*b*a/h})+(x*h+b*b/2)*a) == 0
    control = {a:0, f:1, w:Q(1,16)}
    control.update({H[i,j]: -int(i == j) for i in J for j in J})
    assert zero(E.subs(control))
    assert v.dot(Y+actual/16).subs(sub).subs(control).expand() == Q(9,32)
    print("exceptional plane determinant and extra scalar")


def plane():
    b = symbols("b", nonzero=True)
    r = 2*b*b-1
    val = sum((1-e*b)**3*(1+e*r/b)**2/4 for e in (-1, 1))-(1-r)**3
    assert factor(val-(1-b*b)**2*(4*b*b-1)**2/(2*b*b)) == 0
    x = symbols("x")
    assert zero(2*(2*x*x-1)**2-1-x-(x-1)*(2*x+1)*(4*x*x+2*x-1))
    print("weighted plane identity and two-cycles")


def endpoints():
    D = symmetric(4, "D")
    d = Matrix([0,*symbols("d1:3")])
    c = Matrix([0,*symbols("c1:3")])
    u = d+c/2
    W = [skew(wedge(v3[i],u),zeros(3,1)) for i in J]+[skew(zeros(3),d)]
    z = c.col_join(zeros(1))

    def value(w, z, r):
        return sum((w[i]*D*w[j]-w[j]*D*w[i])[i,j]
                   +r[j]*((w[i]*D)[i,j]*z[j]-(w[i]*D)[j,j]*z[i])
                   for i,j in product(ALL,repeat=2))

    H = D[:3,:3]
    target = 2*d.dot(H*d)+d.dot(H*c)+c.dot(H*c)/2
    for W0 in [W[0],zeros(4)]:
        assert zero(value([W0,*W[1:]],z,[-1,1,1,1])-target)
    W0 = skew(wedge(v3[0],d),zeros(3,1))
    assert zero(value([W0,zeros(4),zeros(4),W[3]],zeros(4,1),[1,-1,-1,1])
                -2*d.dot(H*d))
    print("ordinary axis, endpoint and double corner with arbitrary D")


def one_combination():
    w = Matrix([7, 3, 1])
    assert w[0]**2 > 2*(w[1]+w[2])**2 and w[1]**2 > 2*w[2]**2
    for a in product((-1,0,1), repeat=3):
        assert (w.dot(Matrix(a)) == 0) == (a == (0,0,0))
    # Symbol in the twelve possible exceptional frequencies.
    exceptional = [a for a in product((-1,0,1), repeat=3) if a.count(0) == 1]
    assert len(exceptional) == 12
    assert min(abs(w.dot(Matrix(a))) for a in exceptional) == 2
    s, r = [Matrix(symbols(f"{n}0:3")) for n in "sr"]
    P = Matrix(3,3,symbols("P0:9"))
    L = cross(symbols("L0:3"))
    H = symmetric(3, "g")
    V = [cross(symbols(f"v{j}_0:3")) for j in J]
    def one(P, V):
        return 2*sum(1-x for x in r)*P*w+2*sum(V,zeros(3))*H*w
    altered = [V[j]+(1-r[j])*L for j in J]
    assert zero(one(P,V)-one(P-L*H,altered))
    assert zero((P-L*H).trace()-P.trace())
    # Curl identities plus one observed column recover every entry.
    for j in J:
        assert zero(s.dot(w)*P[:,j]-s[j]*P*w
                    -sum((w[m]*(s[m]*P[:,j]-s[j]*P[:,m]) for m in J),zeros(3,1)))
    print("one combination, 12 nonzero symbols, frame invariance")


if __name__ == "__main__":
    odd()
    depth()
    even()
    plane()
    endpoints()
    one_combination()
