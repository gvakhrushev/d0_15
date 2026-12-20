"""Sharp bound for the number of consecutive old answers.
Exact tests use Q[a], a^4+a^2=1. Separate complex tests use fixed
seeds and propagate whole density matrices. No trajectory sampling.
"""

from fractions import Fraction as F
from itertools import product as choices
from math import factorial

import numpy as np

from check_unread_cut import dagger, mm, near, pinch, projector, rotation
from check_tag_selection import (
    A, H, I, P, Z, add, adjoint, apply, check, combine, inner, mul, product, scale, trace,
)
from check_tag_journal import apply as evolve
from check_tag_journal import bracket, density_step, merge, neg, total

P2 = mul(P, P)
P4 = mul(P2, P2)
A0 = add(P2, P4)
X0 = add(I, neg(A0))


def eye(d):
    return [{i: I} for i in range(d)]


def zero(d):
    return [{} for _ in range(d)]


def proj(d, *columns):
    return [combine(*((x.get(i, Z), x) for x in columns)) for i in range(d)]


def minus(t, u):
    check(len(t) == len(u), "same dimension")
    return [combine((I, x), (neg(I), y)) for x, y in zip(t, u)]


def total_op(ops, d):
    u = eye(d)
    for op in ops:
        u = product(op, u)
    return u


def positive(x):
    return bracket(x)[0] > 0


def gram(x):
    return mul(x, x)


def level(j, c):
    return 2+2*j+c


def bit(b, c):
    return 2*c+b


def pairs(d, choices, reflect=False):
    u = eye(d)
    touched = set()
    for i, j in choices:
        check(i not in touched and j not in touched and i != j, "disjoint commands")
        touched.update((i, j))
        if reflect:  # XG, with the two destination names exchanged.
            u[i], u[j] = {i: P, j: A}, {i: A, j: neg(P)}
        else:
            u[i], u[j] = {i: A, j: P}, {i: neg(P), j: A}
    return u


def program(n, deficient=False, sign=1):
    check(n >= 2, "there are at least two extra levels")
    d = 2*(n+2)
    basic = eye(d)
    live = [bit(i, i) for i in (0, 1)]
    done = [bit(1-i, i) for i in (0, 1)]
    stages = []
    used = 1
    while used < n-1:
        batch = min(used, n-1-used)
        tree = [(level(j+2, i), level(j+2+used, 1-i))
                for i in (0, 1) for j in range(batch)]
        if deficient:
            tree = []
        stages.append(pairs(d, tree, reflect=True))
        used += batch
    stages.append(pairs(d, [(0, 1), (2, 3)]))
    seam = [None]*d
    for i in (0, 1):
        seam[live[i]] = {done[1-i]: scale(sign, I)}
        seam[done[i]] = basic[level(1, i)]
        for j in range(1, n):
            seam[level(j, i)] = basic[level(j+1, i)]
        seam[level(n, i)] = basic[live[1-i]]
    # Final f=1 is a single ordinary terminal word for each prefix.
    end = pairs(d, [(bit(1-c, c), level(2, c)) for c in (0, 1)])
    full = stages+[seam]+[adjoint(t) for t in reversed(stages)]+[adjoint(end), end]
    b = len(stages)
    check(len(full) == 2*(n-2).bit_length()+5, "logarithmic number of layers")
    check(total_op(full[b:]+full[:b], d) == seam, "monodromy in the b frame")
    return full, b, seam, live, done


def payment(n, steps):
    d = len(steps[0])
    start = [i % 2 for i in range(d)]
    # Incoming h,k have indices 0,1 in either prefix. The extra
    # coordinate of prefix c at each level has color c.
    colors = start
    edges, graph = 0, {i: set() for i in range(d*len(steps))}
    for s, u in enumerate(steps):
        check(product(adjoint(u), u) == eye(d), "all physical inputs")
        out = [None]*d
        for i, col in enumerate(u):
            for j, value in col.items():
                k, = (k for k, v in enumerate((I, A, P)) if value in (v, neg(v)))
                color = (colors[i]+k) % 2
                check(out[j] in (None, color), "integer information at all positions")
                out[j] = color
                twice = 4+colors[i]+color+k
                check(twice % 2 == 0 and twice > 0, "ZC7-ZC9")
                edges += 1
                v, w = d*s+i, d*((s+1) % len(steps))+j
                graph[v].add(w)
                graph[w].add(v)
        colors = out
    check(colors == start and edges == d*len(steps)+8*n, "the paid cycle")
    seen = {}
    components = []
    for seed in graph:
        if seed in seen:
            continue
        front, odd = [seed], False
        seen[seed] = 0
        while front:
            x = front.pop()
            for y in graph[x]:
                if y not in seen:
                    seen[y] = 1-seen[x]
                    front.append(y)
                elif seen[y] == seen[x]:
                    odd = True
        components.append(odd)
    return edges, components


