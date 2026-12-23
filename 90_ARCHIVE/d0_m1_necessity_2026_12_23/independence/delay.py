"""Five consecutive non-deliveries under the actual P, R, S, g of #334.

The signed preparations are labelled after the public final permutation.
No inverse decoder, artificial erasure or replacement of that permutation
is used. Times refer to first active hits in a monitored repeat.
"""
import contextlib
import io
import json

import numpy as np
import scipy.sparse as sp

from check_access import clock
from late import close, need, ones


def delays(d, old=None):
    p = clock.p
    g, R, S = d["g"], d["R"], d["S"]
    q = sp.diags(1-d["P"].diagonal(), format="csr")
    U = sp.hstack((S, R @ g), format="csr")
    step = q @ U
    n = g.shape[0]-1
    # Select the real columns before g whose physical birth labels
    # AFTER g are (prefix, one of ABAB, ABBA, BAAB, BABA).
    ix = np.arange(n//16)
    suffix = np.array([5, 6, 9, 10])
    words = ix[:, None]*16 + suffix
    pre = g.tocsr().indices[1+words]
    need(np.array_equal(g.tocsc().indices[pre], words+1), "true handoff")
    late = (q @ R @ g)[:, pre.ravel()].tocsr()
    defects, masses = [], []
    for nstep in range(1, 6):
        if nstep > 1:
            late = step @ late
        difference = late[:, ::4] - late[:, 3::4]
        defects.append(float(np.max(np.abs(difference.data), initial=0)))
        weight = np.asarray(late.power(2).sum(axis=0)).reshape(-1, 4)
        masses.append(float(weight.min()))
    need(min(defects[:-1]) > 0.001, "four samples are not five")
    for j in (1, 2, 3):
        close((late[:, ::4]-late[:, j::4]).data, 0., "whole delayed vector")
    need(masses[-1] >= p**17 - 1e-14, "unconditional delayed weight")
    # The old clock's contribution is retained, including its previous g
    # as an interior transition rather than a second closing permutation.
    previous = np.zeros(1)
    if old is not None:
        prior = old["g"].shape[0]-1
        earlier = q @ sp.vstack((old["R"][:, 1:],
                                 sp.csr_matrix((U.shape[0]-old["size"], prior))),
                                format="csr")
        for _ in range(4):
            earlier = step @ earlier
        previous = np.asarray(earlier.power(2).sum(axis=0)).ravel()
    fresh = n//len(previous)
    b = fresh.bit_length()-1-4
    count = np.array([ones(i % (1 << b)) for i in ix])
    mu = p**(b+count)
    expected = p**15*(1-mu) + p**6*mu*previous[ix >> b]
    close(weight, expected[:, None], "all previous names, all four suffixes")
    # Form a coherent preparation on the two equal-B columns. The
    # measured contrast is absolute, not conditioned on a late event.
    a, b = np.sqrt(p), p
    group = late[:, ::4]*a + late[:, 3::4]*b
    profile = np.asarray(group.power(2).sum(axis=0)).ravel()
    signal = profile - a*a*weight[:, 0] - b*b*weight[:, 3]
    close(signal, 2*a*b*expected, "golden coherence on a delayed pair")
    share = signal**2/((2*a*b)**2 * (weight[:, 0] + weight[:, 3]))
    close(share, expected/2, "observable lower bound with arbitrary joint record")
    # One real pair. A later trace preserving first hit cannot distinguish
    # its two identical continuations. Check the entire tail, including Q.
    r = int(np.argmin(expected))
    delayed = late[:, [4*r, 4*r+3]]
    total = np.zeros(2)
    times = []
    for i in range(1, d["ticks"]+1):
        moved = U @ delayed
        hit = d["P"] @ moved
        close((hit[:, 0]-hit[:, 1]).data, 0., "even with all later active rows")
        if hit.nnz:
            times.append(5+i)
        total += np.asarray(hit.power(2).sum(axis=0)).ravel()
        delayed = q @ moved
        if not delayed.nnz:
            break
    need(not delayed.nnz and len(times) > 0, "complete first-hit history")
    close(total, expected[r], "no dropped late rejections")
    # If the five-step record is not made, all original columns of the
    # coherent one-step map remain orthogonal. Full separation is possible.
    plain = (R @ g)[:, pre[r, :]]
    close((plain.T @ plain).toarray(), np.eye(4), "unmonitored control")
    # Moving one of the differing pairs outside the last four can fail.
    shifted = (q @ R @ g)[:, g.tocsr().indices[1+np.array([17, 34])]]
    for _ in range(4):
        shifted = step @ shifted
    edge = np.max(np.abs((shifted[:, 0]-shifted[:, 1]).data), initial=0)
    need(edge > 0.001, "the final positions matter")
    return dict(words=n, groups=len(ix), lower=float(f"{p**17:.12g}"),
                true_min=float(f"{masses[-1]:.12g}"),
                inferred=float(f"{share.min():.12g}"),
                last_before=float(f"{defects[-2]:.12g}"),
                after=float(f"{defects[-1]:.12g}"), later_hits=times)


def main():
    identity = np.arange(4)
    switch = np.array([0, 2, 1, 3])
    base = clock.complete_birth([identity, switch], 1, mode="released")
    grown = clock.complete_birth([identity, identity], 0, base,
                                  (11, [identity, switch], 1), "released")
    out = {"prior": delays(base), "refined": delays(grown, base)}
    for name, tail, changed in (("unchanged", identity, 0), ("altered", switch, 1)):
        port = clock.complete_birth([identity, identity, tail], changed, mode="port")
        out[name] = delays(port)
    return out


if __name__ == "__main__":
    with contextlib.redirect_stdout(io.StringIO()):
        results = main()
    print(json.dumps(results, sort_keys=True))
