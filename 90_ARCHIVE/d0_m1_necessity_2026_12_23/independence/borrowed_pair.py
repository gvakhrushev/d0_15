"""Two fully paid turns. Use one occupied bit of r as a temporary place
for a. Read only the final, dated rows, after the actual exchange g.

The owner's 8 fresh bits are augmented by one occupied pair on each list.
Their four additional birth rotations are applied below as ordinary
two-dimensional G blocks. The remaining R, P and g come from the clock.
"""
import numpy as np
from late import close, need, ones


def trans(x, i, j, on=True):
    return x ^ (((x >> i ^ x >> j) & 1) * ((1 << i) + (1 << j)) * on)


def angle(probe, out, ix, prob):
    # One signed source at a time. No 2**20 by 2**20 arrays.
    # All prefixes remain fixed. Share a vector of size two inside each.
    import scipy.sparse as sp

    p = probe.p
    g = probe.handoff.tocsr().indices[1:]-1
    need(np.all(g == (np.arange(len(g)) & ~255) +
                ((np.arange(len(g)) & 15) << 4) + ((np.arange(len(g)) >> 4) & 15)),
         "last actual exchange")
    z = (out >> 4).astype(int)
    low = ((out & 3) << 2) + ((out >> 2) & 3)
    end = 16*g[z]+low
    need(np.array_equal((end >> 13), ix >> 13), "earlier prefixes")
    old = ix >> 12
    wt = np.sqrt(prob[ix & 4095])
    cols = np.zeros((end.size, 2))
    cols[end, old & 1] = wt
    cols = cols.reshape(-1, 16, 2)
    v, k = np.array([np.sqrt(p), p]), np.array([-p, np.sqrt(p)])
    extra = np.zeros((probe.old//2, 2, 2))
    for _ in range(4):
        halves = cols.reshape(len(g), -1, 2, 2)
        d = k[0]*halves[:, :, 0] + k[1]*halves[:, :, 1]
        pivots = d.reshape(probe.old//2, -1, 2)
        extra += np.einsum("ijk,ijl->ikl", pivots, pivots)
        cols = v[0]*halves[:, :, 0] + v[1]*halves[:, :, 1]
    rows = np.arange(len(g))
    sources = 2*(rows//512)
    lift = sp.csr_matrix((cols.ravel(), (np.repeat(1+rows, 2),
                         np.column_stack((sources, sources+1)).ravel())),
                         shape=(len(g)+1, probe.old))
    # Check both P and Q from the literal detector.
    def gram(A):
        new = A @ lift
        full = (new.T @ new).toarray()
        pairs = np.arange(probe.old).reshape(-1, 2)
        need(np.count_nonzero(full) <= 2*probe.old, "new rows keep their prefix")
        return full[pairs[:, :, None], pairs[:, None, :]]
    waiting = gram(probe.hidden)+p*extra
    active = gram(probe.retained)+p**2*extra
    changed = old != end >> 12
    rel = np.bincount(old, weights=changed*wt**2).reshape(-1, 2)
    rate = np.sum(rel, axis=1)
    close(rel, rate[:, None]*[p*p, p], "unchanged conditional choice of c")
    loss = rate*(2-rate)
    expected = loss[:, None, None]*np.outer(k, k)
    close(waiting, p*expected, "all delayed power, both signs and cross terms")
    close(active, p*p*expected, "all active power, both signs and cross terms")

    # Old responses Q,R on their previous physical dates. This contraction
    # uses the actual inclusion before g exactly once.
    post = lift[1:, :]
    root = (probe.lift.T @ post).toarray()
    pairs = np.arange(probe.old).reshape(-1, 2)
    prediction = np.eye(probe.old)
    prediction[pairs[:, :, None], pairs[:, None, :]] -= rate[:, None, None]*np.outer(k, k)
    close(root, prediction, "old terminal compression including changed names")
    prior = np.sqrt(p)*k
    prior_loss = np.outer(prior, prior)-np.einsum(
        "i,b,j->bij", prior, (1-rate)**2, prior)
    close(prior_loss, waiting, "the total waiting power misses every error")
    before = probe.handoff.T @ lift
    old_use = probe.old_map @ before[1:, :]
    reference = probe.old_map @ probe.lift
    close(old_use.toarray(), (reference @ root), "all retained old rows, one g")
    deficit = (reference.T @ reference-old_use.T @ old_use).toarray()
    close(deficit[pairs[:, :, None], pairs[:, None, :]], active, "loss by date")
    # Guard against reading the entire old prefix from the unlabelled
    # power. A single signed name, in contrast, is sufficient at a bad prefix.
    close(np.einsum("i,bij,j->b", v, waiting, v), 0, "neutral input")
    positive = np.flatnonzero(rate > 0)
    need(np.all(waiting[positive, 0, 0] > 0) and np.all(waiting[positive, 1, 1] > 0),
         "any signed old input on each affected prefix")
    # Optimize the signed old continuation without fixing J. Endpoints
    # from different source names have disjoint physical support.
    for name, (last, full) in probe.dated.items():
        past = last.toarray()[pairs[:, 0]//2, pairs[:, 1]].copy()
        actual = full.tocsc()
        need(np.all(np.diff(actual.indptr) == 1), "one last row per terminal")
        need(np.array_equal(actual.indices, rows // 512), "literal dates before g")
        sign = actual.data[0]/(k[0]*np.sqrt(probe.cond[0, 0]))
        close(sign**2, p*p if name == "P" else p, "actual scale of the detail")
        close(past**2, sign**2*p, "original B reading")
        coeff = actual.data[end >> 4] * np.sqrt(prob[end & 15] / p**8)
        optimum = np.bincount(old, weights=coeff**2).reshape(-1, 2)
        base = (sign*k)**2
        close(optimum[:, 1], base[1]*(1-p*rel[:, 1]), "sharp single B bound")
        close(optimum[:, 0], base[0]*(1+(1/p**2-1)*rel[:, 0]), "reversed A bound")
        best = coeff/np.sqrt(optimum.ravel()[old])
        close(np.bincount(old, weights=best**2), 1, "normalized extremizers")
        close(np.bincount(old, weights=coeff*best)**2, optimum.ravel(), "attained")
        if len(positive):
            need(np.all(optimum[positive, 1] < base[1]-1e-8) and
                 np.all(optimum[positive, 0] > base[0]+1e-8), "the label matters")
            # Exact old reading on A despite a real error. Use an orthogonal
            # component on two old completions, independently for each prefix.
            j = positive[0]
            h = slice(8192*j, 8192*j+4096)
            direction = np.zeros(4096)
            direction[:2] = best[h][[1, 0]]*[1, -1]
            direction /= np.linalg.norm(direction)
            shrink = np.sqrt(base[0]/optimum[j, 0])
            false = shrink*best[h]+np.sqrt(1-shrink**2)*direction
            close(np.sum(false**2), 1, "unit input with unchanged A reading")
            close(np.sum(coeff[h]*false)**2, base[0], "A can hide the error")
    return int(len(positive)), float(np.max(rate)), float(np.max(waiting))

def verify(probe, tables):
    """Compare the two real traversals of the original F and its inverse.
    The old application marks h_{1-B} only once. Recover that full
    permutation by removing the two outer W operations of previous_letter.
    """
    p = probe.p
    short = np.arange(65536, dtype=np.int32)
    ix = np.arange(1 << 20, dtype=np.int32)
    pop = np.array([ones(i) for i in range(4096)], dtype=np.int32)
    prob = p**(12+pop)
    weights = pop[ix >> 12]+pop[ix & 4095]
    current = ix >> 12
    g = probe.handoff.tocsr().indices[1:] - 1
    good = np.logical_and.reduce([np.isin((short >> k) & 3, [1, 2]) for k in (2, 4, 6)])
    start = (short >> 2) & 3
    rows = []
    for m, inside, wrong, claim, terminal, hits in tables:
        armed = inside & good & (start == 1) & ((short >> (6-2*m) & 3) == 2)
        W = trans(short, 8, 0, armed)
        A = W[terminal[W]]
        b = m ^ ((short >> 1 & 1)*wrong)
        valid = good & ((start ^ (3*(((short >> 8) == 11) != claim))) == 1)
        need(np.array_equal(A, short ^ (valid * (3 << (4+2*b)))), "read the actual turn")
        need(np.array_equal(A[A], short), "the two paid turns are inverse")
        need(np.all((A ^ short) == (A[short ^ 1] ^ (short ^ 1))), "the turn ignores c")
        # Blind repetition and a swap of the lines. A change of line may
        # expose the old error but need not restore both scratch marks.
        need(np.all(terminal[terminal] == short), "blind uncompute")
        effect = terminal[g[terminal]]
        survive = np.sum(((terminal ^ short) & 256 != 0) & ((effect ^ short) & 256 != 0))
        scratch = int(np.sum((g[effect] ^ short) & 240 != 0))

        def turn(x):
            return 16*A[x >> 4]+(x & 15)

        def gate(x):
            return trans(x, 0, 4, armed[x >> 4])

        placed = trans(ix, 12, 0)
        first = gate(placed)
        mid = turn(first)
        second = gate(mid)
        restored = turn(second)
        end = trans(restored, 12, 0)
        need(np.all(first >> 12 == second >> 12), "identical addresses at the two turns")
        need(np.all((ix ^ end) & ~((1 << 12) + 16) == 0), "r and both borrowed marks")
        got = valid[placed >> 4] & inside & (start[placed >> 4] == 1)
        wanted = got & (b[placed >> 4] != m)
        need(np.array_equal(end, trans(ix, 12, 4, wanted)), "decisive signed exchange")
        need(np.all(end[end] == ix), "all words and refusals are still present")
        need(np.all(weights[end] == weights), "the total raw mass on every history")
        active = int(np.sum(current != (end >> 12)))
        need((active > 0) == (hits > 0), "failure iff one admitted interior test is wrong")
        count, top, signal = angle(probe, end, ix, prob)
        need(count == (0 if not hits else 1 if claim else 128), "same affected addresses")
        rows.append({"m": m, "inside": inside, "wrong": wrong, "claim": claim,
                     "first": hits, "cross_survive": int(survive), "cross_scratch": scratch,
                     "complete": active, "prefixes": count, "rate": top, "new_Q": signal})
    mixed = [[int(np.sum((other[g[out]] ^ short) & 256 != 0))
              for *_, other, _ in tables] for *_, out, _ in tables]
    for i, row in enumerate(mixed):
        for j, count in enumerate(row):
            need((count != 0) == (tables[i][-1]+tables[j][-1] > 0),
                 "fixture only: crossed lines")
    return {"borrowed": {"inputs": len(ix), "cases": rows, "crossed": mixed}}