def setup(n, deficient=False, sign=1):
    steps, b, seam, live, done = program(n, deficient, sign)
    d, m = len(seam), len(steps)
    frames = [None]*m
    # A frame maps from the b coordinates into the physical words.
    for s in range(m):
        if s < b:
            frames[s] = adjoint(total_op(steps[s:b], d))
        else:
            frames[s] = total_op(steps[b:s], d)
    basic = eye(d)
    h = [apply(adjoint(frames[0]), basic[bit(0, i)]) for i in (0, 1)]
    l, t = [basic[i] for i in live], [basic[i] for i in done]
    y, f0, f1 = [], [], []
    weights = []
    for i in (0, 1):
        a, c = (A, P) if i == 0 else (P, A)
        check(h[i] == combine((a, l[i]), (c, t[i])), "complementary b decisions")
        o = 1-i
        f1.append(apply(adjoint(frames[-1]), basic[bit(1-o, o)]))
        f = apply(frames[-1], l[i])
        check(f.get(bit(1-o, o), Z) == scale(sign, P), "actual f=1 amplitude")
        f1[-1] = combine((scale(sign, I), f1[-1]))
        check(inner(l[i], f1[-1]) == P, "actual terminal probability")
        # y = (f1-p*l)/a and f0 = (l-p*f1)/a, a^-1 = a+a^3.
        inv = add(A, mul(A, P))
        check(mul(A, inv) == I, "unit denominator")
        yy = combine((inv, f1[-1]), (neg(mul(P, inv)), l[i]))
        y.append(yy)
        f0.append(combine((A, l[i]), (neg(P), yy)))
        check(combine((P, l[i]), (A, yy)) == f1[-1], "real f split")
        check(not set(yy).intersection(range(4)), "independent f direction")
        check(inner(yy, yy) == I and inner(f0[-1], f1[-1]) == Z, "orthogonal records")
        check(apply(frames[-1], f0[-1]) ==
              {bit(o, o): scale(-sign if o else sign, A), level(2, o): scale(-sign, P)},
              "literal outgoing record f=0")
        hits = [add(gram(yy.get(level(j, 0), Z)), gram(yy.get(level(j, 1), Z)))
                for j in range(1, n+1)]
        check(hits[-1] == P2 and add(*hits[:-1]) == P, "last and previous weights")
        weights.append(hits)
    for j, (u, v) in enumerate(zip(*weights), 1):
        test = [level(j, i) for i in (0, 1)]
        x, z = [{i: a for i, a in col.items() if i in test} for col in y]
        check(inner(x, z) == Z and u == v, "blockwise cross terms")
        if not deficient:
            check(positive(u), "all levels covered")
    old = []
    for s in range(m):
        ports = h if s < b else l if s < m-1 else ()
        old.append(proj(d, *(apply(frames[s], vec) for vec in ports)))
    return steps, b, seam, old, frames, (h, l, t, y, f0, f1), weights[0]


def frame_certificate(data, p, costs):
    steps, b, seam, old, frames, groups, weights = data
    h, l, t, y, f0, f1 = groups
    m, d = len(steps), len(seam)
    costs0 = []
    for s, u in enumerate(steps):
        a = p[s]
        e = old[s]
        x = minus(a, e)
        r = product(adjoint(u), product(p[(s+1) % m], u))
        check(product(a, a) == a == adjoint(a), "actual orthogonal cut")
        check(product(x, r) == product(r, x), "zero hidden defect")
        check(product(a, e) == e, "no dropped work")
        loss = product(a, product(minus(eye(d), r), a))
        work = zero(d)
        if s == b-1:
            # The first and second prefix have complementary resolutions.
            for v, q in zip(h, [P2, P]):
                frame = proj(d, apply(frames[s], v))
                work = [combine((I, x0), (q, y0)) for x0, y0 in zip(work, frame)]
        if s == m-2:
            work = e
        extra = minus(loss, work)
        check(product(extra, extra) == extra and product(work, extra) == zero(d),
              "complete feedback split")
        costs0.append(trace(extra))
        check(product(x, x) == x, "whole rank")
        for col in h+l+t+y:
            check(not apply(x, apply(frames[s], col)), "all existing calibrations")
        if s == m-1:
            for col in t+f0+f1:
                check(not apply(a, apply(frames[s], col)), "old terminal refusals")
            continue
        for ix, vec in enumerate(h if s < b else l):
            old_col = apply(frames[s], vec)
            for word in choices((1, -1), repeat=3):
                marked = combine(*((scale(k, inner(v, vec)), v)
                                    for k, v in zip(word, [t[ix], f0[ix], f1[ix]])))
                z = apply(frames[s], marked)
                c = inner(old_col, z)
                stay = apply(a, z)
                check(stay == combine((c, old_col)) and c != Z, "e=0, both successes")
    check(add(*costs0) == scale(costs, I), "extra j(1) on each spin")


