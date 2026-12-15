"""Exact price tangent on a complete measured clock with a moving retained cut.

For A=S T S, K=S^-1 dA S^-1=dT+B T+T B*, B=S^-1 dS.
Its unitary tangent is dT+[skew(B),T]. For any invariant scalar of T
and an equivariantly generated cut, the commutator differentiates a
simultaneous unitary conjugation, hence contributes zero.
"""
import sympy as sp


def need(test, label):
    if not test:
        raise ArithmeticError(label)


def tangent(T, K):
    return (K-T*K.H*T)/2


def golden():
    a = sp.Symbol("a", positive=True)
    p = a**2
    G = sp.Matrix([[a, -p], [p, a]])
    J = sp.Matrix([[0, -1], [1, 0]])
    t00, t01, t10, t11 = sp.symbols("t00 t01 t10 t11", real=True)
    K = G.multiply_elementwise(sp.Matrix([[t00, t01], [t10, t11]]))
    expected = G*J*(a*p*(t10+t01-t00-t11)/2)
    need(all(sp.rem(v, a**4+a**2-1, a) == 0 for v in tangent(G, K)-expected),
         "golden signed contrast")


def measured():
    # Addresses are root, four-dimensional work, and two rank-two records.
    # Birth uses h0. The other birth slots close the clock with the root.
    I = sp.eye(9)
    root, h0, h1, h2, h3, f0, f1, g0, g1 = I.columnspace()
    P0 = root*root.T
    records = (f0*f0.T+f1*f1.T, g0*g0.T+g1*g1.T)
    t = sp.Symbol("t", real=True)
    c, s = (1-t*t)/(1+t*t), 2*t/(1+t*t)
    f, other = c*f0+s*f1, -s*f0+c*f1
    split = ((3*f+4*g0)*h0.T+(-4*f+3*g0)*h1.T)/5 + other*h2.T + g1*h3.T
    close = (root*(3*f0+4*f1).T+h1*(-4*f0+3*f1).T)/5 + h2*g0.T + h3*g1.T
    path = h0*root.T + split + close
    need(all(sp.cancel(v) == 0 for v in path.H*path-I), "all nine columns")
    T, dT = path.subs(t, 0), path.diff(t).subs(t, 0)

    # S(t) is positive near 0. Its two changing blocks do not commute
    # with their derivatives. The complex block checks the adjoint sign.
    S = sp.diag(1, 2, 3, 1, 1, 2, 3, 1, 1)
    dS = sp.I*(h0*h1.T-h1*h0.T)+f0*f1.T+f1*f0.T
    need(dS.H == dS and S*dS != dS*S, "moving Hermitian metric")
    A = S*T*S
    dA = dS*T*S+S*dT*S+S*T*dS
    inv = S.inv()
    B = inv*dS
    X = (B-B.H)/2
    Y = tangent(T, inv*dA*inv)
    need(Y == dT+X*T-T*X and Y != dT, "nonzero change of frame")
    need(T.H*Y+Y.H*T == sp.zeros(9), "unitary tangent")

    def retained(V):
        # Generate each reached ray, keeping the outcomes separate.
        P, dP = P0, sp.zeros(9)
        for v, dv in [(T*root, V*root)]+[
                (M*T*T*root, M*(V*T+T*V)*root) for M in records]:
            mass = (v.H*v)[0]
            need(mass > 0, "occupied branch")
            ray = v*v.H/mass
            P += ray
            dP += (dv*v.H+v*dv.H-ray*(v.H*dv+dv.H*v)[0])/mass
        return P, dP

    P, dP = retained(dT)
    _, dPY = retained(Y)
    need(P*P == P and P.rank() == 4, "retained cut")
    need(dPY == dP+X*P-P*X and dPY != dP, "transport the cut too")
    z = sp.Rational(1, 2)
    W = (I-P)*T*P
    det_matrix = I-z*W.H*W

    def rate(V, change):
        dW = (I-P)*(V*P+T*change)-change*T*P
        return z*(det_matrix.inv()*(dW.H*W+W.H*dW)).trace()

    # Independent root compression on the two reached leaf rays f and g0.
    det = (1-z)*(1-z+z*((3*c+4*s)/5)**2)
    slope = (-det.diff(t)/det).subs(t, 0)
    need(det_matrix.det() == det.subs(t, 0), "full determinant")
    need(rate(dT, dP) == rate(Y, dPY) == slope == -sp.Rational(24, 17),
         "nonzero price derivative")
    need(rate(Y, dP) != slope, "frozen frame gives a false derivative")

    # Independent left and right real prices on each address.
    for M in (P0, I-P0-sum(records, sp.zeros(9)), *records):
        for change in (M*A, A*M):
            need(tangent(T, inv*change*inv) == sp.zeros(9), "address price")
    return slope


if __name__ == "__main__":
    golden()
    print("Golden contrast and both address prices checked. Measured dJ =", measured())
