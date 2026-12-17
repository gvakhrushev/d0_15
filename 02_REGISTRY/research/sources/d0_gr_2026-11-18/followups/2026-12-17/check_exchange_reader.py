"""Exact two-list exchange tests on one real preparation.

The script checks the operator calibration and the sign symmetry of the
feedback price.  It assumes access to the named tests, including their
action on the unused input space.  No physical admission is inferred.
"""
from itertools import product

import sympy as sy


M = 16
I = sy.eye(M)
half = sy.Rational(1, 2)
a, r, x, y, t, A, B = sy.symbols("a r x y t A B", real=True)
items = sy.symbols("t0:6", real=True)
names = (a, r, x, y, t, A, B) + items
axis = dict(zip(names, I.columnspace()))
slack = sy.sqrt(M - sum(w*w for w in names))
X = sy.Matrix([*names, *([0]*(M-len(names)-1)), slack])
state = X/sy.sqrt(M)


def need(ok, what):
    if not ok:
        raise ArithmeticError(what)


def same(mat, expected, what):
    need(all(sy.expand(v) == 0 for v in mat-expected), what)


def probability(effect):
    return sy.expand((state.T*effect*state)[0])


def graph(left, right, word, outcome, name):
    """Distinguish (q,+q) from (q,-q) with labels unknown beforehand."""
    L, R = sy.Matrix.hstack(*left), sy.Matrix.hstack(*right)
    n = len(left)
    frame = L.row_join(R)
    same(frame.T*frame, sy.eye(2*n), name + " orthogonal lists")
    plus, minus = (L+R)/sy.sqrt(2), (L-R)/sy.sqrt(2)
    rest = I-frame*frame.T
    Z = I-2*R*R.T
    # Compress even a nonscalar unused block. The exchange identity
    # forces its unique neutral value and does not rely on testing just X.
    raw = sy.Matrix(M, M, lambda i, j: sy.Symbol(f"d{i}_{j}"))
    hidden = rest*raw*rest
    same(rest*(Z*hidden*Z+hidden-I)*rest, 2*hidden-rest,
         name + " arbitrary unused block")
    same(Z*plus, minus, name + " exchange")
    same(Z*rest, rest, name + " unchanged complement")
    same(rest*rest, rest, name + " complement projection")

    # Exact outcomes of a positive contraction force eigenvectors.
    # Their span reduces the effect.  Compressing Z F Z = I-F to the
    # untouched complement leaves F_rest = rest/2, including off-diagonals.
    q = sy.ones(n, 1)/sy.sqrt(n)
    same(plus.T*(plus*q), q, name + " common positive probe")
    same(minus.T*(minus*q), q, name + " common negative probe")
    good = []
    effects = {}
    for signs in product((1, -1), repeat=n):
        yes = sy.diag(*[(1+s)//2 for s in signs])
        no = sy.eye(n)-yes
        F = plus*yes*plus.T+minus*no*minus.T+rest/2
        same(F*plus, plus*yes, name + " positive basis")
        same(F*minus, minus*no, name + " negative basis")
        same(F-F*F, rest/4, name + " positive contraction")
        same(Z*F*Z, I-F, name + " whole-input reversal")
        effects[signs] = F
        # The common pair must itself be perfectly distinguishable.
        p_pos = sy.expand(((plus*q).T*F*(plus*q))[0])
        p_neg = sy.expand(((minus*q).T*F*(minus*q))[0])
        need(p_pos+p_neg == 1, name + " complementary outcomes")
        if p_pos in (0, 1):
            good.append(signs)
            sign = 2*p_pos-1
            same(F, (I+sign*(L*R.T+R*L.T))/2, name + " forced block")
            need(sy.expand(probability(F)-half-sign*word/M) == 0,
                 name + " one-column probability")
    need(set(good) == {(1,)*n, (-1,)*n}, name + " global signs only")
    outcome.append(probability(effects[(1,)*n]))
    return effects


def anchor():
    # A decisive answer at a, invariance under complement sign changes
    # and permutations, and balance on a complete uniform basis scan.
    P = axis[a]*axis[a].T
    c = sy.Symbol("c")
    probe = sy.Matrix(M, M, lambda i, j: sy.Symbol(f"p{i}_{j}"))
    for i in range(1, M):
        sign = I-2*I[:, i]*I[:, i].T
        probe = (probe+sign*probe*sign)/2
    same(probe, sy.diag(*(probe[i, i] for i in range(M))),
         "sign invariance removes all coherences")
    trial = P+c*(I-P)
    for i in range(1, M):
        sign = I-2*I[:, i]*I[:, i].T
        same(sign*trial*sign, trial, "complement sign change")
        if i > 1:
            swap = I.copy()
            swap.row_swap(1, i)
            same(swap*trial*swap.T, trial, "complement transposition")
    roots = sy.solve(sy.trace(trial)-M*half, c)
    need(roots == [sy.Rational(M-2, 2*(M-1))], "uniform anchor scan")
    F = trial.subs(c, roots[0])
    same(F*axis[a], axis[a], "anchor deterministic at its own place")
    need(sy.expand(probability(F)-half-(a*a-1)/(2*(M-1))) == 0,
         "anchor residual including slack")
    return probability(F)


def prices(outputs):
    # For 0<z<1 the logarithm is single-valued on these determinants.
    # Compute both c rows, including their different exit probabilities.
    z = sy.Rational(1, 2**20)
    q = sy.Symbol("q")
    det = (sy.eye(2)-z*sy.diag(q, 1-q)).det()
    need(sy.expand(det-det.subs(q, 1-q)) == 0, "S(1-q) = S(q)")
    # A noncentral input with nonzero contrasts for every named test.
    point = {w: sy.Rational(i+2, 20) for i, w in enumerate(names)}
    need(slack.subs(point) > 0, "positive slack")
    values = [p.subs(point) for p in outputs]
    need(all(0 < v < 1 and v != half for v in values), "strict test values")
    factors = []
    for v in values:
        row = tuple(sy.expand(det.subs(q, w)) for w in (v, 1-v))
        need(row[0] == row[1] and row[0] > 0, "feedback factor on each name")
        factors.append(row)
    baseline = sy.prod(pair[0] for pair in factors)
    for bits in product((0, 1), repeat=len(factors)):
        actual = sy.prod(pair[j] for pair, j in zip(factors, bits))
        need(actual == baseline, "independent whole-query reversals")
    print("price invariant under", 2**len(factors), "independent sign patterns")


def main():
    need(sy.expand(state.dot(state)-1) == 0, "common unit column")
    out = [anchor()]
    pair = graph([axis[a], axis[x]], [axis[r], -axis[y]], a*r-x*y,
                 out, "product")
    # Without the common sum pair every basis test and Z still pass.
    wrong = pair[(1, -1)]
    need(sy.expand(probability(wrong)-half-(a*r+x*y)/M) == 0,
         "partial reversal changes subtraction to addition")
    common = (axis[a]+axis[r]+axis[x]-axis[y])/2
    need((common.T*wrong*common)[0] == half, "common sum detects wrong code")
    graph([axis[a]], [(axis[r]-axis[x]-axis[y])/sy.sqrt(3)],
          a*(r-x-y)/sy.sqrt(3), out, "sum")
    graph([axis[t]], [(axis[a]+axis[r])/sy.sqrt(2)],
          t*(a+r)/sy.sqrt(2), out, "work")
    for m in (1, 3, 6):
        right = (axis[B]-sum((axis[w] for w in items[:m]), sy.zeros(M, 1)))
        graph([axis[A]], [right/sy.sqrt(m+1)],
              A*(B-sum(items[:m]))/sy.sqrt(m+1), out, "global sum")
    # Three independently flippable pairs before the common test.
    graph([axis[a], axis[x], axis[A]], [axis[r], -axis[y], axis[B]],
          a*r-x*y+A*B, out, "three terms")
    print("exact anchor, product, sum, work, global sums and three-term probe")
    print("missing common probe permits ar+xy instead of ar-xy")
    prices(out)


if __name__ == "__main__":
    main()
