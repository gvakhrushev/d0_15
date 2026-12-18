"""Gold-only synthesis after a real f report, on the original wires.

The words on three wires use Z[a], a^4+a^2=1. The general length
and tolerance estimates use rational enclosures. Random tests on
complex matrices are separate from both exact calculations.
"""
from fractions import Fraction as F
from math import gcd, isqrt, sqrt

import numpy as np

from check_tag_selection import (
    A, I, P, Z, add, adjoint, apply, check, combine, inner, mul, product, scale, trace,
)
from check_tag_journal import bracket, neg
from check_repeated_answer import (
    bound, eye, gram, low, minus, normsq, pairs, positive, proj, total_op, zero,
)
from check_unread_cut import dagger as adj, mm, near, rotation, pinch, projector as pr


def weight(x):
    return bin(x).count("1")


# Wire masks, low to high. Duplicates of X are intentional, charged.
B, U, C = 1, 2, 4


def x(t):
    return ("x", t, 0)


def g(t):
    return ("g", t, 0)


def cx(ctrl, target):
    return ("cx", target, ctrl)


def wires(d, letter):
    how, t, ctrl = letter
    check(0 < t < d and weight(t) == 1, "single target")
    if how == "g":
        return pairs(d, [(j, j ^ t) for j in range(d) if not j & t])
    check(how == "x" or (how == "cx" and ctrl != t and weight(ctrl) == 1 and ctrl < d),
          "single control")
    return [{i ^ t if not ctrl or ctrl & i else i: I} for i in range(d)]


