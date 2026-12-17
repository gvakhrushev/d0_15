"""One real preparation and five sharp, independently testable addresses.

Explicit matrices for the positive effects, c/b/f history, physical cut,
feedback, and reverse replay. One Spin coordinate suffices because every
gate acts identically on the others. No field compiler is being tested.
"""
import numpy as np


M, alpha, z = 8., 1/8, 2.**-20
d = 7                 # x0, two inputs, three intermediates, norm slack
size = 8*d            # c, b, f, preparation
addresses = range(5)  # anchor, multiplication, addition, copy, work
eye = np.eye(d)
I = np.eye(size)
slots = np.arange(size).reshape(2, 2, 2, d)


def need(ok, what):
    if not ok:
        raise ArithmeticError(what)


def check(left, right, what, tol=4.e-12):
    delta = np.max(np.abs(np.asarray(left)-right))
    need(delta < tol, f"{what}, error {delta}")


def mul(first, *rest):
    for other in rest:
        first = np.einsum("ij,jk->ik", first, other)
    return first


def values(x):
    a, b, c, u, v, w = x
    return np.array([a*a-1, b*c-a*u, a*(v-b-c), a*(b-w), a*u])


def jacobian(x):
    a, b, c, u, v, w = x
    return np.array([[2*a, 0, 0, 0, 0, 0],
                     [-u, c, b, -a, 0, 0],
                     [v-b-c, -a, -a, 0, a, 0],
                     [b-w, a, 0, 0, 0, -a],
                     [u, 0, 0, a, 0, 0]])


def state(x):
    slack = M-x.dot(x)
    need(slack > .1, "interior chart")
    v = np.r_[x, np.sqrt(slack)]/np.sqrt(M)
    check(v.dot(v), 1., "one pure unit input")
    return v


def preparation(v):
    u = eye[0]-v
    block = eye - 2*np.outer(u, u)/u.dot(u)
    check(block[:, 0], v, "common preparation")
    return np.kron(np.eye(8), block)


def quadratic(i, j):
    return (np.outer(eye[i], eye[j]) + np.outer(eye[j], eye[i]))/2


# The constant in the anchor uses I on the full preparation, including slack.
Q = [quadratic(0, 0)-eye/M,
     quadratic(1, 2)-quadratic(0, 3),
     quadratic(0, 4)-quadratic(0, 1)-quadratic(0, 2),
     quadratic(0, 1)-quadratic(0, 5),
     quadratic(0, 3)]
effects = [eye/2+alpha*q for q in Q]


def b_gate(effect):
    lam, u = np.linalg.eigh(effect)
    need(np.min(lam) > 0 and np.max(lam) < 1, "strict positive effect")
    yes = mul(u*np.sqrt(lam), u.T)
    no = mul(u*np.sqrt(1-lam), u.T)
    block = np.block([[no, -yes], [yes, no]])
    check(mul(block.T, block), np.eye(2*d), "both input flags")
    check(mul(yes.T, yes), effect, "actual compression")
    # Same effect on both values of c. The final f bit stays untouched.
    gate = np.zeros_like(I)
    for c in range(2):
        for f in range(2):
            rows = slots[c, :, f].ravel()
            gate[np.ix_(rows, rows)] = block
    return gate


gates = [b_gate(e) for e in effects]


def rotate(prob):
    s, t = np.sqrt(prob), np.sqrt(1-prob)
    return np.array([[t, -s], [s, t]])


def recorded(v, label):
    column = np.zeros_like(v)
    column[slots[label]] = v[slots[label]]
    mass = column.dot(column)
    need(mass > 1.e-10, "all sharp outcomes reachable")
    return column/np.sqrt(mass), mass


def feedback(steps, active, full):
    # The nonzero spectrum of (QUP)*QUP on the true active columns.
    eig = []
    for i, u in enumerate(steps):
        k = mul(I-mul(active[i+1], active[i+1].T), u, active[i])
        eig.extend(np.linalg.eigvalsh(mul(k.T, k)))
    if full:
        # Dense independent verification including every unused direction.
        # The clock entry after f is empty, so the closing frame drops out.
        n = len(steps)+1
        P = np.zeros((n*size, n*size))
        U = np.zeros_like(P)
        block = lambda i: slice(i*size, (i+1)*size)
        for i, basis in enumerate(active):
            P[block(i), block(i)] = mul(basis, basis.T)
            U[block((i+1) % n), block(i)] = steps[i] if i < n-1 else I
        check(mul(P, P), P, "active projector")
        check(mul(U.T, U), np.eye(n*size), "complete unitary history")
        F = mul(P, U.T, np.eye(n*size)-P, U, P)
        check(np.linalg.eigvalsh(F), np.sort(np.pad(eig, (0, n*size-len(eig)))),
              "dense versus compressed feedback")
    return np.array(eig)


