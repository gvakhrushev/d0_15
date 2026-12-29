#!/usr/bin/env python3
"""Finite tests for JUMP_DESCENT_RU.md. Exact arithmetic in Q(r), r^2+r=1.

The countable family, compactness, Baire and the operator extension arguments
are proofs in the companion file, not inferences from a numerical sample.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product

from check_observations import Golden, ONE, PHI, R, ZERO, check, interval

S = R * R
TWO = ONE + ONE
HALF = Golden(Q(1, 2))
INV = {"A": PHI, "B": PHI * PHI}


@lru_cache(None)
def layer(n):
    return tuple("".join(s) for s in product("AB", repeat=n))


@lru_cache(None)
def nodes(n):
    return tuple(w for j in range(n) for w in layer(j))


@lru_cache(None)
def length(w):
    a, b = interval(w)
    return b - a


def absolute(x):
    return max(x, -x)


def average(u, v):
    return R * u + S * v


def jump(x, w):
    return x[w] - average(x[w + "A"], x[w + "B"])


def endpoints(x, n):
    """Assign raw readings independently from the signed boundary data."""
    pts = {"": (ZERO, x[""])}
    for w in nodes(n):
        left, right = pts[w]
        pts[w + "A"] = (left, left + length(w + "A") * x[w + "A"])
        pts[w + "B"] = (right - length(w + "B") * x[w + "B"], right)
    return pts


def solve(y, n, b, eps=ZERO):
    """Propagate intervals up, choose actual witnesses down. Empty means infeasible."""
    ranges = {w: (-b, b) for w in layer(n)}
    for w in reversed(nodes(n)):
        a, aa = ranges[w + "A"]
        c, cc = ranges[w + "B"]
        lo = max(-b, y[w] - eps + average(a, c))
        hi = min(b, y[w] + eps + average(aa, cc))
        if hi < lo:
            return None
        ranges[w] = (lo, hi)
    x = {"": min(max(ZERO, ranges[""][0]), ranges[""][1])}
    for w in nodes(n):
        z = x[w] - y[w]
        a, aa = ranges[w + "A"]
        c, cc = ranges[w + "B"]
        if eps != ZERO:
            z = min(max(z, average(a, c)), average(aa, cc))
        lo = max(a, (z - S * cc) * INV["A"])
        hi = min(aa, (z - S * c) * INV["A"])
        check(lo <= hi, "incompatible selected parent")
        x[w + "A"] = min(max(ZERO, lo), hi)
        x[w + "B"] = (z - R * x[w + "A"]) * INV["B"]
    return x


@lru_cache(None)
def subtrees(w, n):
    """All initial subtrees starting at w, including the empty one."""
    if len(w) == n:
        return ((),)
    return ((),) + tuple((w,) + a + b for a in subtrees(w+"A", n)
                         for b in subtrees(w+"B", n))


def cut_formula(y, n):
    worst = ZERO
    for v in nodes(n):
        for tree in subtrees(v, n):
            total = sum((length(w[len(v):]) * y[w] for w in tree), ZERO)
            worst = max(worst, absolute(total))
    return HALF * worst


def finite_menus():
    n = 3
    positive = cases = 0
    check(R + S == ONE and PHI * R == ONE, "golden units")
    for w in nodes(n):
        left, right = interval(w)
        check(interval(w+"A") == (left, left + R * length(w)), "first endpoint")
        check(interval(w+"B") == (left + R * length(w), right), "second endpoint")
    for digits in product((-ONE, ZERO, ONE), repeat=len(nodes(n))):
        cases += 1
        y = dict(zip(nodes(n), digits))
        b = cut_formula(y, n)
        x = solve(y, n, b)
        check(x is not None and max(map(absolute, x.values())) == b, "cut bound sharp")
        pts = endpoints(x, n)
        for w in nodes(n):
            raw = pts[w+"B"][0] - pts[w+"A"][1]
            check(raw == length(w) * y[w] and jump(x, w) == y[w], "actual signed jump")
        if ZERO < b:
            positive += 1
            check(solve(y, n, b * Golden(Q(999, 1000))) is None, "below optimum")
    # Only testing sums along complete levels at the root misses the A subtree.
    y = {w: (ZERO if not w else ONE if w[0] == "A" else -ONE) for w in nodes(n)}
    check(cut_formula(y, n) == ONE, "need other apexes")
    check(all(absolute(sum((length(w)*y[w] for w in nodes(k)), ZERO)) < ONE
              for k in range(1, n+1)), "hostile control")
    print("cuts: %d ternary menus, %d strictly smaller bounds rejected" % (cases, positive))


def one_block(m):
    """Base a, with a free choice of one descendant of depth d."""
    d = 2*m + 3
    a = {w: ONE if not w or (len(w) == m and w != "B"*m) else ZERO
         for w in nodes(d)}
    x = {w: -ONE for w in layer(d)}
    for w in reversed(nodes(d)):
        x[w] = a[w] + average(x[w+"A"], x[w+"B"])
    check(x[""] == ONE - length("B"*m), "unused capacity at root")
    check(max(map(absolute, x.values())) == ONE, "admissible base")
    return d, a, x


def insertions():
    trials = 0
    for m in range(1, 5):
        d, a, x = one_block(m)
        for v in layer(d):
            # Only ancestors can change. Check both endpoints of the full
            # interval of a replacement and every equation along its path.
            for end in (-ONE, ONE):
                trials += 1
                val = end
                for i in reversed(range(d)):
                    w = v[:i]
                    val = a[w] + (average(val, x[w+"B"]) if v[i] == "A"
                                  else average(x[w+"A"], val))
                    check(absolute(val) <= ONE, "pointwise insertion escaped unit ball")
                check(val == x[""] + length(v)*(end+ONE), "root transport")
        # Attempt a simultaneous (+1) choice at all d leaves. It must fail.
        check(x[""] + TWO > ONE, "wrong quantifier in lower bound")
        check(sum((length(w)*a[w] for w in a), ZERO) == TWO-length("B"*m),
              "total signed input")
    # Removing the one absent pulse invalidates the freedom to insert.
    d, a, x = one_block(1)
    a["B"] = ONE
    check(sum((length(w)*a[w] for w in a), ZERO) + TWO*length("A"*d) - ONE > ONE,
          "a saturated template should fail")
    print("grafting: %d endpoint insertions, simultaneous and saturated controls rejected" % trials)


def force(depth, m, budget):
    """Independent interval lower propagation for the limiting root constraints.

    At each step the proof takes a limit separately for each depth-d node.
    This function checks the consequence of those inequalities, not that limit.
    """
    d, a, _ = one_block(m)
    required = -budget
    for _ in range(depth):
        low = {w: required for w in layer(d)}
        for w in reversed(nodes(d)):
            low[w] = a[w] + average(low[w+"A"], low[w+"B"])
        required = low[""]
    return required


def limits():
    for k in range(1, 6):
        c = Golden(2*k)
        smaller = c - Golden(Q(1, 8))
        lower = force(k, 4, smaller)
        check(lower == Golden(k)*(TWO-length("BBBB"))-smaller, "recurrence")
        check(lower > ZERO, "opposite signs must force incompatible limits")
        check(force(k, 4, c) <= ZERO, "compatible sharp bound")
    for a in (-ONE, ZERO, ONE):
        for b in (-ONE, ONE):
            for delta in (-HALF, HALF):
                c = a + delta
                if absolute(c) > ONE:
                    continue
                w = S*S
                # Test the raw inequality before dividing by the positive 1-w.
                check(absolute(c-a-w*b) <= ONE-w, "two-bit graft")
    print("limit inequalities: ranks 1..5, C=2k and C=2k-1/8, interior graft OK")


def center():
    """Finite harmonic correction, lifting an entire fiber at once."""
    n = 2
    groups = {}
    for v in product((-ONE, ZERO, ONE), repeat=len(nodes(n+1))):
        x = dict(zip(nodes(n+1), v))
        y = tuple(jump(x, w) for w in nodes(n))
        groups.setdefault(y, []).append(x)
    for y, reps in groups.items():
        u = reps[0]
        h = {w: u[w] for w in layer(n)}
        for w in reversed(nodes(n)):
            h[w] = average(h[w+"A"], h[w+"B"])
        c = {w: u[w]-h[w] for w in u}
        check(tuple(jump(c, w) for w in nodes(n)) == y, "lost data")
        for v in reps:
            check(max(absolute(c[w]-v[w]) for w in c) <= ONE, "not a center")
    check(len(groups) < 3**7, "must exercise a nontrivial kernel")
    print("center: %d distinct jump profiles from 2187 slope tables" % len(groups))


def averages(x, height, steps):
    result = [x]
    for j in range(steps):
        last = result[-1]
        result.append({w: average(last[w+"A"], last[w+"B"])
                       for w in nodes(height-j)})
    return result


def approximants():
    """Check (16) and the constant correction used when gluing local lifts."""
    tests = 0
    for n in range(1, 7):
        h = n + 3
        for sample in range(3):
            def value(w):
                if sample == 0:
                    return ONE if len(w) <= 1 else -ONE
                if sample == 1:
                    return ONE if len(w) < 2 or w[-2:] == "AB" else -HALF
                return (ZERO, -R, S, ONE, -ONE)[(2*len(w) + w.count("B")) % 5]

            u = {w: value(w) for w in nodes(h+1)}
            y = {w: jump(u, w) for w in nodes(h)}
            pu = averages(u, h, n+1)
            py = averages(y, h-1, n)
            q = Golden(Q(1, n))
            x = {w: sum(((ONE-Golden(j)*q)*py[j][w] for j in range(n)), ZERO)
                 for w in nodes(4)}
            corrected = {w: v-x[""] for w, v in x.items()}
            check(corrected[""] == ZERO, "root was not removed")
            check(max(map(absolute, corrected.values())) <= TWO*TWO, "root budget")
            for w in x:
                mean = q*sum((s[w] for s in pu[1:n+1]), ZERO)
                check(x[w] == u[w]-mean and absolute(x[w]) <= TWO, "Cesaro lift")
            for w in nodes(3):
                error = y[w]-jump(x, w)
                check(error == q*sum((s[w] for s in py[1:]), ZERO), "residual identity")
                check(error == q*(pu[1][w]-pu[n+1][w]), "non-telescoping residual")
                check(absolute(error) <= TWO*q, "residual bound")
                check(jump(corrected, w) == jump(x, w), "correction changed jumps")
                if sample == 0 and not w:
                    check(error == TWO*q, "missing sharp example")
                tests += 1
    print("averaging: %d residuals, sharp 2/N and root correction OK" % tests)


def binary_signs():
    """Two-level encoding and the converse without assuming identical copies."""
    third = Golden(Q(1, 3))
    scale = TWO*third
    table = {-ONE: (-third, -third), ZERO: (third, -third), ONE: (third, third)}
    for digit, (top, lower) in table.items():
        for a, b in product((-ONE, ZERO, ONE), repeat=2):
            u = digit + average(a, b)
            x = {"": scale*u}
            for c, v in zip("AB", (a, b)):
                x[c] = lower + scale*v
                x[c+"A"] = x[c+"B"] = scale*v
                check(jump(x, c) == lower, "child sign")
            check(jump(x, "") == top, "top sign")
            if absolute(u) <= ONE:
                check(max(map(absolute, x.values())) <= ONE, "sign encoding budget")

    def project(x, w):
        result = ZERO
        for s in layer(len(w)):
            v = "".join(c+d for c, d in zip(w, s))
            result = result + length(s)*x[v]
        return Golden(Q(3, 2))*result

    for i in nodes(5):
        x = {v: ONE if v == i else ZERO for v in nodes(5)}
        u = {w: project(x, w) for w in nodes(3)}
        y = {v: jump(x, v) for v in nodes(4)}
        pairs = {v: y[v]+average(y[v+"A"], y[v+"B"]) for v in nodes(4)
                 if len(v) % 2 == 0}
        for w in nodes(2):
            check(jump(u, w) == project(pairs, w), "two-step projection")
    print("binary signs: 27 forward cases and 31 independent basis vectors")


def error_budgets():
    """Finite tests for (17)-(19), including sharp radial rows."""
    count = 0
    for eps in (Q(1, 3), Q(4, 5), Q(1), Q(3, 2), Q(2)):
        b = 1-eps/2
        weights = []
        rem = Q(1)
        while rem:
            weights.append(min(eps/2, rem))
            rem -= weights[-1]
        cost = abs(1-weights[0]) + sum(weights[1:])
        diff = [a-c for a, c in zip(weights+[0], [0]+weights)]
        check(cost == 2-eps and sum(map(abs, diff)) == eps, "finite linear filter")
        for m in range(2, 9):
            c = 2*b*(1-Q(1, m))
            mu = [[Q(i == j) - b*(Q(i == j)-Q(1, m)) for j in range(m)]
                  for i in range(m)]
            diag = sum(mu[i][i] for i in range(m))
            telescoped = sum(mu[0])
            for i in range(m-1):
                change = [v-u for u, v in zip(mu[i], mu[i+1])]
                check(sum(change) == 0 and sum(map(abs, change)) == eps, "row error")
                telescoped += sum(change[i+1:])
            check(diag == telescoped == m*(1-c/2) == 1+(m-1)*eps/2, "radial trace")
        n = 2
        for digits in product((-TWO, -ONE, ZERO, ONE, TWO), repeat=len(nodes(n))):
            y = dict(zip(nodes(n), digits))
            if cut_formula(y, n) > ONE:
                continue
            x = solve(y, n, Golden(b), Golden(eps))
            check(x is not None and max(map(absolute, x.values())) <= Golden(b),
                  "nonlinear budget")
            for w in y:
                check(absolute(jump(x, w)-y[w]) <= Golden(eps), "jump tolerance")
            if y[""] == TWO:
                check(x[""] == Golden(b), "root not saturated")
            count += 1
    print("positive error: %d menus, 5 filters, sharp radial rows m=2..8" % count)


if __name__ == "__main__":
    finite_menus()
    insertions()
    limits()
    center()
    approximants()
    error_budgets()
    binary_signs()
    print("Finite checks only. See JUMP_DESCENT_RU.md for the infinite statements.")
