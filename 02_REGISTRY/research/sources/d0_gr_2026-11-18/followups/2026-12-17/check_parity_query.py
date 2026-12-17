"""Exact parity query on the pulled-back cuts of check_history_deadline.

The two controls act coherently on the same blank bit. Test the active
effect R after discarding that bit, then separately construct a joint
POVM for R and the parity effect when they commute. Equal marginals do
not identify the two instruments. Access to the controls and their cost
are not inferred. Calculations are per Spin component, with spectator I_4.
"""
from fractions import Fraction

from check_history_deadline import (
    H, I, O, P, S, V, W, X, add, basis, branch, c, check, combine, gram,
    feedback, inner, monodromy, mul, scale, t,
)

HALF = Fraction(1, 2)


def control(frame, pair):
    """Apply a controlled XOR without recording an intermediate outcome."""
    a, b = pair
    return (combine((I, branch(frame, a, 0)), (I, branch(frame, b))),
            combine((I, branch(frame, a)), (I, branch(frame, b, 0))))


def query(controls, x):
    pair = (x, {})
    for frame in controls:
        pair = control(frame, pair)
    return pair


def phase(controls, x):
    for frame in controls:
        x = combine((I, x), (scale(-2, I), branch(frame, x)))
    return x


def test_effect(cols, controls, right):
    """Compare every matrix entry, including off-diagonal terms."""
    def active(x):
        return branch(right, x)

    def missed_norm(x):
        v = branch(right, x, 0)
        return inner(v, v)

    pair = [query(controls, x) for x in cols]
    u = [phase(controls, x) for x in cols]
    for x, y, outputs in zip(cols, u, pair):
        for sign, observed in zip((1, -1), outputs):
            expected = combine((scale(HALF, I), x), (scale(sign*HALF, I), y))
            check(observed == expected, "ordered parity amplitude")

    before = [active(x) for x in cols]
    after = [active(x) for x in u]
    resolved = [[active(x) for x in channel] for channel in zip(*pair)]
    check(gram(u) == gram(cols), "unitary phase product")
    g0, g1 = map(gram, resolved)
    g, gu = gram(before), gram(after)
    preserved = True
    for i in range(len(cols)):
        for j in range(len(cols)):
            effect = add(g0[i][j], g1[i][j])
            check(effect == scale(HALF, add(g[i][j], gu[i][j])), "forgotten-bit effect")
            if effect != g[i][j]:
                preserved = False
    commutes = after == [phase(controls, x) for x in before]
    check(preserved == commutes, "R preservation iff R commutes with the ordered product")

    # The trace is over a full orthonormal basis, with R on the input.
    # The two evaluations respectively use the physical output branches
    # and the off-diagonal block of the ordered reflection product.
    loss = add(O, *(missed_norm(y) for x in before for y in query(controls, x)))
    block = add(O, *(missed_norm(phase(controls, x)) for x in before))
    check(loss == scale(HALF, block), "activation loss equals half the squared HS norm")
    check((loss == O) == preserved, "zero activation loss iff noninvasive")
    return loss


def test_joint(cols, left, right):
    """Test [E,R] on every column and certify the four effects by Grams."""
    def difference(x):
        return combine((I, branch(left, x)), (scale(-1, I), branch(H, x)))

    def effect(x, delta):
        odd = difference(difference(x))
        return odd if delta else combine((I, x), (scale(-1, I), odd))

    controls = [H, left]
    parity = [query(controls, x) for x in cols]
    for delta in (0, 1):
        g = gram([pair[delta] for pair in parity])
        check(g == [[inner(x, effect(y, delta)) for y in cols] for x in cols],
              "XOR marginals are I-E and E, E=(P-H)^2")
    if any(branch(right, effect(x, 1)) != effect(branch(right, x), 1) for x in cols):
        return None

    # A positive factorization: first resolve R, then interrogate parity
    # on that sector. Its Gram is R_s E_delta R_s = R_s E_delta.
    joint = {}
    for active in (0, 1):
        projected = [branch(right, x, active) for x in cols]
        factors = [query(controls, x) for x in projected]
        for delta in (0, 1):
            images = [branch(right, effect(x, delta), active) for x in cols]
            g = gram([pair[delta] for pair in factors])
            check(g == [[inner(x, y) for y in images] for x in cols],
                  "joint effect is positive with the claimed matrix")
            joint[active, delta] = images
    for j, x in enumerate(cols):
        for active in (0, 1):
            check(combine(*((I, joint[active, b][j]) for b in (0, 1)))
                  == branch(right, x, active), "joint active marginal")
        for delta in (0, 1):
            check(combine(*((I, joint[a, delta][j]) for a in (0, 1)))
                  == effect(x, delta), "joint parity marginal")
        check(combine(*((I, images[j]) for images in joint.values())) == x,
              "joint normalization")
    return joint


def trial(d, alpha, beta):
    _, _, end = monodromy(d)
    cols = list(map(basis, range(2*d)))
    live = combine((alpha, W), (scale(-1, beta), V))
    p, r, stop = [W, X], [live, X], [X]
    paths = {"now": [H, p, r, stop, stop, [], end],
             "wait": [H, p, r, r, stop, [], end],
             "copy": [H, [W, V, X], r, stop, stop, [], end]}
    q = mul(beta, beta)
    target = scale(2, mul(q, add(I, scale(-1, q))))
    check(target != O, "nontrivial angle")
    check(test_effect(cols, [H], r) == target, "H alone disturbs R on m")
    check(phase([H, r], W) != phase([r, H], W), "control order matters on the wait")
    check(feedback(paths["now"]) == feedback(paths["wait"]), "same leakage spectrum and determinant")
    for name, path in paths.items():
        losses = [test_effect(cols, [H, left], right) for left, right in zip(path, path[1:])]
        expected = [O]*6
        if name == "wait":
            expected[2] = target  # m+1
        if name == "copy":
            expected[1] = target  # m
        check(losses == expected, "unexpected disturbance on " + name)
        for k, (left, right) in enumerate(zip(path, path[1:])):
            joint = test_joint(cols, left, right)
            check((joint is None) == (name == "copy" and k == 1), "parity compatibility")
            if name == "wait" and k == 2:
                check(cols[0] == W, "root input")
                probability = inner(W, joint[1, 1][0])
                check(probability == mul(q, mul(alpha, alpha)) != O,
                      "joint probability of active and different is q(1-q)")
                # W has b=1, so delta=1 selects only a=0. The actual
                # control pair gives a nonzero amplitude before R but
                # its entire output lies in the inactive sector.
                odd = query([H, left], W)[1]
                check(odd == branch(left, branch(H, W), 0) and inner(odd, odd) == q,
                      "physical b=1, a=0 branch")
                check(not branch(right, odd), "zero joint mass for the coherent history")
    print("d =", d, "q coefficients =", q, "loss per Spin = 2q(1-q)")


if __name__ == "__main__":
    for d in (2, 4, 8):
        trial(d, S, P)
        trial(d, c, t)
    print("All immediate edges preserve R. Wait fails at m+1, copy and H alone at m.")
    print("Joint POVM exists throughout the wait. On W at m+1 it gives q(1-q), the history gives 0.")
    print("Conditional finite check only. GR_closed=false")
