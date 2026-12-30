"""Finite controls for CARRIED_RU.md. Exact 3*f units in Q(p)."""
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] /
                       "d0_condensed_observations_2026-12-29"))
from check_observations import Golden, ONE, PHI, R, ZERO, check

P, Q, TWO, THREE = R, R*R, Golden(2), Golden(3)


@lru_cache(None)
def power(n):
    return P*power(n-1) if n else ONE


@lru_cache(None)
def words(n):
    return tuple(map("".join, product("AB", repeat=n)))


def tree(n):
    return (u for k in range(n+1) for u in words(k))


@lru_cache(None)
def mass(u):
    return power(len(u)+u.count("B"))


@lru_cache(None)
def z(u, right=False):
    if right:
        return z(u)+mass(u)
    if not u:
        return ZERO
    return z(u[:-1])+(mass(u[:-1]+"A") if u[-1] == "B" else ZERO)


def diff(x, u):
    return x(u)-P*x(u+"A")-Q*x(u+"B")


def lift(m, u):
    if len(u) % 2 == 0:
        return TWO*m(u[::2])
    return TWO*m(u[::2])+(ONE if diff(m, u[:-1:2]) == ONE else -ONE)


def impulses(pulses):
    # An antichain of signed nodes. Its ancestors average, descendants vanish.
    @lru_cache(None)
    def m(w):
        return sum((value*mass(node[len(w):]) for node, value in pulses.items()
                    if node.startswith(w)), ZERO)
    return m


@lru_cache(None)
def end(x, u, right=False):
    if right:
        return end(x, u)+mass(u)*x(u)
    if not u:
        return ZERO
    lo = end(x, u[:-1])
    if u[-1] == "A":
        return lo
    return lo+mass(u[:-1])*x(u[:-1])-mass(u)*x(u)


def jump(f, u):
    return f(u+"B", False)-f(u+"A", True)


def flat(u):
    return ZERO if len(u) % 2 == 0 else -ONE


def finite():
    W = "BAAB"
    copies = [u for u in words(4) if u[::2] == "BA"]
    check(len(copies) == 4 and sum(map(mass, copies), ZERO) == P*Q, "copy mass")

    def step(u, right):
        name = u.ljust(5, "B" if right else "A")
        return -TWO*sum((mass(v) for v in copies if name >= v+"B"), ZERO)

    def displaced(u, right):
        return end(flat, u, right)+step(u, right)

    def control(i):
        r = step(W+i, False)
        return lambda u, right: end(flat, u, right)+r*min(z(u, right)*PHI, ONE)

    ga, gb = control("A"), control("B")
    for u in tree(8):
        for f in (ga, gb, displaced):
            span = f(u, True)-f(u, False)
            check(-THREE*mass(u) <= span <= THREE*mass(u), "finite budget")
            scale = -ONE if f is displaced and u in copies else ONE
            check(jump(f, u) == scale*diff(flat, u)*mass(u), "finite sign")
        for i, g in zip("AB", (ga, gb)):
            for right in (False, True):
                check(g(W+i+u, right) == displaced(W+i+u, right), "graft")
    left, right = gb(W+"B", False), ga(W+"A", True)
    check(left-right == -power(6) and jump(ga, W) == power(6), "two repeats")
    forced = left-ga(W+"B", False)
    check(forced == -TWO*power(6) and forced != ZERO, "sign-only reader")
    print("BAAB -> ABAB: 4 linked flips, 511 nodes, 3*change = -2*p^6; sign-only fails")


