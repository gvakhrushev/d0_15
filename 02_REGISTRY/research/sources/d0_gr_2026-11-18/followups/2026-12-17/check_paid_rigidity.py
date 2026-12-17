"""Exact KR5 packet tests on KA7, u=e. Standard library only.

The route measure is classical |U_vi|^2, not the coherent record law.
The two-dimensional memory fixture uses I and a quarter turn. Costs are
tested through g=R^(-2). Calculations use 5*g and four unit Spin masses.
No physical admission of packet probes or contractivity is inferred.
"""
from itertools import product


def need(ok, why):
    if not ok:
        raise ArithmeticError(why)


class Z:
    """x + y p, 0 < p < 1, p+p^2=1."""
    def __init__(self, x, y=0):
        self.x, self.y = x, y

    def __add__(self, b):
        return Z(self.x+b.x, self.y+b.y)

    def __sub__(self, b):
        return Z(self.x-b.x, self.y-b.y)

    def __mul__(self, b):
        if isinstance(b, int):
            return Z(self.x*b, self.y*b)
        return Z(self.x*b.x+self.y*b.y, self.x*b.y+self.y*(b.x-b.y))

    def __eq__(self, b):
        return (self.x, self.y) == (b.x, b.y)

    def __lt__(self, b):
        t = b-self
        a, b = 2*t.x-t.y, t.y
        if a >= 0 and b >= 0:
            return bool(a or b)
        if a <= 0 and b <= 0:
            return False
        return a*a > 5*b*b if a > 0 else a*a < 5*b*b

    def __repr__(self):
        return f"({self.x},{self.y})"


zero, one, five = Z(0), Z(1), Z(5)
p = {0: one}
for j in range(1, 25):
    p[j] = p[j-1]*Z(0, 1)
    p[-j] = p[1-j]*Z(1, 1)


def ka7():
    # check_coherent_copy.program(4): actual births, two SourceI for Z_e,
    # an inverse bank Z_e G_e^3 Z_e and the final encoder CX G_t CX.
    e, b, r, t = 4, 8, 16, 32
    A, phase = [("G", e)]*3, [("I", e)]*2
    body = A + [("CX", e, r), ("CX", e, b)] + phase
    body += phase + A + phase + [("G", b), ("CX", r, t), ("G", t), ("CX", r, t)]
    return [("J", m) for m in (e, b, r, t)] + body


def column(cmd, i):
    # Triples are (destination, exponent of sqrt(p), sign).
    op, m = cmd[:2]
    if op == "I":
        if i & m:
            return [(i ^ 1, 0, -1 if i & 1 else 1)]
        return [(i, 0, 1)]
    if op == "CX":
        return [(i ^ cmd[2] if i & m else i, 0, 1)]
    return [(i, 1, 1), (i ^ m, 2, -1 if i & m else 1)]


