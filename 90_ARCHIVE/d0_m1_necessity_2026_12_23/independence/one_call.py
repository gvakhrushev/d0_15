"""Phase-sensitive transition comparison and nonuniform version weights.
Only the finite combinatorics and signed row budgets use exact arithmetic.
The unitary tests use the same numerical tolerance as the clock matrices.
"""
from itertools import product
from fractions import Fraction as Q
import numpy as np
from late import close, need


def combinatorial():
    total = 0
    for n in range(1, 4):
        ranks = list(range(n))
        subsets = list(product((0, 1), repeat=n))
        # For a given cardinality every binary assignment of that
        # weight is an image of the original set. A write is either
        # identity or flip, before the version choice.
        cases = np.array(list(product((0, 1, 3), repeat=2*n)), dtype=np.int64)
        smaller = np.minimum(cases[:, :n], cases[:, n:])
        for a, b in product(range(n+1), repeat=2):
            tests = []
            for l in subsets:
                if sum(l) != a:
                    continue
                for r in subsets:
                    if sum(r) != b:
                        continue
                    for mask in subsets:
                        tests.append([1 ^ t[j] ^ mask[j] for t in (l, r) for j in ranks])
            h = abs(a-b)
            brute = (cases @ np.array(tests, dtype=np.int64).T).min(axis=1)
            best = np.sort(smaller, axis=1)[:, :h].sum(axis=1)
            need(np.array_equal(brute, best), "cheapest version on exactly H ranks")
            need(np.array_equal(best == 0, (smaller == 0).sum(axis=1) >= h), "exact capacity")
            for v, k in product((0, 1, 3, 7), (0, 1, 3, 10)):
                slack = np.maximum(v-k*smaller, 0).sum(axis=1)
                need(np.all(v*h <= slack+k*brute), "dual bound before the lift")
                if k == 10:
                    need(np.array_equal(slack, v*(smaller == 0).sum(axis=1)), "zero budget")
            total += len(cases)
    return total


def ordinary():
    # Independent orders are tested through the actual idle drift.
    # N(y)=S(z), so the two first outputs coincide in the crossed test.
    from itertools import permutations
    count = 0
    for n in range(1, 5):
        for s, idle in product(permutations(range(n)), repeat=2):
            for z in range(n):
                y = idle.index(s[z])
                labels = [(z, s[z]), (y, idle[z])]
                left, right = [{(a[u], a[v]) for a in (s, idle)} for u, v in labels]
                if left.isdisjoint(right):
                    need(s[s[z]] != idle[idle[z]], "order through the shifted clock")
                if list(idle) == list(range(n)):
                    need(left.isdisjoint(right) == (s[s[z]] != z), "stationary converse")
                count += 1
    return count


def experiment(S, N, z, q):
    def meter(x, y):
        return abs((1-q)+q*np.vdot(x, y))**2
    a, b = S @ S @ z, N @ N @ z
    d = np.linalg.norm(a-b)**2
    for y in [S @ z, N @ z, z]:
        first, last = meter(S @ z, y), meter(b, S @ y)
        close(first, meter(a, S @ y), "reference at both dates")
        if d < 1e-16:
            close(first, last, "exact reciprocity")
    gap = 1-meter(b, a)
    close(gap, q*(1-q)*d+q*q*(1-abs(np.vdot(a, b))**2), "calibration gap")
    need(q*(1-q)*d <= gap+1e-12 and gap <= q*d+1e-12, "both estimates")
    return d, gap


def random_probes(q):
    rng = np.random.default_rng(814)
    total = 0
    for width in (1, 2, 3, 7):
        def draw():
            a = rng.normal(size=(width, width))+1j*rng.normal(size=(width, width))
            return np.linalg.qr(a)[0]
        for _ in range(24):
            s, n, x = draw(), draw(), draw()[:, 0]
            for S, N in [(s, n), (s, s), (s, -s), (1j*s, s)]:
                experiment(S, N, x, q)
                total += 1
    return {"unitary_tests": total, "occupations": combinatorial(), "shifts": ordinary()}


def occupied(probe, perm, u, v):
    """A noncommuting private two-dimensional state. The two
    isometries are mathematical probes, not an extra native gate
    assumption. Both fourth powers return every initial state.
    """
    p, q = probe.p, probe.p**2
    G = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
    S0 = np.diag([1j, 1])
    S1 = G.T @ S0 @ G
    need(np.linalg.norm(S0 @ S1-S1 @ S0) > .1, "genuine idle drift")
    x = np.array([1., 1j])/np.sqrt(2.)
    for t in (S0, S1):
        close(np.linalg.matrix_power(t, 4), np.eye(2), "honest calibration")
    T = [S0, S1]
    seq = np.arange(len(perm))
    unequal = (seq >> 8 ^ seq) & 1 != 0
    old = probe.before
    after = np.outer(old[1:], x)
    for _ in range(2):
        side = np.zeros_like(after)
        for a, b in product(range(2), repeat=2):
            take = (u == a) & (v == b)
            apply = take & unequal
            side[apply] = after[apply] @ (T[b] @ T[a]).T
            side[take & ~unequal] = after[take & ~unequal]
        after[perm] = side
    ans = np.vstack([old[0]*x, after])
    output = G.T @ (probe.origins @ (probe.handoff @ ans))
    lost = 1-np.linalg.norm(output[0])**2
    f = after / old[1:, None]
    mean = probe.weights @ f
    close(output[0], p*x+q*mean, "the retained origin with all refusals")
    close(np.linalg.norm(f, axis=1), 1., "individual names unaffected")
    changes = np.sum(abs(f-x)**2, axis=1)
    cost = probe.weights @ changes
    close(lost, p*q*cost + q*q*(1-np.linalg.norm(mean)**2), "sum of two nonnegative terms")
    close(lost, q*cost - q*q*np.linalg.norm(mean-x)**2, "upper estimate at equality")
    need(np.array_equal(changes > 1e-10, (u != v) & unequal), "every changed old letter")
    for a in range(2):
        d, gap = experiment(S1, S0, T[a] @ x, q)
        where = (u == a) & (u != v) & unequal
        close(changes[where], d, "one-step contrast on the actual preparation")
        need(lost+1e-12 >= p*float(probe.weights[where].sum())*gap, "all packets")
    return {"cost": float(cost), "loss": float(lost)}


def budget(record, tau, g, n):
    """All 148 responses, exact fractions. An entire side may be
    blind over the last k blocks. This is the sharp number of
    corrections that would enable these particular signed readings.
    """
    cap = 0
    exact = Q(0)
    shifted = Q(0)
    for _, _, x, _ in record:
        H = abs(x)*g/tau
        need(H.denominator == 1, "integer discrepancy at the registered price")
        v = tau/g
        # Initial free block plus any additional missing observations.
        extra = max(H-g, 0)
        cap += int(extra)
        exact += v*(g+extra)
        need(v*H <= v*(g+extra) and (extra == 0 or v*(g+extra-1) < v*H), "least missing ranks")
        # No fixed threshold on the positive calibration gap. Let
        # every visible cost shrink with resolution and adjust only
        # the analyst's multiplier, leaving the physical price fixed.
        k = n**3
        c = v/k
        weak = v*g+max(v-k*c, 0)*extra
        spent = c*extra
        shifted += weak+k*spent
    need(shifted == exact, "support and finite tolerance agree at the boundary")
    return {"needed": str(cap), "mean_allowance": str(exact/len(record))}
