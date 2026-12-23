"""Two existing control readings on the actual occupied-word fixture.
No edit to V, to the clock, to the receipt or to the paid exposure.
"""
from itertools import product
import math
import numpy as np
from late import close, need
from earlier import examples, on_words
import phase_word
import role_order
import one_call


def decision(p, r):
    """Optimize the joint reading of the sharp verdict and old preparation.
    The first two axes are e and the equal-control B component. The last
    holds the unequal-control B component. Empty axes are kept with zero mass.
    """
    q = p*p
    a, b = math.sqrt(p), p
    x = np.array([a, b*math.sqrt(1-r), b*math.sqrt(r)])
    y = np.array([-b, a*math.sqrt(1-r), a*math.sqrt(r)])
    X, Y = np.outer(x, x), np.outer(y, y)
    close(X+Y, np.diag([1., 0., 0.])+np.outer(
        [0, math.sqrt(1-r), math.sqrt(r)], [0, math.sqrt(1-r), math.sqrt(r)]), "two inputs")
    close(X @ Y, 0, "old answers alone")
    P = np.diag([0., 0., 1.])
    Q = np.eye(3)-P
    # Both arrays come out of the same physical decision. Probe the
    # effect of announcing which of the two answers to ask for.
    separate = X-Y
    together = P @ separate @ P + Q @ separate @ Q
    close(np.sum(np.abs(np.linalg.eigvalsh(separate))), 2., "full access erases the flag")
    lam = np.linalg.eigvalsh(together)
    err = (2.-np.sum(abs(lam)))/4.
    sharp = (2.-(p-q)*r-math.sqrt((2.-r)**2-4*p*q*r*r))/4.
    close(err, sharp, "optimal joint error")
    need(2*err >= q*r-1e-12, "shared sector lower bound")
    close(x @ P @ y, a*b*r, "overlap on a confirmed counterexample")
    close((x @ P @ y)**2, p*q*r*r, "reverse order cannot disturb a past outcome")
    close(np.trace(P @ X @ P), q*r, "comparison is read earlier")
    # Project on the first origin, then offer the command comparison on
    # the surviving record. The sharp comparison is no longer correct
    # on its signed basis, even though there is no backwards signalling.
    R = np.eye(3)-X
    after = X @ P @ X + R @ P @ R
    close(after[0, 0], 2*p*q*r, "false positives on e after an origin reading")
    need((after[0, 0] > 2e-12) == (r > 0), "unless there was no discrepancy")
    # If a silent swap of an occupied AB pair takes place privately,
    # forgetting the pair exactly gives the same block decomposition.
    def marked(z):
        return np.column_stack((Q @ z, P @ z))
    for v in (x, y):
        A = marked(v)
        close(A @ A.T, Q @ np.outer(v, v) @ Q+P @ np.outer(v, v) @ P, "private record")
        close(A.sum(axis=1), v, "undo on the full public and private word")
    # Active Q8 sign on each of the two controller uses. Contrast is
    # observable on a fixed reference, a passive change would cancel.
    phase = Q-P
    close(y @ phase @ x, -2*a*b*r, "active order signal")
    close((y @ phase @ x)**2, 4*p**3*r**2, "error on the old receiver")
    close((phase @ y) @ (phase @ x), 0, "a known sign can be decoded away")
    need(err >= -1e-13, "nonnegative Helstrom risk")
    return float(max(err, 0.))