def spectral(n, data, sign=1):
    steps, b, seam, old, frames, _, _ = data
    d = len(seam)
    a = eye(d)
    for j in range(1, n+3):
        a = product(seam, a)
        check(trace(a) == (Z if j < n+2 else scale(d*sign, I)), "all return traces")
    check(a == [{i: scale(sign, I)} for i in range(d)], "cycle sign and complete width")
    for t in data[5][2]:
        check(inner(t, apply(a, t)) == scale(sign, I), "one coherent terminal test")
    # Every stage has a conjugate product, including the physical last place.
    for s in range(len(steps)):
        c = frames[s]
        check(total_op(steps[s:]+steps[:s], d) == product(c, product(seam, adjoint(c))),
              "all conjugate monodromies")


def physical_word(data, cuts):
    steps, b, seam, _, frames, _, _ = data
    d, m = len(seam), len(steps)
    yes = [density_step(p) for p in cuts]
    no = [density_step(minus(eye(d), p)) for p in cuts]
    operations = [density_step(u) for u in steps]

    def try_from(vec, f, turns):
        # The true f is first read at the very last position. Reading
        # its backwards column at b would dephase that column before f.
        s = m-1 if f else b
        v = apply(frames[s], vec)
        state = {(i, j): mul(c, w) for i, c in v.items() for j, w in v.items()}
        if f:
            state = merge(evolve(yes[s], state), evolve(no[s], state))
        result = []
        while len(result) < turns:
            state = evolve(operations[s], state)
            s = (s+1) % m
            a, z = evolve(yes[s], state), evolve(no[s], state)
            if s == b:
                result.append(total(a))
                state = z
            else:
                state = merge(a, z)
        check(add(*result, total(state)) == I, "all first b openings and final survival")
        return result
    return try_from


def freshness(n, data, cuts, defect=False):
    """No postselection on b in the archive.  F is read once at
    the chosen time.  On the run used to form the second marginal
    it is read jointly with b, after the b projection.
    """
    steps, b, seam, _, frames, groups, _ = data
    h, l, t, y, f0, f1 = groups
    d, m = len(seam), len(steps)
    yes = [density_step(p) for p in cuts]
    no = [density_step(minus(eye(d), p)) for p in cuts]
    commands = [density_step(u) for u in steps]
    fresh = density_step(proj(d, *l, *t))
    def matrix(w, z):
        return {(i, j): mul(a, c) for i, a in w.items() for j, c in z.items()}
    def advance(rho, s):
        while True:
            rho = evolve(commands[s], rho)
            s = (s+1) % m
            positive = evolve(yes[s], rho)
            rho = merge(positive, evolve(no[s], rho))
            if s == b:
                return rho, total(evolve(fresh, rho)), total(evolve(fresh, positive))
    # Old terminal states one through n turns later.
    used = {}
    for name, z in enumerate(t):
        rho = matrix(z, z)
        for visit in range(1, n+1):
            rho, current, _ = advance(rho, b)
            goal = scale(F(1, 2), I) if defect and visit == n and name == 0 else Z
            check(current == goal and total(rho) == I, "old arrivals in W")
            used = merge(used, rho)
    if defect:
        # Jointly optimal receiver: no hidden coherence crosses W, and
        # the old mass in W after averaging ages is below either fresh mass.
        check(all((i < 4) == (j < 4) for i, j in used), "block diagonal even on the last visit")
        check(positive(add(scale(2*n, P2), neg(I))), "smaller eigenvalue on W")
        return
    check(used == {(i, i): I for i in range(4, d)}, "old ages occupy the whole port")
    for branch, ywt, lwt in ((f0, P2, P), (f1, P, P2)):
        issued = [apply(frames[-1], z) for z in branch]
        for i, j in choices(range(2), repeat=2):
            rho = matrix(issued[i], issued[j])
            held = lwt if i == j else Z
            mass = Z
            for k in range(1, n+1):
                rho, current, hold_next = advance(rho, m-1 if k == 1 else b)
                change = add(current, neg(held))
                held = hold_next
                p = n+1-k
                val = add(*(mul(y[i].get(level(p, s), Z), y[j].get(level(p, s), Z))
                            for s in (0, 1)))
                check(change == mul(ywt, val), "one final measurement, all matrix elements")
                mass = add(mass, change)
            check(mass == (ywt if i == j else Z), "all n groups")

