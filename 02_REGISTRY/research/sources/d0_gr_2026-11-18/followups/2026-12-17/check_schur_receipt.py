"""Coherent return, without a read of P or of the elapsed archive time.

All 11-place tests use Q[a], a^4+a^2=1, in physical bases.
The inverse is computed after eliminating open chains, then every
equation including the seam is checked on the resulting columns.
"""
from fractions import Fraction as F
from math import lcm

from check_archive_tick import rank_mod, sub
from check_first_opening import val
from check_tag_rigidity import red, neg, ff
from check_tag_selection import (
    A, D, Z, H, I, P, ROOT, ID, ZERO, add, adjoint, apply, check,
    combine, complement, cut_data, inner, linear, marks, mul, paid_clock,
    product, proj, tag, trace,
)


def decimals(w):
    values = []
    for z in w[2:]:
        d = lcm(*(F(a).denominator for a in z))
        values.append(round(val(tuple(int(a*d) for a in z))/d, 9))
    return tuple(values)


def inverse(x):
    """(e+a f)^-1 with e,f in Q[p]."""
    c, d, e, f = x
    r = (c, -d, e, -f)
    u, v, w, t = mul(x, r)
    check(v == 0 and t == 0, "relative norm")
    n = u*u-u*w-w*w
    check(n != 0, "nonzero denominator")
    b = scale_by(F(1, n), mul((u-w, 0, -w, 0), r))
    check(mul(x, b) == I, "field inverse")
    return b


def scale_by(s, x):
    return tuple(s*a for a in x)


def factor(mat):
    rows = [{**x, D+i: I} for i, x in enumerate(adjoint(mat))]
    for k in range(D):
        pivot = next(i for i in range(k, D) if k in rows[i])
        rows[k], rows[pivot] = rows[pivot], rows[k]
        rows[k] = combine((inverse(rows[k][k]), rows[k]))
        for i in range(D):
            if i != k and k in rows[i]:
                rows[i] = combine((I, rows[i]), (neg(rows[i][k]), rows[k]))
    result = adjoint([{j-D: x for j, x in row.items() if j >= D} for row in rows])
    check(product(mat, result) == ID == product(result, mat), "both inverse equations")
    return result


def sq(x):
    return mul(x, x)


def norm2(xs):
    return add(Z, *(inner(x, x) for x in xs))


def extend(steps, cuts, b):
    """B values of the returning mark, advanced only at the last seam."""
    lap = ID
    for u, p in zip(steps, cuts):
        lap = product(u, product(complement(p), lap))
    full = ID
    for _ in range(b):
        full = product(lap, full)
    solve = factor(linear((I, ID), (neg(I), full)))
    stages, apertures = steps*b, cuts*b
    archive = [complement(a) for a in apertures]

    def transfer(launch):
        # The incident and outgoing port are on the same position
        # of a cycle, regardless of how often the archive was traversed.
        check(len(launch) == len(stages), "all starting positions")

        def travel(x):
            active, field = [], []
            for a, u, p, q in zip(launch, stages, apertures, archive):
                check(apply(p, a) == a, "input lies in actual aperture")
                active.append(apply(p, x))
                y = combine((I, a), (I, apply(q, x)))
                field.append(y)
                x = apply(u, y)
            return x, active, field

        z = apply(solve, travel({})[0])
        zz, reply, field = travel(z)
        check(zz == z, "periodic solution")
        for i, u in enumerate(stages):
            j = (i+1) % len(stages)
            received = apply(u, field[i])
            check(sub(received, reply[j]) == sub(field[j], launch[j]), "all archive equations")
        check(norm2(launch) == norm2(reply), "lossless total active transfer")
        return reply, field

    return transfer


def launch(pos, value, b):
    inp = [{} for _ in range(11*b)]
    inp[pos] = value
    return inp


def launch_old(live, pos, b):
    return launch(pos, live[pos], b)


def combine_old(live, values, b):
    return [combine((s, v)) for s, v in zip(values, live)]+[{} for _ in range(11*b-4)]


def reference(sign):
    if sign == 1:
        return [[Z, I, Z, Z], [Z, Z, I, Z], [neg(I), Z, Z, Z], [Z, Z, Z, neg(I)]]
    off = scale_by(2, mul(A, P))
    return [[Z, I, Z, Z], [Z, Z, I, Z], [H, Z, Z, off], [neg(off), Z, Z, H]]


