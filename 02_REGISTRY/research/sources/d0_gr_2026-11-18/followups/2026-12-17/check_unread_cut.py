"""Unreported binary recordings and one decision at the very end.

Old word, boundary code and the two tests use exact sparse arithmetic
in Z[a]. General work planes, imperfect readers and physical tape are
checked separately in complex floating point.
"""
import numpy as np

from check_tag_return import times
from check_tag_selection import (
    A, P, I, Z, ID, ROOT, add, adjoint, apply, certificate, check,
    combine, complement, cut_data, inner, mul, paid_clock, product, proj,
    scale, trace,
)

p = (5**.5-1)/2
a = p**.5
LEAVES = [3, 2, 4, 5, 7, 6, 8, 11, 10, 9, 13, 12, 14, 15]


def val(x):
    return sum(t*a**i for i, t in enumerate(x))


def minus(x, y):
    return add(x, scale(-1, y))


def tree(xs):
    """First column of the real golden tree on an ordered list of leaves."""
    if len(xs) == 1:
        return xs[0]
    n = (len(xs)+1)//2
    return combine((A, tree(xs[:n])), (P, tree(xs[n:])))


def overlap(effect, states):
    return add(Z, *(inner(x, apply(effect, x)) for x in states))


def gold(x, y):
    return (combine((A, x), (P, y)), combine((scale(-1, P), x), (A, y)))


def report(label, value):
    print(label, value, f"{val(value):.12f}", end="  ")


def old_clock():
    steps, paths = paid_clock()
    check(len(steps) == 11 and len(paths) == 336, "old clock")
    frames = [times(steps[:i]) for i in range(len(steps)+1)]
    code = [ID[i] for i in LEAVES]
    v = tree(code)
    check(inner(v, v) == I and len(v) == 14, "one full mixture of amplitudes")
    print("Original clock d=16 k=14")
    for extra, off, count in [(0, False, 0), (4, False, 1),
                              (8, False, 2), (0, True, 1)]:
        certificate(steps, extra, off)
        cuts = cut_data(steps, extra, off)[-1]
        pulled = [product(adjoint(b), product(r, b)) for b, r in zip(frames, cuts)]
        check(product(pulled[2], proj(*ID[:4])) == proj(ROOT), "old H")
        check(pulled[3] == proj({0: A, 1: scale(-1, P)}), "old L")
        check(all(not apply(b, code[0]) for b in pulled), "one silent direction")

        def run(s):
            # Histories are kept orthogonal. The receiving instrument sees
            # no branch label. Move the resulting output to the input basis.
            histories = [s]
            for u, cut in zip(steps, cuts):
                histories = [apply(u, x) for c in (cut, complement(cut))
                             for y in histories if (x := apply(c, y))]
            check(add(*(inner(x, x) for x in histories)) == I, "all failures")
            return [apply(adjoint(frames[-1]), x) for x in histories]

        sharp = [run(x) for x in code]
        name_loss = minus(scale(len(code), I),
                          add(*(overlap(proj(x), xs) for x, xs in zip(code, sharp))))
        ev = proj(v)
        binary_loss = add(I, *(overlap(ev, xs) for xs in sharp),
                          scale(-2, overlap(ev, run(v))))
        check((name_loss == Z and binary_loss == Z) == (not count), "two questions")
        t = times([complement(c) for c in pulled])
        leak = minus(scale(len(code), I), add(*(inner(apply(t, x), apply(t, x))
                                               for x in code)))
        check(leak == scale(count, I), "lost code directions in these four models")
        pair_loss = Z
        for x in code[1:]:
            y, z = gold(code[0], x)
            g = proj(y)
            pair_loss = add(pair_loss, I, scale(-1, overlap(g, run(y))),
                            overlap(g, run(z)))
        check(val(pair_loss) >= p*p*count - 1e-10, "anchor pair bound")
        print("K", count, "after completion", off, end="  ")
        report("names", name_loss)
        report("binary", binary_loss)
        report("pairs", pair_loss)
        print()