def word_test(n, data, cuts):
    run = physical_word(data, cuts)
    _, _, t, _, f0, f1 = data[5]
    weights = data[6]
    rows = []
    for i in (0, 1):
        tword = run(t[i], False, n+1)
        check(tword == [Z]*n+[A0], "n quiet repeats and an actual opening")
        early = run(f0[i], True, n)
        late = run(f1[i], True, n)
        for j in range(2, n+1):
            d = mul(A0, weights[n-j])
            check((early[j-1], late[j-1]) == (mul(P2, d), mul(P, d)),
                  "both first opening laws from terminated f")
        rows.append((tword, early, late))
        check(add(*early[1:], *late[1:]) == mul(P, A0), "observable sum")
    check(positive(add(P2, neg(mul(P, A0)))), "strict gap for level n")
    return rows


def extra_axis(data, s, x, denom=1):
    steps, b, _, old, frames, _, _ = data
    d = len(frames[s])
    a = apply(frames[s], x)
    check(inner(a, a) == scale(denom, I), "rank-one column")
    dx = proj(d, a)
    out = old.copy()
    out[s] = [combine((I, q), (scale(F(1, denom), I), w)) for q, w in zip(old[s], dx)]
    return out


def controls():
    n = 6
    data = setup(n)
    basic = eye(16)
    # Before imposing the other tests, an arbitrary contraction can
    # lose every last input just outside the measured interval.
    seam = data[2].copy()
    for c in range(2):
        seam[level(n, c)] = {}
    for t in data[5][2]:
        q = t
        for _ in range(n):
            q = apply(seam, q)
            check(inner(q, q) == I and not apply(data[3][data[1]], q),
                  "undetected loss through n repeated b")
        check(not apply(seam, q), "last input was never tested")
    # y0 has equal nonzero weights on two adjacent levels.
    x = combine((I, basic[level(2, 0)]), (neg(I), basic[level(3, 0)]))
    t0, t1 = data[5][2]
    for s in range(len(data[0])):
        p = extra_axis(data, s, x, 2)
        frame_certificate(data, p, 1)
        run = physical_word(data, p)
        freshness(n, data, p, True)
        if s == data[1]:
            check(run(t0, False, n)[1] == scale(F(1, 2), I), "public site reads the change directly")
        else:
            check(run(t0, False, n) == [Z]*(n-1)+[scale(F(1, 2), A0)],
                  "five repeats miss the change, the sixth sees it")
        check(run(t1, False, n) == [Z]*n, "need the other name as well")
    print("adjacent levels on 10 hidden sites including 0, sixth repeat", float(bracket(A0)[0]/2))
    print("optimal freshness error for this axis on all Spin copies", F(1, 8*n))
    # The tree now uses paid identity wires in both devices of this pair.
    data = setup(n, deficient=True)
    q = data[3]
    altered = extra_axis(data, 1, basic[level(2, 0)])
    frame_certificate(data, q, 0)
    frame_certificate(data, altered, 1)
    check(data[6][1] == Z, "no issued f on level two")
    check(word_test(n, data, q) == word_test(n, data, altered),
          "uncovered f defeats a perfect run of old t responses")
    for s in (1, data[1], len(data[0])-1):
        cut = extra_axis(data, s, basic[level(2, 0)])
        frame_certificate(data, cut, 1)
        freshness(n, data, cut)
    print("uncovered control: same recorded words, different price")


