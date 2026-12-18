"""One root, two times, no read of intervening admissions.
Exact real calculations in Z[a], a^4+a^2=1, except numeric checks marked below.
"""
from fractions import Fraction as F
from math import lcm

from check_tag_selection import (
    A, P, I, Z, D, H, ID, ROOT, ZERO, add, adjoint, apply, check, combine,
    complement, cut_data, degree_rigidity, inner, linear, mul, paid_clock,
    parity, product, proj, scale, trace,
)
from check_tag_journal import apply as move
from check_tag_journal import bracket, density_step, merge, total
from check_schur_receipt import check_loss, decimals, hidden, neg
from check_archive_tick import rank_mod

P2 = mul(P, P)
g = 8


def march(ops):
    u = ID
    for w in ops:
        u = product(w, u)
    return u


def rotate(pairs):
    used = [x for pair in pairs for x in pair]
    check(len(set(used)) == len(used), "disjoint golden pairs")
    m = ID.copy()
    for i, j in pairs:
        m[i] = {i: A, j: P}
        m[j] = {i: neg(P), j: A}
    return m


def schedule():
    steps = paid_clock()[0][:8]
    color = [parity(i) for i in range(D)]
    old, fresh = [2, 3], list(range(4, D))
    parts = []
    for n in (2, 4, 6):
        pairs = []
        for i in old[:n]:
            j = next(j for j in fresh if color[j] != color[i])
            fresh.remove(j)
            pairs.append((i, j))
            color[i], color[j] = color[j], color[i]
        old = sorted(old+[j for _, j in pairs])
        parts.append(pairs)
    check(not fresh, "all names used")
    v = march([rotate(pairs) for pairs in parts])
    axes = adjoint(v)
    paths = [[i for i in old if color[i] == k] for k in (0, 1)]
    cycle = [None]*D
    for i, path in enumerate(paths):
        check(len(path) == 7, "two equal arms")
        for s, t in zip([1-i]+path, path+[i]):
            cycle[s] = ID[t]
    layers = [rotate(pairs+([(0, 1)] if i == 0 else [])) for i, pairs in enumerate(parts)]
    steps += layers+[cycle]+[adjoint(rotate(k)) for k in reversed(parts)]
    print("pairs", parts, "two paths", paths)
    return steps, [[axes[i] for i in path] for path in paths]


def calibrated(steps):
    # The h arm continues after b, the t arm is complete at b.
    _, live, cuts, _ = cut_data(steps, 0)
    fb = adjoint(march(steps[:3]))
    h, t, y = fb[:3]
    for i in range(2):
        check(set(fb[i]) == {0, 1}, "split in the delivered basis")
    check(inner(h, ROOT) == A and inner(t, ROOT) == P, "old probabilities")
    check(y == {2: A, 3: neg(P)}, "the independent f direction")
    for j in range(3):
        v = apply(march(steps[:j+1]), y)
        check(not apply(cuts[j+1], v), "old extra direction rejected")
    return h, t, y, live, cuts