def boundary():
    # A real four-dimensional experiment. The sparse primitives pad by
    # unused zero coordinates only for arithmetic; no output uses them.
    h, n, f, x = ID[:4]
    l, reject = gold(h, n)
    code = [n, combine((P, x), (A, f))]
    first, second = proj(h), proj(l, x)
    out = (proj(l, x), proj(reject, f))
    check(product(first, second) != product(second, first), "genuine b change")
    check(trace(second) == scale(2, I), "one additional full exit")
    check(trace(product(first, complement(second))) == mul(P, P), "first price")
    check(all(not apply(first, v) for v in code), "both inputs start in Q")
    for i in range(2):
        check([apply(out[i], c) for c in code] ==
              [combine(((P, A)[i], u)) for u in ((l, x), (reject, f))[i]],
              "same two-dimensional register in distinct output spaces")
    for pair in [code, gold(*code)]:
        decision = proj(*(gold(u, v)[0] if pair != code else u
                          for u, v in ((l, x), (reject, f))))
        for k, state in enumerate(pair):
            answers = [apply(b, state) for b in out]
            check(overlap(decision, answers) == (I, Z)[k], "both questions survive")
    print("At d=2k=4 both errors vanish with an additional unit exit")

def dagger(x):
    return x.conj().T


def mm(x, *factors):
    for b in factors:
        x = np.einsum("ij,jk->ik", x, b)
    return x


def projector(b):
    return mm(b, dagger(b))


def near(x, y, label, tol=8e-11):
    check(np.max(abs(x-y)) <= tol, label)


def rotation(n, rng, real=False):
    x = rng.normal(size=(n, n))
    if not real:
        x = x+1j*rng.normal(size=(n, n))
    return np.linalg.qr(x)[0]


def pinch(rho, cut):
    eye = np.eye(len(cut))
    return mm(cut, rho, cut)+mm(eye-cut, rho, eye-cut)


def probability(b, x):
    return np.einsum("ij,ji->", b, x).real


def reading(cuts, code, reader, yes, v):
    k = code.shape[1]
    samples = [projector(code[:, i:i+1]) for i in range(k)]
    samples += [projector(mm(code, v))]
    branch = []
    for cut in cuts:
        branch.append(np.array([probability(cut, x) for x in samples]))
        samples = [pinch(x, cut) for x in samples]
    e1 = sum(1-probability(projector(reader[:, i:i+1]), x)
             for i, x in enumerate(samples[:k]))
    e2 = (1+sum(probability(yes, x) for x in samples[:k])
          -2*probability(yes, samples[-1]))
    return max(0., e1), max(0., e2), np.array(branch)


def hierarchy(size, amp=1.):
    if size == 1:
        return [amp]
    n = (size+1)//2
    return hierarchy(n, a*amp)+hierarchy(size-n, p*amp)


def hidden(rng, d=16, r=2, n=0, mixed=False):
    eye = np.eye(d, dtype=complex)
    h, l, y = eye[:, :r], eye[:, r:2*r], eye[:, 2*r:3*r]
    d0 = eye[:, 3*r:]
    # Both c buttons have complementary b mismatch rates. Last f is live
    # in both cases. Its orthogonal column really is in the terminal span.
    q = np.resize([.53, .47], r)
    s = l*np.sqrt(q)+h*np.sqrt(1-q)
    t = h*np.sqrt(q)-l*np.sqrt(1-q)
    b = np.resize([p*p, p*p+.07], r)
    z0, z1 = s*np.sqrt(1-b)+y*np.sqrt(b), s*np.sqrt(b)-y*np.sqrt(1-b)
    near(projector(z0)+projector(z1)+projector(t), eye-projector(d0), "G")
    near(z0*np.sqrt(b)-z1*np.sqrt(1-b), y, "last f supplies the anchor")
    w = projector(h)+projector(l)
    work = [projector(h[:, :1]), projector(h), projector(s), 0*w, 0*w]
    cuts = list(work)
    if n:
        positions = rng.choice(len(cuts), size=n, replace=False)
        for j in positions:
            m = rng.integers(1, d-3*r+1)
            hidden_frame = rotation(d-3*r, rng) if mixed else np.eye(d-3*r)
            cuts[j] = cuts[j]+projector(mm(d0, hidden_frame[:, :m]))
    return cuts, work, w, eye[:, 2*r:], np.min(np.minimum(q, 1-q))