def oriented_twin(data):
    # Put a minus on the true H result. Move it into orientations
    # of four ordinary golden pairs, keeping every length unchanged.
    steps, b, seam, old, frames, groups, weights = data
    n, d, m = len(weights), len(seam), len(steps)
    check((n, d, m) == (6, 16, 11), "concrete comparison")
    def phase(indices):
        return [{i: neg(I) if i in indices else I} for i in range(d)]
    j, k, f = phase({0}), phase({2}), phase({0, 2})
    maps = [k]+[j]*b+[k]*(m-b-1)
    def conjugate(x, y):
        return product(x, product(y, x))
    changed = steps.copy()
    changed[b-1] = conjugate(j, steps[b-1])
    for s in (b+1, m-2, m-1):
        changed[s] = conjugate(k, steps[s])
    new = [conjugate(z, p) for z, p in zip(maps, old)]
    for s, u in enumerate(steps):
        ref = product(u, f) if s == 0 else u
        check(product(changed[s], maps[s]) == product(maps[(s+1) % m], ref),
              "gauge on the same oriented product")
        check([{i: gram(v) for i, v in col.items()} for col in u] ==
              [{i: gram(v) for i, v in col.items()} for col in changed[s]], "unchanged work")
    check(conjugate(f, old[0]) == old[0] and product(f, old[0]) ==
          minus(zero(d), old[0]), "phase spent on just H")
    other = total_op(changed[b:]+changed[:b], d)
    check(other == conjugate(j, product(product(adjoint(frames[0]), product(f, frames[0])), seam)),
          "monodromy differs by one reflection")
    check(trace(other) == Z and trace(product(other, other)) == scale(8, H),
          "first changed return trace")
    late = total_op([other]*(n+2), d)
    deficit = add(scale(2, I), *(neg(inner(t, apply(late, t))) for t in groups[2]))
    check(positive(deficit), "coherent late comparison resolves that ambiguity")
    frame = []
    for s in range(m):
        if s < b:
            frame.append(adjoint(total_op(changed[s:b], d)))
        else:
            frame.append(total_op(changed[b:s], d))
    other_groups = tuple([apply(j, v) for v in g] for g in groups)
    twin = changed, b, other, new, frame, other_groups, weights
    frame_certificate(twin, new, 0)
    check(payment(n, changed) == payment(n, steps), "same integer gross work")
    check(word_test(n, data, old) == word_test(n, twin, new), "indistinguishable old answers")
    freshness(n, twin, new)
    # Fourier coefficient of the two real modes at 2m is bounded
    # from below. All subsequent modes can be charged adversely.
    p0 = F(618, 1000)
    c0, c1 = 2*p0**2/26, 2*F(619, 1000)**2/22
    lead = 8*p0**3*c0**(2*m)/factorial(2*m)
    # exp(beta*norm(B)+chi^2)<3, and the geometric tail factor is below 2.
    tail = 2*d*3*2*c1**(3*m)/factorial(3*m)
    check(lead > tail > 0, "strict heat gap using only rational inequalities")
    print("oriented twin heat, tail/first < ", float(tail/lead),
          "terminal phase deficit", float(bracket(deficit)[0]))


def before_c(data):
    """Only one live column exists before the first sharp bit."""
    h, l, t, y, f0, f1 = data[5]
    d = len(data[2])
    old = t+f0+f1
    x = combine((A, h[0]), (P, h[1]))
    u = proj(d, x)
    check(len(x) == 4 and inner(x, x) == I, "two positive prefixes")
    check(apply(proj(d, *h), x) == x, "no loss at c")
    for z in old:
        w = inner(z, x)
        check(w != Z and apply(u, z) == combine((w, x)), "six separate names")
        reflected = combine((I, x), (scale(-2, w), z))
        stay = apply(u, reflected)
        check(stay == combine((inner(x, reflected), x)) and stay, "early gold tag")
    # A hidden orientation in the unused part of H spoils this test.
    unearned = combine((neg(P), h[0]), (A, h[1]))
    check(inner(unearned, x) == Z and all(inner(unearned, z) != Z for z in old),
          "a mistaken early extra prefix is detected by any one of the six signs")

def exact():
    for n in (2, 3, 4, 6, 14, 30):
        data = setup(n)
        m = len(data[0])
        d = len(data[2])
        edges, components = payment(n, data[0])
        check(components == [n != 2], "odd support as stated for tested lengths")
        spectral(n, data)
        before_c(data)
        frame_certificate(data, data[3], 0)
        laws = word_test(n, data, data[3])
        freshness(n, data, data[3])
        lower = P
        for _ in range((n-2).bit_length()):
            lower = mul(P2, lower)
        for x in data[6][:-1]:
            check(x == lower or positive(add(x, neg(lower))), "balanced tree lower bound")
        print("depth", n, "width", d, "places", m, "arrows", edges,
              "modes", 425*4*m*d, "f weight min", float(min(bracket(z)[0] for z in data[6])))
        if n == 6:
            oriented_twin(data)
            # A separate sign in the oriented seam can matter to heat.
            twin = setup(n, sign=-1)
            spectral(n, twin, -1)
            frame_certificate(twin, twin[3], 0)
            check(laws == word_test(n, twin, twin[3]), "phase after actual b is invisible")
    controls()


def low(a):
    near(a, dagger(a), "Hermitian")
    return float(np.linalg.eigvalsh(a)[0])


def bound(a, b, label):
    check(a <= b+8e-9, (label, a, b))


def normsq(x):
    return float(np.sum(abs(x)**2))


