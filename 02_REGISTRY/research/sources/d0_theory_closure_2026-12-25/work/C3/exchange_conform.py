"""C3. Conformal invariance, moving densities and flat and curved symbol checks."""

from itertools import product

import sympy as s


def cube():
    t, eps, m, r = s.symbols("t eps m r", positive=True)
    u = s.Matrix([3, -4, 2])
    G = s.diag(t**2, t**4, t**(-6))
    # Square of |du|^3 * sqrt(det) has no choice of a square root.
    def density(g, p):
        return (u.dot(g.inv()*u))**p*g.det()
    for p in (2, 3, 4):
        ratio = s.factor(density((2+t)**4*G, p)/density(G, p))
        assert ratio == (2+t)**(12-4*p)
        assert (ratio == 1) == (p == 3)
    assert s.diff(density(G, 3), t).subs(t, 1) != 0
    b2 = eps**2+r**2/(1+r**2/m**2)
    assert s.factor(r*b2.diff(r)) > 0
    assert s.factor(2*b2-r*b2.diff(r)) > 0
    h = s.Matrix([[1, 2, -1], [2, -2, 3], [-1, 3, 2]])
    C = h*s.diag(1, 1, 2)
    assert (C*C).trace()*2 >= (C.T*C).trace() > 0
    assert (C*C).trace() != (C.T*C).trace()
    print("1467/1475  scale powers 4,0,-4; tr(DY^2), |DY|^2", (C*C).trace(), (C.T*C).trace())


def flat():
    a, b, c, d, e = s.symbols("a b c d e")
    V = s.Matrix([[a, b, c], [b, d, e], [c, e, -a-d]])
    for k in map(s.Matrix, ([1, 0, 0], [3, -4, 1], [-1, -3, 2], [2, 5, 4])):
        r, D = k.dot(k), k.dot(V*k)
        W = r*V - k*(k.T*V)-(V*k)*k.T
        u = -D/(4*r)
        U = W-2*u*(k*k.T+r*s.eye(3))
        p = s.eye(3)-k*k.T/r
        tt = p*V*p-p*(p*V).trace()/2
        assert (U-r*tt).applyfunc(s.expand).is_zero_matrix
        assert (U*k).applyfunc(s.expand).is_zero_matrix and s.expand(U.trace()) == 0
        operator, _ = s.linear_eq_to_matrix(list(U), [a, b, c, d, e])
        assert operator.rank() == 2
        bad, _ = s.linear_eq_to_matrix(list(W+2*u*(k*k.T+r*s.eye(3))), [a, b, c, d, e])
        assert bad.rank() == 3
        assert s.expand(((W-U).T*U).trace()) == 0
        # Direct fourth order symbol and the differential of the potential (1488).
        rem = r**2*V-r*(k*k.T*V + V*k*k.T) + D*(k*k.T+r*s.eye(3))/2
        X = V*k/r-k*D/(4*r**2)
        assert (rem-r*U).applyfunc(s.expand).is_zero_matrix
        assert (V-k*X.T-X*k.T+D*s.eye(3)/(2*r)-tt).applyfunc(s.expand).is_zero_matrix
    print("1481/1487/1488/1494  corrected ranks 2,2,2,2; reversed sign 3,3,3,3")


def curved():
    # Local scalar-flat q(t)=f(t)^4 I, f(t) harmonic. V=0, u=-f_t/f.
    x, y, z, t = s.symbols("x y z t")
    X, I = (x, y, z), range(3)
    f = 2+x-3*y+z+2*x*z+t*(1+3*x-2*z+y*y-z*z)
    assert sum(f.diff(i, 2) for i in X) == 0
    zero = {i: 0 for i in X+(t,)}
    val = lambda expr: expr.xreplace(zero)
    df = s.Matrix([f.diff(i) for i in X])
    P = -2*s.hessian(f, X)/f+(6*df*df.T-2*df.dot(df)*s.eye(3))/f**2
    Q = P.diff(t)
    G = {(k, i, j): 2*(int(i == k)*df[j]+int(j == k)*df[i]
                        -int(i == j)*df[k])/f for k, i, j in product(I, repeat=3)}
    u = -f.diff(t)/f
    H = s.Matrix(3, 3, lambda i, j: u.diff(X[i], X[j])
                 -sum(G[k, i, j]*u.diff(X[k]) for k in I))
    assert val(H.trace()) == 0 and (Q-2*H).applyfunc(val).is_zero_matrix
    def cov(T, i, a, j):
        return T[a, j].diff(X[i])-sum(
            G[k, i, a]*T[k, j]+G[k, i, j]*T[a, k] for k in I)
    tests = []
    for j in I:
        assert val(sum(cov(P, i, i, j) for i in I)) == 0
        lhs = sum(cov(Q, i, i, j) for i in I)
        rhs = sum(G[k, i, i].diff(t)*P[k, j]+G[k, i, j].diff(t)*P[i, k]
                  for k, i in product(I, repeat=2))
        assert val(lhs-rhs) == 0
        tests.append(val(lhs/f**4))
    assert all(tests)
    print("1493  curved variation div(P_dot)", *tests, "connection terms required")


def moving():
    # Separate W and P_dot, also vary the volume factor.
    t = s.symbols("t")
    Q = s.Matrix([[2+t, 1], [1, 2-2*t]])
    M = (1+t)*Q
    C = s.Matrix([[2+t, 1-t], [3*t, 1]])
    A = (1+t)*C.T*C + 5*M
    W = s.Matrix([2+t, t*t-1])
    P = s.Matrix([4-3*t+t*t, 3+t])
    Z = A.inv()*M*P
    Y = A.inv()*M*W
    dot = lambda a, g, b: (a.T*g*b)[0]
    jet = lambda f: f.subs(t, 0)
    terms = [dot(P.diff(t), M, Y), dot(W.diff(t), M, Z), dot(W, M.diff(t), Z),
             dot(P, M.diff(t), Y), -dot(Z, A.diff(t), Y)]
    terms = [jet(a) for a in terms]
    assert all(terms) and sum(terms) == jet(dot(W, M, Z).diff(t))
    assert terms[0] != jet(dot(P.diff(t), M, A.inv()*M*P.diff(t)))
    print("1495  five moving terms sum", sum(terms))


if __name__ == "__main__":
    cube()
    flat()
    curved()
    moving()