def bulk():
    rng = np.random.default_rng(35671)
    tested = 0
    certified = 0
    smallest = 1e6
    for size, r in [(8, 1), (16, 2), (24, 5)]:
        for i in range(48):
            d, k = size, size-2*r
            unit = np.eye(d)
            v = np.array(hierarchy(k))[:, None]
            c, w, work, quiet, bound = hidden(rng, d, r, i % 6, i % 4 > 1)
            code = mm(quiet, rotation(k, rng)) if i % 3 != 1 else rotation(d, rng)[:, :k]
            reader = code if i % 7 else rotation(d, rng)[:, :k]
            yes = projector(mm(reader, v))
            nerr, berr, branch = reading(c, code, reader, yes, v)
            width = k*nerr/(2*k-d)
            diff = 4*(np.sqrt(nerr)+np.sqrt(berr))/np.min(abs(v))
            check(np.ptp(branch[:, :-1], axis=1).max() <= diff+1e-9,
                  "binary alternatives remove dependence on the old name")
            mass = branch[:, :-1].sum(axis=1)
            floor = np.minimum(mass, k-mass)
            check(max(floor) <= k*(width+diff)+1e-9, "one small side per slot")
            touched = probability(work, projector(code))
            check(floor[2] >= bound*touched-1e-9, "both outcomes on the work planes")
            wrong = [j for j in range(len(c)) if np.linalg.norm(c[j]-w[j]) > .5]
            if wrong:
                check(floor[wrong[0]] >= 1-touched-1e-9, "first hidden direction")
                check(max(floor) >= bound/(1+bound)-1e-9, "gap")
                smallest = min(smallest, max(floor))
            if k*(width+diff) < bound/(1+bound):
                check(not wrong, "wrong selector passed")
                certified += 1

            # Separate anchored test. Its receiver can be any effect.
            q = quiet[:, :1]
            rest = mm(quiet[:, 1:], rotation(k-1, rng))
            if i % 5 == 2:
                rest = rotation(d-1, rng)[:, :k-1]
                rest = np.insert(rest, 2*r, 0., axis=0)
            total = 0.
            for j in range(k-1):
                s = rest[:, j:j+1]
                v0, v1 = a*q+p*s, -p*q+a*s
                x, y = projector(v0), projector(v1)
                for cut in c:
                    x, y = pinch(x, cut), pinch(y, cut)
                # Optimal two-outcome receiver chosen only after the word.
                total += 1-.5*abs(np.linalg.eigvalsh(x-y)).sum()
            if wrong:
                check(total >= p*p*bound-1e-8, "anchored lower bound")
            elif i % 5 != 2:
                check(total <= 1e-8, "no disturbance on the right code")
            tested += 1
    check(certified >= 15, "exact passing examples")
    print("Complex frames", tested, "below sufficient threshold", certified,
          "least hidden lower side", f"{smallest:.7f}")


def cost(cuts):
    z = 2.**-20
    unit = np.eye(len(cuts[0]))
    return sum(-np.log1p(-z*np.linalg.eigvalsh(mm(x, unit-y, x))).sum()
               for x, y in zip(cuts, cuts[1:]+[0*unit]))


def errors():
    rng = np.random.default_rng(287)
    d, r, k = 16, 2, 12
    b = np.eye(d)[:, :3*r]
    cut0, _, _, code, q = hidden(rng, d, r)
    v = np.array(hierarchy(k))[:, None]
    yes = projector(mm(code, v))
    for delta in [0., 2e-14, 1e-10, .0001, .05]:
        actual, rounded, loss = [], [], []
        for x in cut0:
            u = np.eye(d)+delta*rotation(d, rng)
            u = np.linalg.qr(u)[0]
            # Avoid QR sign changes for arbitrary near-identity inputs.
            u *= np.where(u.diagonal().real < 0, -1., 1.)
            t = mm(u, x, dagger(u))
            actual.append(t)
            loss.append(np.linalg.norm(mm(t-x, b)))
            val0, vec = np.linalg.eigh(t[3*r:, 3*r:])
            corrected = x.copy()
            corrected[3*r:, 3*r:] += projector(vec[:, val0 > .5])
            rounded.append(corrected)
            near(corrected, x, "hidden part rounded to zero")
            check(np.linalg.norm(t-corrected)**2 <= 3*loss[-1]**2+1e-20, "rounding")
        pe, be, _ = reading(actual, code, code, yes, v)
        allowance = k*np.sqrt(3.)*sum(loss)
        check(max(pe, be) <= allowance+1e-11, "errors on k inputs")
        z = 2.**-20
        budget = 3*np.sqrt(3*d)*z/(1-z)*sum(loss)
        check(abs(cost(actual)-cost(rounded)) <= budget+1e-17, "full price error")
        g = k*(k*(pe+allowance)/(2*k-d)
               +4*(np.sqrt(pe+allowance)+np.sqrt(be+allowance))/np.min(v))
        print("Perturbation", delta, "bound", f"{g:.6g}", "gap", q/(1+q),
              "certified", g < q/(1+q))