def pay(d, ls, color):
    u = eye(d)
    start = color
    gross = edges = ng = 0
    for letter in ls:
        mat = wires(d, letter)
        ng += int(letter[0] == "g")
        target = [None]*d
        for i, col in enumerate(mat):
            for j, w in col.items():
                k, = [v for v, z in enumerate((I, A, P)) if w in (z, neg(z))]
                nxt = (color[i]+k) % 2
                check(target[j] in (None, nxt), "coherent endpoint information")
                target[j] = nxt
                twice = 4+color[i]+nxt+k
                check(twice % 2 == 0 and twice > 0, "integer positive work")
                gross += twice//2
                edges += 1
        check(sum(target) == d//2, "balanced")
        color = target
        u = product(mat, u)
    check(start == color, "full parity return")
    check(edges == d*(ng+len(ls)) and 2*gross == d*(8*ng+5*len(ls)), "whole inventory")
    return u, (len(ls), ng, edges, gross)


def config(k):
    check(k in (1, 3), "two histories")
    return [g(B)]*3+[x(B)]*2 if k == 3 else [g(B)]*2+[x(B), g(B), x(B)]


def short(k):
    # Order is the order of execution, not right-to-left composition.
    prep = config(k)
    end = [g(U)]
    back = [x(U), g(U), x(U)]
    d = [x(U), g(B), cx(U, B), g(B), cx(U, B), x(U)]
    s = [cx(B, U), cx(C, U), cx(B, C), cx(C, B), cx(B, C), x(C)]
    turn = [x(B)]+d+[x(B)]+s+d
    return prep+end+back+turn+[x(B)]+prep+[x(B)], len(prep), len(prep+end)


def exact(k):
    ls, b, f = short(k)
    d = 8
    colors = [weight(i & (B | U)) % 2 for i in range(d)]
    _, work = pay(d, ls, colors)
    word = [wires(d, a) for a in ls]
    m = len(word)
    check(work == (36, 12, 384, 1104), "36 charged places")
    M = total_op(word[b:]+word[:b], d)
    basic = eye(d)

    def at(i, flag, extra=0):
        return basic[C*i+B*(i ^ flag)+U*extra]

    def goto(s):
        return (total_op(word[b:s], d) if s >= b
                else adjoint(total_op(word[s:b], d)))
    h = [apply(adjoint(goto(0)), basic[C*i]) for i in range(2)]
    live, done, y = [], [], []
    for i in range(2):
        lsign = -1 if i == 0 and k == 3 else 1
        tsign = -1 if i == 1 and k == 3 else 1
        live.append(combine((scale(lsign, I), at(i, 0))))
        done.append(combine((scale(tsign, I), at(i, 1))))
        y.append(combine((scale(lsign, I), at(i, 0, 1))))
    q = [gram(inner(t0, h0)) for t0, h0 in zip(done, h)]
    check(add(*q) == I, "both prefixes")
    check(all(positive(inner(a, u)) for a, u in zip(live+done, h+h)), "issued orientations")
    f0 = [combine((A, l), (neg(P), j)) for l, j in zip(live, y)]
    f1 = [combine((P, l), (A, j)) for l, j in zip(live, y)]
    for i, (a0, a1) in enumerate(zip(f0, f1)):
        check(set(apply(goto(f), a0)) == {i*C+i*B}, "f=0")
        check(set(apply(goto(f), a1)) == {i*C+i*B+U}, "f=1")
    active = []
    for s in range(m):
        block = h if s < b else live if s < f else ()
        active.append(proj(d, *(apply(goto(s), z) for z in block)))
    for s, u in enumerate(word):
        p = active[s]
        check(product(p, p) == p and adjoint(p) == p, "actual working cut")
        nxt = product(adjoint(u), product(active[(s+1) % m], u))
        loss = product(p, product(minus(eye(d), nxt), p))
        if s == b-1:
            for i in range(2):
                z = apply(goto(s), h[i])
                check(apply(loss, z) == combine((q[i], z)), "full b eigenvalue")
        else:
            check(loss == (p if s == f-1 else zero(d)), "no third exit")
        if s >= f:
            for z in done+f0+f1:
                check(not apply(p, apply(goto(s), z)), "no false reopening after f")
        else:
            for i, z in enumerate(h if s < b else live):
                for a in [done[i], f1[i]]:
                    marked = combine((I, z), (scale(-2, inner(a, z)), a))
                    e = apply(p, apply(goto(s), marked))
                    check(e and e == combine((inner(z, marked), apply(goto(s), z))), "old tag")
    turn = eye(d)
    used = zero(d)
    coverage = []
    for j in range(1, 5):
        turn = product(M, turn)
        check(trace(turn) == (Z if j < 4 else scale(8, I)), "whole spectrum")
        if j <= 2:
            v = [apply(turn, t) for t in done]
            group = proj(d, *v)
            for t in live+done:
                check(not apply(group, t), "fresh versus old")
            image = [apply(group, a) for a in y]
            check(not any(inner(image[i], image[1-i]) != Z for i in range(2)),
                  "no cross terms")
            c = inner(image[0], image[0])
            check(positive(c) and c == inner(image[1], image[1]), "all f directions")
            coverage.append(c)
            for s in range(m):
                pos = product(adjoint(goto(s)), product(active[s], goto(s)))
                check(product(pos, group) == zero(d), "both ageing groups undisturbed")
            used = [combine((I, u), (I, a)) for u, a in zip(used, group)]
    check(turn == eye(d) and used == minus(eye(d), proj(d, *live, *done)), "age capacity")
    check(coverage[0] == gram(mul(P, mul(P, P))) and add(*coverage) == I, "coverage p^6")
    print("exact k", k, "q0", float(bracket(q[0])[0]), "clock", work)
    return M, q[0]


# A fixed coarse rotation net, independent of the width.
Q = 1048
NUM = 889
DEN = 2096


def pulse(t, how):
    return {1: [g(t), g(t), x(t), x(t)], 0: [g(t), x(t), g(t), x(t)],
            -1: [x(t), g(t), g(t), x(t)]}[how]


def local_template():
    for a, b in [(B, U), (U, B)]:
        for k in (0, 1, -1):
            p = pulse(a, k)
            op, work = pay(4, p+[cx(b, a)]+p+[cx(b, a)], [0, 1, 1, 0])
            check(work == (10, 4, 56, 164), "all three orders")
            pair = pairs(4, [(0, a)])
            verify = total_op(([pair if k > 0 else adjoint(pair)]*4 if k else []), 4)
            check(op == verify, "one slot of the local plane")
    for bits in range(3, 8):
        count = 1 << (bits-2)
        for i in range(count):
            check(sum((-1)**weight(i & j) for j in range(count)) ==
                  (0 if i else count), "all external column phases")


def atan_interval(lo, hi, n=70):
    def partial(x, k):
        return sum((-1)**j*x**(2*j+1)/(2*j+1) for j in range(k))
    check(0 < lo <= hi < 1 and n % 2 == 0, "alternating arctangent")
    return partial(lo, n), partial(hi, n+1)


def rate_certificate():
    unit = 1 << 68
    s = isqrt(5*unit*unit)
    p = (s-unit)//2
    a = isqrt(p*unit)
    check(0 < a and 2*a+1 >= unit, "golden angle enclosure")
    lo, hi = atan_interval(F(p, unit+a+2), F(p+1, unit+a))
    t0, t1 = atan_interval(F(1, 5), F(1, 5))
    u0, u1 = atan_interval(F(1, 239), F(1, 239))
    pi0, pi1 = 16*t0-4*u1, 16*t1-4*u0
    # theta=2 atan(p/(1+a)), hence 2 theta/pi is enclosed.
    z, err = F(NUM, DEN), F(26, 10**9)
    check(z-err < 4*lo/pi1 < 4*hi/pi0 < z+err and gcd(NUM, DEN) == 1,
          "certified coarse net")
    check(6*pi1*(F(1, 2*DEN)+Q*err) < F(1, 144), "three elementary angles")
    print("base net", NUM, DEN, "slots per plane", Q)


def gray_flips(bits):
    d = 1 << bits
    return (2*bits-1)*d*d//4-d//2

def budget(bits, depth, prefix, count_only=False):
    d, masks = 1 << bits, 1 << (bits-2)
    planes = d*(d-1)//2
    if count_only:
        outside = gray_flips(bits)
    else:
        gray = [i ^ (i >> 1) for i in range(d)]
        outside = 2*sum(weight(gray[j] & gray[j-1])
                        for i in range(d-1) for j in range(d-1, i, -1))
    triples = planes*masks*5**depth
    gold = triples*3*4*Q
    flips = gold+outside
    copies = triples*3*2+planes*masks*(bits-2)
    length = prefix+gold+flips+copies
    return length, gold, flips, copies


def upper_root(q):
    scale0 = 1 << 100
    return F(1+isqrt((q.numerator*scale0**2)//q.denominator), scale0)


def margins(n, r, mu, beta, rho, c_measurement=False):
    # rho bounds one turn. Use only bounds on the actual end measurements.
    e = (n*rho)**2
    for fresh in (False, True):
        ell = 8*r*n*(1+1/mu)*e if fresh else 4*r*e/mu
        loss = (3*n+2)*ell
        E = 2*n*ell+2*upper_root(n*loss)
        if fresh:
            r0 = upper_root(2*r*e/mu+n*(upper_root(2*r*e)+upper_root(ell))**2+n*ell)
            kappa = F(1, n)-(4*n*rho+E+2*r0)/beta
        else:
            scale0 = 2*n*rho/beta
            head = (mu*mu/(2*(n-1))-scale0)/(1-mu)-E/beta
            tail = 1-n*ell-((1-mu)*mu/2+(n-1)*scale0)/mu-(n-1)*E/beta
            kappa = min(head, tail)
        if c_measurement:
            kappa -= upper_root(loss)
        gap = kappa*(1-n*ell)-2*(n-1)*loss-n*ell
        yield kappa, gap, ell


def rate_table():
    for bits in (3, 4, 8, 12, 20):
        n, r, mu, beta = 2**(bits-1)-2, 8, F(1, 8), F(3, 8)
        b = 2
        d = 1 << bits
        for depth in range(20):
            eps = F(1, 36*2**b)
            length, gold, flips, copies = budget(bits, depth, 0, count_only=True)
            rho = 3*(d*(d-1)//2)*(d//4)*eps
            seen = list(margins(n, r, mu, beta, rho, c_measurement=True))
            if (all(k > 0 and a > 0 and n*z < 1 for k, a, z in seen)
                    and n*n*rho < 1):
                print("width", bits, "depth", depth, "three words", 3*length,
                      "one turn ≤", float(rho), "min margin", float(min(a for _, a, _ in seen)))
                if bits == 3:
                    check(depth == 6 and 3*length == 66039750396, "uniform three-wire schedule")
                    check(gold+flips+copies == length, "all compiler slots")
                break
            b = (3*b)//2
            check(36*eps**3 <= F(1, 36*2**b)**2, "rounding the error upwards")
        else:
            raise AssertionError("missing uniform margin")
    for k in range(3, 8):
        check(budget(k, 3, 0, count_only=True) == budget(k, 3, 0),
              "closed count and Gray list")


def stable(n, r, m, mode, rng):
    """Test the length-independent estimate, with post-f cuts."""
    d = (n+2)*r
    b = 2
    f = 4
    ev = rotation(d, rng)
    l, t, Ncols = ev[:, :r], ev[:, r:2*r], ev[:, 2*r:]
    N = pr(Ncols)
    L, T = pr(l), pr(t)
    W = L+T
    one = np.eye(d)
    q = rng.uniform(.37, .63, r)
    mu = min(min(q), min(1-q))
    h = l*np.sqrt(1-q)+t*np.sqrt(q)
    H = pr(h)
    beta = rng.uniform(.25, .72, r)
    v = [ev[:, i*r:(i+1)*r] for i in range(2, n+2)]
    y = sum(v[:-1])*.5/sqrt(n-1)+v[-1]*sqrt(.75)
    anchor = np.eye(n, dtype=complex)[:, :1]
    c = np.array([.5/sqrt(n-1)]*(n-1)+[sqrt(.75)])[:, None]
    flip = (c-anchor)/np.linalg.norm(c-anchor)
    full = mm(Ncols, np.kron(np.eye(n)-2*pr(flip), np.eye(r)))
    near(full[:, :r], y, "reserved complementary basis")
    ghost = full[:, r:]
    start = mm(v[0], adj(t))+sum(mm(v[i+1], adj(v[i])) for i in range(n-1))
    u0 = start+mm(np.hstack((t, l)), rotation(2*r, rng), adj(np.hstack((l, v[-1]))))
    u = u0
    if mode == 1:
        z = rotation(d, rng)[:, :1]
        u = mm(one+np.expm1(1j*2.e-6)*pr(z), u)
    if mode == 2:
        u = rotation(d, rng)
    xs = []
    for s in range(m):
        if mode <= 2 or (mode == 3 and s != m-1):
            x0 = np.zeros_like(u)
        else:
            rank = int(rng.integers(1, (n-1)*r+1))
            x0 = pr(mm(ghost, rotation((n-1)*r, rng)[:, :rank]))
        xs.append(x0)
        near(mm(x0, y), 0, "exact calibration including archive")
    cuts = [x0+(H if s < b else L if s < f else 0) for s, x0 in enumerate(xs)]
    # D=pre(post(.)); f was issued after the holding cuts.
    def post(a):
        for s in range(b+1, m):
            a = pinch(a, cuts[s])
        return a
    def pre(a):
        a = mm(u, a, adj(u))
        for s in range(b+1):
            a = pinch(a, cuts[s])
        return a
    def pred(a):
        for s in reversed(range(b+1)):
            a = pinch(a, cuts[s])
        return mm(adj(u), a, u)
    def postd(a):
        for s in reversed(range(b+1, m)):
            a = pinch(a, cuts[s])
        return a
    def back(a):
        return postd(pred(a))
    def op(a):
        return np.max(abs(np.linalg.eigvalsh(a)))
    def tr(a):
        return np.trace(a).real
    ages = [T]
    rho = [T]
    for j in range(n):
        ages.append(pre(post(ages[-1])))
        rho.append(mm(N, pre(post(rho[-1])), N))
    gap = max(0., r-tr(rho[-1]))
    loss = (3*n+2)*gap
    slack = N-sum(rho[1:])
    bound(0., low(slack), "capacity")
    bound(tr(slack), n*gap, "slack")
    power = [r-normsq(z) for z in rho]
    bound(power[-1], loss, "purity deficit")
    for j in range(1, n+1):
        bound(normsq(back(rho[j])-rho[j-1]), power[j]-power[j-1], "adjoint recovery")
        bound(normsq(pred(rho[j])-post(rho[j-1])), power[j]-power[j-1], "partial recovery")
    tail = 2*n*gap+sqrt(n*loss)
    bound(sqrt(normsq(back(W)-L-rho[n])), tail, "old and new at b")
    bound(sqrt(normsq(pred(W)-L-post(rho[n]))), tail, "old and new at f")
    new, old = pinch(H, cuts[b]), sum(ages[1:])/n
    values, axes = np.linalg.eigh(new-old)
    test = pr(axes[:, values > 0])
    err = max(0., tr(mm(one-test, new)+mm(test, old))/(2*r))
    before = 8*n*r*(1+1/mu)*err
    bound(gap, before, "unknown receiver")
    receiver = sqrt(2*r*err/mu+n*(sqrt(2*r*err)+sqrt(before))**2+n*before)
    bound(sqrt(normsq(test-W)), receiver, "receiver stability")
    mix = l*np.sqrt(1-beta)-y*np.sqrt(beta)
    zf = np.diag(np.sqrt(beta))
    forecast = test
    continued = mm(cuts[b], test, cuts[b])
    prev = np.diag(1-beta)
    recovery = 2*n*gap+2*sqrt(n*loss)
    small = []
    for k in range(1, n+1):
        expected = mm(adj(y), rho[n+1-k], y)
        small.append(low(expected))
        got = mm(adj(mix), pred(forecast), mix)-prev
        bound(op(got-mm(zf, expected, zf)), recovery+2*receiver,
              "length-independent observed effect")
        prev = mm(adj(mix), pred(continued), mix)
        forecast, continued = back(forecast), back(continued)
    cover = max(0., min(small))
    actual = [rho[j] for j in range(1, n+1)]
    late = []
    for s in range(b+1, m):
        actual = [pinch(a, cuts[s]) for a in actual]
        late.append((s, actual))
    prior = [mm(N, u, post(rho[j]), adj(u), N) for j in range(n)]
    early = []
    for s in range(b+1):
        prior = [pinch(a, cuts[s]) for a in prior]
        early.append((s, prior))
    for s, group in early+late:
        slot = xs[s]
        vari = 0.
        bound(0., low(N-sum(group)), "all slots fit")
        bound(tr(N-sum(group)), n*gap, "all slots fill")
        for j, state in enumerate(group, 1):
            near(mm(slot, state), mm(state, slot), "actual pinching")
            near(mm(adj(y), state, y), mm(adj(y), rho[j], y), "same old direction")
            local = tr(state)-normsq(state)
            bound(cover*tr(mm(slot, state)), local, "rank via compression")
            vari += local
        bound(vari, 2*(n-1)*loss+n*gap, "last block")
        bound(cover*(tr(slot)-n*gap), 2*(n-1)*loss+n*gap, "all-site rank test")
    # First b=0 without the second receiver.
    if normsq(xs[b]) > 1e-6:
        return False
    no = one-L
    current = L
    for k in range(1, n+1):
        observed = mm(adj(mix), pred(current), mix)
        if k >= 2:
            ref = mm(zf, adj(y), rho[n+1-k], y, zf)
            bound(-mu*recovery, low(observed-mu*ref), "first opening lower")
            bound(-(1-mu)*recovery, low((1-mu)*ref-observed), "first opening upper")
        current = mm(no, back(current), no)
    return True


def stable_suite():
    rng = np.random.default_rng(181205)
    count = count_b = 0
    for n in (2, 3, 6):
        for r in (1, 2, 4):
            for m in (6, 15, 42):
                for mode in range(5):
                    count_b += stable(n, r, m, mode, rng)
                    count += 1
    print("complex trial count", count, "including b-only estimates", count_b)


def run(t, n, v):
    check(abs(v) <= n and (n-v) % 2 == 0, "signed exponent in a fixed slot")
    return [g(t)]*((n+v)//2)+[x(t)]+[g(t)]*((n-v)//2)+[x(t)]


def entangled(h):
    # Two choices of the actual prefix. b is conditional on the f wire.
    # The round trip only uses X, G, CX. There is no free matrix at the end.
    i, j = {4: (1, -9), 8: (-3, 1)}[h]
    t, u = (i+j)//2, (i-j)//2
    stop = abs(t)
    def turn(v):
        return run(U, stop, v*t)+[cx(B, U)]+run(U, 9-stop, v*u)+[cx(B, U)]
    first = run(U, 8, h)+[g(B)]*6+[cx(U, B)]+[g(B)]*2+[cx(U, B)]
    back = [x(B), cx(U, B)]+[g(B)]*2+[cx(U, B)]+[g(B)]*6+[x(B)]
    # Use the two extra X's needed to reverse the b rotations in both words.
    first += [x(B)]*2
    back += run(U, 8, -h)
    f = [cx(B, U)]
    s = [cx(B, U), cx(C, U), cx(B, C), cx(C, B), cx(B, C), x(C)]
    d = [x(U)]+[g(B)]*3+[cx(U, B)]+[g(B)]*3+[cx(U, B), x(U)]
    tail = turn(-1)+[x(B)]+d+[x(B)]+s+d+turn(1)
    def op(ls):
        return total_op([wires(8, item) for item in ls], 8)
    a = op(first)
    rot = op(turn(1))
    check(op(turn(-1)) == adjoint(rot) and op(back) == adjoint(a), "paid exact inverses")
    word = first+f+f+tail+back
    color = [weight(i & (B | U)) % 2 for i in range(8)]
    root, work = pay(8, word, color)
    M = op(word[len(first):]+first)
    frame = product(rot, op(d))
    check(M == product(frame, product(op(s), adjoint(frame))) == product(
        a, product(root, adjoint(a))), "the actual common conjugacy")
    basis = eye(8)
    for c in (0, 1):
        path = [C*c+B*(1-c), C*c+B*c+U, C*(1-c)+B*c+U, C*(1-c)+B*(1-c)]
        for k, bit in enumerate(path):
            check(op(s)[bit] == basis[path[(k+1) % 4]], "all four sites in the cycle")
    w = gram(op(d)[U][U])
    lo, hi = bracket(w)
    check(F(42, 100) < lo <= hi < F(43, 100), "strict angular reserve")
    for b in (0, 1):
        other = 1-b
        for c in (0, 1):
            v = rot[C*c+B*b]
            check(set(v) == {C*c+B*b, C*c+B*b+U}, "true pair frame")
            check(inner(rot[C*c+B*b+U], v) == Z, "both frames")
            check(rot[C*c+B*b+U][C*c+B*b] == neg(v[C*c+B*b+U]), "positive orientation")
        check(not set(rot[B*b]).intersection(rot[B*other]), "distinct b values")
    q = []
    delta = F(1, 160)
    for c in (0, 1):
        v = a[C*c]
        check(len(v) == 4, "both old physical outcomes for each b")
        det = add(mul(v[C*c], v[C*c+B+U]), neg(mul(v[C*c+B], v[C*c+U])))
        check(det != Z, "the two wires are genuinely entangled")
        for b in (0, 1):
            z = {key: val for key, val in v.items() if key & B == b}
            sq = inner(z, z)
            if b != c:
                q.append(sq)
            else:
                mass = gram(apply(op(f), z)[C*c+B*b+U])
                check(positive(add(scale(14, mass), neg(sq))) and
                      positive(add(scale(13, sq), scale(-14, mass))), "issued f")
            dot = inner(z, rot[C*c+B*b])
            check(bracket(gram(dot))[0] > bracket(sq)[1]*(1-delta**2/2)**2,
                  "strict frame distance, signs chosen inside the proof")
    check(add(*q) == I and all(positive(add(scale(3, a0), neg(I))) for a0 in q),
          "lambda > 1/3")
    print("entangled h", h, "q0", float(bracket(q[0])[0]), "clock", work)
    return M, q[0], work, a, rot, op(s), op(d)


def short_gap():
    left, right = [entangled(h) for h in (4, 8)]
    check(left[0] != right[0] and left[2] == right[2], "distinct charged settings")
    check(mul(left[1], add(I, neg(left[1]))) != mul(right[1], add(I, neg(right[1]))),
          "different field-dependent price terms at common heat")
    r, mu, rho = 8, F(1, 3), F(1, 80)
    clean = F(5, 4)*rho**2
    opening = 4*rho**2
    w = F(42, 100)
    spill = 2*w*(1-w)
    e_floor = spill/(4*r*(1+1/mu))
    b_floor = mu*spill/r
    check(clean < F(1, 5000) and opening < F(1, 1500), "realizable errors")
    check(32*r*(1+1/mu)*F(1, 5000) < 1 and 8*r*F(1, 1500) < mu, "true isometry")
    check(4*F(1, 5000) < e_floor and 4*F(1, 1500) < b_floor, "one hidden direction excluded")
    check(left[2] == (104, 62, 1328, 4064), "short schedule")
    rng = np.random.default_rng(18)
    for entry in (left, right):
        controls(entry, rng)
    print("old/first upper", float(clean), float(opening),
          "one extra dimension lower", (sqrt(e_floor)-sqrt(clean))**2,
          (sqrt(b_floor)-sqrt(opening))**2)


def dense(op):
    return np.array([[float(bracket(col[k])[0]) if k in col else 0.
                      for col in op] for k in range(len(op))])


def controls(desc, rng):
    M, _, (m, _, _, _), a, rot, s, d = desc
    u, h0, orient, shift, seed = map(dense, (M, a, rot, s, d))
    # Work in the B frame. Every clock stage is pinched in its own
    # transported coordinates. All four Spin copies can mix in X.
    r = 8
    h = h0[:, [0, C]]
    ref, ll, tt, yy, zz = np.zeros_like(h0), [], [], [], []
    for c in (0, 1):
        for b in (0, 1):
            j = C*c+B*b
            z = h[[j, j+U], c]
            z = z/np.linalg.norm(z)
            z2 = np.array([-z[1], z[0]])
            ref[[j, j+U], j] = z
            ref[[j, j+U], j+U] = z2
            if ref[:, j] @ orient[:, j] < 0:
                ref[:, [j, j+U]] *= -1
            (ll if c == b else tt).append(ref[:, j])
            (yy if c == b else zz).append(ref[:, j+U])
    def spin(z):
        return np.kron(z, np.eye(4))
    def cols(ls):
        return spin(np.column_stack(ls))
    L, T, Y, Zc = map(cols, (ll, tt, yy, zz))
    H, L0, T0 = pr(spin(h)), pr(L), pr(T)
    W = L0+T0
    ideal = mm(ref, seed, shift, adj(seed), adj(ref))
    u, ideal = map(spin, (u, ideal))
    bound(np.linalg.norm(ideal-u, ord=2), 1/80, "rounding the true word")
    I0 = np.eye(4*r)
    old = pinch(H, L0)
    mu = 1/3
    w = seed[U, U]**2
    alt = pr(mm(ideal, ideal, T))
    ev = np.linalg.eigvalsh
    def run(op, xs):
        # An omitted hidden addition is zero. Consecutive identical
        # nominal cuts in empty intervals pinch only once.
        marks = {0, 21, 22, 23, m-1} | xs.keys()
        pairs0 = []
        for i in sorted(marks):
            p0 = H if i < 22 else L0 if i == 22 else 0.*W
            pairs0.append((i, p0+xs.get(i, 0.)))
        def edge(z):
            for i, p0 in pairs0:
                if i > 22:
                    z = pinch(z, p0)
            z = mm(op, z, adj(op))
            for i, p0 in pairs0:
                if i <= 22:
                    z = pinch(z, p0)
            return z
        one = edge(T0)
        two = edge(one)
        mix = (one+two)/2
        error = (np.trace(old).real-sum(np.maximum(ev(old-mix), 0.)))/(2*r)
        good = I0-L0-xs.get(22, 0.)
        survived = mm(good, one, good)
        b_err = 1.-np.trace(mm(good, edge(survived))).real/r
        after = one
        for i, p0 in pairs0:
            if i > 22:
                after = pinch(after, p0)
        return error, b_err, np.trace(mm(alt, after)).real, np.trace(mm(W, two)).real

    cases = [{}, *[{i: pr(Zc[:, :1])} for i in range(m)]]
    for rank in range(1, r+1):
        for j in range(2):
            slots = range(m) if not j else (k for k in range(m) if k != 22)
            cases.append({i: pr(mm(Zc, rotation(r, rng)[:, :rank])) for i in slots})
    ans = []
    for ix, xs in enumerate(cases):
        e0, b0, defect, mass = run(ideal, xs)
        e1, b1, _, _ = run(u, xs)
        near(defect, mass, "the second old group arrives at W")
        bound(abs(sqrt(max(0., e0))-sqrt(max(0., e1))), sqrt(5)/160+1.e-7,
              "optimal decoder at each endpoint")
        bound(abs(sqrt(max(0., b0))-sqrt(max(0., b1))), .025+1.e-7,
              "unchanged calibration")
        if not ix:
            near(max(abs(e0), abs(b0)), 0., "ideal center")
            bound(e1, 1/5000, "reference receiver")
            bound(b1, 1/1500, "reference opening")
            continue
        K = np.eye(r)
        peak = max(round(np.trace(a0).real) for a0 in xs.values())
        for s0 in range(m):
            if s0 in xs:
                K = mm(np.eye(r)-mm(adj(Zc), xs[s0], Zc), K)
        near(defect, 2*w*(1-w)*(r-np.trace(K).real), "noncommuting product")
        bound(2*w*(1-w)*peak, defect, "hidden dimension")
        bound(defect/(4*r*(1+1/mu)), e0, "any decoder")
        bound((1-w)/r if 22 in xs else mu*defect/r, b0, "opening before deadline")
        bound(.00227, e1, "uniform perturbed decoder floor")
        bound(.0138, b1, "uniform perturbed opening floor")
        ans.append((e1, b1))
    print("mixed cuts", len(ans), "min observed over controls", np.min(ans, axis=0))


def main():
    m1, q1 = exact(1)
    m2, q2 = exact(3)
    check(m1 == m2 and q1 != q2 and add(q1, q2) != I, "common short clock and distinct effects")
    short_gap()
    local_template()
    rate_certificate()
    rate_table()
    stable_suite()
    print("PASS golden completion, finite checks only")


if __name__ == "__main__":
    main()