def hidden(cuts, pos, v):
    out = cuts.copy()
    out[pos] = linear((I, out[pos]), (inverse(inner(v, v)), proj(v)))
    check(product(out[pos], out[pos]) == out[pos], "even non-integral hidden projections")
    return out


def check_loss(steps, live, cuts, variant):
    """Evaluate every original feedback block and every old sign."""
    check(len(steps) == len(cuts) >= 4 and len(live) == 4, "one cut at each clock position")
    extra = 0
    for t, (u, p) in enumerate(zip(steps, cuts)):
        r = product(adjoint(u), product(cuts[(t+1) % len(steps)], u))
        e = proj(live[t]) if t < 4 else ZERO
        check(product(p, e) == e, "mandatory working response")
        x = linear((I, p), (neg(I), e))
        check(product(x, r) == product(r, x), "vanishing defect")
        f = product(p, product(complement(r), p))
        a = linear(({2: sq(P), 3: I}.get(t, Z), e))
        j = linear((I, f), (neg(I), a))
        check(product(j, j) == j and product(j, a) == ZERO, "full loss split")
        check(trace(j) in (I, Z, scale_by(2, I)), "rank difference")
        extra += trace(j)[0]
        if t < 4:
            suffix = ID
            for step in steps[t:4]:
                suffix = product(step, suffix)
            for z in marks(suffix):
                e0, success = tag(live[t], z, p)
                check(e0 == Z and success != Z, "all old tags")
    check(extra == variant, "price increment on each Spin")


def residue(v):
    out = []
    for i in range(D):
        q = [F(t) for t in v.get(i, Z)]
        check(all(t.denominator == 1 for t in q), "integral field vector")
        out.append(red(tuple(int(t) for t in q)))
    return out


def flat(steps, live, transfer):
    # No externally supplied vector of ones. Use the ordinary old
    # columns, then a single normalized four-slot golden input.
    x = combine_old(live, [I]*4, 1)
    _, field = transfer(x)
    check(all(residue(v) == [1]*D for v in field), "all 176 coordinates")
    for v in field:
        for col in v.values():
            check(sum(abs(F(x))*F(4, 3)**i for i, x in enumerate(col)) < 45,
                  "bound at the three other embeddings")
    for u in steps:
        check(all(residue(col).count(0) < D for col in u), "nonvanishing columns")
        for col in adjoint(u):
            total = 0
            for v in col.values():
                total ^= red(v)
            check(total == 1 and ff(total, total) == 1, "all row sums in F4")
    weights = [P, sq(P), mul(A, P), mul(A, P)]
    x = combine_old(live, weights, 1)
    check(norm2(x) == I, "two golden bits")
    _, y = transfer(x)
    for s in range(11):
        if s in (0, 1):
            # Only the active component changes. Project away this
            # explicit difference before testing for the flat residue.
            y[s] = combine((I, y[s]), (add(I, neg(weights[s])), live[s]))
        check(residue(y[s]) == [1]*D, "single normalized launch")


def out_of_book(response, old):
    return add(Z, *(inner(apply(complement(p), v), apply(complement(p), v))
                    for p, v in zip(old, response)))


def positive(x):
    from check_tag_journal import bracket

    d = lcm(*(F(a).denominator for a in x))
    return bracket(tuple(int(a*d) for a in x))[0] > 0


def check_minimum(cols, bound):
    # Sylvester on a one- or two-column Gram matrix.
    check(1 <= len(cols) <= 2, "one or two axes")
    z = scale_by(-bound*bound, I)
    a = add(inner(cols[0], cols[0]), z)
    check(positive(a), "first pivot")
    if len(cols) == 2:
        b = add(inner(cols[1], cols[1]), z)
        c = inner(cols[0], cols[1])
        check(positive(add(mul(a, b), neg(sq(c)))), "strictly positive minor")


