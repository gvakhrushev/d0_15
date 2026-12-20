"""Five paid steps, one word of public outcomes. Exact Q[a], a^4+a^2=1.
The last function only is numerical (complex, noncommuting hidden cuts).
"""

from fractions import Fraction as F
from itertools import product as choices

from check_tag_selection import (
    A, H, I, P, Z, add, adjoint, apply, check, combine, hs2, inner, mul, product,
    scale, tag, trace,
)
from check_tag_journal import apply as evolve
from check_tag_journal import bracket, density_step, merge, neg, total
from check_two_deadlines import rotate


N = 4
E = [{i: I} for i in range(N)]
P2 = mul(P, P)
DARK = [{} for _ in E]


def plus(*matrices):
    return [combine(*((I, x[i]) for x in matrices)) for i in range(N)]


def minus(x, y):
    return [combine((I, a), (neg(I), b)) for a, b in zip(x, y)]


def project(*cols):
    return [combine(*((x.get(i, Z), x) for x in cols)) for i in range(N)]


def frame(*steps):
    q = E
    for u in steps:
        q = product(u, q)
    return q


def clock():
    low = rotate([(0, 1), (3, 2)])[:N]
    high = rotate([(0, 2), (1, 3)])[:N]
    bit = rotate([(0, 1), (2, 3)])[:N]
    last = [E[i] for i in [2, 3, 1, 0]]
    # G and G^-1 on low pair; twice G^-1 on high pair.
    return [low, adjoint(bit), rotate([(0, 1)])[:N],
            product(high, bit), product(last, adjoint(high))]


