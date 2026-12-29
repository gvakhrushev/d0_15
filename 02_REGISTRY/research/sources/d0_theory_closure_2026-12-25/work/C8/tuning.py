"""C8. A false infinite continuation, passive transfer and singular projections."""
from itertools import product

import sympy as s

from check import EYE, PAIRS, encode, symbol, wedge
from compensation import unpack
from oblique import skew

I = s.eye(3)
HALF = s.Rational(1, 2)
d = s.Symbol("d")
u = 1-d
b, t, r, p, z, x = s.symbols("b t r P Z x")
B0, P0, Z0, R0 = s.symbols("B0 P0 Z0 R0")


def zero(vals):
    for j, expr in enumerate(vals):
        if expr != 0:
            test = s.cancel(expr)
            assert test == 0, (j, s.factor(test))


def ax(R):
    a, c, f = R
    return s.Matrix([[0, f, -c], [-f, 0, a], [c, -a, 0]])


def unax(J):
    return s.Matrix([J[1, 2], J[2, 0], J[0, 1]])


def pack(W, w):
    return s.Matrix([0] + [D[i, j] for D in W for i, j in PAIRS] + list(w))


def branch():
    # All 45 unprojected rows as rational functions of tan(p/2).
    tau = s.Symbol("tau")
    a, f, h, G = s.symbols("a f h G")
    g = s.diag(-a, -f, -h, G)
    e2 = EYE[:, 2]
    W = [-wedge(EYE[:, i], e2)/2 for i in range(3)] + [-wedge(e2, EYE[:, 3])]
    rows = symbol(g, [tau, tau, 0, 0])*pack(W, e2)
    zero(rows-3*h*s.eye(45)[:, 40])
    assert rows[40].subs(h, 5) == 15
    plus, minus = (1+1/d)/4, (1-1/d)/4
    zero([2*(plus+minus)-1, 2*d*(plus-minus)-1])
    factor = s.factor(4*((1+d)*plus+(1-d)*minus))
    assert factor == 4
    print("infinite formal tree: only row 40 = 3h (15 at h=5), stored z and W exact, real input ratio", factor)


def transfer():
    a, h = s.symbols("a h")
    cos = lambda v: (v+1/v)/2
    sin2i = lambda v: v-1/v
    directions = [s.Matrix(v) for v in product((-1, 0, 1), repeat=3) if v > (0, 0, 0)]
    normals = set()
    pairs = 0
    for i, i0 in enumerate(directions):
        for j0 in directions[:i]:
            N = i0.cross(j0)
            if not all(N):
                continue
            if N[0] < 0:
                N = -N
            pair = [a**k*h**l for k, l in zip(i0, j0)]
            assert s.prod(v**n for v, n in zip(pair, N)) == 1
            dd = [cos(v) for v in pair]
            zeta = next((c for c, n in zip(dd, N) if abs(n) == 2), 1)
            mult = 2*(sum(dd)+zeta)
            zero([sum(n*(sin2i(v**2)-mult*sin2i(v)) for n, v in zip(N, pair))])
            normals.add(tuple(N))
            pairs += 1
            if N[0]+N[1]:
                zero([s.prod(v**(2*n) for v, n in zip(pair, N))-1])
                continue
            c = dd[2]
            bcos = cos(pair[0]/pair[1])
            expr = 2*((4*c*c-1)*(1+sum(dd))+(2*c-1)*(bcos-c))
            zero([expr-(1+2*cos(pair[2]**2))*mult])
    assert pairs == 24 and len(normals) == 16
    assert sorted(abs(n[2]) for n in normals if n[0]+n[1] == 0) == [1, 1, 2, 2]
    assert {abs(n[0]+n[1]) for n in normals} == {0, 1, 2, 3}
    print("Laurent identity (945) on", pairs, "pairs and", len(normals), "planes")


def raw(A, G, m, J, V, Ji, Vi, w, last=0):
    """Validate before using y. The free K3 block and y3 are read separately."""
    q = s.Symbol("q")
    mu = s.Matrix([*m, 1])
    g = s.diag(-A, 0) + G*mu*mu.T
    W = [skew(j, v, m) for j, v in zip([*Ji, J], [*Vi, V])]
    col = pack(W, [*w, x-m.dot(w)])
    mat = symbol(g, [q, q, [0, q, 2*q/(1-q*q)][last], 0])
    out = mat*col.subs(d, (1-q*q)/(1+q*q))
    zero(out[:35])
    return out, g


def split(f, rules, even=False):
    """Compute (f - 2 sum cos(q_i)*f(q))/u using both half-angle signs."""
    C = s.Symbol("C")
    if not f:
        return s.S.Zero

    def child(c):
        sub = {d: c}
        for a, deriv in rules.items():
            sub[a] = (a+(a-u*deriv)/c)/4
        return f.xreplace(sub)

    g, h = child(C), child(-C)
    out = f-2*(d*(g+h) if even else C*(g-h))
    num, den = s.cancel(out/u).as_numer_denom()
    return s.factor(s.cancel(s.rem(num, 2*C*C-1-d, C)
                             / s.rem(den, 2*C*C-1-d, C)))