def wiring(steps, paths, h, t, y):
    count = 0
    color = [parity(i) for i in range(D)]
    for op in steps:
        check(product(adjoint(op), op) == ID, "full instruction")
        new = [None]*D
        for i, u in enumerate(op):
            for j, w in u.items():
                k = next(n for n, z in enumerate((I, A, P)) if w in (z, neg(z)))
                a = color[i] ^ (k % 2)
                check(new[j] in (None, a), "compatible arrival frames")
                new[j] = a
                cost2 = 4+color[i]+new[j]+k
                check(cost2 % 2 == 0 and cost2 > 0, "ZC7")
                count += 1
        color = new
    check(color == [parity(i) for i in range(D)], "same seam")
    check((len(steps), count) == (15, 418), "full step and work")
    degree_rigidity(steps)
    m = march(steps)
    for i, (v, chain) in enumerate(zip((t, h), paths)):
        for col in chain+[ID[i]]:
            v = apply(m, v)
            check(v == col, "turn on an old branch")
    cols = paths[0]+paths[1]
    check(proj(*cols) == complement(proj(*ID[:2])), "complete outside W")
    weights = [mul(inner(c, y), inner(c, y)) for c in cols]
    check(all(bracket(z)[0] > 0 for z in weights), "y seen at each stop")
    check(all(bracket(add(w, neg(mul(P, mul(H, H)))))[0] > 0 or
              w == mul(P, mul(H, H)) for w in weights), "p^7 floor")
    print("squared overlaps", [decimals([Z, Z, w])[0] for w in weights])
    check(add(*weights) == I, "exact normalization of the anchor")
    u, v = ID, ROOT
    orbit = []
    for j in range(1, 17):
        orbit.append(v)
        u = product(m, u)
        v = apply(m, v)
        check(trace(u) == (scale(16, I) if j == 16 else Z), "all heat moments")
        if j == 8:
            check(u[0] == {0: P, 1: A} and u[1] == {0: A, 1: neg(P)},
                  "first return reflection")
    check(u == ID and rank_mod(orbit) == D, "16 roots and no unseen subspace")
    for i, v in enumerate(orbit):
        for j, w in enumerate(orbit):
            check(inner(v, w) == (I if i == j else P if abs(i-j) == g else Z),
                  "all normalized input angles")
    print("arrows", count, "width", D*len(steps)*4, "heat", D*len(steps)*4*425)
    return m, weights


def density(x):
    return {(i, j): mul(z, w) for i, z in x.items() for j, w in x.items()}


def transfer(steps, cuts, split_f=False):
    move_u = [density_step(u) for u in steps]
    def scaled(c):
        m = lcm(*(F(z).denominator for col in c for w in col.values() for z in w))
        def op(d):
            return density_step([{i: tuple(int(z*m) for z in w) for i, w in x.items()}
                                 for x in d])
        return op(c), op(complement(c)), m*m
    resolve = [scaled(c) for c in cuts]
    # Start immediately after the first, physically registered outcome b.
    # All later P and Q branches are included. No other f read in this run.
    def rollout(bit, end, f=None):
        if bit < 0:
            first = 1 if end == g else 3
            rho = {(i, i): I for i in range(D) if i != 1 and (first == 1 or i >= 3)}
            mass = D-first
        else:
            rho = density(ID[bit])
            mass = 1
        norm = 1
        for k in range(3, end*len(steps)):
            s = (k+1) % len(steps)
            rho = move(move_u[k % len(steps)], rho)
            if k == 3 and f is not None:
                check(bit == 0, "final name requested only after continuing b")
                rho = density(ID[2*f])
            elif k == 3 and split_f and bit == 0:
                rho = {(i, j): w for (i, j), w in rho.items() if (i & 2) == (j & 2)}
            hit, miss, den = resolve[s]
            if cuts[s] != ZERO:
                rho = merge(move(hit, rho), move(miss, rho))
                norm *= den
            check(total(rho) == scale(norm*mass, I), "no discarded attempts")
        return scale(F(1, norm), rho.get((0, 0), Z))
    if split_f == "late":
        return rollout(1, 2*g)
    if split_f == "outside":
        return rollout(-1, g), rollout(-1, 2*g)
    if split_f == "read":
        return rollout(1, g), rollout(0, 2*g, 0), rollout(0, 2*g, 1)
    return rollout(1, g), rollout(0, 2*g)


def positive(w):
    k = lcm(*(F(c).denominator for c in w))
    return bracket(tuple(int(c*k) for c in w))[0] > 0


