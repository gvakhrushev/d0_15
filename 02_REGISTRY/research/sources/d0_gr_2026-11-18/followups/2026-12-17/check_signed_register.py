"""One continuously readable bit. Exact signed calibration and full paid clock.

The first part uses Q[a], a^4+a^2=1, a>0. There are no dropped pointer
states. A separate floating point section tests non-product projectors.
"""
from fractions import Fraction
from math import factorial

from check_first_opening import CONTINUE, LOAD, W, val
from check_tag_return import times
from check_tag_selection import (
    A, P, I, Z, D, ID, ROOT, adjoint, add, apply, certificate, check,
    combine, cut_data, inner, mul, paid_clock, parity, product,
    proj, scale, trace,
)


NEG = scale(-1, I)
SIZE = 2*D
ONE = [{k: I} for k in range(SIZE)]
NULL = [{} for _ in range(SIZE)]


def mat(*terms):
    return [combine(*((a, u[k]) for a, u in terms)) for k in range(SIZE)]


def embed(bit, x):
    return {bit*D+i: a for i, a in x.items()}


def twice(m):
    return [embed(bit, x) for bit in range(2) for x in m]


def turn(sign):
    return ONE[D:] + [{j: scale(sign, I)} for j in range(D)]


def write(p, flip):
    d = mat((I, ONE), (NEG, p), (I, product(flip, p)))
    check(product(adjoint(d), d) == ONE, "unitary writer on all columns")
    check(product(d, adjoint(d)) == ONE, "commutation forced")
    check(product(p, flip) == product(flip, p), "the actual cut")
    return d


def feedback(p, u, r):
    q = mat((I, ONE), (NEG, r))
    f = product(q, product(u, p))
    return product(adjoint(f), f)


def move(u, p):
    return product(product(u, p), adjoint(u))


def charge(layers, cuts):
    colors = [parity(i % D) for i in range(SIZE)]
    new = colors
    edges = 0
    f = []
    for s, (u, p) in enumerate(zip(layers, cuts)):
        check(adjoint(p) == p and product(p, p) == p, "held cut")
        check(product(adjoint(u), u) == ONE, "unitary on both bit values")
        nxt = [None]*SIZE
        for i, col in enumerate(u):
            for j, a in col.items():
                k = 0 if len(col) == 1 else 1+int(i != j)
                check(a in ((I, A, P)[k], scale(-1, (I, A, P)[k])),
                      "oriented normalized amplitude")
                c = (new[i]+k) % 2
                gross = k+4+new[i]+c
                check(gross % 2 == 0 and gross >= 4, "integer positive work")
                check(nxt[j] in (None, c), "one output weight")
                nxt[j] = c
                edges += 1
        new = nxt
        f.append(feedback(p, u, cuts[(s+1) % len(cuts)]))
    check(new == colors, "closure including pointer")
    check((len(layers), edges) == (24, 1152), "physical schedule size")
    return f


def physical(kind, sign=-1):
    steps = paid_clock()[0]
    extra = kind if kind in (4, 8) else 0
    _, _, _, physical_cuts = cut_data(steps, extra, kind == "after")
    cuts = [twice(v) for v in physical_cuts]
    if kind == "seventh":
        cuts[2] = twice(proj(ROOT, ID[14]))
    if kind == "invisible":
        # Sole extra exit on an old empty stage. The equal superposition
        # of the two pointer values is a +1 eigenvector of unsigned XOR.
        cuts[4] = [{4: scale(Fraction(1, 2), I),
                    D+4: scale(Fraction(1, 2), I)} if k % D == 4 else {}
                   for k in range(SIZE)]
    writes = [write(p, turn(sign)) for p in cuts]
    layers, held, pos = [], [], []
    for s, (u, p, w) in enumerate(zip(steps, cuts, writes)):
        if s == 1:
            # The old G_b |0> port uses a real change of coordinates.
            g = twice(steps[0])
            z = move(adjoint(g), p)
            wc = write(z, turn(sign))
            check(product(g, product(wc, adjoint(g))) == w, "same physical aperture")
            layers.extend([adjoint(g), wc, g])
            held.extend([p, z, z])
        else:
            layers.append(w)
            held.append(p)
        pos.append(len(layers))
        layers.append(twice(u))
        held.append(p)
    f = charge(layers, held)
    old = [feedback(p, twice(u), cuts[(s+1) % len(cuts)])
           for s, (p, u) in enumerate(zip(cuts, steps))]
    check(all(x == NULL for s, x in enumerate(f) if s not in pos),
          "all internal transfers charged, no loss")
    check([f[s] for s in pos] == old, "same feedback operators")
    q = mul(P, P)
    ref = mat((q, twice(proj(ROOT))))
    units = 0
    for s, x in enumerate(old):
        y = mat((I, x), (NEG, ref)) if s == 2 else x
        check(product(y, y) == y, "integer part of the price")
        if s == 2:
            check(product(ref, y) == NULL, "orthogonal spectra")
        units += trace(y)[0]
        check(trace(y) == scale(trace(y)[0], I), "integer multiplicity")
    expected = {0: 2, 4: 4, 8: 6, "after": 4, "seventh": 4, "invisible": 3}
    check(units == expected[kind], "all unit exits")
    return layers, pos, units


