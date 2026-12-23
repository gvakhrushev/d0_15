"""A single directed real switch on four successive calls.
The order comparison, the extra mixing word and its integer bill are
exact. Full clock matrices are compared at their stored precision.
"""
from itertools import product
import numpy as np
from late import need, close
from phase_word import Z, U, neg, mv, block


def calibration():
    reports = []
    for s in product(range(2), repeat=2):
        read = {}
        for u, i, b, c in product(range(2), repeat=4):
            rec = (i ^ u, b ^ (u*s[i]), c ^ (u*s[i ^ 1]))
            read.setdefault(rec, set()).add(i ^ b ^ c)
        need(len(read) == 8, "all labelled pairs are possible")
        need(all(len(v) == (1 if s[0] != s[1] else 2) for v in read.values()),
             "unassisted orientation")
        reports.append(sum(len(v) == 2 for v in read.values()))
    # Complex amplitudes may pass the relative test while squaring to I.
    J = np.array([[0, -1], [1, 0]])
    close(J @ J, -np.eye(2), "real exchange")
    close((1j*J) @ (1j*J), np.eye(2), "unfixed complex phase")
    close(J @ (1j*J), (1j*J) @ J, "same relative orientation")
    return reports


def program():
    # Use the first triple of the existing golden word. The physical
    # fourth coordinate is the other high-length arm. No blank.
    results = []
    for d in range(2):  # change sign on C or on D
        seq = {1: d, 2: 1-d, 3: d+2}
        bills = []
        for active in (0, 1):
            ops = [(a, seq[i], seq[j]) for a, i, j in block(active)[:7]]
            for src in range(4):
                x = [Z]*4
                x[src] = U
                for op in ops:
                    x = mv(x, op)
                y = [Z]*4
                y[src] = neg(U) if active and src % 2 == d else U
                need(x == y, "exact diagonal on the four occupied arms")
            charges = []
            sizes = [4, 4, 5, 5]
            for a, i, j in ops:
                dest = sizes.copy()
                dest[i], dest[j] = dest[j], dest[i]
                for m, n in product(range(4), repeat=2):
                    if a and {m, n} <= {i, j}:
                        need(abs(sizes[i]-sizes[j]) == 1, "allowed length pair")
                        power = 1 if m == n else 2
                    elif (m == n and m not in (i, j)) or (not a and {m, n} == {i, j}):
                        power = 0
                    else:
                        continue
                    total = power+sizes[m]+dest[n]
                    need(total % 2 == 0 and total > 0, "positive integer price")
                    charges.append((m, n, total//2))
                sizes = dest
            need(sizes == [4, 4, 5, 5], "including the untouched arm")
            bills.append(charges)
        need(bills[0] == bills[1], "same price for both command values")
        results.append(len(charges))
    return {"ambiguous": calibration(), "arrows": results, "steps": 7}


def full(probe, perm, u, v, arithmetic):
    seq = np.arange(len(perm))
    ac = (seq >> 8 & 1)*2+(seq & 1)
    diff = (ac == 1) | (ac == 2)
    moved = (perm >> 8) != (seq >> 8)
    need(np.array_equal(moved, diff & (u != v)), "old-letter event")
    # The occupied spectator can be borrowed at either command,
    # including the altered second address. Test every possible bit.
    for h in (u, v):
        for toggle in (512, 256, 1):
            # h is indexed on the original word. The second switch
            # acts on the permuted address, not on the original one.
            local = v[perm] if h is v else u
            need(np.array_equal(local, local[seq ^ toggle]), "control independent of triple")
    p = probe.p
    g = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
    w = probe.weights
    old = np.vstack([g[0], np.sqrt(w[:, None])*g[1]])
    close(old[:, 0], probe.before, "real input receiver")
    m = float(w[moved].sum())
    add, scale, power, mul = arithmetic
    costs = np.fromiter((16+bin(int(s)).count("1") for s in seq[moved]), dtype=int)
    mass = add((0, 0), *(scale(int(c), power(j)) for j, c in enumerate(np.bincount(costs)) if c))
    close(mass[0]+mass[1]*p, m, "integer mass of old-letter event", 1e-9)
    for a, b in product((1, -1), repeat=2):
        # Negative control includes arbitrary signs on unused ports.
        x = old[1:].copy()
        for turn in range(2):
            signs = np.ones(len(perm), dtype=int)
            legs = ac.copy()
            for call in (u, v):
                signs *= np.where(call, np.array([-1, a, b, 1])[legs],
                                  np.array([1, -1, 1, -1])[legs])
                legs = np.where(call, np.array([0, 2, 1, 3])[legs], legs)
            need(np.array_equal(legs, ac[perm]), "payload at the actual second address")
            x[perm] = signs[:, None]*x
        z = np.vstack([old[0], x])
        need(np.array_equal(np.abs(z), np.abs(old)), "name powers")
        need(np.array_equal(z[1:, 0] < 0, moved & (a != b)), "same device used forward four times")
        ans = g.T @ (probe.origins @ (probe.handoff @ z))
        r = m if a != b else 0.
        close(ans, np.eye(2)-2*r*np.outer(g[1], g[1]), "original calibrated response after g")
        close(1-ans[0, 0]**2, 4*p*p*r*(1-p*p*r), "loss includes all rejected branches")
        close(ans[0, 1]**2, 4*p**3*r**2, "explicit false answer")
    return {"count": int(moved.sum()), "mass": mass, "r": m,
            "miss": 4*p*p*m*(1-p*p*m), "crossed": 4*p**3*m**2}