def payment(steps):
    inc = [0, 1, 0, 1]
    nodes = {i: set() for i in range(N*len(steps))}
    work = []
    powers = [I]
    for _ in range(4):
        powers.append(mul(A, powers[-1]))
    for s, u in enumerate(steps):
        check(product(adjoint(u), u) == E, "unitary command")
        out = [None]*N
        count = 0
        for i, col in enumerate(u):
            for j, a in col.items():
                length, = [k for k, b in enumerate(powers) if a in (b, neg(b))]
                z = inc[i] ^ (length % 2)
                check(out[j] in (None, z), "consistent boundary on every path")
                out[j] = z
                bill = length+4+inc[i]+z
                check(bill % 2 == 0 and bill > 0, "positive integral gross cost")
                check(2*(bill//2)-(4+inc[i]+z) == length, "paid exponent")
                count += 1
                v, w = s*N+i, ((s+1) % len(steps))*N+j
                nodes[v].add(w)
                nodes[w].add(v)
        work.append(count)
        inc = out
    check(inc == [0, 1, 0, 1] and work == [8, 8, 6, 16, 8], "closed positive price")
    front, color, odd = [0], {0: 0}, False
    while front:
        u = front.pop()
        for v in nodes[u]:
            if v not in color:
                color[v] = 1-color[u]
                front.append(v)
            elif color[v] == color[u]:
                odd = True
    check(odd and len(color) == 20, "rigidity also of the boundary degrees")
    print("arrows", work, "total", sum(work), "heat dimension", 425*20*4)


def setup(steps):
    j = [frame(*steps[:s]) for s in range(len(steps)+1)]
    m = j[-1]
    l, t, y, z = adjoint(j[3])
    h, k = E[:2]
    check(l == {0: A, 1: neg(P)} and t == {0: P, 1: A}, "b at position 3")
    v, w = apply(m, t), apply(m, l)
    check(v == combine((P, y), (A, z)) == {2: neg(P), 3: A}, "returning direction")
    check(w == combine((A, y), (neg(P), z)) == {2: A, 3: P}, "continued direction")
    check(apply(m, v) == h and apply(m, w) == k and apply(m, y) == t,
          "all monodromy equations")
    f0, f1 = combine((A, l), (neg(P), y)), combine((P, l), (A, y))
    check([apply(j[4], f) for f in (f0, f1)] == [{0: A, 1: P}, {2: A, 3: P}],
          "actual bit in the last occupied site")
    check(frame(*([m]*4)) == E and [trace(frame(*([m]*i))) for i in range(4)]
          == [scale(4, I), Z, Z, Z], "constant heat spectrum")
    live = [h, h, h, l]
    old = [project(apply(j[i], x)) for i, x in enumerate(live)]+[DARK]
    # Physical sign of b and the high bit f, pulled back to the initial frame.
    signs = []
    others = [combine((A, t), (neg(P), z)), combine((P, t), (A, z))]
    for f, bit in zip(others, [0, 1]):
        check(all(i//2 == bit for i in apply(j[4], f)), "f control on the second arm")
    for bits in choices((0, 1), repeat=3):
        reject = [x for flag, x in zip(bits, [t, f0, f1]) if flag]
        if bits[0]:
            reject.append(z)
        proj = project(*reject)
        signs.append(minus(E, plus(proj, proj)))
    return j, live, old, (h, k, l, t, y, z, v, w, f0, f1), signs


def ext(j, old, additions):
    p = list(old)
    for s, x in additions:
        p[s] = plus(p[s], project(apply(j[s], x)))
    return p


def charge(steps, j, old, live, signs, p):
    # Split the actual compression into the old part and the extras.
    failures, v, epsilon = [], [], []
    for s, (u, a, r) in enumerate(zip(steps, p, old)):
        b = product(adjoint(u), product(p[(s+1) % 5], u))
        check(product(a, a) == a == adjoint(a) and product(a, r) == r, "true cut")
        x = minus(a, r)
        err = hs2(minus(product(x, b), product(b, x)))
        epsilon.append(err)
        q = product(a, product(minus(E, b), a))
        work = product(r, product(q, r))
        check(work == [combine(({2: P2, 3: I}.get(s, Z), col)) for col in r],
              "working leakage")
        d = minus(q, work)
        check(product(work, d) == DARK, "no price cross term")
        v.append(trace(d))
        if err == Z:
            check(product(d, d) == d, "integer leakage")
        if s < 4:
            for i, phase in enumerate(signs):
                phi = product(j[s], product(phase, adjoint(j[s])))
                mass, amp = tag(apply(j[s], live[s]), phi, a)
                check(amp != Z, "nonempty double success")
                if s == 3 and i == 4:
                    check(apply(phase, live[s]) == live[s] and amp == I, "unit b tag at 3")
                if mass != Z:
                    failures.append((s, i))
    return v, [i for i, w in enumerate(epsilon) if w != Z], failures


def receipt(steps, p, start=None, second_f=True):
    # Keep distinct subnormalised states for the two public b's.
    # Every private answer is included in both cycles.
    ops = [density_step(u) for u in steps]
    yes = [density_step(q) for q in p]
    no = [density_step(minus(E, q)) for q in p]
    states = {(): {(0, 0): I} if start is None else start}
    for tick in range(10):
        site = (tick+1) % 5
        new = {}
        for history, rho in states.items():
            inp = evolve(ops[tick % 5], rho)
            if site == 4 and history[-1] == 0 and (tick < 5 or second_f):
                inp = {(i, j): a for (i, j), a in inp.items() if i//2 == j//2}
            a, b = evolve(yes[site], inp), evolve(no[site], inp)
            if site == 3 or tick == 9:
                new[history+(0,)] = a
                new[history+(1,)] = b
            else:
                new[history] = merge(a, b)
        states = new
        check(add(*(total(x) for x in states.values())) == I, "retain all outcomes")
    # H is the positive reading, hence final index zero.
    return {k: total(x) for k, x in states.items()}


def normalization(steps, j, old, col):
    h, k, l, t, y, z, v, w, f0, f1 = col
    # Supports already forced by the physical recorded b and f.
    # The last P,Q pair is summed linearly before the terminal H read.
    start = [h]
    for n in range(3):
        start = [apply(steps[n], x) for x in start]
        check(start == [j[n+1][0]], "coherent path in the reached span")
    check(start == [{0: A, 1: P}], "root before real b")
    first = [apply(a, start[0]) for a in (old[3], minus(E, old[3]))]
    check(first == [{0: A}, {1: P}], "both input axes")
    after = [apply(steps[3], x) for x in first]
    sides = [{i: a for i, a in after[0].items() if i//2 == b} for b in (0, 1)]
    check([inner(x, x) for x in sides+[after[1]]] == [P2, H, P2],
          "all three old weights")
    check(set(after[0]) == set(range(4)), "common diagonal degree at place 4")
    before_root = [apply(steps[4], x) for x in sides+[after[1]]]
    check(before_root == [combine((P, apply(j[5], f0))), combine((mul(A, P), apply(j[5], f1))),
                          combine((P, v))], "three returning columns")
    reached = [apply(a, y) for y in before_root for a in (old[0], minus(E, old[0]))]
    # Exact rank: all four independent columns can be retained after H.
    from check_archive_tick import rank_mod
    check(rank_mod(reached) == 4, "the whole width after just one turn")
    print("three old masses", [P2, H, P2], "span on first return", 4)


def exact():
    steps = clock()
    payment(steps)
    j, live, old, col, signs = setup(steps)
    h, k, l, t, y, z, v, w, f0, f1 = col
    normalization(steps, j, old, col)
    weight = mul(P, add(P2, mul(P2, P2)))
    values = []
    for pattern in choices((0, 1), repeat=4):
        p = ext(j, old, [(s, z) for s in range(1, 5) if pattern[s-1]])
        price, err, bad = charge(steps, j, old, live, signs, p)
        check(not bad, "all eight real terminal signs at all live sites")
        check(err == ([4] if pattern[3] else []), "commutator test at each step")
        hidden = sum(a*(1-b) for a, b in zip(pattern, pattern[1:]))
        check(add(*price) == add(scale(hidden, I), scale(pattern[3], P2)),
              "all additional eigenvalues including the last")
        hist = receipt(steps, p)
        false = hist[(0, 1, 0)]
        miss = add(hist[(1, 0, 1)], hist[(1, 1, 1)])
        check(sum(1 for x in hist.values() if bracket(x)[0] > 0) > 0, "positive histories")
        expected = mul(weight, scale(2*int(any(pattern))-pattern[2], H))
        check(expected == false, "actual forbidden triple")
        factor = 2*int(any(pattern))-pattern[2]
        check(hist[(1, 1, 1)] == scale(factor, mul(P2, H)),
              "a request for t from two consecutive t answers")
        check(add(hist[(1, 1, 1)], false) == scale(factor, add(mul(P2, P2), mul(mul(P2, P2), mul(P2, P2)))),
              "full comparison copying the true answer only when b2 is one")
        no_f = receipt(steps, p, second_f=False)
        check(no_f[(0, 1, 0)] == false, "no f decision required on the second acceptance")
        check(add(*(x for k0, x in hist.items() if k0[0] == 1)) == P2, "all old t attempts")
        check(miss == mul(P2, add(scale(2*int(any(pattern)), H),
                                   scale(pattern[2]*2, mul(P2, H)))),
              "the unconditioned t reading with the real second f")
        if pattern in ((1, 1, 0, 0), (1, 0, 1, 0)):
            values.append((pattern, hidden, false))
    print("all 16 patterns, same total rank examples", values)
    # Remove a single assumption at a time: the public f sign before
    # the issue, or the final rejection of one of the old histories.
    for position, x, expected in ((1, v, True), (3, v, True), (4, t, False), (4, w, False)):
        p = ext(j, old, [(position, x)])
        price, err, bad = charge(steps, j, old, live, signs, p)
        check(not err and bool(bad) == expected and add(*price) == I,
              "one hidden exit survives if this premise is dropped")
        check(receipt(steps, p)[(0, 1, 0)] == Z, "false zero at weaker calibration")
    print("negative controls", 4, "including both types of completed name")
    first = combine((A, y), (P, z))
    back = combine((P, y), (neg(A), z))
    low_bit = minus(E, plus(project(t, z), project(t, z)))
    fbit = project(f1, combine((P, t), (A, z)))
    high_bit = minus(E, plus(fbit, fbit))
    check(product(low_bit, high_bit) == product(high_bit, low_bit),
          "the two individually addressable signs commute")
    check(apply(high_bit, h) == combine((H, h), (scale(-2, mul(A, P)), first)),
          "returning f without conditioning on b")
    smallest = I
    for mask in choices((0, 1), repeat=4):
        p = ext(j, old, [(s, back if s < 3 else z)
                         for s in range(1, 5) if mask[s-1]])
        _, _, bad = charge(steps, j, old, live, [low_bit, high_bit], p)
        check(not bad, "only the two real sign bits")
        rh = receipt(steps, p)
        observed = add(rh[(1, 1, 1)], rh[(0, 1, 0)])
        check((observed == Z) == (not any(mask)), "selection on the second b response")
        if any(mask):
            if bracket(add(smallest, neg(observed)))[0] > 0:
                smallest = observed
            p9 = mul(mul(H, H), H)
            floor = mul(p9, add(P2, weight))
            check(bracket(add(observed, neg(floor)))[0] > 0, "two signs estimate")
    print("two marginal signs, minimum nonzero scalar error", float(bracket(smallest)[0]))
    p0, p1 = F(61803398, 10**8), F(61803399, 10**8)
    check(p0+p0**2 < 1 < p1+p1**2, "strict rational bracket")
    for name, count, risk, gap in (
            ("both", 71, 20, lambda u: (u**4+u**8)/4),
            ("both", 108, 100, lambda u: (u**4+u**8)/4),
            ("any decoder", 81, 20, lambda u: u**4/4),
            ("t", 132, 20, lambda u: u**5/4),
            ("two signs", 1285, 20, lambda u: (u+u**5)*u**9/4)):
        check(risk*(1-gap(p0))**count < 1 < risk*(1-gap(p1))**(count-1),
              "finite zero-count error under fixed preparation")
        print(name, "uniform four-spin gap above", float(gap(p0)), "attempts", count)


def complex_tests():
    """New calculation from full unnormalised matrices in the transported frame."""
    import numpy as np
    from check_unread_cut import mm, near, pinch, projector, rotation

    rng = np.random.default_rng(318177)
    count = 0

    def star(m):
        return m.conj().T

    def trace_over(rho):
        val = np.trace(rho)/r
        check(abs(val.imag) < 1.e-10, "real probability")
        return val.real

    for r in (1, 2, 4, 7):
        eye = np.eye(4*r, dtype=complex)
        H0, K0, Y, Z0 = np.hsplit(eye, 4)
        root = projector(H0)
        for n in (2, 4, 9):
            for trial in range(16):
                q = rng.uniform(.11, .89, size=r)
                f = rng.uniform(.12, .88, size=r)
                ell = H0*np.sqrt(1-q)-K0*np.sqrt(q)
                term = H0*np.sqrt(q)+K0*np.sqrt(1-q)
                f0 = ell*np.sqrt(1-f)-Y*np.sqrt(f)
                f1 = ell*np.sqrt(f)+Y*np.sqrt(1-f)
                c = rng.uniform(.25, .86)
                d = (1-c*c)**.5
                v, w = c*Y+d*Z0, d*Y-c*Z0
                m = mm(np.column_stack((v, w, H0, K0)), star(np.column_stack((term, ell, v, w))))
                near(mm(m, star(m)), eye, "unitary two-stage return")
                near(mm(m, m, m, m), eye, "fourth power")
                for it in (1, 2, 3):
                    check(abs(np.trace(mm(*([m]*it)))) < 1.e-9,
                          "variable angle and constant heat")
                uniform = trial % 2 == 0
                losses, extra, kk, angles = [], [], [], []
                for j in range(n):
                    rank = (0 if trial in (0, 1) else int(j == n-2) if trial == 2
                            else int(rng.integers(0, r+1)))
                    nk = rotation(r, rng)[:, :rank]
                    fproj = projector(nk)
                    kk.append(rank)
                    losses.append(fproj)
                    if uniform or j >= n-2:
                        aux = Z0
                        angles.append((c*d)**2)
                    else:
                        # At early sites the extra axis can point in an unrelated
                        # two-dimensional direction, including a nonreal phase.
                        vec = rotation(2, rng)[:, 0]
                        aux = Y*vec[0]+Z0*vec[1]
                        angles.append(abs((c*vec[0]+d*vec[1])*(d*vec[0]-c*vec[1]))**2)
                    extra.append(mm(aux, fproj, star(aux)))
                charges = [root+e for e in extra[:-2]]+[projector(ell)+extra[-2], extra[-1]]
                def run(source):
                    x = pinch(mm(m, source, star(m)), root)
                    for j, pp in enumerate(charges):
                        if j == n-2:
                            x = mm(eye-pp, x, eye-pp)
                        else:
                            x = pinch(x, pp)
                    return mm(m, x, star(m))

                from_t = run(projector(term))
                from_l = run(projector(ell))
                mt = trace_over(mm(eye-root, from_t))
                ml = trace_over(mm(root, from_l))
                direct = trace_over(mm(root, run(projector(f0)+projector(f1))))
                check(abs(direct-ml) < 1.e-10, "both real f histories")
                source = projector(term*np.sqrt(q))
                goal = projector(f0*np.sqrt((1-q)*(1-f)))+projector(f1*np.sqrt((1-q)*f))
                rho0, rho1 = run(goal), run(source)
                false = trace_over(mm(root, rho0))
                miss = trace_over(mm(eye-root, rho1))
                check(miss+1.e-10 >= min(q)*mt, "all real t weights")
                check(false+1.e-10 >= min((1-q)*(f*f+(1-f)**2))*ml, "physical f weights")
                # Optimum over every two-outcome effect on the entire data
                # register, even before a final sharp root read erases information.
                lam = np.linalg.eigvalsh(rho0-rho1)
                best = trace_over(rho1)+sum(min(0., t) for t in lam)/r
                prior0 = min((1-q)*np.minimum(f, 1-f))
                prior1 = min(q)
                check(-1.e-10 <= best <= false+miss+1.e-10, "any decoder including the root")
                if kk[-2]:
                    angle = angles[-2]*kk[-2]
                else:
                    angle = 2*max(a*k for a, k in zip(angles, kk))
                check(best+1.e-10 >= angle*min(prior0, prior1)/(2*4**(n-1)*r),
                      "angle bound for the best effect")
                if uniform:
                    cprod = np.eye(r, dtype=complex)
                    for uu in losses:
                        cprod = mm(np.eye(r)-uu, cprod)
                    cost = (c*d)**2*(2-kk[-2]/r-2*np.trace(cprod).real/r)
                    check(abs(mt-cost)+abs(ml-cost) < 1.e-10, "common direction identity")
                    check(cost+1.e-10 >= (c*d)**2*max(kk)/r, "rank bound without commutation")
                    floor = min(prior0*d*d, prior1*c*c)
                    check(best+1.e-10 >= floor*max(kk)/r, "full-rank overlap for any decoder")
                    _, sv, vals = np.linalg.svd(cprod)
                    ker = vals[sv < 1.e-9].conj().T
                    check(ker.shape[1] >= max(kk), "common lost span")
                    if ker.shape[1]:
                        common = projector(mm(m, Y, ker))
                        near(mm(from_t, common), c*c*common, "common density in t")
                        near(mm(from_l, common), d*d*common, "common density in l")
                        for state in (rho0, rho1):
                            check(min(np.linalg.eigvalsh(state-floor*common)) > -1.e-10,
                                  "both true subnormalised ensembles dominate the same block")
                if kk[-2] > 0:
                    bound = angles[-2]*kk[-2]/(2**(n-1)*r)
                else:
                    bound = max(a*k for a, k in zip(angles, kk))/(2**(n-2)*r)
                check(min(mt, ml)+1.e-10 >= bound, "selective response bound")
                check((miss+false < 1.e-10) == (best < 1.e-10) == (not any(kk)),
                      "a full mixture sees every nonzero rank")
                count += 1
    print("multi-name complex cuts", count, "including arbitrary ranks, q, f and tilted signs")


if __name__ == "__main__":
    exact()
    complex_tests()