def replay_check(n, r, u, cuts, b, l, t, h, v, y, mu, clean):
    eye_d = np.eye(len(u))
    fresh = projector(l)+projector(t)
    amount = eye_d-fresh
    new = pinch(projector(h), cuts[b])
    bound(0., low(new-mu*fresh), "fresh has both supports")
    def step(state):
        for cut in cuts[b+1:]:
            state = pinch(state, cut)
        state = mm(u, state, dagger(u))
        for cut in cuts[:b+1]:
            state = pinch(state, cut)
        return state
    old = projector(t)
    traj = old
    ages = []
    absorbed = []
    for _ in range(n):
        old = step(old)
        ages.append(old)
        traj = mm(amount, step(traj), amount)
        absorbed.append(traj)
    missing = max(0., r-np.trace(traj).real)
    pooled = sum(ages)/n
    overlap = np.trace(mm(fresh, pooled)).real
    vals, basis = np.linalg.eigh(new-pooled)
    reader = projector(basis[:, vals > 0.])
    err = np.trace(mm(new, eye_d-reader)+mm(pooled, reader)).real/(2*r)
    near(err, .5-np.sum(abs(vals))/(4*r), "optimal arbitrary reader")
    bound(overlap, 2*r*(1+1/mu)*err, "freshness by any reader")
    bound(missing, 4*n*overlap, "without inspecting b")
    bound(0., low(amount-sum(absorbed)), "all artificial histories fit")
    bound(r-normsq(traj), (3*n+2)*missing, "purity without prescribed b")
    if not clean:
        return
    near(reader, fresh, "forced effect")
    near(sum(ages), amount, "exact age coverage")
    for j, w in enumerate(v):
        near(ages[j], projector(w), "all individual ages")
    f = (l-y)/np.sqrt(2)
    previous = np.eye(r)/2
    # Compute both marginal effects on the actually issued f columns.
    # At each k there is only a final readout.
    def back(a):
        for cut in reversed(cuts[:b+1]):
            a = pinch(a, cut)
        a = mm(dagger(u), a, u)
        return a
    fresh_effect, hold_effect = fresh, mm(fresh, cuts[b])
    for k in range(1, n+1):
        cur, cont = back(fresh_effect), back(hold_effect)
        change = mm(dagger(f), cur, f)-previous
        near(change, mm(dagger(y), projector(v[n-k]), y)/2,
             "observed compression from the fresh and joint effects")
        previous = mm(dagger(f), cont, f)
        for cut in reversed(cuts[b+1:]):
            cur, cont = pinch(cur, cut), pinch(cont, cut)
        fresh_effect, hold_effect = cur, cont