def record_tape():
    # Actual copy acts on every initial tape pattern, not just on zeros.
    # Three paid copies, three original work positions, one parity bit.
    rng = np.random.default_rng(926)
    d, m = 8, 16
    sys, tape = np.eye(d), np.eye(m)
    for wrong in (0, 1):
        cuts, _, _, _, _ = hidden(rng, d, 1)
        cuts = cuts[:3]
        if wrong:
            cuts[1] += projector(sys[:, 4:5])
        us = [rotation(d, rng) for _ in cuts]
        v = sys
        lift = np.eye(d*m, dtype=complex)
        src = projector(a*sys[:, 2:3]+p*sys[:, 4:5])
        y = src
        expanded = []
        steps = []
        for j, (u, h) in enumerate(zip(us, cuts)):
            c = mm(v, h, dagger(v))
            flip = tape[np.arange(m) ^ ((1 << j)+8)]
            copy = np.kron(c, flip)+np.kron(sys-c, tape)
            transported = np.kron(c, tape)
            next_u = np.kron(u, tape)
            near(mm(copy, dagger(copy)), np.eye(d*m), "full copy isometry")
            near(mm(copy, transported), mm(transported, copy), "copy holds the cut")
            expanded.extend((transported, transported))
            steps.extend((copy, next_u))
            lift = mm(next_u, copy, lift)
            y = mm(u, pinch(y, c), dagger(u))
            v = mm(u, v)
        state = mm(lift, np.kron(src, projector(tape[:, :1])), dagger(lift))
        actual = np.trace(state.reshape(d, m, d, m), axis1=1, axis2=3)
        near(actual, y, "discarded physical tape gives exactly the dephased channel")
        near(probability(actual, actual), (1., 1-2*p**3)[wrong],
             "one hidden test destroys coherence of a superposition")
        # Compute each nonzero spectrum after lifting. No multiplication
        # of the logarithm of the heat trace is part of this comparison.
        price = 0.
        for z, next_z, u in zip(expanded, expanded[1:]+[0*expanded[0]], steps):
            f = mm(z, dagger(u), np.eye(d*m)-next_z, u, z)
            price -= np.log1p(-2.**-20*np.linalg.eigvalsh(f)).sum()
        near(price, m*cost(cuts), "full tape cost", 1.e-16)
        print("Copies on 128 states, hidden", wrong, "feedback", f"{price:.12g}")


def palette():
    def parity(i):
        return bin(i).count("1") % 2

    def orders(xs):
        if len(xs) == 1:
            return []
        n = (len(xs)+1)//2
        return [(xs[0], xs[n])]+orders(xs[:n])+orders(xs[n:])

    colors = [parity(i) for i in range(16)]
    initial = colors[:]
    turns = orders(LEAVES)
    for i, j in reversed(turns):
        check(initial[i] != initial[j], "opposite operation colors")
        initial[i] ^= 1
        initial[j] ^= 1
    data = ID[:]
    current = initial[:]
    for i, j in turns:
        r = ID[:]
        r[i], r[j] = gold(ID[i], ID[j])
        before = current[:]
        current[i] ^= 1
        current[j] ^= 1
        for x, col in enumerate(r):
            for y, amp in col.items():
                length = 0 if x not in (i, j) else 1+int(x != y)
                twice = 4+before[x]+current[y]+length
                check(amp in ((I, A, P)[length], scale(-1, (I, A, P)[length]))
                      and twice % 2 == 0, "full signed work")
        data = product(r, data)
    check(current == colors and product(adjoint(data), data) == ID, "paid tree")
    check(data[LEAVES[0]] == tree([ID[i] for i in LEAVES]), "exact column")
    # Input transport on both values of the spare parity bit.
    for x in [0]+LEAVES:
        for target in (initial, colors):
            hit = set()
            for s in range(16):
                for z in range(2):
                    t = s ^ x
                    out = z ^ parity(s) ^ target[t]
                    check((target[t] ^ out) == (parity(s) ^ z), "input color")
                    hit.add((t, out))
            check(len(hit) == 32, "all input ports")
    # Initial labels for all 32 states of this local table can be transported
    # back through the six independent key/address G gates.
    m = 1 << (11+1+6+1)
    check(m == 524288, "paid tape and source wires")
    print("Paid turns", len(turns), "ancillary states", m,
          "charge j1", 1+m*(1+3*16//2), "charge j(p^2)", m)


if __name__ == "__main__":
    old_clock()
    boundary()
    palette()
    bulk()
    errors()
    record_tape()
    print("PASS terminal tests, sharp boundary, hidden rotations and paid copies. GR_closed=false")