def tests(steps, paths, h, t, y, live, cuts):
    check_loss(steps, live, cuts, 0)
    correct = (I, P)
    check(transfer(steps, cuts) == correct, "both public deadlines")
    both = transfer(steps, cuts, "read")
    check(both == (I, P2, H) and add(*both[1:]) == P, "genuine recorded f")
    check(transfer(steps, cuts, "late") == P2, "late confirmation of the first name")
    check(transfer(steps, cuts, "outside") == (Z, Z), "neither certificate can be false")
    print("old binary read and both physical f histories", both)
    split = transfer(steps, cuts, split_f=True)
    check(split[0] == I and positive(add(P, neg(split[1]))),
          "copying and discarding f during the second test changes the result")
    check(split[1] == add(mul(P, both[1]), mul(P2, both[2])), "raw unequal weights")
    print("dephased f", decimals([Z, Z, split[1]])[0])
    # A single contact outside the working names, with epsilon=e=0.
    effects = []
    for s in range(1, len(steps)):
        u = march(steps[:s])
        x = apply(u, ID[4])
        p = hidden(cuts, s, x)
        check(inner(apply(u, y), x) == Z, "the completed f name")
        check_loss(steps, live, p, 1)
        a, b0, b1 = transfer(steps, p, "read")
        b = add(b0, b1)
        check(a != I or b != P, "one of the two probabilities differs")
        if s in (1, 6, 14):
            later = transfer(steps, p, "late")
            outside = transfer(steps, p, "outside")
            check(outside == (add(I, neg(a)), add(I, neg(later), neg(b))),
                  "dual equality when both deadlines may fail")
        effects.append((decimals([Z, Z, a])[0], decimals([Z, Z, b])[0]))
    print("one extra direction, locations", len(effects), sorted(set(effects)))
    # A direction on the second arm, killed by the anchor y, is invisible
    # to the first test. Make it orthogonal to y by a two-term contrast.
    u = march(steps[:6])
    x, z = paths[1][:2]
    w = combine((inner(z, y), x), (neg(inner(x, y)), z))
    check(inner(w, y) == Z and w, "a legal direction")
    p = hidden(cuts, 6, apply(u, w))
    check_loss(steps, live, p, 1)
    a, b0, b1 = transfer(steps, p, "read")
    b = add(b0, b1)
    check(a == I and positive(add(P, neg(b))), "the second deadline is essential")
    check(transfer(steps, p, "outside") == (Z, add(P, neg(b))),
          "second false attestation equals the gap on the two old names")
    print("missed at the first deadline", decimals([Z, Z, b])[0])
    # If the completed f record need not be kept, a whole axis of the
    # orbit may be read early without disturbing either clean branch.
    x = paths[0][0]
    check(inner(y, x) != Z, "this direction sees the old f record")
    p = hidden(cuts, 6, apply(u, x))
    check_loss(steps, live, p, 1)
    check(transfer(steps, p) == correct and transfer(steps, p, "read") == both
          and transfer(steps, p, "late") == P2,
          "all probes need the completed record")