def hidden_projection(amplitude):
    """The unnamed flag with no false reports can have total miss one."""
    h = amplitude / np.linalg.norm(amplitude)
    miss = h*h
    close(np.sum(miss), 1., "total misses on signed words")
    # Apply the projector without a 65536-square matrix.
    def remove(x):
        return x - h * np.sum(h*x)
    close(remove(amplitude), 0, "no violation is announced on either old preparation")
    example = np.cos(np.arange(len(h))+.5)
    close(remove(remove(example)), remove(example), "idempotent")
    for i in sorted(set((0, len(h)//2, len(h)-1))):
        word = np.zeros_like(h)
        word[i] = 1.
        click = remove(word)
        close(np.sum(click**2), 1-miss[i], "signed maximum")
        if len(h) > 1:
            need(0 < np.sum(click**2) < 1, "an anonymous click need not name its history")
    return [float(np.min(miss)), float(np.max(miss))]


def check(probe, tables, arithmetic):
    p, q = probe.p, probe.p**2
    add, scale, power, mul = arithmetic
    seq = np.arange(65536)
    w = probe.weights
    need(np.all(w > 0), "strict support of B")
    close(np.sum(w), 1, "no post-selection")
    exponents = np.fromiter((16+bin(x).count("1") for x in seq), dtype=int)
    close(w, p**exponents, "old and new word masses")
    good = np.logical_and.reduce([np.isin(seq >> k & 3, [1, 2]) for k in (2, 4, 6)])
    issued_start = (seq >> 2 & 3) == 1
    checks = []
    for m, inside, wrong, claim, out, counts in tables:
        first = good & issued_start & inside & ((seq >> (6-2*m) & 3) == 2)
        last = first[out]
        mid = seq ^ (257 * (first & ((seq >> 8 ^ seq) & 1 != 0)))
        valid = ((mid >> 8 == 11) == claim)
        diff = first != last
        need(np.array_equal(diff, good & issued_start & inside & valid & wrong &
                            (seq >> 1 & 1 == 1)), "two controls include equal a,c")
        need(np.array_equal(out[out], seq), "old couplings actually return every word")
        need(np.array_equal(diff & ((seq >> 8 ^ seq) & 1 != 0),
                            (out >> 8) != seq >> 8), "the old test is a subevent")
        need((np.sum(diff) > 0) == (counts > 0), "one joint comparison")
        r = float(np.sum(w[diff]))
        exact = add((0, 0), *(scale(int(v), power(j))
                                for j, v in enumerate(np.bincount(exponents[diff])) if v))
        lower = mul(power(2), exact)
        close(r, exact[0]+exact[1]*p, "integer arithmetic in Z[p]", 2e-10)
        close(q*r, lower[0]+lower[1]*p, "weight charged against the two errors", 5e-10)
        err = decision(p, r)
        detail = hidden_projection(np.sqrt(w[diff])) if np.any(diff) else []
        # Routing choices are read directly on an AB target. Retain
        # the same occupied pair at every release, including failures.
        for a in range(4):
            wheel = np.array([0, 2, 1, 3])
            b = np.where(first, wheel[a], a)
            c = np.where(last, wheel[b], b)
            need(np.array_equal(c != a, diff & (a in (1, 2))), "a nontrivial initial state suffices")
        checks.append({"flag_count": int(np.sum(diff)), "mass": exact, "r": r,
                       "optimal_joint": err, "unnamed_miss": detail,
                       "earlier": on_words(w, diff, p),
                       "drift": one_call.occupied(probe, out, first, last),
                       "one_direction": role_order.full(probe, out, first, last, arithmetic),
                       "different_devices": phase_word.full(probe, out, first, last, r)})
    # Exhaustive finite memory test. Both second actions have to return
    # *every* occupied state on equal inputs. Test even non-bijections.
    n = 3
    words = list(product(range(n), repeat=n))
    codes = [(a, b) for a, b in product(words, repeat=2)
             if all(b[a[j]] == j for j in range(n))]
    need(len(codes) == math.factorial(n), "return on every input forces bijections")
    for m in product(codes, repeat=2):
        for j, x, y in product(range(n), range(2), range(2)):
            end = m[y][1][m[x][0][j]]
            need((end != j) == (m[0][0][j] != m[1][0][j] and x != y), "classification")
    # One bad stage can be masked on one extension but never on all
    # extensions containing an idle child at each previous address.
    # An ordinary full binary tree of control histories, one bit per
    # parent on the nonempty extension. Every other child is inactive.
    for mask in range(128):
        def walk(j, bit):
            if j >= 7:
                return bit
            return walk(2*j+1, bit) + walk(2*j+2, bit ^ (mask >> j & 1))
        need((walk(0, 0) == 0) == (mask == 0), "reuse on all prefixes")
    mark = np.array([1, 1, 1, 1])  # first level, both choices change the memory
    twice = mark ^ np.ones_like(mark)  # remove every idle extension at the next level
    need(np.all(mark != 0) and np.all(twice == 0), "idle-child assumption")
    return {"joint_origin": checks, "gates": len(codes)**2, "comparison": tests(p),
            "before_choice": examples(p), "local_sign": phase_word.tests(p),
            "exchange": role_order.program(), "contrast": one_call.random_probes(q)}

def pareto(p, r, ratio):
    """The least sum of the errors on ξ0 and ξ1 at fixed rate tolerance.
    No auxiliary memory restriction, and no demand on individual x.
    """
    q = p*p
    d = ratio*q*r
    a, b = np.sqrt(p), p
    U = np.array([[a, -b], [b, a]])
    F = np.outer([-np.sqrt(d), np.sqrt(r-d)], [-np.sqrt(d), np.sqrt(r-d)])
    G = np.eye(2)-F
    yes = U.T @ F @ U
    e = (b*np.sqrt(r-d)-a*np.sqrt(d))**2
    close(yes[0, 0], e, "orientation minimizes the overlap")
    h = e*(r-e)
    risk = e+2*h/(2-r+np.sqrt((2-r)**2-4*h))
    close(yes[0, 1]**2, h, "off diagonal in the two old states")
    # Exact choice of effects for the two announcements. All four
    # matrices are tested on both bases.
    events = []
    Z = U @ np.diag([1., -1.]) @ U.T
    for event in (F, G):
        values, B = np.linalg.eigh(event)
        need(values.min() >= -1e-12, "contraction")
        A = (B*np.sqrt(np.maximum(values, 0.))) @ B.T
        g, B = np.linalg.eigh(A @ Z @ A)
        H = A @ (B*(g > 0)) @ B.T @ A
        events.append([H, event-H])
    events = np.array(events)
    close(events.sum(axis=(0, 1)), np.eye(2), "all terminal outcomes")
    need(np.linalg.eigvalsh(events).min() >= -1e-12, "positive effects")
    close(events[0].sum(axis=0).diagonal(), [d, r-d], "two target frequencies")
    test = U.T @ events.sum(axis=0) @ U
    close(test[0, 1, 1]+test[1, 0, 0], risk, "Helstrom bound attained")
    # Every two-by-two effect with this diagonal is parametrized by
    # an off-diagonal in a disk. Test real and complex perturbations.
    z = np.sqrt(d*(r-d))*np.outer(np.linspace(0., 1., 6),
                                 np.exp(1j*np.pi*np.arange(20)/10))
    mixed = a*b*(r-2*d)+p*z-q*z.conj()
    need(np.all(abs(mixed)**2 >= h-1e-13), "optimal direction on the full disk")
    need(q*r <= 2*(d+risk)+1e-12, "robust budget")
    if ratio == 1:
        close(risk, 0, "sharp Blackwell threshold")
    return risk


def tests(p):
    q = p*p
    # Stochastic postprocessing of the exact old answer. Check a lower
    # bound over the entire unit square by its two supporting lines.
    u, v = np.meshgrid(np.linspace(0, 1, 41), np.linspace(0, 1, 41))
    primary, secondary = p*u+q*v, q*u+p*v
    grid = 0
    for r in (0., 1e-9, .00010100244937379435, .02, .125, .5, .77, .999, 1.):
        need(np.all(np.maximum(primary, abs(secondary-r)) >= q*r-1e-12),
             "one common decoder")
        close(max(q*r, r-p*r), q*r, "use the same randomized answer on e and B")
        risk = [pareto(p, r, d) for d in np.linspace(0., 1., 21)]
        close(risk[0], 2*decision(p, r), "sharp comparison versus matching its frequencies")
        need(np.all(np.diff(risk) <= 1e-12), "larger tolerance cannot hurt")
        grid += len(risk)
    # Keep the old prefix while appending new B words. Marginalization
    # is exact for each prefix. In contrast, the latest valid format
    # alone becomes rare regardless of the field.
    frozen, latest = 2*p**3, 1.
    for k in range(1, 41):
        frozen *= p+p*p
        latest *= 2*p**3
    close(frozen, 2*p**3, "mass of all continuations of one old question")
    need(latest < 2e-13, "wrong moving questions can pass by dilution")
    return {"attained": grid, "decoder_pairs": u.size, "last": float(latest),
            "continued": float(frozen)}