def replay(steps, active, terminal, labels, masses):
    # Test the actual projector at each tick, then run forward to the
    # whole old record detector, not just its reached one-dimensional part.
    for i, basis in enumerate(active):
        suffix = I.copy()
        for u in steps[i:]:
            suffix = mul(u, suffix)
        projector = mul(basis, basis.T)
        for label, mass in zip(labels, masses):
            c, b, f = label
            v = mul(suffix.T, terminal[label][:, None])
            accepted = mul(projector, v)
            a = np.sum(accepted**2)
            fresh = mass
            if i == 2:
                fresh /= sum(m for w, m in zip(labels, masses) if w[0] == c)
            if i == 3:
                fresh = (mass/sum(m for w, m in zip(labels, masses) if w[:2] == (c, b))
                         if c == b else 0.)
            if i == 4:
                fresh = 0.
            replayed = np.sum(mul(suffix, accepted)[slots[label]]**2)
            check(a, fresh, "actual acceptance versus fresh conditional probability")
            check(replayed, a*fresh, "joint acceptance and replay")
            if i == 2 and label == (0, 1, 0):
                # Illicitly promote a hidden terminal component to active.
                extra = v-accepted
                bad = projector + mul(extra, extra.T)/np.sum(extra**2)
                recovered = mul(bad, v)
                check(np.sum(recovered**2), 1., "illicit acceptance")
                bad_joint = np.sum(mul(suffix, recovered)[slots[label]]**2)
                need(bad_joint > fresh+.01, "reverse test detects enlarged cut")


def one_address(prep, j, pc, pf, full):
    steps = [prep, np.kron(rotate(pc), np.eye(4*d)), gates[j],
             np.kron(np.eye(4), np.kron(rotate(pf), eye))]
    columns = [I[:, :1]]
    for u in steps:
        columns.append(mul(u, columns[-1]))
    active = columns[:2]
    active.append(np.column_stack([recorded(columns[2][:, 0], (c,))[0] for c in range(2)]))
    active.append(np.column_stack([recorded(columns[3][:, 0], (c, c))[0] for c in range(2)]))
    active.append(I[:, :0])
    result = columns[4][:, 0]
    q = np.sum(result[slots[:, 1]]**2)
    check(result.dot(result), 1., "all outcome probabilities")
    eig = feedback(steps, active, full)
    check(np.sort(eig), np.sort([0., 0., 1., 1., q, 1-q]), "full leakage spectrum")
    check(eig.sum(), 3., "field-independent linear term")
    if full:
        labels = list(np.ndindex(2, 2, 2))
        branches = [recorded(result, label) for label in labels]
        masses = [m for _, m in branches]
        replay(steps, active, dict(zip(labels, [v for v, _ in branches])), labels, masses)
        # Keeping both mismatches active until f erases the entire signal.
        bad = active.copy()
        bad[3] = np.column_stack([recorded(columns[3][:, 0], w)[0] for w in np.ndindex(2, 2)])
        check(np.sort(feedback(steps, bad, False)), [0.]*4+[1.]*4, "erasure control")
    price = -np.log1p(-z*eig).sum()
    check(price, -2*np.log1p(-z)-np.log1p(-z+z*z*q*(1-q)), "actual 2j(1)+S(q)", 1.e-19)
    # Work with (price-3z)/z². The trace is identically three. Removing
    # this known constant before numerical differences avoids cancellation.
    centered = sum(z**(k-2)*np.sum(eig**k)/k for k in range(2, 9))
    check(centered, 2*sum(z**(k-2)/k for k in range(2, 9))
          + sum(z**(k-2)*(q**k+(1-q)**k)/k for k in range(2, 9)),
          "centered determinant from actual eigenvalues")
    return q, centered


def assess(x, pc, pf, full=False):
    # The controlled operation is a direct sum over previously retained
    # labels. The common prep acts once as I_address tensor prep. No
    # tensor copies of the input, and no address frequency in Tr j(F).
    prep = preparation(state(x))
    measured = [one_address(prep, j, pc[j], pf[j], full) for j in addresses]
    q, centered = np.array(measured).T
    check(q, .5+alpha*values(x)/M, "quadratic laws")
    return np.r_[q, centered, centered.sum()]