def old_volume():
    # First: full endpoint maps for arbitrary incoming states. The
    # binary readings are earlier copies of the next root readout.
    # Second: even the ranks on each place can agree for the old
    # letter protocol with f asked only on genuine continuation.
    from check_binary_continuation import chain
    for sign in (1, -1):
        steps = paid_clock(sign)[0]
        _, live, old, _ = cut_data(steps, 0)
        ending = [adjoint(march(steps[s:]))[0] for s in range(len(steps))]
        for s in (6, 7, 8):
            check(set(ending[s]) <= {14, 15}, "later copy avoids completed names")
        count = 0
        # Every pattern at 5..10, including a final copy having no exit.
        for mask in range(64):
            cuts = old.copy()
            rank = 0
            for j in range(6):
                if mask >> j & 1:
                    cuts[5+j] = proj(ending[5+j])
                    if j < 5 and not (mask >> (j+1) & 1):
                        rank += 1
            check_loss(steps, live, cuts, rank)
            count += 1
        print("old seam", sign, "all root-copy patterns", count)
        # Patterns 011 and 101 in places 6,7,8 have equal total rank.
        data = []
        for pos in ((6, 7), (6, 8)):
            cuts = old.copy()
            for s in pos:
                cuts[s] = proj(ending[s])
            check(add(*(trace(c) for c in cuts)) == scale(6, I), "equal total volume")
            check_loss(steps, live, cuts, 1+int(pos[1] == 8))
        levels = [proj(*ID[2*j:2*j+2]) for j in range(8)]
        u = march(steps)
        for i, p in enumerate(levels):
            check(product(u, p) == product(levels[(i+1) % 8], u), "level advance")
        for s in range(4):
            port = march(steps[:s])
            active = product(adjoint(port), product(old[s], port))
            check(product(levels[0], active) == active, "only level zero is public")
        for k in (2, 3):
            cuts = old.copy()
            for s, i in ((6, 2), (7, k)):
                v = march(steps[:s])
                cuts[s] = product(v, product(levels[i], adjoint(v)))
                check(cuts[s] == levels[i], "literal two-name copy")
            check_loss(steps, live, cuts, 2 if k == 2 else 4)
            check([trace(c) for c in cuts] ==
                  [I]*4+[Z]*2+[scale(2, I)]*2+[Z]*3, "same volume at every place")
            data.append(chain(steps, cuts, old, True, 110)[0])
        private = {6, 7}
        diff = [i+1 for i, (x, y) in enumerate(zip(*data))
                if (i+1) % 11 not in private and x != y]
        check(diff == [110], "first difference of the public admission marginals")
        print("when f is read on archival inputs, first public binary change", diff[:1])


def threshold(weights):
    check(weights[6] == mul(H, H), "first root return weight of y")
    check(mul(P, mul(H, H)) in weights, "sharp overlap floor")
    p0, p1 = F(618, 1000), F(619, 1000)
    check(p0+p0**2 < 1 < p1+p1**2, "rational interval")
    delta = F(1, 2**26)
    w = 2/p0 * (2+p1**2+2/p0)*delta
    bound = 2*4*120*7*(delta+w/p0**6)
    check(bound < p0**7, "all hidden ranks excluded")
    # The sum of both nonnegative deficits is the only observable here.
    obs = F(1, 2**25)
    cost = 2*4*120*7*obs*(1+(1+4/p0)/p0**6)
    check(cost < p0**7, "joint nonnegative test with slack")
    print("nonnegative gap", float(cost))
    print("gap with p bracket", float(bound), "<", float(p0**7))