def build():
    # Coherent amplitude at i = sqrt(p)^d_i times the stored coefficient.
    layers = []
    routes, parity, amplitudes = [[one]*4], [[0]*4], [[one]*4]
    for cmd in ka7():
        n = len(routes[-1])
        if cmd[0] == "J":
            need(n == cmd[1], "birth target")
        edges = [column(cmd, i) for i in range(n)]
        size = 2*n if cmd[0] == "J" else n
        mu, bits, amps = [zero]*size, [None]*size, [zero]*size
        for i, row in enumerate(edges):
            need(sum((p[k] for _, k, _ in row), zero) == one, "route mass")
            for v, k, sign in row:
                power = parity[-1][i]+k
                need(bits[v] in (None, power % 2), "direct parity conflict")
                bits[v] = power % 2
                mu[v] = mu[v]+routes[-1][i]*p[k]
                amps[v] = amps[v]+amplitudes[-1][i]*p[power//2]*sign
        need(all(zero < x for x in mu) and sum(mu, zero) == Z(4), "classical support")
        layers.append(edges)
        routes.append(mu)
        parity.append(bits)
        amplitudes.append(amps)
    need(len(layers) == 22 and len(routes[-1]) == 64, "KA7 shape")

    def event(j, mask):
        return sum((x*x*p[parity[j][i]] for i, x in enumerate(amplitudes[j])
                    if i & mask == mask), zero)

    need(event(-1, 0) == Z(4) and event(-1, 48) == zero, "unit output, forbidden 11")
    need(event(-1, 16) == p[2]*4+p[3]*event(7, 4), "KA7 actual 10")
    need(any(x != zero for i, x in enumerate(routes[-1]) if i & 48 == 48),
         "forbidden quantum output removed from classical support")
    return layers, routes, parity


def windows():
    # Joint mass of alpha,beta, summed over the actual six-bit windows.
    words = [w for w in product((0, 1), repeat=7)
             if not any(x and y for x, y in zip(w, w[1:]))]
    need(len(words) == 34, "KR1 packet")
    counts = [[sum(w[0] == a and w[-1] == b for w in words)
               for b in range(2)] for a in range(2)]
    need(counts == [[13, 8], [8, 5]], "boundary support")
    masses = [[one, zero]]
    joint = []
    for _ in range(22):
        m = masses[-1]
        table = [[m[a]*p[6+b-a]*counts[a][b] for b in range(2)] for a in range(2)]
        need([sum(row, zero) for row in table] == m, "input marginal")
        for _ in range(6):
            m = [m[0]*p[1]+m[1], m[0]*p[2]]
        need([sum(col, zero) for col in zip(*table)] == m, "output marginal")
        masses.append(m)
        joint.append(table)
    return masses, joint


def multiplier(k, d, sign, wrong):
    # The same leaves for every w. Return the excess over squared KR7 amplitude.
    # Pairs (x,y) encode xI+yJ, where J*=-J and J^2=-I.
    if k == 1 and d == 1:
        need(not wrong, "no second leaf on direct d=1")
        leaves = [("10", 1)]
    else:
        prefix = ("", "10", "0")[k]
        leaves = [(prefix+"0", 1), (prefix+"10", -1)]
    a, b = zero, zero
    for word, s in leaves:
        value = p[len(word)]*(s*sign)
        if wrong and s < 0:
            b = b+value
        else:
            a = a+value
    n = (3, 5-3*d, 4)[k]
    excess = (a*a+b*b)*p[-2*n]-one
    need(excess == (p[-3]*2 if wrong else zero), "microsign excess")
    if not wrong:
        need(a == p[n]*sign and b == zero, "KR5 signed leaf amplitude")
    return excess, a, b


def direct_packets(layers, parity, masses):
    # Multiply each leaf coefficient p^ell S_i/S_v by sqrt(b)/R_i.
    # With g_v=1/R_v^2 the common factor left outside the window sum is
    # sqrt(g_v p^(3(d_i-d_v)-6))/m_next. Enumerate all windows directly.
    words = [w for w in product((0, 1), repeat=7)
             if not any(x and y for x, y in zip(w, w[1:]))]
    seen = set()
    for j, edges in enumerate(layers):
        for i, row in enumerate(edges):
            for v, k, sign in row:
                for wrong in ((False, True) if (j, i) == (21, 0) else (False,)):
                    d, out = parity[j][i], parity[j+1][v]
                    key = (j, k, sign, d, out, wrong)
                    if key in seen:
                        continue
                    seen.add(key)
                    excess, a, b = multiplier(k, d, sign, wrong)
                    for beta in range(2):
                        x, y = zero, zero
                        for w in words:
                            if w[-1] == beta:
                                mass = masses[j][w[0]]*p[6+beta-w[0]]
                                x, y = x+a*mass, y+b*mass
                        m = masses[j+1][beta]
                        need((x*x+y*y)*p[3*(d-out)-6] == m*m*p[k]*(one+excess),
                             ("packet norm after inverse framing", key, beta))
    print(len(seen), "distinct signed transfer cases over actual six-bit windows")


def components(layers):
    # After saturation of a common contraction, the off-diagonal equation
    # of each square G forces equal positive output scales on its two rows.
    origin = list(range(64))
    parent = list(range(64))

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    for edges in layers[4:]:
        nxt = [None]*64
        for i, row in enumerate(edges):
            for v, _, _ in row:
                if nxt[v] is not None:
                    parent[root(nxt[v])] = root(origin[i])
                nxt[v] = origin[i]
        need(None not in nxt, "square output support")
        origin = nxt
    need(all((root(i) == root(j)) == (i % 4 == j % 4)
             for i, j in product(range(64), repeat=2)), "four Spin components")
    print("KA7 u=e, 22 commands; the square part connects all 16 WORK labels per Spin")


def run(mode):
    def scale(j, i, alpha):
        # Numerator of 5*g, g=1/R^2.
        if mode == "drift":
            return p[j]*5
        if mode == "internal" and (j, i, alpha) == (11, 0, 1):
            return p[-1]*5
        if mode == "compensated" and (j, i) == (22, 0):
            return Z(3, -4)
        if mode == "varying":
            return p[(j+2*i+alpha) % 5-2]*5
        return five

    def mean(j):
        return sum((x*m*scale(j, i, a) for i, x in enumerate(routes[j])
                    for a, m in enumerate(masses[j])), zero)

    gap, slack = zero, zero
    negative, positive = set(), set()
    tests = 0
    for j, edges in enumerate(layers):
        before = gap+slack
        for i, row in enumerate(edges):
            for beta in (0, 1):
                # Multiply the packet probe inequality by m_{j+1}(beta).
                # No tiny conditional denominator, and all 11 inputs remain.
                lhs = sum((joint[j][a][beta]*scale(j, i, a) for a in (0, 1)), zero)
                rhs, defect = zero, zero
                for v, k, sign in row:
                    bad = mode in ("wrong", "compensated") and (j, i) == (21, 0)
                    extra = multiplier(k, parity[j][i], sign, bad)[0]
                    base = masses[j+1][beta]*p[k]*scale(j+1, v, beta)
                    rhs = rhs+base
                    defect = defect+base*extra
                margin = lhs-rhs-defect
                if margin < zero:
                    negative.add(j)
                if zero < margin:
                    positive.add(j)
                gap = gap+routes[j][i]*defect
                slack = slack+routes[j][i]*margin
                tests += 1
        need(gap+slack-before == mean(j)-mean(j+1), ("local drift", mode, j))
    drift = mean(0)-mean(22)
    need(drift == gap+slack, ("clock telescope", mode))
    if mode == "exact":
        need(gap == slack == drift == zero and not (negative or positive), "anchored")
    elif mode == "wrong":
        need(drift == zero and negative == {21} and not positive, "bad tag")
        need(gap == routes[21][0]*p[-3]*10, "one bad leaf")
    elif mode == "compensated":
        need(not (negative or positive) and drift == gap and zero < gap, "loose endpoint")
        need(gap == routes[21][0]*(five-Z(3, -4)), "exact compensating drift")
    elif mode == "internal":
        need(drift == gap == zero and negative == {10} and positive == {11},
             "single interior credit")
    elif mode == "drift":
        need(not negative and len(positive) == 22 and gap == zero, "contracting clock")
        need(drift == (one-p[22])*20, "endpoint normalization drift")
    else:
        need(negative and positive, "nonconstant frames")
    if mode == "varying":
        print(mode, tests, "probes; nonconstant logical and boundary factors")
    else:
        print(mode, tests, "probes; 20 times endpoint drift", drift,
              "negative stages", sorted(negative))


def action(j, x, backward=False):
    """Physical coordinates are sqrt(p)^d times the stored Z[p] entries."""
    y = [zero]*len(parity[j if backward else j+1])
    for i, col in enumerate(layers[j]):
        for v, k, sign in col:
            h = parity[j][i]-parity[j+1][v]
            source, target, exponent = (v, i, k-h) if backward else (i, v, k+h)
            need(exponent % 2 == 0, "adjoint exponent")
            y[target] = y[target]+x[source]*p[exponent//2]*sign
    return y


def born_mass(j, x):
    return [xi*xi*p[d] for xi, d in zip(x, parity[j])]


def strong_deadline():
    # In physical coordinates X_j=R_j^(-1) x_j tensor the KR cylinder.
    # On each positive (alpha,beta) window, V_j^* V_j X_j=X_j reduces to
    # U_j^* d_{j+1,beta}=d_{j,alpha}, d=(f-1)x. These are vector equations
    # even on coordinates with x_i=0. Verify both inverses column by column.
    columns = [[Z(int(i == spin)) for i in range(4)] for spin in range(4)]
    amplitudes = [[one]*4]  # twice the normalized coherent column
    forced, single = 4, 1
    for j, rows in enumerate(layers):
        n, m = len(rows), len(parity[j+1])
        for i in range(n):
            e = [zero]*n
            e[i] = one
            need(action(j, action(j, e), True) == e, "U*U")
        if j < 4:
            # Fix an actual all-input R2 birth, not just its norm.
            need(rows == [[(i, 1, 1), (i+n, 2, 1)] for i in range(n)], "birth")
        else:
            need(n == m, "non-square after births")
            for v in range(m):
                e = [zero]*m
                e[v] = one
                need(action(j, action(j, e, True)) == e, "U U* on full output")
        # Every beta has a positive conditional window from alpha=0.
        # Hence with d_4=0, applying U to the equation above fixes all d's
        # successively. No constancy of f within a boundary was assumed.
        for alpha, beta in product((0, 1), repeat=2):
            need((zero < joint[j][alpha][beta]) == (j != 0 or alpha == 0),
                 "actual boundary support")
        columns = [action(j, col) for col in columns]
        x = action(j, amplitudes[-1])
        amplitudes.append(x)
        need(all(sum(born_mass(j+1, col), zero) == one for col in columns),
             "spin norm")
        dark = set()
        for v, value in enumerate(x):
            parts = [col[v] for col in columns if col[v] != zero]
            need(len(parts) <= 1 and sum(parts, zero) == value, "Spin overlap")
            if not parts:
                dark.add(v)
        expected = {20: set(range(16, 32)), 21: set(range(48, 64))}.get(j, set())
        need(dark == expected, ("dark coordinates", j+1, dark))
        forced += 2*(m-len(dark))
        single += 2*sum(xi != zero for xi in columns[0])
    need((forced, single) == (2484, 621), "supported frame count")
    print("strong R2 births and square inverse: supported f=1 on", forced,
          "cells, or", single, "for one basis input")
    return columns, amplitudes


def terminal_controls(columns, amplitudes):
    # Both frames below use the same value at both terminal boundaries.
    # Thus m_22(0)+m_22(1)=1 removes no distortion. Earlier f is exactly 1.
    need(sum(masses[-1], zero) == one, "terminal normalization")
    mu = born_mass(22, columns[0])
    a, b = mu[0], mu[16]
    need(zero < a < one and zero < b < one, "both real terminal cells")
    weak = [one-b if i//4 == 0 else one+a if i//4 == 4 else one for i in range(64)]
    dark = [p[1] if i & 48 == 48 else one for i in range(64)]
    # The same drift on each Spin copy makes the counterexample valid on
    # the whole reached space. Off-diagonal entries vanish by disjoint support.
    for spin, x in enumerate(columns):
        weights = born_mass(22, x)
        need((weights[spin], weights[16+spin]) == (a, b), "Spin copy")
        q = sum((w for i, w in enumerate(weights) if i & 16), zero)
        for f, moved in ((weak, True), (dark, False)):
            need(all(zero < t for t in f), "positive endpoint")
            changed = [w*t for w, t in zip(weights, f)]
            need(sum(changed, zero) == one, "KW11 on reached inputs")
            q2 = sum((w for i, w in enumerate(changed) if i & 16), zero)
            residual = action(21, [(t-one)*v for t, v in zip(f, x)], True)
            squared = sum(born_mass(21, residual), zero)
            if moved:
                need(q2 == q+a*b and q < q2 < one, "wrong 10 undetected")
                need(squared == a*b*(a+b) and zero < squared, "strong gap")
            else:
                need(q2 == q and all(v == zero for v in residual), "legal dark frame")
    # f=p on 11 is contractive, with a changed operator on unused columns.
    need(all(not one < t for t in dark) and dark[48] != one, "ambient contraction")
    unused = [zero]*64
    unused[48] = one
    need(any(v != zero for v in action(21, unused, True)), "unused address")
    # Check the actual coherent column, without dropping either boundary.
    for f, moved in ((weak, True), (dark, False)):
        d = [(t-one)*v for t, v in zip(f, amplitudes[22])]
        back = action(21, d, True)
        need((back != [zero]*64) == moved, "coherent response")
    print("KW11 drift q -> q+a*b, strong gap squared a*b*(a+b); dark 11 imposes no f")


if __name__ == "__main__":
    layers, routes, parity = build()
    masses, joint = windows()
    direct_packets(layers, parity, masses)
    components(layers)
    for scenario in ("exact", "wrong", "compensated", "internal", "drift", "varying"):
        run(scenario)
    terminal_controls(*strong_deadline())