def derivatives():
    x = np.array([.92, -.28, .63, -.32, .11, -.51])
    pc = np.linspace(.18, .43, 5)
    pf = np.linspace(.41, .24, 5)
    row = assess(x, pc, pf, full=True)
    check(assess(x, 1-pc[::-1], 1-pf[::-1]), row, "frequencies do not weight addresses")
    q = row[:5]
    dq = np.zeros((5, 16))
    dq[:, :6] = alpha*jacobian(x)/M
    ds = ((2*q-1)/((1-z*q)*(1-z+z*q)))[:, None]*dq
    expected = np.vstack((dq, ds, ds.sum(axis=0)))
    need(np.min(np.abs(expected[-1, :6])) > 1.e-7, "all free inputs have live rows")
    observed = []
    step = .004
    for axis in np.eye(16):
        def probe(offset):
            v = np.r_[x, pc, pf]+offset*axis
            return assess(v[:6], v[6:11], v[11:])
        observed.append((probe(-2*step)-8*probe(-step)+8*probe(step)-probe(2*step))/(12*step))
    actual = np.asarray(observed).T
    check(actual, expected, "all q, S and direct-sum derivatives", 4.e-11)
    print("5 sharp addresses, 5 x 8 x 5 replay checks, 6 amplitude + 10 c,f rows")
    print("maximum absolute slope error (price in z² units)", np.max(np.abs(actual-expected)))


def mixed_counterexample():
    # Both pure inputs satisfy every calibration. Their mixture still
    # passes all four checks but has nonzero connected covariance.
    b, c, delta = .24, -.35, .18
    inputs = []
    for t in (delta, -delta):
        v, w = b+t, c+t
        x = np.array([1., v, w, v*w, v+w, v])
        check(values(x)[:4], np.zeros(4), "pure calibration")
        inputs.append(state(x))
    density = sum(np.outer(v, v) for v in inputs)/2
    check(np.trace(density), 1., "mixed normalization")
    need(np.linalg.matrix_rank(density) == 2, "mixed rank")
    measured = []
    for j in addresses:
        a = gates[j][np.ix_(slots[0, 1, 0], slots[0, 0, 0])]
        measured.append(np.trace(mul(a, density, a.T)))
    decoded = M*density[0, :6]
    check(measured[:4], np.full(4, .5), "mixture passes all calibration queries")
    check(decoded[1:3], [b, c], "same decoded inputs")
    wrong = (measured[4]-.5)*M/alpha
    check(wrong-b*c, delta**2, "mixture changes the decoded product")
    need(abs(wrong-b*c) > .03, "rank-one hypothesis is essential")
    print(f"mixed-state control passes nominal checks but changes product by {wrong-b*c:.6f}")


def receiver():
    # For each deterministic label table the spans of opposite answers
    # must be orthogonal. Their orthogonal projectors suffice as decoders.
    plus = np.array([1., 1.])/np.sqrt(2.)
    minus = np.array([1., -1.])/np.sqrt(2.)
    a, r, t = .97, .37, .21
    for overlap in (1., .23, 0.):
        ref = np.array([1., 0.])
        work = np.array([overlap, np.sqrt(1-overlap**2)])
        vec = np.array([np.kron(sign, tag) for tag in (ref, work)
                        for sign in (plus, minus)])
        signs = []
        for x in (0, 1):
            for y in (0, 1):
                labels = np.array([x, 1-x, y, 1-y])
                one, zero = vec[labels == 1], vec[labels == 0]
                if np.max(abs(one @ zero.T)) > 1.e-12:
                    continue
                effect = np.linalg.pinv(one) @ one
                check(vec @ effect, vec*labels[:, None], "exact receiver")
                eps = 1 if x == y else -1
                signs.append(eps)
                pm = (a+r)**2/(2*M) + (1-(a*a+r*r)/M)/2
                probs = np.array([.5+1/M, .5-1/M, pm, 1-pm])
                rho = vec.T @ np.diag(probs) @ vec
                q = (.5*(1-2*alpha*t) + t*alpha*np.trace(effect@rho))
                target = .5+t*alpha*(1+eps*a*r)/M
                check(q if x else 1-q, target, "actual reference-plus-signal law")
        need(sorted(signs) == ([1, 1] if overlap else [-1, -1, 1, 1]), "receiver classes")
    print("receiver overlap 1, .23, 0: exact sign tables 2, 2, 4")


if __name__ == "__main__":
    receiver()
    derivatives()
    mixed_counterexample()
    print("one real column, strict positive effects and full projector replay verified")