def local_cover(steps, live, old, sign):
    # F consists of the last H and L only. No rank-one question
    # is adjoined to the tested lists at any place.
    two = old.copy()
    two[:2] = [ZERO]*2
    den = 22 if sign == 1 else 11
    small = F(13, 100) if sign == 1 else F(66, 1000)
    large = F(74, 100) if sign == 1 else F(36, 100)
    check(180*small > den and 32*large > den, "combined conditioning")

    def reduce(x):
        t = F(x)
        return (t.numerator*pow(t.denominator, -1, 101)) % 101

    for b in (1, 8):
        solve = extend(steps, two, b)
        ys = [solve(launch_old(live, i, b))[1] for i in (2, 3)]
        check(positive(add(scale_by(den*den, I), neg(add(*(norm2(y) for y in ys))))),
              "HS bound on one starting label")
        checked = 0
        for s, u in enumerate(steps):
            if b == 1:
                blocks = {tuple(sorted(row)) for row in adjoint(u)}
                check(sum(map(len, blocks)) == D and len(set().union(*blocks)) == D,
                      "complete partition of the incoming axes")
                for row in blocks:
                    cols = [{j: y[s][i] for j, y in enumerate(ys) if i in y[s]}
                            for i in row]
                    check_minimum(cols, small)
                    checked += 1
            else:
                # A translation permutes labels. The 8 starting
                # labels at a fixed output have mutually orthogonal
                # two-column images even in the physical f frame.
                cols = []
                for k in range(8):
                    pair = [y[k*11+s] for y in ys]
                    check_minimum(pair, large)
                    check(all(inner(x, y) == Z for x in pair for y in cols),
                          "orthogonal levels at a fixed output")
                    cols.extend(pair)
                    checked += 1
                reduced = [{i: tuple(reduce(t) for t in z) for i, z in v.items()}
                           for v in cols]
                check(rank_mod(reduced) == 16, "local rank without adjoining old basis")
        check(checked == (96 if b == 1 else 88), "all incoming blocks")
        print("sign", sign, "B", b, checked, "exact Gram tests, sigma >", small if b == 1 else large)


def originals():
    for sign in (1, -1):
        steps, raw = paid_clock(sign)
        check(len(raw) == 336, "same arrow cost count")
        _, live, old, _ = cut_data(steps, 0)
        local_cover(steps, live, old, sign)
        orthogonal = sub(ID[4], ID[8])
        free = hidden(old, 2, orthogonal)
        # Signed parity order is (5,4) at pair 2. The direction
        # orthogonal to G e1 there is G e0 = a e5 + p e4.
        missing = hidden(old, 2, combine((P, ID[4]), (A, ID[5])))
        cases = [
            ("old", old, 0),
            ("4-4", cut_data(steps, 4)[3], 1),
            ("4-8", cut_data(steps, 8)[3], 2),
            ("late", cut_data(steps, 0, True)[3], 1),
            ("free", free, 1), ("one", missing, 1),
        ]
        for label, cuts, rank in cases:
            check_loss(steps, live, cuts, rank)
            for b in (1, 8):
                tr = extend(steps, cuts, b)
                if label == "old" and b == 1:
                    flat(steps, live, tr)
                losses, shifts = [], []
                for i in range(4):
                    reply, field = tr(launch_old(live, i, b))
                    target = combine_old(live, reference(sign)[i], b)
                    loss, shift = out_of_book(reply, old*b), norm2(reply[11:])
                    losses.append(loss)
                    shifts.append(shift)
                    if not rank or (label == "free" and b == 1):
                        check(reply == target, "identical full coherent answer")
                    if b == 8 and not rank:
                        # At each location in the archive only one
                        # level is occupied on each nonzero tag.
                        check(shift == Z, "the old mark came back")
                check(losses[:2] == [Z, Z], "two mandatory continuations")
                check((not any(c != Z for c in losses)) ==
                      (not rank or (label == "free" and b == 1)), "which receipts pass")
                if b == 1 and label == "one":
                    check(losses[2] == Z and losses[3] != Z, "second old launch needed")
                if b == 8:
                    check((shifts == [Z]*4) == (rank == 0), "only the mark")
                print("sign", sign, label, "B", b, "lost", decimals(losses),
                      "mark", decimals(shifts))

                if b == 8:
                    # (1-2u)^2 is the squared expectation of the sign
                    # returned to the two replicas. On the single
                    # deterministic reversal it falsely reports zero.
                    for err in shifts:
                        u = mul(sq(P), err)
                        zeta = add(I, scale_by(-2, u))
                        mass = scale_by(2, mul(H, add(I, neg(sq(zeta)))))
                        check((mass == Z) == (err == Z), "armed golden sign")
                        if err == I:
                            check(sq(add(I, scale_by(-2, err))) == I,
                                  "unarmed sign is constant on a false record")
                    state = launch_old(live, 0, b)
                    failed = []
                    for _ in range(4):
                        state = tr(state)[0]
                        failed.append(norm2(state[11:]) != Z)
                    if sign == -1:
                        check(any(failed) == (rank != 0), "one launch, two possible stops")
                    if sign == 1 and label == "one":
                        check(not any(failed), "invariant inaccessible old column")


