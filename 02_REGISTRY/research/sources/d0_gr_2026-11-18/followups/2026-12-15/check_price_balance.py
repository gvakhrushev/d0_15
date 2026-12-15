"""Finite logarithmic balance and phase bounds on a common support."""
from mpmath import mp


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


def turn(theta):
    c, s = mp.cos(theta), mp.sin(theta)
    return mp.matrix([[c, -s], [s, c]])


def check(U, V, row, col):
    n = U.rows
    tiny = mp.mpf("1e-125")
    for X in (U, V):
        need(mp.norm(X.H*X-mp.eye(n)) < tiny, "unitary input")
    delta, bare, paid, residual, lower, exact = [], [], [], [], [], []
    for i in range(n):
        for j in range(n):
            u, v = U[i, j], V[i, j]
            a, b = abs(u), abs(v)
            need(bool(a) == bool(b), "different supports")
            if not a:
                continue
            log_ratio = mp.log(b/a)
            error = log_ratio-row[i]-col[j]
            mass = (b-a)*(b+a)
            phase = abs(v/b-u/a)
            delta.append((b-a)**2)
            bare.append(mass*log_ratio)
            paid.append(mass*error)
            residual.append((a*a+b*b)*error**2)
            lower.append((min(a, b)*phase)**2)
            exact.append(a*b*phase**2)
    d2, raw, total, budget, minimum, cross = map(
        mp.fsum, (delta, bare, paid, residual, lower, exact))
    gap = mp.norm(V-U)
    need(abs(total-raw) < tiny, "row and column potentials cancel")
    need(2*d2 <= total+tiny, "logarithmic lower bound")
    need(total <= mp.sqrt(2*d2*budget)+tiny, "weighted Cauchy bound")
    need(d2 <= budget/2+tiny, "amplitudes")
    need(abs(gap**2-d2-cross) < tiny, "phase identity")
    need(gap**2 <= budget/2+cross+tiny, "phase in quadrature")
    need(gap <= mp.sqrt(d2)+mp.sqrt(minimum)+tiny, "minimum phase by triangle")
    need(gap <= mp.sqrt(budget/2)+mp.sqrt(minimum)+tiny, "additive phase bound")
    return d2, total, budget, minimum, cross


def positive_balance(U, V, R, L):
    """No simultaneous diagonalization of the positive factors."""
    n, tol = U.rows, mp.mpf("1e-85")
    for Y in (U, V):
        need(mp.norm(Y.H*Y-mp.eye(n)) < tol, "unitary frame")
    r, A = mp.eighe(R)
    l, B = mp.eighe(L)
    for H, vals in ((R, r), (L, l)):
        need(mp.norm(H-H.H) < tol and min(vals) > 0, "positive definite")
        need(max(vals)/min(vals) > 10**39, "large condition number")
    need(mp.norm(R*L-L*R) > 1, "noncommuting factors")
    X, C = R*V*L, A.H*V*B
    trace = mp.fsum((V.H*X)[j, j] for j in range(n))
    weighted = mp.fsum(r[i]*l[j]*abs(C[i, j])**2 for i in range(n) for j in range(n))
    logdet = mp.log(abs(mp.det(X)))
    need(abs(trace-weighted) < tol and weighted+tol >= n+logdet, "weighted trace")
    energy = mp.norm(X)**2-n-2*logdet
    need(mp.norm(X-V)**2 <= energy+tol, "positive balance")
    eps = mp.norm(X-U)
    need(eps < 1, "small perturbation")
    factor = mp.sqrt(1+(1-eps)**-2)
    need(energy <= (factor*eps)**2+tol, "singular-value upper bound")
    need(mp.norm(U-V) <= (1+factor)*eps+tol, "unitary discrepancy")
    return eps, energy


def dense_metrics(G, H):
    scale, tilt = mp.mpf("1e20"), mp.mpf("1e-22")
    A, B = G, mp.diag([1, mp.j])*H
    D = mp.diag([scale, 1/scale])
    R, L = A*D*A.H, B*(D**-1)*B.H
    V = A*B.H
    eps, energy = positive_balance(V, V, R, L)
    need(eps < mp.mpf("1e-100") and abs(energy) < mp.mpf("1e-100"),
         "exact cancellation in different frames")
    # A small relative rotation of L is amplified by the condition number.
    C = B*turn(tilt/scale**2)
    moved = C*(D**-1)*C.H
    U = A*turn(tilt/3)*B.H
    eps, energy = positive_balance(U, V, R, moved)
    need(tilt/2 < eps < 2*tilt and energy > tilt**2/2, "resolved small perturbation")
    # One indefinite Hermitian factor can itself change the unitary at zero error.
    reflection = mp.diag([1, -1])
    wrong = reflection*V
    need(mp.norm(wrong.H*wrong-mp.eye(2)) < mp.mpf("1e-125")
         and mp.norm(wrong-V) > 1, "positivity is essential")


def main():
    p = (mp.sqrt(5)-1)/2
    G = mp.matrix([[mp.sqrt(p), -p], [p, mp.sqrt(p)]])
    theta = mp.asin(p)
    zero = [0, 0]
    # Tiny tilt near G and a tiny supported transition near the identity.
    for U, V in ((G, turn(theta+mp.mpf("1e-40"))),
                 (turn(mp.mpf("1e-36")), turn(mp.mpf("3e-36"))),
                 (G, turn(mp.mpf("1.2")))):
        d2, total, budget, _, _ = check(U, V, zero, zero)
        need(total > 0 and d2 > 0, "resolved small tilt")
        if U is G and d2 < mp.mpf("1e-70"):
            need(abs(budget/(2*d2)-1) < mp.mpf("1e-35"), "sharp small-tilt factor")
        # Large positive diagonal scalings, represented by their logarithms.
        row = [mp.log(mp.mpf("1e900")), mp.log(mp.mpf("1e-900"))]
        col = [mp.log(mp.mpf("1e-700")), mp.log(mp.mpf("1e500"))]
        _, shifted, large, _, _ = check(U, V, row, col)
        need(abs(total-shifted) < mp.mpf("1e-125") and large > 10**6,
             "poorly conditioned gauges leave the pairing unchanged")

    # Dense four-dimensional rotations and a separate common sparse support.
    H = turn(mp.mpf(".43"))

    def dense(X):
        return mp.matrix([[X[i//2, j//2]*H[i%2, j%2] for j in range(4)]
                          for i in range(4)])

    check(dense(G), dense(H), [2, -3, 5, 7], [4, 0, -9, 2])
    check(mp.eye(2), mp.diag([1, -1]), zero, zero)
    phase = mp.diag([1, mp.j])
    d2, _, budget, minimum, cross = check(G, phase*G, zero, zero)
    need(d2 == budget == 0 and abs(cross-minimum) < mp.mpf("1e-125") and cross > 1,
         "equal masses do not control phase")
    d2, _, budget, minimum, cross = check(G, phase*H, zero, zero)
    need(d2+cross > budget/2+minimum, "minimum phase alone fails in quadrature")
    dense_metrics(G, H)
    print("Balance, phase bounds and dense positive factors with condition 1e40 verified")


if __name__ == "__main__":
    with mp.workdps(160):
        main()