def grafts():
    count = 0
    for y in ("BAA"+"A"*21, "BAA"+"B"*21, "BAA"+"BAA"*7):
        cuts = [y[:i]+("B" if y[i] == "A" else "A")+"A" for i in range(4, 22, 2)]
        roots = [u[::2] for u in cuts]
        check(all(not u.startswith(v) for u, v in permutations(roots, 2)), "overlap")
        pulses = {w: (-ONE if i % 2 else ONE) for i, w in enumerate(roots)}
        m = impulses(pulses)
        cover = {w[:j] for w in roots for j in range(len(w)+1)}
        for w in cover:
            check(-ONE <= m(w) <= ONE and diff(m, w) == pulses.get(w, ZERO), "copy")
        for u in cuts:
            check(z(u+"AB")-z(u) == Q*mass(u) == z(u, True)-z(u+"AB", True), "room")
            check(mass(u) >= P*Q*mass(u[:-2]), "bounded slopes")
            for tail in ("", "A"):
                node = u+tail
                addr = node[:len(node)//2*2:2]
                responses = set()
                for data in ({}, {addr: ONE if tail else -ONE}):
                    model = impulses(data)
                    responses.add(diff(lambda w: lift(model, w), node))
                check(responses == {-ONE, ONE}, "both signs at a given depth")
                # Nearest multiple in units of 3*f. Choose the offset 1.
                size = mass(node)
                lo, hi = 0, 1
                while Golden(2*hi)*size < ONE:
                    hi *= 2
                while hi-lo > 1:
                    mid = (lo+hi)//2
                    if Golden(2*mid)*size < ONE:
                        lo = mid
                    else:
                        hi = mid
                check(min(ONE-Golden(2*lo)*size, Golden(2*hi)*size-ONE) <= size, "tent")
                count += 1
    print("3 grafts: 27 branches disjoint within each tree, %d two-sign periods" % count)


def base(w):
    if not w:
        return ZERO
    if w.startswith(("A", "BA")):
        return -P
    return ONE if len(w) <= 2 else (ZERO if len(w) == 3 else -ONE)


@lru_cache(None)
def twin(t, u):
    slopes = {"AABA": P*Q, "AABB": -Q, "ABAA": -P*Q, "ABAB": Q}
    return lift(base, u)+t*slopes.get(u[:4], ZERO)


def plus(u):
    return twin(Golden(Fraction(3, 4)), u)


def minus(u):
    return twin(Golden(Fraction(-3, 4)), u)


def background(u, right=False):
    return end(flat, u, right)-Golden(6)*z(u, right)


def bias(u, v):
    return background(u, True)-background(v, True)


def calibration():
    # Use the actual lift, check signs before the ramp and both filled blocks after.
    tests = 0
    for k in range(1, 5):
        for a, b in permutations(words(k), 2):
            w, u, v = b+a, b+a+"A", a+b+"A"
            lo, hi = sorted((u, v))
            check(z(lo, True) < z(hi), "no room")
            for sign in (ONE, -ONE):
                m = impulses({w[::2]: -ONE} if sign == -ONE else {})
                x = lru_cache(None)(lambda name: lift(m, name))
                check(diff(x, w) == sign, "wrong reference")
                shift = end(x, lo)-end(x, hi)

                def g(name, right=False):
                    # Only the two plateaux and their endpoints are queried.
                    pos = z(name, right)
                    check(pos <= z(lo, True) or pos >= z(hi), "point in ramp")
                    return end(x, name, right)+(shift if pos >= z(hi) else ZERO)

                for tail in tree(2):
                    for r in (False, True):
                        check(g(u+tail, r) == g(v+tail, r), "unequal fillings")
                check(g(w+"B")-g(v, True) == sign*mass(w), "changed control")
                end.cache_clear()
                tests += 1
    print("%d equal-fill controls at both signs to k=4" % tests)


def masking():
    for u in tree(9):
        for x in plus, minus:
            check(diff(x, u) == diff(plus, u) >= diff(flat, u), "negative extra jump")
            check(-THREE <= x(u) <= THREE and x(u)-flat(u)+Golden(6) >= THREE, "slope")
    tests, flips, robust, first = 0, 0, 0, None
    for k in range(1, 7):
        for a, b in permutations(words(k), 2):
            w, v = b+a, a+b+"A"
            u = w+"A"
            eps = mass(w)
            dz = z(w+"B")-z(v, True)
            check(dz >= eps or dz <= -eps, "too close")
            check(bias(u, v) == background(u)-background(v), "nonconstant offset")
            ds = []
            for x in (plus, minus):
                raw = end(x, w+"B")-end(x, v, True)
                ds.append(raw)
                answer = raw-bias(u, v)
                alt = (end(x, w+"B")-background(w+"B"))-(end(x, v, True)-background(v, True))
                check(answer == alt+eps and answer*dz > ZERO, "masking")
            tests += 1
            flips += ds[0]*ds[1] < ZERO
            if min(ds) < -eps and max(ds) > eps:
                first = first or (a, b)
                robust += 1
            if (a, b) == ("AAABAA", "AABBBA"):
                check(eps == power(16) and ds[0] > eps and ds[1] < -eps, "pair")
                check(Golden(4)*ds[0] == Golden(5969, -9658), "plus value")
                check(Golden(4)*ds[1] == Golden(-12001, 19418), "minus value")
                check(bias(u, v) < -eps or bias(u, v) > eps, "missing failed control")
    check(first == ("AAABAA", "AABBBA"), "first strict pair")
    print("k=1..6: %d ordered pairs, %d strict reversals, %d beyond both controls" %
          (tests, flips, robust))
    print("AAABAA/AABBBA: + and - beyond p^16 in 3*f units; mask leaves 0 reversals")


def composition():
    group = ("AAB", "ABA", "BAA")
    count = 0
    for seq in permutations(group):
        pi = dict(zip(group, seq))
        for other in permutations(group):
            rho = dict(zip(group, other))
            for u in group:
                v = pi[u]
                w = rho[v]
                for tail in tree(3):
                    offset = bias(u, v)
                    check(offset == background(u+tail)-background(v+tail), "internal")
                    check(offset+bias(v, w) == bias(u, w), "composition")
                    check(offset+bias(v, u) == ZERO, "inverse")
                    count += 1
    print("%d internal and composition checks, including inverse" % count)


def returns():
    # Proper format, two retained coordinates out of three; the other checks match.
    # Use the same table on the two beta addresses. B is tested even off contract.
    def run(x, b, mask, theta, claim):
        a, c, h, m, z0 = x
        z = z0
        if not z & mask and h[m]:
            a, c = c, a
        z ^= theta
        z ^= claim
        if not z & mask:
            h = (1-h[0], h[1]) if b else (h[0], 1-h[1])
        z ^= claim
        z ^= theta
        if not z & mask and h[m]:
            a, c = c, a
        return a, c, h, m, z

    seen, traces, count, moved = {0: set(), 1: set()}, set(), 0, 0
    bits = (0, 1)
    for j, theta, claim in product(range(3), range(8), range(8)):
        keep = [i for i in range(3) if i != j]
        mask = sum(1 << i for i in keep)
        for a, c, h0, h1, m, b, z in product(bits, bits, bits, bits, bits, bits, range(8)):
            x = a, c, (h0, h1), m, z
            out = run(x, b, mask, theta, claim)
            chi = all(((theta >> i) ^ (z >> i) ^ (claim >> i)) % 2 == 0 for i in keep)
            trace = tuple(old ^ new for old, new in zip(x[2], out[2]))
            traces.add(trace)
            check((sum(trace) % 2) == chi, "late parity")
            if chi:
                check(trace[1-b] == 1, "late polarity")
            if a == c and chi:
                seen[b].add(out[2])
            bad = (a != c and m != b and (z & mask) == 0 and chi)
            check((out[0] != a) == bad, "old letter")
            moved += bad
            check(run(out, b, mask, theta, claim) == x, "second pass")
            count += 1
    check(seen[0] == seen[1] == set(product(bits, repeat=2)), "unknown filling")
    check(traces == {(0, 0), (0, 1), (1, 0)} and moved > 0, "traces")
    print("%d two-pass cases, 3 traces after V, %d changed letters, all restored by V^2" %
          (count, moved))


def cost(u):
    return len(u)+u.count("B")


@lru_cache(None)
def exact(n):
    if n < 0:
        return ()
    if not n:
        return ("",)
    return tuple("A"+s for s in exact(n-1))+tuple("B"+s for s in exact(n-2))


def exchange(w, u):
    if u.startswith(w+"B"):
        return w+"AA"+u[len(w)+1:]
    if u.startswith(w+"AA"):
        return w+"B"+u[len(w)+2:]
    return u


def routes():
    # Relative to a common prefix containing B. No growth estimate from enumeration.
    sizes = []
    for n in range(1, 5):
        cut = exact(n)+tuple(s+"B" for s in exact(n-1))
        gen = [tuple(cut.index(exchange(w, u)) for u in cut)
               for k in range(n-1) for w in exact(k)]
        queue = [tuple(range(len(cut)))]
        seen = set(queue)
        for pi in queue:
            for g in gen:
                other = tuple(g[i] for i in pi)
                if other not in seen:
                    queue.append(other)
                    seen.add(other)
        k = len(exact(n))
        for left in permutations(range(k)):
            for right in permutations(range(k, len(cut))):
                check(left+right in seen, "missing simultaneous permutation")
        sizes.append(len(seen))
    check(sizes == [1, 2, 12, 720], "cut groups")
    print("B/AA cut groups n=1..4:", *sizes)


def witness():
    def ref(u):
        return ONE if cost(u) % 2 == 0 else -ONE

    w = "AABBA"
    for tail in tree(6):
        for right in (False, True):
            offset = end(ref, w+"B"+tail, right)-end(ref, w+"AA"+tail, right)
            check(offset == end(ref, w+"B")-end(ref, w+"AA"), "inner reference")
    answers = []
    for x in (plus, minus):
        def observed(u, right):
            v = exchange(w, u)
            return end(x, v, right)+end(ref, u, right)-end(ref, v, right)
        delta = observed(w+"BA", False)-observed(w+"AB", True)
        check(delta == mass(w)*diff(ref, w)+mass(w+"A")*(ref(w+"A")-x(w+"A")),
              "old connector")
        answers.append(Golden(4)*delta)
    check(answers == [Golden(-118, 191), Golden(-322, 521)] and
          answers[0] > ZERO > answers[1], "one exchange")
    print("AABBA: one E, 12*delta = -118+191p > 0 or -322+521p < 0")


def digits(u):
    return "".join("0" if c == "A" else "10" for c in u)


@lru_cache(None)
def price_tag(u):
    return sum(4**i for i, bit in enumerate(digits(u)) if bit == "1")


def obstruction():
    # Both cut points land at exact cost n. Check even arbitrary source pairs.
    total = neutral = 0
    for n in range(3, 10):
        names = exact(n)
        for j in range(1, (n-1)//2+1):
            w = "A"*(n-1-2*j)
            s, t = w+"B"+"A"*(2*j-1), w+"A"+"B"*j
            check(cost(s) == cost(t) == n, "source level")
            old = price_tag(s)-price_tag(t)
            for a, b in permutations(names, 2):
                total += 1
                tag = old-price_tag(a)+price_tag(b)
                if not tag:
                    neutral += 1
                    eq = digits(a)[:cost(w)]
                    check(eq == digits(b)[:cost(w)] and not eq.endswith("1"), "prefix")
                    check(digits(a)[cost(w):] == digits(s)[cost(w):] and
                          digits(b)[cost(w):] == digits(t)[cost(w):], "suffix")
                # Attach a fixed B on the left. Tags scale by 4^2.
                err = Golden(3*16*16*tag)
                d = [end(x, "B"+a)-end(x, "B"+b, True)+err for x in (plus, minus)]
                check(d[0]*d[1] > ZERO, "visible inversion in digital mask")
    check(0 < neutral < total, "missing digit case")
    for i in range(24):
        w = "B"+"A"*i+"B"
        check(price_tag(w+"B")-price_tag(w+"AA") == 4**cost(w), "unbounded shift")
    print("%d pairs at exact costs 3..9, %d zero defects, 0 reversals in (12)" %
          (total, neutral))


def gap_walk():
    # Verify the finite covering inequality on disconnected finite sets.
    count = 0
    for bits in range(1, 1 << 8):
        e = [i for i in range(8) if (bits >> i) & 1]
        for step in range(1, 8):
            r, spent = e[0], 0
            while e[-1]-r >= step:
                nxt = min(t for t in e if t >= r+step)
                check(not any(r+step <= t < nxt for t in e), "charged a point")
                spent += nxt-r-step
                r = nxt
            check(spent <= e[-1]-e[0]+1-len(e) and e[-1]-r < step, "gap charge")
            count += 1
    print("%d finite gap walks with no repeated charge" % count)


if __name__ == "__main__":
    finite()
    grafts()
    calibration()
    masking()
    composition()
    returns()
    routes()
    witness()
    obstruction()
    gap_walk()