def multiple():
    # Complex ports, distinct probabilities for each name, and
    # projections mixing different spin and question indices.
    import numpy as np
    from check_unread_cut import mm, near, pinch, probability, projector, rotation

    def adj(x):
        return x.conj().T

    def weight(p, x):
        return probability(p, x)/r

    rng = np.random.default_rng(301615)
    count = 0
    for length in (2, 3, 5, 8):
        for r in (1, 2, 4):
            n = 2*r*length
            eye = np.eye(n, dtype=complex)
            w0, w1 = eye[:, :r], eye[:, r:2*r]
            h0, k0 = projector(w0), projector(w1)
            for trial in range(8):
                q = rng.uniform(.12, .88, size=r)
                if r > 1:
                    q[0] = .48
                    q[1] = .52
                gamma = 1-q
                a, b = np.sqrt(gamma), np.sqrt(q)
                ell, term = w0*a-w1*b, w0*b+w1*a
                low, t0 = projector(ell), projector(term)
                y = eye[:, 2*r:3*r]
                y0 = projector(y)
                seed = mm(eye[:, 2*r:], rotation(n-2*r, rng))
                F = [seed[:, i*r:(i+1)*r] for i in range(2*(length-1))]
                first, second = F[:length-1], F[length-1:]
                cols_in = np.column_stack([term]+first+[ell]+second)
                cols_out = np.column_stack(first+[w0]+second+[w1])
                u = mm(cols_out, adj(cols_in))
                near(mm(adj(u), u), eye, "true unitary for the whole width")
                cur = eye
                for j in range(1, 2*length+1):
                    cur = mm(u, cur)
                    check(abs(np.trace(cur)-(n if j == 2*length else 0)) < 2.e-10,
                          "heat independent of internal field")
                near(cur, eye, "complete monodromy")
                overlap = min(np.linalg.svd(mm(adj(y), x), compute_uv=False)[-1]**2 for x in F)
                alpha = np.linalg.eigvalsh(mm(adj(y), adj(u), h0, u, y))
                split = min(alpha[0], 1-alpha[-1])
                check(overlap > 0 and split > 0, "both overlap gaps")

                def extra():
                    v = mm(eye[:, 3*r:], rotation(n-3*r, rng))
                    k = 0 if trial == 0 else rng.integers(0, n-3*r+1)
                    return projector(v[:, :k])

                # Before b there may be a separate earlier reading on
                # a varying superposition of two pending c directions.
                pending = projector(mm(w0, rotation(r, rng))[:, :r//2])
                defects = [extra() for _ in range(4)]
                pre = [pending+defects[0], h0+defects[1], low+defects[2]]
                post = [defects[3]]
                seq = []
                for j in range(length):
                    if j:
                        seq.extend(pre)
                    seq.extend(post+[None, h0])

                def evolve(state, ops, back=False):
                    y = state
                    for c in reversed(ops) if back else ops:
                        if c is None:
                            y = mm(adj(u), y, u) if back else mm(u, y, adj(u))
                        else:
                            y = pinch(y, c)
                    return y

                back_t = evolve(h0, seq, True)
                near(evolve(eye, seq), eye, "all branches, no controller feedback")
                near(evolve(t0, pre, True),
                     evolve(mm(w0*q, adj(w0)), pre[:2], True)+mm(w1*gamma, adj(w1)),
                     "true old effect after early dephasing")
                # Independent final f probabilities do not enter the
                # unweighted sum of the two conditional densities.
                f = rng.uniform(.17, .83, size=r)
                old = (projector(ell*np.sqrt(1-f)-y*np.sqrt(f))
                       +projector(ell*np.sqrt(f)+y*np.sqrt(1-f)))
                near(old, low+y0, "sum after real f readout")
                other = evolve(old, seq)
                one = weight(h0, evolve(t0, seq))
                two = weight(h0, evolve(evolve(other, pre), seq))
                extra = evolve(eye-t0-old, seq)
                far = weight(h0, evolve(evolve(extra, pre), seq))
                check(abs(two+weight(h0, evolve(evolve(evolve(t0, seq), pre), seq))
                          +far-1) < 1.e-10, "same rank at second deadline")
                check(abs(two-weight(back_t, evolve(other, pre))) < 1.e-10, "adjoint at twice")
                u1 = max(0., 1-one)
                w = max(0., 1-weight(k0, other))
                v = max(0., 1-weight(k0, evolve(low, seq)))
                check(w <= u1+(2*max(0., far)+4*u1)/min(gamma)+1.e-10,
                      "positive deficit bound")
                check(split*v <= w+1.e-10, "first root pinch separates L and Y")
                check(min(gamma)*w <= gamma.mean()-two+(1+max(q))*u1
                      +2*np.sqrt(w*u1)+1.e-9, "two finite errors")
                ncuts = len(seq)-length
                for d in defects:
                    check(overlap*np.trace(d).real <= 2*r*ncuts*(length-1)*(u1+v)+1.e-8,
                          "rank bound")
                if trial == 0:
                    check(abs(two-gamma.mean())+u1 < 1.e-10, "the endpoint is attained")
                else:
                    check(abs(two-gamma.mean())+u1 > 1.e-9 or
                          all(np.trace(d).real < .1 for d in defects), "no false zero")
                count += 1
    print("complex examples", count, "including unequal f weights and moving earlier apertures")


if __name__ == "__main__":
    steps, paths = schedule()
    h, t, y, live, cuts = calibrated(steps)
    m, weights = wiring(steps, paths, h, t, y)
    threshold(weights)
    tests(steps, paths, h, t, y, live, cuts)
    old_volume()
    multiple()
