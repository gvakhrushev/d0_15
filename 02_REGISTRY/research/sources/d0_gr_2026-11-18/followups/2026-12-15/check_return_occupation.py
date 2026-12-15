"""Exact first-return moments, unreached modes and work on a finite cut."""
import sympy as sp


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


def equal(a, b, label):
    need((a-b).expand().is_zero_matrix if isinstance(a, sp.MatrixBase)
         else sp.expand(a-b) == 0, label)


def check(T, i, N, stages):
    D = T.rows
    I = sp.eye(D)
    equal(i.H*i, sp.eye(i.cols), "whole input basis")
    Q = I-i*i.H
    C = (I-T.H*T).expand()
    need(C.is_positive_semidefinite, "contractive input")
    B = (Q*T).expand()
    defect = (Q-B*B.H).expand()
    need(defect.is_positive_semidefinite, "contractive output")
    L, V, missing = i, sp.zeros(D), I
    moment = loss = price = 0
    # A dense Hermitian work matrix, including off-diagonal entries inside
    # each stage. The same occupation identity applies to any such matrix.
    H = sp.Matrix(D, D, lambda a, b: (a+1)*(b+1)+sp.I*(a-b))
    # Track all matrix-unit coefficients, not just the probe H.
    visits = [sp.zeros(s.stop-s.start) for s in stages]
    for j in range(N):
        K = (i.H*T*L).expand()
        moment += (j+1)*(K.H*K).trace()
        loss += (j+1)*(L.H*C*L).trace()
        V = (V+L*L.H).expand()
        missing = (defect+B*missing*B.H).expand()
        equal(I-V, missing, "positive occupation deficit at each horizon")
        price += (L.H*H*L).trace()
        for k, s in enumerate(stages):
            X = L[s, :]
            visits[k] += X.conjugate()*X.T
        L = (B*L).expand()
    equal(price, (H*V).trace(), "joint work")
    for coeff, s in zip(visits, stages):
        equal(coeff, V[s, s].T, "every stage work coefficient")
        value = sp.trace(coeff.T*H[s, s])
        equal(value, (H[s, s]*V[s, s]).trace(), "stage work")
        equal(H[s, s].trace()-value, (H[s, s]*missing[s, s]).trace(), "unvisited work")
    terms = [sp.expand(x) for x in (missing.trace(), N*(L.H*L).trace(), loss)]
    equal(D-moment, sum(terms), "weighted first-return identity")
    # C >= 0 gives ||C||_1=tr C. The weighted loss dominates tr(C V).
    extra = sp.expand(loss-(C*V).trace())
    margin = sp.expand((D-moment)-C.trace())
    equal(margin, (T.H*T*missing).trace()+terms[1]+extra, "trace-norm gap")
    need(all(x.is_nonnegative for x in terms+[extra, margin]), "nonnegative terms")
    return terms


def growing():
    # G3–G5: 2 -> 4 -> 4. The final command is part of the return.
    p = (sp.sqrt(5)-1)/2
    a = sp.sqrt(p)
    G = sp.Matrix([[a, -p], [p, a]])
    I = sp.eye(2)
    birth = sp.kronecker_product(I, G[:, 0])
    detail = sp.eye(4)-birth*birth.H
    R = birth.H.col_join(detail).col_join(sp.zeros(4))
    T = sp.zeros(10)
    T[2:6, :2] = birth
    T[6:, 2:6] = sp.kronecker_product(sp.diag(1, sp.I), I)
    T[:, 6:] = R*sp.kronecker_product(I, G)
    equal(T.H*T, sp.eye(10), "G5 keeps all birth details")
    stages = [slice(0, 2), slice(2, 6), slice(6, 10)]
    root = sp.eye(10)[:, :2]
    late = check(T, root, 3, stages)
    equal(late[1], 6*p**2, "late return from birth complement")
    later = check(T, root, 7, stages)
    equal(later[1], 14*p**2*p**2, "two more visits to detail")
    # A final command acting only on the old bit leaves four dark modes.
    T[:, 6:] = R*sp.kronecker_product(sp.diag(sp.I, 1), I)
    need(check(T, root, 7, stages) == [4, 0, 0], "unreached detail cycle")


def main():
    growing()
    cycle = sp.eye(4)[[3, 0, 1, 2], :]
    stages = [slice(k, k+1) for k in range(4)]
    root = sp.eye(4)[:, :1]
    need(check(cycle, root, 3, stages) == [1, 3, 0], "too early")
    need(check(cycle, root, 4, stages) == [0, 0, 0], "on time")
    cycle[0, 3] = sp.Rational(3, 5)
    equal(check(cycle, root, 4, stages)[2], sp.Rational(64, 25), "loss at last step")
    # Non-normal complex contraction, coherent root, no stage-cycle assumption.
    U = sp.Matrix([[1, 1, 1, 1], [1, sp.I, -1, -sp.I],
                   [1, -1, 1, -1], [1, -sp.I, -1, sp.I]])/2
    T = U*sp.diag(1, sp.Rational(2, 3), 0, 1)
    need(all(x > 0 for x in check(T, U[:, :2], 5, stages)), "all defects active")
    need(check(sp.zeros(4), sp.eye(4), 1, stages) == [0, 0, 4], "sharp trace bound")
    print("Exact occupation identity, trace bound, G5 details and stage work verified")


if __name__ == "__main__":
    main()