def line112():
    a, e, h, G, M, N, O = s.symbols("a e h G M N O")
    c = -(a+e)/2
    A = s.Matrix([[a, e, c], [e, a, c], [c, c, h]])
    m = s.Matrix([M, N, O])
    v = s.Matrix([1, 1, 2*d])
    J = ax(r*v)
    V = s.Matrix([p-d*z, -p-d*z, z])
    w = s.Matrix([b, -b, 0])
    alpha = -x/4-u*(M-N)*b/8
    Ji, Vi = [], []
    for i, ui in enumerate([u, u, 2*u*(1+d)]):
        Y = u*b*v[i]*wedge(I[:, 0], I[:, 1])/4
        Ji.append(m[i]*J+wedge(I[:, i], V+(1+d)*w/4)+Y)
        Vi.append(m[i]*V-J*A[:, i]/G-alpha*I[:, i]-w*ui*m[i]/2
                  -v[i]*u*b*s.Matrix([M, -N, 0])/4)
    raw(A, G, m, J, V, Ji, Vi, w, last=2)
    rules = {r: r, z: z, b: B0, p: P0, x: s.Symbol("X0")}

    def E(i, j):
        return split(unax(Ji[j])[i], rules, even=(j == 2))

    zero([E(0, 0)-M*r, E(1, 0)-(M*r-z), split(Vi[0][2], rules)-(M*z-(a-e)*r/G),
          E(2, 2)-d*(8*O*r+2*B0+b)/4, E(0, 2)-(O*r+d*B0/4+d*z+p+b/4),
          E(2, 0)-(-M*r-P0+b/4+z/2)])
    assert split((d-2)*b/8, {b: -b/2}) == b/16
    print("112: original first 35 rows, six storage identities, b/16 != b/4 for b != 0")


def line011(eps_case):
    sig, h, a, c, G, M, N, O = s.symbols("sigma h a c G M N O")
    eps = s.Symbol("eps") if eps_case else s.S.Zero
    beta = s.S.Zero if eps_case else b
    v = [1+eps, eps-1]
    A = s.Matrix([[a+sig*v[0], a, c*v[0]], [a, a-sig*v[1], c*v[1]], [c*v[0], c*v[1], h]])
    det = sig*h-2*c*c
    m = s.Matrix([M, N, O])
    direction = s.Matrix([1, 1, 0])
    J = ax(r*direction)
    V = s.Matrix([p, -p, z])
    w = s.Matrix([beta, -beta, t])
    L1 = c*(sig*beta+c*t)/(2*det)
    L2 = c*(2*c*beta+h*t)/(2*det)
    Q0 = -p-d*beta/2+u*L2
    Q2 = -z-t/2-2*u*L1
    e, f = M*r+v[0]*u*L1, N*r+v[1]*u*L1
    Ji = [ax([e, e+Q2, Q0]), ax([f-Q2, f, Q0]), ax((O*r+p+(1+d)*beta/4)*direction)]
    alpha = -x/4-u*(M-N)*beta/8
    Vi = [m[i]*V-J*A[:, i]/G-alpha*I[:, i] for i in range(3)]
    for i in range(2):
        Vi[i] -= u*(w*m[i]/2+beta*s.Matrix([M, -N, 0])/4)
    # Keep x and M-N arbitrary during the full C2 check.
    out, g = raw(A, G, m, J, V, Ji, Vi, w)
    delta = u*(M-N)*beta
    X = skew(J, V, m)
    bX = sum((X*g)[i, i] for i in range(2))
    q = s.Symbol("q")
    zero([out[44]-(G*(3*x/4-3*delta/8)+u*bX).subs(d, (1-q*q)/(1+q*q)),
          Vi[0][0]+Vi[1][1]-(bX/G+x/2-delta/2)])
    # Impose (963) now. If b=0 then no relation between M and N is needed.
    data = {x: 0} if eps_case else {x: 0, N: M}
    S0 = B0+t/2
    D0 = c*(3*sig*beta+2*c*S0)/(4*det)
    rules = {b: b, t: B0, r: R0, p: P0, z: Z0}
    zero([split(Q0, rules)+P0-beta/4-c*(3*c*beta+h*S0)/(2*det),
          split(Q2, rules)+Z0+B0/2+2*D0])
    for i in range(2):
        zero([split(unax(Ji[i])[i], rules)-m[i]*R0-v[i]*D0])
        zero([split(Vi[i][0].subs(data), rules)
              -(m[i]*(P0-9*beta/8)+c*v[i]*R0/G).subs(data),
              split(Vi[i][2].subs(data), rules)
              -(m[i]*(Z0-S0/2)-sig*v[i]*R0/G).subs(data)])
    print("011:", "b=0" if eps_case else "eps=0", "first 35 rows, y3, trace, all of (965)")


