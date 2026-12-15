"""Exact same-frame test of a second echo on a purified full-rank input.

The second branch is NOT normalized after the repeated outcome. Tracing
out the reference or discarding the repeat probability can hide a failure.
"""
import sympy as sp


def need(ok, label):
    if not ok:
        raise ArithmeticError(label)


def ray(x):
    return x*x.H


def norm2(x):
    return (x.H*x)[0]


def distance2(x, y):
    """Squared trace norm of a difference of two subnormalized pure states."""
    return (norm2(x)+norm2(y))**2-4*abs((x.H*y)[0])**2


I = sp.eye(4)
P = sp.diag(1, 1, 0, 0)
R = sp.Matrix([[3, -4], [4, 3]])/5
mix = sp.kronecker_product(R, sp.eye(2))
inside = sp.diag(R, R.T)


def check(U, reduced_same=False):
    # Work in the F-output coordinates. The first Kraus operator is U P
    # with U=F B*, so a bare repeat compresses U between two copies of P.
    need(U.H*U == I, "unitary relative frame")
    Psi = (I/2).vec()

    def on_work(M):
        return sp.kronecker_product(I, M)

    h, target, budget = 0, 0, 0
    p = (sp.sqrt(5)-1)/2
    for Q, mu in ((P, p**2), (I-P, p**3)):
        K = U*Q
        x, y, yy = (on_work(M)*Psi for M in (Q, K, K*K))
        m, loss = norm2(x), norm2(y)-norm2(yy)
        need(m == norm2(y), "unchanged first mass")
        delta2 = distance2(y, yy)
        need(delta2 == distance2(x, on_work(Q)*y), "undo the same unitary")
        need(distance2(x, y) == delta2+(4*m-loss)*loss, "exact loss correction")
        need(loss**2 <= delta2 <= 4*m*m, "trace bounds")
        need(distance2(x, y)**2 <= 16*m*m*delta2, "no inverse input spectrum")
        # Fixed passive effect on this same purification, normalized only
        # by the first mass. The two states being compared have equal trace.
        gap = abs((Psi.H*(ray(x)-ray(y))*Psi)[0])/m
        need(4*m*m*gap**2 <= distance2(x, y), "passive bound per occupied leaf")
        h += mu*abs((Psi.H*y)[0])**2/m
        target += mu*abs((Psi.H*x)[0])**2/m
        budget += mu*sp.sqrt(sp.sqrt(delta2)/m)
        phase = (x.H*y)[0]/m
        need((delta2 == 0) == (abs(phase) == 1 and K == phase*Q),
             "joint repeat iff sector phase")
        if reduced_same:
            # Without access to the reference the complete WORK states agree,
            # including subnormalization. The passive return still changes.
            need(K*K.H == (K*K)*(K*K).H == Q, "repeat invisible on WORK")
            need(delta2 > 0 and gap > 0, "reference detects sector rotation")
        if U == mix:
            need(loss > 0 and ray(yy)*m == ray(y)*norm2(yy),
                 "conditional repetition hides failed second outcomes")
            need(distance2(x, y) > delta2, "linear bound fails with loss")
    # For either ordering, |log r| <= max(r,1/r)-1 bounds the RC3 gap.
    z = sp.Rational(1, 2**20)
    ratio = (1-z+z*h)/(1-z+z*target)
    for r in (ratio, 1/ratio):
        need(sp.simplify(r-1-z*budget/(1-z)) <= 0, "RC3 price estimate")


def symbolic():
    # The exact relation and bound depend only on three scalar invariants.
    m, loss, delta, overlap = sp.symbols("m loss delta overlap", real=True)
    prior = 4*m*m-4*overlap
    after = (2*m-loss)**2-4*overlap
    need(sp.expand(prior-after-(4*m-loss)*loss) == 0, "pure trace identity")
    # loss <= delta <= 2m makes both factors nonnegative.
    need(sp.expand(4*m*delta-delta**2-(4*m-loss)*loss
                   -(delta-loss)*(4*m-delta-loss)) == 0, "uniform estimate")


if __name__ == "__main__":
    symbolic()
    check(sp.diag(sp.I, sp.I, -1, -1))
    check(inside, reduced_same=True)
    check(mix)
    check(inside*mix)
    print("Exact joint repeat, loss bound, hidden reference and conditional controls. "
          "GR_closed=false")