def controls():
    steps, _ = paid_clock()
    _, live, old, _ = cut_data(steps, 0)
    changed = old.copy()
    changed[8] = proj(ID[0], ID[1])
    # Two entire extra axes in W can collect every response before
    # the seam if empty stages are neither covered nor reported.
    # Here both unit eigenvalues occur at one stage.
    check_loss(steps, live, changed, 2)
    t = extend(steps, changed, 8)
    for i in (2, 3):
        resp, _ = t(launch_old(live, i, 8))
        check(norm2(resp[11:]) == Z and norm2(resp[4:]) != Z, "empty stage guard")
        check(out_of_book(resp, old*8) != Z, "new name on the old label")
    # If different marks can mix, the constant mark mode is equivalent
    # to B=1. A single real rank-one aperture can live in it.
    hidden_dir = sub(ID[4], ID[8])
    y0 = extend(steps, old, 8)
    for s in range(8):
        for i, v in enumerate(live):
            _, field = y0(launch(s*11+i, v, 8))
            check(add(*(inner(hidden_dir, j) for j in field[2::11])) == Z,
                  "invisible coherent sum of mark directions")
    check(inner(hidden_dir, hidden_dir) == scale_by(2, I), "joint hidden rank one")
    print("The empty-stage and mixed-mark obstructions use 2 and 1 extra exits.")


def rank_one_control():
    """For any B<g one extra axis can survive even complete old returns."""
    for sign in (1, -1):
        steps, _ = paid_clock(sign)
        _, live, old, _ = cut_data(steps, 0)
        # At position 8 all normal data work has been inverted.
        # Old fields there are a sum of M^j v on residue j mod B.
        # In particular level zero and level B have matching frames.
        for b in range(1, 8):
            v = ROOT
            for _ in range(b):
                for step in steps[8:]:
                    v = apply(step, v)
            xx = sub(ROOT, v)
            check(inner(xx, xx) == scale_by(2, I), "two separate levels")
            alternate = hidden(old, 8, xx)
            check_loss(steps, live, alternate, 1)
            a, c = (extend(steps, cuts, b) for cuts in (old, alternate))
            for i in (2, 3):
                col = launch_old(live, i, b)
                first, field = a(col)
                check(all(inner(z, xx) == Z for z in field[8::11]), "zero projection")
                check(c(col)[0] == first, "insufficient number of labels")
    print("All 14 shorter periodic pointers admit the explicit extra rank.")


def boundaries():
    # Direct algebraic upper and lower bounds for the constants.
    p_lo, p_hi = F(618, 1000), F(619, 1000)
    a_hi = F(787, 1000)
    check(p_lo+p_lo**2 < 1 < p_hi+p_hi**2 and a_hi**2 > p_hi,
          "positive golden interval")
    mu = 1-a_hi
    n, s, k = F(82, 10), F(345, 1000), F(103)
    check(14/mu < n**2 and s < p_lo/(1+a_hi), "archive and incidence")
    check(1+88*((1+1/mu)**2+(1+n)**2) < k*k, "one input changed reply")
    two = s*s/((1+1/mu+n)**2*88)
    single = two/(1+(1+k*k)/(4*p_lo**3))
    check(two > F(69, 10**7) and single > F(6, 10**10), "uniform receipt bounds")
    check(8*p_lo**6 > F(44, 100), "trivial-sign control")
    check(8*336 == 2688 and 425*4*8*176 == 2393600, "all modes of new clock")
    check(99/mu < 465 and 45**2*704 < 1200**2, "inverse and algebraic norm bounds")
    check(F(4, 3)**2 > 1/p_lo and F(4, 3)+1/p_lo < 3, "other embeddings")
    for den, cutoff in ((180, F(7, 10**11)), (32, F(2, 10**9))):
        check(2*465**2*(den+1)**2*cutoff < 1 and den**2*cutoff < p_lo**4,
              "small enough to force all golden rows to have full norm")
    print("Rational lower bounds for the sum of error probabilities:",
          ">6.9e-6 on two inputs and >6e-10 on one input at two stops.")