def block_rotation():
    a, h, e, f, G, O, q, v = s.symbols("a h e f G O q v")
    A = s.Matrix([[a, e, 0], [e, f, 0], [0, 0, h]])
    m = s.Matrix([0, 0, O, 1])
    g = s.diag(-A, 0)+G*m*m.T
    sine = lambda t: 2*t/(1+t*t)
    R = [sine(q), sine(v), 0]
    col = encode(g, 0, R, s.zeros(3, 1), 0)
    out = symbol(g, [q, v, 0, 0])*col
    zero([*out[:35], *out[41:]])
    L = unpack(out[35:41, 0]/2)
    zero(L-s.diag(2*A*ax(R)*A/G, 0))
    assert not L.is_zero_matrix
    print("block rotation (959): all 45 rows, arbitrary spatial pair of non-pi angles")


def axis():
    # A may be non-diagonal on the stationary 12 block.
    a, h, c, e, G, M, N, O = s.symbols("a h c e G M N O")
    A = s.Matrix([[a, 0, 0], [0, c, e], [0, e, h]])
    m = s.Matrix([M, N, O])
    mu = m.col_join(s.Matrix([1]))
    g = s.diag(-A, 0)+G*mu*mu.T
    w = s.Matrix([0, b, t])
    V = -w/4
    J = ax([r, 0, 0])
    Ji = [m[i]*J+wedge(I[:, i], w/4) for i in range(3)]
    Vi = [m[i]*V-J*A[:, i]/G for i in range(3)]
    q = s.Symbol("q")
    Vi[0] -= M*w*q**2/(1+q**2)
    W = [skew(j, v, m) for j, v in zip([*Ji, J], [*Vi, V])]
    out = symbol(g, [q, 0, 0, 0])*pack(W, [*w, -m.dot(w)])
    zero([*out[:35], out[44], *unpack(out[35:41, 0])[:3, 3]])
    zero(out[42:44, 0]+3*(A*w)[1:, 0]/4)
    print("axis: gamma and y3 zero, y1,y2 = -3/4 times the transverse block on w")


def line012():
    a, e, h, G, M, N, O = s.symbols("a e h G M N O")
    A = s.diag(a, e, h)
    m = s.Matrix([M, N, O])
    V = s.Matrix([-2*d*z, z, p])
    J = ax([r, 2*d*r, 0])
    w = s.Matrix([0, 0, t])
    Ji = [m[i]*J+wedge(I[:, i], V+w/2) for i in range(3)]
    Vi = [m[i]*V-J*A[:, i]/G+x*I[:, i]/4-m[i]*ui*w/2
          for i, ui in enumerate([u, 2*u*(1+d), 0])]
    mu = m.col_join(s.Matrix([1]))
    g = s.diag(-A, 0)+G*mu*mu.T
    q = s.Symbol("q")
    W = [skew(j, v, m) for j, v in zip([*Ji, J], [*Vi, V])]
    col = pack(W, [*w, x-m.dot(w)])
    out = symbol(g, [q, 2*q/(1-q*q), 0, 0])*col.subs(d, (1-q*q)/(1+q*q))
    zero(out[:35])
    zero([out[43].subs({r: 0, x: 0, p: -t/2, z: 0})+h*t/2])
    rules = {r: r, z: z, t: B0, p: P0, x: s.Symbol("X0")}
    expr = Vi[1].applyfunc(lambda v: split(v, rules, True)).subs({p: -t/2, z: 0})
    zero(expr-(-J*A[:, 1]/G+x*I[:, 1]/4-N*(3+d)*w/2))
    print("012: first 35 rows, even-axis storage and y2")


def line111():
    a, e, h, c, G, M, N, O = s.symbols("a e h c G M N O")
    A = s.Matrix([[a, e, c], [e, a, a+e-c], [c, a+e-c, h]])
    m = s.Matrix([M, N, O])
    J = ax([r, r, r])
    V = s.Matrix([p, -p-z, z])
    w = s.Matrix([b, -b, 0])
    alpha = -x/4-u*(M-N)*b/8
    Y = u*b*wedge(I[:, 0], I[:, 1])/4
    Ji = [m[i]*J+wedge(I[:, i], V+(1+d)*w/4)+Y for i in range(3)]
    Vi = [m[i]*V-J*A[:, i]/G-alpha*I[:, i]-m[i]*u*w/2
          -u*b*s.Matrix([M, -N, 0])/4 for i in range(3)]
    out, _ = raw(A, G, m, J, V, Ji, Vi, w, last=1)
    rules = {r: R0, z: 0, p: b/4, b: -b/2, x: s.Symbol("X0")}
    zero([split(Vi[0][2], rules)+(a-e)*R0/G, split(u*b, rules)])
    rules[r] = 0
    for i in range(3):
        zero([split(Vi[i][j], rules)-m[i]*w[j]/4 for j in range(3) if j != i])
    yy = out[41:44, 0].subs({M: 0, N: 0, O: 0})
    q = s.Symbol("q")
    for j in (1, 2):
        h0 = A*(V+d*w)
        zero([yy[0]-yy[j]+((h0[0]-h0[j])*(1+d)/2).subs(d, (1-q*q)/(1+q*q))])
    print("111: first 35 rows, (956), all off-diagonal transfers and y differences")


def main():
    branch()
    transfer()
    line112()
    line111()
    block_rotation()
    line012()
    line011(False)
    line011(True)
    axis()


if __name__ == "__main__":
    main()
