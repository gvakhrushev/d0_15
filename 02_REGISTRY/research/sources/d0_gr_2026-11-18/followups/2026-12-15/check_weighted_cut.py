"""Exact comparison of a measured clock and two raw, dual propagations."""
import sympy as sp


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


def same(A, B, label):
    need((A-B).expand().is_zero_matrix, label)


def rotation(u, v, w):
    return sp.Matrix([[u, -v], [v, u]])/w


def metric(size, shift):
    col = sp.Matrix(range(shift, shift+size))
    return 2*sp.eye(size)+col*col.T


def clock():
    # Each layer has width four. The first holds the full 2D root and an
    # unused address. Two live layers lead to two measured 2D addresses.
    H = sp.Matrix([[1, 1, 1, 1], [1, -1, 1, -1],
                   [1, 1, -1, -1], [1, -1, -1, 1]])/2
    R, V = rotation(3, 4, 5), rotation(5, 12, 13)
    shuffle = sp.eye(4)[[0, 2, 1, 3], :]
    split = sp.diag(R, V)*shuffle*sp.diag(V, R)
    middle = sp.diag(V, R)*H
    T = sp.zeros(16)
    T[4:8, :4] = H
    T[8:12, 4:8] = middle*H.H
    T[12:, 8:12] = split*middle.H
    T[:4, 12:] = shuffle*sp.diag(V, sp.eye(2))  # full unitary closure
    blocks = [metric(k, i+1) for i, k in enumerate((2, 2, 4, 4, 2, 2))]
    # A complex off-diagonal pair makes a transpose-only implementation fail.
    blocks[-1] = sp.Matrix([[3, sp.I], [-sp.I, 2]])
    S = sp.diag(*blocks)
    need(T.H*T == sp.eye(16) and S.is_positive_definite, "unitary and positive")
    return T, S, S*T*S


def independent(X, reverse=False):
    if reverse:
        X = X[:, ::-1]
    return X[:, list(X.rref()[1])]


def project(X):
    B = independent(X)
    return B*(B.H*B).inv()*B.H


def reached(T, S, A):
    # Every column of the root. Projection to each child is by row selection.
    eye = sp.eye(T.rows)
    root = slice(0, 2)
    pure = plus = minus = naive = eye[:, root]
    P = Q = bad = pure*pure.H
    dual = A.H.inv()
    need(dual == S.inv()*T*S.inv(), "contragredient step")
    for block in (slice(4, 8), slice(8, 12), slice(12, 14), slice(14, 16)):
        select = eye[:, block]*eye[block, :]
        Y = select*T*pure
        Xp, Xm = select*A*minus, select*dual*plus
        wrong = select*A*naive
        # Starting both columns at the root basis interchanges the two
        # invertible right factors at every step. Both leaves are step 3.
        factor = S[root, root].inv() if block.start == 8 else S[root, root]
        need(Xp == S*Y*factor and Xm == S.inv()*Y*factor.inv(),
             "two unnormalized transports")
        Bp, Bm = independent(Xp), independent(Xm, reverse=True)
        gram = Bp.H*Bm
        need(gram.det() != 0, "nonsingular pairing on selected bases")
        Pv = project(Y)
        Qv = (Bm*gram.expand().inv()*Bp.H).expand()
        same(Qv, S.inv()*Pv*S, "oblique projector at each address")
        P, Q, bad = P+Pv, Q+Qv, bad+project(wrong)
        if block.start < 12:
            pure, plus, minus, naive = Y, Xp, Xm, wrong
        else:
            # Both leaves have the same parent. Both root columns survive
            # separately, but only one independent image survives per leaf.
            need(Bm.cols == Bp.cols == 1 and Bp == Xp[:, 0] and Bm == Xm[:, 1],
                 "rank loss with different nonzero column choices")
    need(P.rank() == 8 and P == P.H == P*P, "measured cut rank")
    need(Q != Q.H, "genuinely oblique")
    same(Q*Q, Q, "idempotent cut")
    same(Q, S.inv()*P*S, "full oblique cut")
    return P, Q, bad


def main():
    T, S, A = clock()
    P, Q, bad = reached(T, S, A)
    I = sp.eye(T.rows)
    z = sp.Symbol("z")
    leakage = P*T.H*(I-P)*T*P
    before = (Q*A.inv()*Q.H*A*Q).expand()
    same(before, S.inv()*P*T.H*P*T*P*S, "forward compression squared")
    W = (A*Q*A.inv()).expand()
    same(W, S*T*P*T.H*S.inv(), "raw image projection")
    M = (Q.H*W*Q.H).expand()
    same(M, S*P*T*P*T.H*P*S.inv(), "reversed compression squared")
    need(before != M, "different raw operators")

    def determinant(G):
        return sp.Poly((sp.eye(G.rows)-z*G).det(method="domain-ge"), z)

    expected = determinant(leakage)
    need(expected == sp.Poly((1-sp.Rational(3136, 4225)*z)*(1-sp.Rational(144, 169)*z), z),
         "two distinct leakage modes with nonzero returns")
    # Coordinates on ran Q*: no determinant of a singular ambient restriction.
    B = independent(Q.H)
    restricted = ((B.H*B).expand().inv()*B.H*M*B).expand()
    same(M*B, B*restricted, "invariant measured range")
    for raw in (Q-before, Q.H-M, sp.eye(B.cols)-restricted):
        need(determinant(raw) == expected, "same feedback for every z")

    # Keep the identical A and closure, but use only A to generate columns
    # and orthogonally project their spans. Even the linear coefficient fails.
    wrong = bad-bad*A*bad*A.inv()*bad
    need((wrong.trace()-leakage.trace()).expand().is_zero is False,
         "naive propagation changes feedback")
    print(f"Dual weighted cut: rank {P.rank()}/{T.rows}, det={sp.factor(expected.as_expr())}")


if __name__ == "__main__":
    main()