def trial(rng, n, r, m, cyclic, kind):
    """Arbitrary complex orientations in the b frame.  Root s=0.
    Evolution on forgotten outcomes retains the full density.  Compare
    its first-hit law with an artificial absorbing process on N.
    """
    d = (n+2)*r
    eye_d = np.eye(d, dtype=complex)
    h0 = rotation(d, rng)
    l, t = h0[:, :r], h0[:, r:2*r]
    v = [h0[:, i*r:(i+1)*r] for i in range(2, n+2)]
    nn = np.hstack(v)
    w = np.hstack([l, t])
    b = m//2
    q = rng.uniform(.23, .76, r)
    mu = float(np.min(np.minimum(q, 1-q)))
    h = l*np.sqrt(1-q)+t*np.sqrt(q)
    z = mm(nn, rotation(n*r, rng))
    y, spare = z[:, :r], z[:, r:]
    yj = [mm(dagger(a), y) for a in v]
    kappa = min(low(projector(u)) for u in yj)
    check(kappa > 0, "strict coverage")
    move = sum(mm(v[j+1], dagger(v[j])) for j in range(n-1))
    start = mm(v[0], dagger(t))+move
    rot = rotation(r, rng)
    close = (np.hstack((mm(t, dagger(rot)), mm(l, rot))) if cyclic
             else mm(w, rotation(2*r, rng)))
    last = np.hstack((l, v[-1]))
    u = start+mm(close, dagger(last))
    near(projector(u), eye_d, "full unitary")
    a = t
    for _ in range(n+2):
        a = mm(u, a)
    delta = r-np.trace(mm(dagger(t), a)).real
    f = mm(u, v[-1])
    c = mm(dagger(l), f)
    g = mm(dagger(t), u, l)
    d0 = normsq(mm(dagger(t), f))
    near(2*delta, normsq(c-dagger(g))+2*d0, "one phase residual")
    left, sv, right = np.linalg.svd(c+dagger(g))
    polar = mm(left, right)
    ref = start+mm(l, polar, dagger(v[-1]))+mm(t, dagger(polar), dagger(l))
    near(projector(ref), eye_d, "nearest cyclic monodromy")
    near(normsq(u-ref), 4*r-2*np.sum(sv), "polar formula")
    bound(normsq(u-ref), 4*delta, "stable heat input")
    if cyclic:
        near(delta, 0, "cyclic")
    a, a0 = eye_d, eye_d
    for k in range(1, 2*n+6):
        a = mm(u, a)
        a0 = mm(ref, a0)
        near(np.trace(a0), d if k % (n+2) == 0 else 0, "roots with multiplicity")
        bound(abs(np.trace(a-a0)), 2*k*np.sqrt(d*max(0., delta)), "all moments")
    xs = []
    position = int(rng.integers(m))
    for s in range(m):
        if kind in (0, 4, 5) or (kind == 1 and s != position):
            x = np.zeros_like(u)
        else:
            rank = int(rng.integers(1, (n-1)*r+1))
            basis = mm(spare, rotation((n-1)*r, rng)[:, :rank])
            x = projector(basis)
        xs.append(x)
        near(mm(x, y), 0, "golden name")
    cuts = [(projector(h) if s < b else projector(l) if s < m-1 else 0)+x
            for s, x in enumerate(xs)]
    near(mm(cuts[0], projector(l), h), h*(1-q), "root tag")
    no = eye_d-cuts[b]

    # Change the closing command itself.  The rest of the cuts
    # remain in their own physical frames.  A non-unitary example
    # with exactly preserved first n turns is tested separately.
    if kind == 3:
        u = rotation(d, rng)
    if kind in (4, 5):
        turn = 2.e-6 if kind == 4 else .013
        col = rotation(d, rng)[:, :1]
        u = mm(eye_d+(np.exp(1j*turn)-1)*projector(col), u)
    replay_check(n, r, u, cuts, b, l, t, h, v, y, mu, kind == 0)
    if kind == 0:
        # One level is not reached by Y. The device accepts this
        # level at b, yet an independent test still separates every age.
        bad = cuts.copy()
        bad[b] = cuts[b]+projector(v[0])
        replay_check(n, r, u, bad, b, l, t, h, v, v[-1], mu, True)
        near(mm(bad[b], v[0]), v[0], "reopening without a false fresh report")
    ident = projector(nn)
    safe = no-projector(t)
    near(safe, ident-xs[b], "remove b=0 and the true t")
    near(projector(safe), safe, "artificial stop")

    def turn_map(rho, stop):
        for cut in cuts[b+1:]:
            rho = pinch(rho, cut)
        rho = mm(u, rho, dagger(u))
        for cut in cuts[:b]:
            rho = pinch(rho, cut)
        gap = np.trace(mm(eye_d-safe, rho)).real
        yes = np.trace(mm(cuts[b], rho)).real
        bound(mu*gap, yes, "one pre-b tag, both branches")
        return mm(stop, rho, stop), gap

    def operator(rho):
        return turn_map(rho, safe)[0]

    def dual(effect):
        a = mm(safe, effect, safe)
        for cut in reversed(cuts[:b]):
            a = pinch(a, cut)
        a = mm(dagger(u), a, u)
        for cut in reversed(cuts[b+1:]):
            a = pinch(a, cut)
        return mm(ident, a, ident)

    # Physical data are read only at b.  After a b=1 there is no f.
    actual = projector(t)
    arrivals = 0.
    for _ in range(n):
        actual, value = turn_map(actual, no)
        arrivals += value
    leak = r-np.trace(actual).real
    eta = leak/r
    bound(mu*arrivals, leak, "all arrivals")
    after, _ = turn_map(actual, no)
    when = (np.trace(actual-after).real)/r
    if kind == 0:
        near(leak, 0, "n quiet replies")
        bound(mu, when, "first possible opening, lower")
        bound(when, 1-mu, "first possible opening, upper")
    if kind in (1, 2):
        check(leak > 1e-12, "no spurious extra cut")
    first = operator(projector(t))
    bound(0., low(ident-first-operator(ident)), "both inputs fit")
    rho = [first]
    for _ in range(n):
        rho.append(operator(rho[-1]))
    loss = max(0., r-np.trace(rho[-2]).real)
    bound(loss, 4*arrivals, "sequential projection bound")
    bound(loss*mu, 4*r*eta, "actual first opening controls artificial loss")
    rem = ident-sum(rho[:-1])
    bound(0., low(rem), "capacity")
    bound(np.trace(rem).real, n*loss, "full coverage")
    bound(np.trace(xs[b]).real, n*loss, "no spare at b")
    bound(np.trace(rho[-1]).real, n*loss, "overflow")
    e = ident-dual(ident)
    bound(0., low(e), "dual exit")
    bound(np.trace(e).real, r+n*loss, "dual trace")
    near(np.trace(mm(rho[-2], e)), np.trace(rho[-2]-rho[-1]), "last exit")
    end_loss = max(0., r-normsq(rho[-2]))
    bound(end_loss, (3*n+2)*loss, "purity from exits")
    phi = []
    a = t
    for j, qj in enumerate(rho[:-1], 1):
        a = mm(u, a)
        phi.append(a)
        bound(normsq(projector(a)-qj), j*m*end_loss, "bare column vs measured")
    wdef = np.sqrt(normsq(projector(np.hstack(phi))-ident))
    tau = np.sqrt(n*m*end_loss)
    bound(wdef, n*(tau+loss), "approximate basis")
    coverage = min(low(projector(mm(dagger(a), y))) for a in phi)
    # The polar frame is only used to exhibit a nearby ideal motion.
    left, _, right = np.linalg.svd(mm(dagger(nn), np.hstack(phi)))
    frame = mm(nn, left, right)
    gap = np.sqrt(normsq(frame-np.hstack(phi)))
    bound(gap**2, wdef**2+n*tau**2, "rounding the orbit in N")
    early = np.hstack([t, frame[:, :-r]])
    rest = np.hstack([l, frame[:, -r:]])
    left, _, right = np.linalg.svd(mm(dagger(w), u, rest))
    ideal = mm(frame, dagger(early))+mm(w, left, right, dagger(rest))
    near(projector(ideal), eye_d, "unitary completed after rounding")
    bound(normsq(ideal-u), 12*gap**2, "nearby exact shift")
    for s, x in enumerate(xs):
        angle = 0.
        for j, a in enumerate(phi, 1):
            pr = projector(a)
            if j < n or s < b:
                cut = cuts[s]
                bound(normsq(mm(cut, pr)-mm(pr, cut)), n*m*end_loss,
                      "all measured passages")
            angle += normsq(mm(x, pr, y))
        rank = np.trace(x).real
        bound(coverage*(1-wdef)*rank, angle, "raw coverage and rank")
        bound(angle, (n-1)*tau**2+((n-1)*tau+wdef)**2, "last late site")
        if kind < 3:
            bound(kappa*rank, 4*r*(3*n+2)*(n-1)*(n+2)*m*eta/mu, "known shift")
    if kind != 0:
        return
    # Pull back the first b=0 effects from the actuated device.
    # Start just after a genuine f, not a backwards f measurement at b.
    beta_f = rng.uniform(.21, .72, r)
    fx = [l*np.sqrt(1-beta_f)-y*np.sqrt(beta_f),
          l*np.sqrt(beta_f)+y*np.sqrt(1-beta_f)]
    effect = cuts[b]
    for cut in reversed(cuts[:b]):
        effect = pinch(effect, cut)
    effect = mm(dagger(u), effect, u)
    for k in range(1, n+1):
        if k > 1:
            j = n-k
            s = mm(dagger(yj[j]), yj[j])
            target = None
            for batch, prob in zip(fx, [beta_f, 1-beta_f]):
                f_norm = batch/np.sqrt(prob)
                estimate = mm(dagger(f_norm), effect, f_norm)
                bound(0., low(estimate-mu*s), "f lower")
                bound(0., low((1-mu)*s-estimate), "f upper")
                if target is None:
                    target = estimate
                else:
                    near(estimate, target, "both genuine f answers")
        for s in reversed(range(m)):
            effect = mm(no, effect, no) if s == b else pinch(effect, cuts[s])
        effect = mm(dagger(u), effect, u)


def numeric():
    rng = np.random.default_rng(180329)
    count = 0
    for n, r, m, cyclic, kind in choices((2, 3, 4, 6), (1, 2, 4), (5, 8),
                                          (False, True), range(6)):
        trial(rng, n, r, m, cyclic, kind)
        count += 1
    print("complex interval tests", count)
    p_lo = F(618, 1000)
    n, r, m = 6, 8, 11
    kappa = p_lo**(1+2*(n-2).bit_length())
    threshold = kappa*p_lo**2/(4*r*(3*n+2)*(n-1)*(n+2)*m)
    fresh = kappa/(8*r*n*(1+1/p_lo**2)*(3*n+2)*(n-1)*(n+2)*m)
    check(threshold > F(466, 10**10) and fresh > F(28, 10**10), "exclusion thresholds")
    print("six repeats: early b threshold", float(threshold), "freshness", float(fresh))


if __name__ == "__main__":
    exact()
    numeric()