def numeric():
    import numpy as np
    from check_unread_cut import mm, near, projector

    rng = np.random.default_rng(280334)

    def unitary(d):
        return np.linalg.qr(rng.normal(size=(d, d))+1j*rng.normal(size=(d, d)))[0]

    def transfer(p, u, x):
        eye = np.eye(p.shape[0], dtype=complex)
        y = np.linalg.solve(eye-mm(eye-p, u), x)
        out = mm(p, u, y)
        near(mm(out.conj().T, out), mm(x.conj().T, x), "isometric transfer")
        return out, y

    # Exact obstruction at one phase in arbitrary finite dimension.
    # Build both an invisible change and a visible one.
    for d in (6, 8, 11):
        for _ in range(20):
            u, v = unitary(d), unitary(d)
            x = v[:, :2]
            old = projector(x)
            se, y = transfer(old, u, x)
            m = np.hstack((x, y))
            ker = np.linalg.qr(m, mode="complete")[0][:, 4:5]
            sx, _ = transfer(old+projector(ker), u, x)
            near(sx, se, "complete coherent answers without rank")
            z = projector(v[:, 2:3])
            sy, yp = transfer(old+z, u, x)
            eye = np.eye(d, dtype=complex)
            near(mm(eye-mm(eye-old, u), y-yp), mm(z, sy), "resolvent identity")
            check(np.linalg.norm(mm(z, sy)) > 1.e-5, "visible aperture")

    # Exact port hypothesis does not require the earlier questions
    # to commute with the price scale. Compare the two parts of
    # missing mass, the auxiliary kernel and its quantitative bound.
    checked = strong = 0
    for n in (6, 9, 12):
        eye = np.eye(n, dtype=complex)
        f = eye[:, :2]
        last = projector(f)
        for j in range(30):
            u = unitary(n)
            later = mm(eye[:, 2:], unitary(n-2))
            x = np.hstack((f, later[:, :1]))
            e = projector(x)
            p = e+projector(later[:, 1:2]) if j % 3 == 2 else e
            q = eye-p
            eps = (0., 2.e-12, .2, .01, .1)[j % 5]
            s = np.diag(1-eps*rng.uniform(.2, 1., size=n))
            r = np.linalg.inv(s)
            d = r+s
            t = mm(s, u, s)
            b = eye-mm(t.conj().T, t)
            y = np.linalg.solve(eye-mm(q, t), x)
            v = mm(t, y)
            a = mm(p, v)
            tau1 = np.linalg.norm(mm(p-e, v))**2
            tau2 = np.trace(mm(y.conj().T, b, y)).real
            tau = x.shape[1]-np.linalg.norm(mm(e, a))**2
            check(min(tau1, tau2) >= -1.e-10 and abs(tau-tau1-tau2) < 1.e-9,
                  "two sources of missing mass")
            near(mm(d, t), mm(u, d)-mm(u, r, b), "nonunitary scale identity")
            green = np.linalg.inv(eye-mm(eye-last, u))
            field = mm(green, f)
            k = mm(eye-e, np.linalg.inv(d), eye-u)
            right = mm(green, d, eye-e)
            near(mm(k, right), eye-e, "one right inverse")
            near(mm(k, field), 0*field, "port field in the kernel")
            if eps == 0 and j % 3 != 2:
                near(mm(d, y, x.conj().T, np.linalg.inv(d), field),
                     field, "exact interpolation of port fields")
            # The reference has nonzero coverage on singleton blocks.
            # The scaling here is nonconstant. For a general unitary
            # B can mix all these blocks, so the trace implication is
            # tested separately on true two-wire blocks below.
            de = np.linalg.qr(mm(d, x))[0]
            c = mm(eye-projector(de), eye-u)
            _, sing, vh = np.linalg.svd(c)
            null = vh[-3:].conj().T
            dist = np.linalg.norm(mm(eye-projector(null), d, y), 2)
            norm = np.linalg.norm(d, 2)
            kappa = np.linalg.norm(green, 2)
            check(kappa*sing[-4] >= 1-1.e-10, "gap on complement")
            alpha = kappa*norm*(2*max(0., tau1+tau2))**.5
            check(dist <= alpha+1.e-7, "subspace residual")
            sig = min(np.linalg.norm(row) for row in field)/np.linalg.norm(field, 2)
            if alpha < sig/(1+sig):
                strong += 1
                check(min(np.linalg.norm(row) for row in y) >= sig/norm-1.e-9,
                      "uniform row coverage")
            checked += 1
    check(strong >= 10, "nontrivial interpolation bounds")
    print("Contractive scale tests:", checked, "including", strong, "small deficits.")

    # On the original clock the spectral defect is block diagonal.
    # Each block is exactly a one- or two-wire input of the step.
    for sign in (1, -1):
        steps, _ = paid_clock(sign)
        _, live, _, _ = cut_data(steps, 0)
        n = 11*D
        eye = np.eye(n)
        u = np.zeros_like(eye)
        x = np.zeros((n, 4))
        blocks = []
        for j, step in enumerate(steps):
            blocks.extend([[j*D+i for i in row] for row in
                           sorted({tuple(sorted(row)) for row in adjoint(step)})])
            for i, col in enumerate(step):
                for v, c in col.items():
                    u[((j+1) % 11)*D+v, j*D+i] = val(c)
        for j, col in enumerate(live):
            for i, c in col.items():
                x[j*D+i, j] = val(c)
        old = mm(x, x.T)
        for eps in (1.e-14, 1.e-13, 1.e-5, .03):
            s = np.diag(1-eps*rng.uniform(.5, 1., n))
            t = mm(s, u, s)
            y = np.linalg.solve(eye-mm(eye-old, t), x)
            b = eye-mm(t.T, t)
            tau = np.trace(mm(y.T, b, y))
            check(abs(tau-(4-np.linalg.norm(mm(old, t, y))**2)) < 1.e-8, "clock loss")
            mu = min(np.linalg.svd(y[block], compute_uv=False)[-1] for block in blocks)
            check(mu*mu*np.trace(b) <= tau+1.e-10, "actual charge bound")
            check((tau*2.1**2 < 7.e-11) == (eps == 1.e-14),
                  "examples on both sides of the conservative threshold")
            if tau*2.1**2 < 7.e-11:
                check(mu >= 1/(180*2.1) and np.trace(b) <= tau*(180*2.1)**2,
                      "bound on full trace from measured probabilities")
    # Fail the last-H rank precisely when R L meets H.
    q0 = .4
    l0, t0 = np.eye(2)
    h0 = np.sqrt(1-q0)*l0 + np.sqrt(q0)*t0
    w0 = -np.sqrt(q0)*l0 + np.sqrt(1-q0)*t0
    r0 = np.stack([h0, w0], axis=1)
    k0 = mm(np.eye(2)-np.outer(l0, l0), np.eye(2)-np.outer(h0, h0))
    v0 = np.linalg.solve(np.eye(2)-mm(k0, r0), np.stack([np.sqrt(q0)*t0, l0], axis=1))
    cut0 = np.stack([h0, 0*l0], axis=1)+mm(np.eye(2)-np.outer(h0, h0), r0, v0)
    check(np.linalg.matrix_rank(v0) == 2 and np.linalg.matrix_rank(cut0) == 1,
          "rank lost when R L equals H")
    print("Two orientations at four scales and the last-H rank-one control.")

    trials = 0

    def check_laps(g, count, kind):
        # Work in physical data frames pulled back to one stage.
        # Every label can have an entirely different hidden cut.
        d = 2*g*count
        eye = np.eye(d, dtype=complex)
        l, t = eye[:, :count], eye[:, count:2*count]
        q = rng.uniform(.2, .8, size=count)
        h = l*np.sqrt(1-q)+t*np.sqrt(q)
        w = -l*np.sqrt(q)+t*np.sqrt(1-q)
        basis = mm(h, unitary(count))
        work = [projector(basis[:, :1]), projector(h), projector(l), 0*eye, 0*eye]
        s0 = 3
        m = len(work)
        matrix = np.roll(eye, 2*count, axis=0)
        matrix[:, -2*count:] = mm(eye[:, :2*count], unitary(2*count))
        jump = mm(*([matrix]*g))
        f = np.zeros((m, d, 2*count), dtype=complex)
        f[1, :, :count], f[2, :, count:] = h, l
        mu = 1-np.sqrt(1-min(q))
        sigma = np.sqrt(min(q))/(1+np.sqrt(1-min(q)))
        cost = (2*(g-1)/mu)**.5
        kappa = (g+1)*m/mu
        bound = sigma**2/((1+1/mu+cost)**2*g*m)
        total = total_old = 0.
        pc = np.asarray([work for _ in range(g)]).copy()
        spare = eye[:, 2*count:]
        for b in range(g):
            for slot in range(m):
                if kind == 0 or (kind == 1 and (b != 0 or slot != 0)):
                    continue
                v0 = spare
                if slot >= s0 and kind == 3:
                    v0 = eye
                if kind == 4:
                    v0 = eye-pc[b, slot]
                    # Permit any extension overlapping the work plane.
                    u = mm(v0, unitary(d)[:, :1])
                    pc[b, slot] += projector(u/np.linalg.norm(u))
                else:
                    u = mm(v0, unitary(v0.shape[1])[:, :1])
                    pc[b, slot] += projector(u)
        # Compute state before each rotation of the residue.
        laps = []
        additions = []
        for b in range(g):
            fwd, addend = matrix, 0*f[0]
            for j in range(m):
                a = eye-pc[b, j]
                fwd = mm(a, fwd)
                addend = f[j]+mm(a, addend)
            laps.append(fwd)
            additions.append(addend)
        ideal = np.linalg.solve(eye-mm(eye-projector(l), eye-projector(h), jump),
                                np.hstack([t*np.sqrt(q), l]))
        near(mm(w.conj().T, h), np.zeros((count, count)), "old directions")
        check(np.linalg.svd(ideal, compute_uv=False)[count*2-1] >= sigma-1.e-11,
              "input span on the last working pair")

        for start in range(g):
            full = eye
            rhs = 0*f[0]
            for j in range(g):
                b = (start+j) % g
                full, rhs = mm(laps[b], full), mm(laps[b], rhs)
                if j == 0:
                    rhs += additions[b]
            x = np.linalg.solve(eye-full, rhs)
            state = x.copy()
            error = old_error = cumulative = 0.
            for j in range(g):
                b = (start+j) % g
                state = mm(matrix, state)
                for i in range(m):
                    y = mm(pc[b, i], state)
                    p = np.linalg.norm(y)**2
                    cumulative += p
                    # On an empty place kind 3 also records any
                    # positive return even if the old label is right.
                    if j or (kind == 3 and i >= s0):
                        error += p
                    old_error += np.linalg.norm(mm(eye-work[i], y))**2
                    state = state-y+(f[i] if j == 0 else 0)
                    if i+1 == s0 and j == 0:
                        at_issue = state.copy()
            near(state, x, "one coherent cycle for every label")
            check(abs(cumulative-2*count) < 1.e-9, "every column accounted for")
            if kind != 4:
                step = (g*m*error)**.5
                archive = np.linalg.norm(at_issue[2*count:])
                delta = np.linalg.norm(at_issue[:2*count]-ideal[:2*count])
                check(archive <= cost*step+1.e-8 and delta <= step/mu+1.e-8,
                      "estimates on the actual blank position")
            total += error
            total_old += old_error
        if kind == 0:
            check(total < 1.e-18 and total_old < 1.e-18, "no artificial error")
        else:
            if kind != 4:
                check(total >= bound, "tag-only rank test with shifted apertures")
            check(total_old >= sigma**2*min(1-q)/kappa**2,
                  "all actual old names, arbitrary positions")

    for g in (2, 3, 5, 8):
        for count in (1, 2, 3):
            for kind in range(5):
                for _ in range(3):
                    check_laps(g, count, kind)
                    trials += 1
    print("Numerical cases: 60 single phase,", trials,
          "cyclic groups, including different apertures for every label.")


if __name__ == "__main__":
    originals()
    controls()
    rank_one_control()
    boundaries()
    numeric()
