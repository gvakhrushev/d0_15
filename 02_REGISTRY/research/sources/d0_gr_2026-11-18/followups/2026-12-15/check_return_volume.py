"""Exact first-return determinants, including a singular clock and late echoes."""
import sympy as sp


t = sp.Symbol("t")


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


def check_identity(T, i):
    """The terminal columns of (Q - tT)(I - tQT)^(-1) are -i K."""
    D, m = i.shape
    need(i.H*i == sp.eye(m), "terminal isometry")
    Q = sp.eye(D) - i*i.H
    A = sp.eye(D) - t*Q*T
    K = t*i.H*T*A.inv()*i
    need(sp.cancel(A.det()*K.det() - (-1)**m*(Q - t*T).det()) == 0,
         "return determinant")
    return Q, K


def check_delays():
    # Terminal inputs 0, 1, 2 travel for 1, 2, 3 ticks. Input 1 passes
    # through 3 and input 2 through 4, 5. A self-loop on 5 delays a copy.
    i = sp.eye(6)[:, :3]
    W = sp.Matrix([[1, 2, 2], [2, 1, -2], [2, -2, 1]])/3
    need(W.H*W == sp.eye(3), "invertible first return")
    u, v, w = (i*W).columnspace()
    a, b, c = sp.eye(6)[:, 3:].columnspace()
    clean = sp.Matrix.hstack(u, a, b, v, c, w)
    need(clean.H*clean == sp.eye(6), "lossless baseline")
    echo, early = sp.symbols("echo early", real=True)
    T = clean + echo*c*c.H + early*w*b.H
    Q, K = check_identity(T, i)
    times = (1, 2, 3)
    need(sum(times) == T.rows, "the prescribed delays exhaust the dimension")
    blocks = [i.H*T*(Q*T)**j*i for j in range(4)]
    marked = sp.Matrix.hstack(*(blocks[d-1][:, j] for j, d in enumerate(times)))
    need(marked == W, "marked columns unchanged even under premature return")
    late = T.subs(early, 0)
    for j, d in enumerate(times):
        for k in range(d - 1):
            need(blocks[k][:, j].subs(early, 0) == sp.zeros(3, 1), "no early return")
    need(blocks[3][:, 2] == echo*W[:, 2], "fourth tick echo")
    need(sp.cancel(K.subs(early, 0).det() - t**6*W.det()/(1 - echo*t)) == 0,
         "all later returns")
    need(late.det() == (-1)**(T.rows - i.cols)*W.det(), "signed volume")
    need(sp.trace(late) - sp.trace(clean) == echo, "first return misses trace")
    example = late.subs(echo, sp.Rational(1, 2))
    need(example.H*example != example*example.H, "nonnormal clock")
    # With both shortcuts active at unit strength, columns 4 and 5 coincide.
    need(blocks[1][:, 2] == early*W[:, 2], "third input returns one tick early")
    bad = T.subs({early: 1, echo: 1})
    need(bad.det() == 0 and marked.det() != 0, "wrong-delay conclusion fails")
    check_identity(bad, i)


def check_scale():
    # No echoes, two distinct deadlines. A single relative scale remains.
    lam = sp.Symbol("lam", positive=True)
    i = sp.eye(3)[:, :2]
    U = sp.Matrix([[3, -4], [4, 3]]) / 5
    e = sp.eye(3)[:, 2]
    T = sp.Matrix.hstack(lam*i*U[:, 0], e, lam*i*U[:, 1])
    Q, K = check_identity(T, i)
    need(K == lam*U*sp.diag(t, t**2), "common amplitude")
    need((sp.eye(3)-t*Q*T).det() == 1, "delay volume")
    need(sp.expand((sp.eye(3)-t*T).det()-(sp.eye(2)-K).det()) == 0,
         "full characteristic determinant")
    need(T.subs(lam, 1).H*T.subs(lam, 1) == sp.eye(3), "calibrated isometry")
    # The measured chain has norm one at every step. Its basis is oblique.
    a, b, c = sp.eye(3).columnspace()
    y = (3*b+4*c)/5
    T = sp.Matrix.hstack(b, y, a)*sp.Matrix.hstack(a, b, y).inv()
    _, K = check_identity(T, a)
    need(sp.cancel(K[0]-t**3) == 0 and T**3 == sp.eye(3), "cycle and radius")
    need(all((T**j*a).norm() == 1 for j in range(4)), "on-chain mass")
    need((T.H*T).trace() > 3, "average budget is essential")
    need(sum((T.H*T*x).norm()**2 for x in (a, b, y)) > 3, "adjoint budget")


if __name__ == "__main__":
    # Fully independent entries, both parities of the terminal dimension.
    general = sp.Matrix(3, 3, sp.symbols("x:9"))
    for rank in (1, 2):
        check_identity(general, sp.eye(3)[:, :rank])
    check_delays()
    check_scale()
    print("Exact return identity and volume. Late echoes change the trace. "
          "Early returns can destroy the volume. GR_closed=false")