def wrong(z, label):
    return add(Z, *(mul(c, c) for j, c in z.items() if j//D != label))


def run(layers, pos, sharp_f=False, sign=-1):
    # An inspection is a possible ending of the trial. No measurement
    # or reset is inserted between stops after the old issue.
    x = ONE[0]
    for u in layers[:pos[3]]:
        x = apply(u, x)
    check(x == {0: A, D+1: scale(sign, P)}, "joint pointer and work answer")
    active = [(0, {0: A}), (1, {D+1: scale(sign, P)})]
    for u in layers[pos[3]:pos[4]]:
        active = [(j, apply(u, z)) for j, z in active]
    check(active == [(0, {0: P, 2: mul(A, P)}),
                     (1, {D+1: scale(sign, mul(A, P)), D+3: scale(sign, mul(P, P))})],
          "both f slots, including the unused f on b=1")
    if sharp_f:
        active = [(0, {i: a}) for i, a in active[0][1].items()]+active[1:]
    err = []
    for lap in range(8):
        for s, u in enumerate(layers):
            if lap == 0 and s < pos[4]:
                continue
            active = [(j, apply(u, z)) for j, z in active]
            check(add(*(inner(z, z) for _, z in active)) == I, "all probabilities")
            e = add(*(wrong(z, j) for j, z in active))
            if e != Z:
                err.append((lap, s, e))
    return err


def complete_orbit():
    steps = paid_clock()[0]
    m = times(steps)
    x, y = CONTINUE, LOAD
    basis = []
    for j in range(8):
        check(proj(x, y) == proj(ID[2*j], ID[2*j+1]), "exact W tower")
        basis.extend([x, y])
        x, y = apply(m, x), apply(m, y)
    check(proj(*basis) == ID and proj(x, y) == W, "saturated, then work returns")
    # Thermal block of the actual clock. The 8th power at pair 0
    # includes the signed issue, not just the old data monodromy.
    layers, _, _ = physical(0)
    c = ONE
    for u in layers:
        c = product(u, c)
    r, m8 = ONE, ID
    for _ in range(8):
        r = product(c, r)
        m8 = product(m, m8)
    a = product(write(twice(proj(CONTINUE)), turn(-1)),
                write(twice(proj(ROOT)), turn(-1)))
    d = write(twice(proj(ROOT)), turn(-1))
    a = product(a, product(d, d))
    expected = product(twice(m8), a)
    for j in (0, 1, D, D+1):
        check(r[j] == expected[j], "signed holonomy, both memory axes")
    check(24*SIZE*4*425 == 1305600, "full heat modes")
    print("Tower 8 x 2, 24 paid positions, 1152 arrows per Spin, 1305600 heat modes")


def witnesses():
    steps = paid_clock()[0]
    for kind in (0, 4, 8, "after", "seventh"):
        if kind != "seventh":
            extra = kind if kind in (4, 8) else 0
            certificate(steps, extra, kind == "after")
        layers, pos, units = physical(kind)
        err = run(layers, pos)
        print("Signed", kind, "unit exits", units, "first discrepancy",
              (err[0][:2], round(val(err[0][2]), 12)) if err else "none")
        if kind == 0:
            check(not err, "actual seven quiet returns")
            early = run(layers, pos, sharp_f=True)
            check(early and early[0][0] == 7, "independent sharp f changes the test")
            print("Irreversible f on b=0", early[0][:2], round(val(early[0][2]), 12))
        else:
            check(err[0][0] == (7 if kind == "seventh" else 2), "insertion seen")
            if kind == 4:
                check(all(s != len(layers)-1 for _, s, _ in err),
                      "the end of each turn alone misses both writes")
    u, pos, _ = physical(0, sign=1)
    v, _, _ = physical("invisible", sign=1)
    check(u == v and not run(v, pos, sign=1), "all unsigned command matrices identical")
    # Heat cannot cancel even a single unit jump on the 24-stage clock.
    check(Fraction(6, 22**24*factorial(24)) < Fraction(1, 2**20), "heat gap")
    print("Unsigned XOR, same full action of the gates, exactly one extra unit exit")


def general():
    import numpy as np
    from check_unread_cut import mm

    rng = np.random.default_rng(3342601)
    tests, beyond, hidden = 0, 0, 0
    j = np.array([[0., -1.], [1., 0.]])
    eig = [np.array([1, a*1j])/np.sqrt(2.) for a in (-1, 1)]
    planes = [np.outer(v, v.conj()) for v in eig]

    def unitary(n):
        return np.linalg.qr(rng.normal(size=(n, n))+1j*rng.normal(size=(n, n)))[0]

    def dagger(v):
        return v.conj().T

    def norm2(v):
        return float(np.vdot(v, v).real)

    def near(x, y):
        check(np.linalg.norm(x-y) < 2e-10, "complex matrix equality")

    for reps in (1, 2):
        for k in (1, 2, 3, 4):
            n = 2*reps
            d = (k+1)*n
            ident = np.eye(d, dtype=complex)
            bit = np.eye(2)
            full = np.eye(2*d)
            flip = np.kron(j, ident)
            l, t = ident[:, :reps], ident[:, reps:n]
            for mode in range(6):
                for _ in range(5):
                    q = rng.uniform(.2, .8, size=reps)
                    h = l*np.sqrt(1-q)+t*np.sqrt(q)
                    H, L = mm(h, dagger(h)), mm(l, dagger(l))
                    # Two consecutive opposite writes cancel on H.
                    e = [H, H, L, 0*L]
                    m = len(e)
                    cut = [np.kron(bit, a) for a in e]
                    if mode in (1, 2, 3):
                        which = int(rng.integers(m))
                        rank = 1 if mode == 1 else int(rng.integers(1, d-n+1))
                        span = unitary(d-n)[:, :rank]
                        addendum = mm(ident[:, n:], span)
                        block = mm(addendum, dagger(addendum))
                        # This commutes with the flip but need not be I x X.
                        cut[which] += np.kron(planes[0] if mode < 3 else bit, block)
                        hidden += 1
                    M = np.roll(ident, n, axis=0)
                    M[:, -n:] = mm(M[:, -n:], unitary(n))
                    if mode == 4:
                        M = unitary(d)
                    elif mode == 5:
                        M = np.linalg.qr(M+1.e-4*unitary(d))[0]
                    R = np.kron(bit, M)
                    gates = []
                    turns = [flip, -flip, flip, flip]
                    for p, f in zip(cut, turns):
                        u = full-p+mm(f, p)
                        near(mm(dagger(u), u), full)
                        near(mm(u, p), mm(p, u))
                        near((mm(dagger(f), u)+mm(dagger(u), f))/2, p)
                        gates.append(u)
                    x = np.vstack([l, 0*l])
                    y = np.vstack([0*t, t])
                    initial = np.hstack([x, y])
                    state = initial
                    data = ident[:, :n]
                    stack = [np.hstack([initial, mm(flip, initial)])]
                    visits = [[] for _ in gates]
                    err = 0.
                    mask = np.kron(bit, np.diag([0.]*n+[1.]*(d-n)))
                    for _ in range(k):
                        data = mm(M, data)
                        state = mm(R, state)
                        ideal = np.vstack([np.hstack([data[:, :reps], 0*t]),
                                           np.hstack([0*l, data[:, reps:]])])
                        err += norm2(state[d:, :reps])+norm2(state[:d, reps:])
                        for a, u in enumerate(gates):
                            visits[a].extend([state, mm(flip, state)])
                            state = mm(u, state)
                            err += norm2(state[d:, :reps])+norm2(state[:d, reps:])
                        stack.append(np.hstack([state, mm(flip, state)]))
                    gram = np.hstack(stack)
                    gap = np.linalg.norm(mm(dagger(gram), gram)-full, 2)
                    local = 1-np.sqrt(1-min(q))
                    nu = np.sqrt(8*k*err/local)
                    check(gap <= nu+1e-9, "actual tower conditioning")
                    for u, p, snapshots in zip(gates, cut, visits):
                        off = np.block([[np.zeros((d, d)), u[:d, d:]],
                                        [u[d:, :d], np.zeros((d, d))]])
                        hidden_off = mm(mask, off)
                        rank = np.trace(mm(mask, p)).real
                        near(norm2(hidden_off), rank)
                        score = norm2(mm(hidden_off, np.hstack(snapshots)))
                        check((1-gap)*rank <= score+1e-8, "actual lower bound")
                        check(score <= 4*err+1e-8, "hidden off-diagonal budget")
                        if 4*err+nu < 1:
                            check(rank < 1e-9, "strict selection")
                    if mode == 0:
                        near(state, ideal)
                        check(err < 1e-24, "exact admissible model")
                        # On the saturated receipt subspace the signed holonomy
                        # at R=I depends just on the rank of L. Check derivatives.
                        v = gates[2]
                        z = unitary(d)
                        skew = np.kron(bit, z-dagger(z))
                        w = full
                        for step in range(1, 10):
                            w = mm(w, v)
                            expected = 2*(d-reps)+2*reps*np.cos(step*np.pi/2)
                            check(abs(np.trace(w)-expected) < 1e-10, "all reduced moments")
                            check(abs(np.trace(mm(skew, w)).real) < 1e-10,
                                  "all skew changes at the scalar return")
                    elif mode < 4:
                        check(err > 1e-8 and 4*err+nu >= 1, "full rank cost")
                    elif mode == 4:
                        beyond += 1
                    else:
                        check(0 < err and 4*err+nu < 1, "open window for the seam")
                    tests += 1
    print("Complex trials", tests, "with hidden filters", hidden,
          "with arbitrary return", beyond)


if __name__ == "__main__":
    complete_orbit()
    witnesses()
    general()
