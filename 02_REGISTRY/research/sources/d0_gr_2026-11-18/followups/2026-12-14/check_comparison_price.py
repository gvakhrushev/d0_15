"""JA. Late queries, joint payment and crossed readouts on NPS2 outputs.

The script checks finite identities, including the Bellman countermodel.
It does not identify the physical price or supply a refining spacetime.
"""
from fractions import Fraction
from itertools import combinations, product
from math import atan2, cos, log, sin, sqrt
from pathlib import Path

import numpy as np

from check_fixed_record import (CX, G, I, X, Z, a, apply, close, k, mul,
                                need, p, prior, rot, tensor, v)
from check_paired_settings import H, arms, ell, mix, nps, ordered, pi

for name, digest in (("check_fixed_record", "d3ffaa3a2a8a87bdb7d3949a0924590aeaf03434"),
                     ("check_paired_settings", "568e04ede788b556cba48fc823432a628098df3e")):
    need(prior.blob(Path(__file__).with_name(name+".py")) == digest, name)


def binary(u):
    return H([1-u, u])


def literal(w, axis, angle, m, separate=False):
    # ref, f, SAM, e, r, second answer, r tail, y tail.
    # SAM selects one of two physical event rotations of the same bank.
    th = atan2(p, a)
    angles = (8*th, 9*th)  # Both Q values lie on the IS24 band.
    joint = np.zeros((2, 2, 2))
    Q = []
    for sign in (1, -1):
        sam = rot(w*sign)@v
        joint += (I+sign*axis)[:, :, None]*sam/(2*sqrt(2))
        Q.append(sum(t*t*(rot(b)@v)[1]**2 for b, t in zip(angles, sam)))
    src = tensor(joint.ravel(), v, v, I[:, 0], v, v)
    gate = np.kron(np.diag([1., 0.]), rot(angles[0]))
    gate += np.kron(np.diag([0., 1.]), rot(angles[1]))
    src = apply(src, gate, 2, 3)
    src = apply(src, CX, 3, 4)
    src = apply(src, Z, 3)
    src = apply(src, rot(angle), 1)
    src = apply(src, CX, 3, 1)
    for _ in range(2):
        src = apply(src, np.linalg.matrix_power(G, m), 5)
        src = apply(src, CX, 1, 5)
    src = apply(src, CX, 3, 1)
    if not separate:
        src = apply(src, CX, 4, 5)
    for head, tail in ((4, 6), (5, 7)):
        for op, loc in ((CX, (head, tail)), (G, (tail,)), (CX, (head, tail))):
            src = apply(src, op, *loc)
    final = src.reshape(16, 2, 2, 2, 2)
    close(final[:, 1, :, 1], 0, "JA1 first invalid")
    close(final[:, :, 1, :, 1], 0, "JA1 second invalid")
    full = np.sum(final**2, axis=(0, 3, 4))
    q = p*p+k*sum(Q)/2
    n_axis = np.trace(axis@rot(angle).T@Z@rot(angle))/2
    eps = sin(2*m*th)**2
    for b in (0, 1):
        prob = [1-q, q][b]
        close(full[b].sum(), prob, "JA1 AD1")
        close(full[b, 1 if separate else 1-b],
              eps*(prob/2-n_axis*(Q[0]-Q[1])/4), "JA2/11 comparison")
    return full, Q[0]-Q[1], eps, n_axis


def comparison():
    C = np.array([[.17, 2.6], [1., 5.1]])
    for m, axis, angle in product((1, 2, 7), (X, Z), (.0, .36, np.pi/4)):
        h = .0001
        plus, delta, eps, n = literal(h, axis, angle, m)
        minus = literal(-h, axis, angle, m)[0]
        close(plus.sum(0), minus.sum(0), "JA3 second law")
        close(plus.sum(1), minus.sum(1), "JA3 first law")
        L = log((2-eps)/eps)/ell
        for rate in (1., 2.):
            def price(tab):
                return np.sum(tab*C)-rate*H(tab)
            slope = (price(plus)-price(minus))/(2*h)
            close(slope, eps*n*delta/(2*h)*(rate*L-mix(C)), "JA6", 1.e-8)
        d = .91
        q = plus[1].sum()
        u = eps/2
        x = -eps*delta/(4*np.array([1-q, q]))
        grad = lambda t: log((1-t)/t)/ell
        close(grad(u), L, "JA10")
        close(mix(-np.log(literal(0., axis, angle, m)[0])/ell), L,
              "JA10 leaf surprises")
    for w in (.019, -.27, .44):
        for m in (1, 2):
            for centers in ([-d, 0., d], [2*k*k-1, k, 1.]):
                lo, mid, hi = centers
                t = (hi-mid)/(hi-lo)
                T = 2*np.array([t, -1., 1-t])
                prob = []
                for center in centers:
                    P, delta, eps, _ = literal(w, Z, np.arccos(center)/2, m, True)
                    prob.append(P[:, 1]/P.sum(1))
                p0, p1 = P.sum(1)
                u = eps/2
                x = -eps*delta/(4*np.array([p0, p1]))
                close(prob, u+np.outer(centers, x), "JA11")
                fee = np.array([[.1, 2.], [8., 7.]])
                table = fee[:, 0]+np.array(prob)*(fee[:, 1]-fee[:, 0])
                table += np.array([4., .8, 11.])[:, None]
                close(np.dot(T, table[:, 1]-table[:, 0]), 0., "JA12 mixed difference")
                B = -np.einsum("i,ij->j", T, [[binary(y) for y in row] for row in prob])
                need(p0 > p1, "JA14 signed domain")
                need(B[1] > B[0] > 0, "JA13 strict order")
                if mid == 0:
                    need(B[1]-B[0] >= eps**2*d*d*delta**2*(p1**-2-p0**-2)/(4*ell)
                         -1.e-13, "JA14")
    # Separate herald. Full law includes the herald, so no large log slope.
    for eps in (.1, .001):
        def herald(z):
            return H([1-eps, eps*(.5-z), eps*(.5+z)])
        close(herald(.03), herald(-.03), "separate herald control")


def bellman(tab, saved, blocks, length_cost):
    """Use every positive leaf, with no renormalization by setting.

    The tree order is a, (r,z) for each block, b, then all the bits of w.
    Each bit denotes its complete word 0 or 10. The forced tail after 1
    carries no further information. Its cost is included in that edge.
    """
    nw = tab.shape[-1]
    need(nw > 1 and (nw & (nw-1)) == 0, "binary late records")
    mass = np.empty((2, 4**blocks, 2, nw**blocks))
    order = [i for i in range(3*blocks) if i % 3 != 2] + list(range(2, 3*blocks, 3))
    for first, second in arms:
        repeats = tensor(*([tab[first, second].ravel()]*blocks))
        joint = repeats.reshape((2, 2, nw)*blocks).transpose(order)
        mass[first, :, second, :] = (pi[first]*pi[second] *
                                      joint.reshape(4**blocks, nw**blocks))
    close(mass.sum(), 1., "one complete tree")
    leaf = mass.ravel()
    f = np.zeros_like(leaf)
    action = np.zeros_like(leaf)
    gross = np.zeros_like(leaf)
    costs = length_cost*np.array([1., 2.])
    # Bellman (3)-(4) with f(leaf)=0. Keep all unvisited leaves at zero mass.
    for depth in reversed(range(leaf.size.bit_length()-1)):
        edge = leaf.reshape(2**depth, 2, -1).sum(axis=2)
        parent = edge.sum(axis=1, keepdims=True)
        cond = np.divide(edge, parent, out=np.zeros_like(edge), where=parent > 0)
        surprise = -np.log(cond, out=np.zeros_like(cond), where=cond > 0)/ell
        entropy = np.sum(cond*surprise, axis=1)
        next_f = f.reshape(-1, 2)
        f = 2*entropy+np.sum(cond*(next_f-costs), axis=1)
        gain = costs-surprise+f[:, None]-next_f
        close(np.sum(cond*gain, axis=1), entropy, f"GAIN at every prefix {depth}")
        action.reshape(len(f), 2, -1)[:] += (costs-gain)[:, :, None]
        gross.reshape(len(f), 2, -1)[:] += costs[:, None]
        if depth == 1+2*blocks:
            close(cond, pi, "independent b for every a,r,z prefix")
            close(entropy, H(pi), "GAIN at b")
            # Independently recover each conditional continuation value
            # from all future leaves, without the backward recurrence.
            given = leaf.reshape(len(f), 2, -1)/edge[:, :, None]
            terms = -np.log(given, out=np.zeros_like(given), where=given > 0)/ell
            late_cost = length_cost*np.array(
                [blocks*(nw.bit_length()-1)+bin(i).count("1")
                 for i in range(given.shape[-1])])
            future = np.sum(given*(2*terms-late_cost), axis=-1)
            close(next_f, future, "Bellman on every a,r,z,b prefix")
            # Average only after the individual prefix checks. In particular,
            # E[max(0,-I_b)] must be computed before summing out r,z.
            credit = (edge*gain).reshape(2, -1, 2).sum(axis=1)/np.outer(pi, pi)
            negative = np.sum(edge*np.maximum(-gain, 0.))
            close(mix(-credit), blocks*saved, "JA19 signed response")
            need(2*p**4*abs(mix(credit)) <= H(pi)+2*negative+1.e-11, "JA20")
    close(f[0], 2*H(leaf)-np.sum(gross*leaf), "Bellman root")
    live = leaf > 0
    close(action[live]+f[0], -np.log(leaf[live])/ell, "BORN log ratio on every leaf")
    weights = np.zeros_like(leaf)
    weights[live] = np.exp(-ell*action[live])
    close(log(weights.sum())/ell, f[0], "global normalizer")
    close(weights/weights.sum(), leaf, "BORN on the complete tree")
    return negative


def repeated_prefix(tab, signal):
    """Amplify the signed gain on the original NPS2 channel.

    At a=0 each (r,z) fixes K. The two orders have identical entropy
    and expected length. Thus for every such prefix the continuation
    value is additive over blocks, with no need to enumerate 32 blocks.
    """
    blocks = 32
    future = []
    for r, z in arms:
        law = tab[0, :, r, z]
        cond = law/law.sum(axis=1, keepdims=True)
        length = np.array([2., 3., 3., 4.])
        close(cond[0]@length, cond[1]@length, "same expected NPS2 length")
        future.append(np.array([2*H(row)-row@length for row in cond]))
    close(future, future[0], "same value on every early prefix at a=0")
    f = blocks*future[0]
    credit = -np.log(pi)/ell + np.dot(pi, f)-f
    close(credit[1], 2-2*pi[0]*blocks*signal, "signed b=1 gain on NPS2")
    close(credit@pi, H(pi), "GAIN at repeated prefix")
    if signal > 1/(pi[0]*blocks):
        need(credit[1] < 0, "negative gain on the whole a=0,b=1 arm")


def additional_records(joint, saved):
    """JA23. joint[a,b,r,z,w,K] precedes the final classical counter."""
    # K is not read here. These are the laws available to the counter.
    visible = joint.sum(axis=3)
    close(visible[0], visible[1], "same r,w,K without z")
    hk = H(visible[0, 1])-H(visible[0, 1].sum(axis=-1))
    need(hk > 0, "K retains uncertainty at b=1")
    close(hk-H(visible[0, 0])+H(visible[0, 0].sum(axis=-1)), saved,
          "JA17 residual conditional information")
    # Kernels depend only on b,w,K. Include a genuine random function of w.
    nw = joint.shape[4]
    post = np.zeros((2, nw, 2, 3))
    post[..., 0] = (np.arange(nw)[:, None]+1)/(nw+1)
    post[..., 1] = 1-post[..., 0]

    def reveal(left, right):
        # Report K or an erasure. Keep the erasure in the same alphabet.
        need(min(left, right) >= -1.e-12 and max(left, right) <= 1+1.e-12,
             "disclosure rates in the probability interval")
        eta = np.clip(np.array([left, right]), 0., 1.)
        channel = np.zeros_like(post)
        channel[:, :, :, :2] = eta[:, None, None, None]*np.eye(2)
        channel[..., 2] = 1-eta[:, None, None]
        return channel

    for kernel, expected in ((post, saved), (reveal(1, 0), hk),
                             (reveal(0, 1), saved-hk), (reveal(1, 1), 0.),
                             (reveal(0, saved/hk), 0.)):
        close(kernel.sum(axis=-1), 1., "late kernel normalized")
        full = joint[..., None]*kernel[None, :, None, None, :, :, :]
        # The real late record contains w,C. K is latent unless copied to C.
        records = full.sum(axis=5)
        accessible = records.sum(axis=3)
        close(accessible[0], accessible[1], "same late observation law")
        entropy = np.zeros((2, 2))
        for i, j in arms:
            row = records[i, j]
            entropy[i, j] = H(row)-H(row.sum(axis=(2, 3)))
        conditional = []
        for b in (0, 1):
            rwkc = full[0, b].sum(axis=1)
            conditional.append(H(rwkc.sum(axis=2))+H(rwkc.sum(axis=3)) -
                               H(rwkc)-H(rwkc.sum(axis=(2, 3))))
        close(2*mix(entropy), saved+conditional[0]-conditional[1], "JA23")
        close(2*mix(entropy), expected, "JA23 disclosure and cancellation")
    if nw == 4 and saved > 1.e-9:
        need(0 < saved/hk < 1, "partial disclosure suffices for cancellation")


def kl(lhs, rhs):
    """KL in golden units on the positive support of the first law."""
    close(lhs.sum(), 1., "KL first law")
    close(rhs.sum(), 1., "KL second law")
    need(lhs.min() >= 0 and rhs.min() >= 0, "KL nonnegative laws")
    live = lhs > 0
    if np.any(rhs[live] == 0):
        return np.inf
    return np.sum(lhs[live]*np.log(lhs[live]/rhs[live]))/ell


def effective_price(P, saved):
    """JA24–26. One actual arm a=b=0. X has axes r,z,w."""
    rz = P.sum(axis=2, keepdims=True)
    rw = P.sum(axis=1, keepdims=True)
    r = rz.sum(axis=1, keepdims=True)
    Q = rz*rw/r
    close(Q.sum(axis=2, keepdims=True), rz, "JA24 r,z marginal")
    close(Q.sum(axis=1, keepdims=True), rw, "JA24 r,w marginal")
    close(kl(P, Q), saved, "JA24 conditional information")
    close(H(Q)-H(P), saved, "JA24 entropy difference")

    # Extra C is either an exact copy of K or a noisy copy using a fresh
    # golden bit. The thermal sum contains only available X,C extensions.
    key = np.bitwise_xor.outer(np.arange(2), np.arange(2))[:, :, None]
    copy = np.eye(2)[key]
    rng = np.random.default_rng(33424)
    split = rng.normal(size=rz.shape)+rng.normal(size=rw.shape)
    prices = {"joint": rng.normal(size=P.shape), "split": split,
              "Q": -np.log(Q)/ell}
    if np.all(P > 0):
        prices["P"] = -np.log(P)/ell
    else:
        need(np.isinf(kl(Q, P)), "no finite reverse divergence off support")
    for channel in (copy, p*copy+p*p*(1-copy)):
        complete = P[..., None]*channel
        # Exact full BORN includes the conditional C law as well. In this
        # control the action exists only at genuinely positive leaves.
        live = complete > 0
        exact = -np.log(complete, where=live, out=np.zeros_like(complete))/ell
        actual = np.exp(-ell*exact, where=live, out=np.zeros_like(complete))
        close(actual.sum(axis=-1), P, "JA24 true support reproduces X")
        close(kl(complete, actual), 0., "JA24 matched full BORN")
        if np.all(P > 0):
            delta = np.sum((P-Q)*np.log(actual.sum(axis=-1)))/ell
            need(delta >= saved-1.e-12, "JA25 full BORN cost lower bound")
        # Comparison laws with strictly positive X require extensions at
        # each X. They need not agree with the conditional Born probabilities.
        support = np.broadcast_to(channel > 0, complete.shape)
        need(np.all(support.any(axis=-1)), "available extension at every X")
        for name, price in prices.items():
            # Choose an independent thermal conditional law on that support.
            raw = rng.uniform(.2, 1.7, size=complete.shape)*support
            conditional = raw/raw.sum(axis=-1, keepdims=True)
            action = price[..., None]-np.log(conditional, where=support,
                                             out=np.zeros_like(raw))/ell
            weight = np.exp(-ell*action, where=support, out=np.zeros_like(raw))
            eff = -np.log(weight.sum(axis=-1))/ell
            close(eff, price, "JA24 thermal contraction over real extensions")
            T = weight/weight.sum()
            tx = T.sum(axis=-1)
            kl_c = sum(P[x]*kl(complete[x]/P[x], T[x]/tx[x])
                       for x in np.ndindex(P.shape) if P[x] > 0)
            close(kl(complete, T), kl(P, tx)+kl_c, "JA24 full KL chain rule")
            if np.all(channel > 0):
                need(kl_c > 1.e-6, "stochastic extension contributes to KL")
            else:
                close(kl_c, 0., "literal copy adds no conditional KL")
            defect = np.sum((Q-P)*eff)
            close(kl(P, tx), saved+kl(Q, tx)-defect, "JA25 full price identity")
            if name == "split":
                close(defect, 0., "JA25 arbitrary separate tariffs")
                need(kl(P, tx) >= saved-1.e-12, "JA25 lower bound")
            if name == "Q":
                close(tx, Q, "JA25 optimal separate law")
                close(kl(P, tx), saved, "JA25 sharp bound")
            if name == "P":
                close(tx, P, "JA25 actual visible law")
                close(defect, saved+kl(Q, P), "JA25 two divergences")
                need(defect >= saved-1.e-12, "JA25 necessary price change")

    if not np.all(P > 0):
        return
    # Swap z in two independent copies only when both r values agree.
    # Measure the increase per copy, retaining the full paired distribution.
    paired = np.multiply.outer(P, P)
    swapped = paired.copy()
    for bit in (0, 1):
        swapped[bit, :, :, bit] = paired[bit, :, :, bit].transpose(2, 1, 0, 3)
    first = swapped.sum(axis=(3, 4, 5))
    second = swapped.sum(axis=(0, 1, 2))
    close(first, second, "JA26 symmetry of both copies")
    close(first, P+r*(Q-P), "JA26 actual swap law")
    close(first.sum(axis=2, keepdims=True), rz, "JA26 preserved r,z law")
    close(first.sum(axis=1, keepdims=True), rw, "JA26 preserved r,w law")
    close(np.sum((first-P)*split), 0., "JA26 separate tariff invariant")
    gain = np.sum((first-P)*prices["P"])
    close(2*gain, kl(swapped, paired), "JA26 total cost of the permutation")
    need(gain >= r.min()*saved-1.e-12, "JA26 per-copy lower bound")


def deferred_readout():
    """JA37 on the entire live input. A premature read need not commute."""
    basis = np.eye(2)
    proj = [np.diag(bit) for bit in basis]
    tail = []
    for z in range(2):
        psi = tensor(basis[z], v)
        for op, sites in ((CX, (0, 1)), (G, (1,)), (CX, (0, 1))):
            psi = apply(psi, op, *sites)
        tail.append(psi.reshape(2, 2)[z])
    close(tail[0], G@v, "JA37 unsampled zero tail")
    close(tail[1], basis[0], "JA37 measured one tail")
    # The late instrument acts on a different wire. Work with unnormalized
    # maps, including their action on every input of the passive reference.
    for z, flag, outcome in product(range(2), repeat=3):
        x = z ^ flag
        U = tensor(X if flag else I, I, I)
        W = tensor(I, proj[outcome]@G, I)
        Pz, Px = (tensor(proj[j], I, I) for j in (z, x))
        close(mul(mul(U.T, Px), mul(U, W)), mul(W, Pz), "JA37 same labelled instrument")
        close(np.linalg.matrix_power(G, 2*(x-z))@tail[x], tail[z],
              "JA37 conditional tail recovery")
        wrong = tensor(G, proj[outcome], I)
        need(np.linalg.norm(mul(Pz, wrong)-mul(wrong, Pz)) > .1, "JA37 disturbed S")


def coding_price(single, tv):
    """JA33–36. Fixed r=1 per block, exactly two paid bits for the pair."""
    close(single.sum(axis=1), .5, "JA33 uniform z")
    need(single.min() > 0, "JA33 full conditional support")
    L = np.array([i-j for i, j in arms])
    one = [np.sum(single*np.array([[-1], [1]])*(sign*L < 0))
           for sign in (1, -1)]
    close(sorted(one), [-tv/2, tv/2], "JA36 one-address code orientations")

    # Rows z1,z2 and columns w1,w2. Every column has all four rows.
    joint = np.kron(single, single)
    pw = joint.sum(axis=0)
    close(joint.sum(axis=1), .25, "JA33 uniform two-bit input")
    m = 2
    z = np.arange(2**m)
    maps = np.array(list(product(z, repeat=len(z))))
    # Counting the possible preimages at each (message,w) also tests
    # decoders that use w when the encoder cannot.
    counts = np.einsum("izb,zw->ibw", np.eye(len(z))[maps], joint > 0)
    valid = counts.max(axis=1) <= 1
    perms = maps[valid[:, 0]]
    need(np.all(valid == valid[:, :1]) and len(perms) == 24,
         "JA33 exactly 24 decodable maps in each column")
    close(np.sort(perms, axis=1), z, "JA33 every code is a permutation")

    # All early costs and the optimum at each observed w.
    z1, z2 = z//2, z%2
    fee = z1+z2+.7*z1*z2
    cost = np.einsum("iz,zw->iw", fee[perms], joint)
    early = cost.sum(axis=1)
    close(early, fee.mean(), "JA33 same price for every early code")
    best = perms[cost.argmin(axis=0)].T
    late = np.take_along_axis(joint, np.argsort(best, axis=0), axis=0)
    close(np.sum(fee[:, None]*late, axis=0), cost.min(axis=0), "JA34 late optimum")
    gain = early-cost.min(axis=0).sum()

    # The fixed JA29 code is available without optimizing by field.
    flip = (1-2*z2[:, None])*np.kron(L, L) < 0
    fixed = z[:, None] ^ (2*flip)
    close(np.take_along_axis(fixed, fixed, axis=0), z[:, None], "JA34 inverse")
    saved = fee.mean()-np.sum(fee[fixed]*joint)
    close(saved, (1+.7/2)*tv**2/2, "JA34 joint tariff on JA29")
    need(np.all(gain >= saved-1.e-12), "JA34 late versus all early codes")
    if tv < 1.e-12:
        close(gain, 0., "JA34 no informational advantage")

    # Couple each next message bit to a fair bit given its prefix and w.
    # The prefix mass times the conditional TV is the mismatch probability.
    ref = np.broadcast_to(pw/len(z), joint.shape)
    info = kl(joint, ref)
    close(kl(late, ref), info, "JA35 conditional permutations preserve KL to uniform")
    mismatch = divergence = 0.
    coupling = pw[None, None, :]  # late prefix, fair prefix, w
    for depth in range(m):
        edge = late.reshape(2**depth, 2, -1, len(pw)).sum(axis=2)
        fair = np.broadcast_to(edge.sum(axis=1, keepdims=True)/2, edge.shape)
        step = np.abs(edge-fair).sum()/2
        part = kl(edge, fair)
        need(step**2 <= ell*part/2+1.e-12, "JA35 conditional Pinsker")
        # Match as much mass as possible along the diagonal for each prefix.
        cond = edge/edge.sum(axis=1, keepdims=True)
        kernel = np.stack([np.minimum(cond, .5), np.maximum(cond-.5, 0.)], axis=2)
        kernel[:, 1] = kernel[:, 1, ::-1].copy()
        coupling = np.einsum("ijw,iabw->iajbw", coupling, kernel).reshape(
            2**(depth+1), 2**(depth+1), -1)
        mismatch += step
        divergence += part
    close(coupling.sum(axis=1), late, "JA35 late marginal")
    close(coupling.sum(axis=0), ref, "JA35 independent fair marginal")
    hamming = (np.abs(z1[:, None]-z1)+np.abs(z2[:, None]-z2))
    close(np.sum(coupling.sum(axis=2)*hamming), mismatch, "JA35 coupled Hamming cost")
    close(divergence, info, "JA35 KL chain rule")
    need(np.all(gain <= 1.7*mismatch+1.e-12), "JA35 joint tariff Lipschitz bound")
    need(mismatch <= sqrt(m*ell*max(0., info)/2)+1.e-12, "JA35 sequential upper bound")

    # Countercontrol. If an external K1 reaches the decoder, a non-injective
    # early encoder can always send (0,z2) with the same two paid slots.
    key = 1 ^ z1
    close(2*(1 ^ key)+z2, z, "JA36 external key restores all four rows")
    need(not np.any(valid[np.all(maps == z2, axis=1)]), "JA36 collisions without key")
    need(fee[z2].mean() < early.min(), "JA36 free side key breaks early bound")


def final_readout(law, bits, target, tv):
    """READOUT on arm 00. Two independent pairs share one late question q=u XOR v."""
    active = (bits[0] == 1) & (bits[4] == 1)
    # Contract each pair to silence, 0, or 10. The target is the actual
    # JA29 result, before choosing the question, even when it is a tie.
    pair = np.bincount(np.where(active, 1+target, 0), weights=law.ravel())
    rate = (2*p**3)**2
    close(pair.sum(), 1., "READOUT complete pair")
    close(pair[0], 1-rate, "READOUT no letter on inactive pair")
    close(pair[2], rate*(1-tv**2)/2, "READOUT active target")

    # F includes every 0/10 length plus a joint surcharge on two 10s.
    # D maps a physical word to its meaning and is fixed before the draw.
    def tariff(m, words):
        ones = np.array([bin(x).count("1") for x in words])
        return m+ones+.7*(ones == 2)

    delta = 0.
    for m, decoder in enumerate(([0], [1, 0], [2, 0, 1, 3])):
        D = np.array(decoder)
        words = np.arange(2**m)
        close(np.sort(D), words, "READOUT fixed bijection")
        fee = tariff(m, words)
        if m == 0:
            close(fee, 0., "READOUT empty word")
        # Sum both activation patterns when exactly one pair contributes.
        weight = np.zeros_like(fee)
        for i, j in product(range(3), repeat=2):
            heads = [code-1 for code in (i, j) if code]
            if len(heads) == m:
                x = sum(bit << k for k, bit in enumerate(heads))
                weight[x] += pair[i]*pair[j]
        close(weight.sum(), (2 if m == 1 else 1)*rate**m*(1-rate)**(2-m),
              "READOUT activation mass")
        # The two comparisons against zero are prepared before q. No
        # late encoder can use a different word with this fixed decoder.
        literal = np.stack([words, words[::-1]])
        refs = D[literal]
        required = np.argsort(D)[refs]
        close(required, literal, "READOUT unique words for both references")
        gap = np.sum(weight*(fee[required[1]]-fee[required[0]]))
        close(gap, weight.sum()*(m+.7*(m == 2))*tv**2, "READOUT nonlinear gap")
        delta += gap
        # If the decoder can see q, both encoders can transmit T.
        same = np.stack([words, words])
        decoded = np.stack([D[same[0]], D[(2**m-1) ^ same[1]]])
        close(decoded, refs, "READOUT q side input restores both meanings")
        close(fee[same[0]], fee[same[1]], "READOUT q side input erases the gap")
        if m:
            need(np.all(D[same[1]] != refs[1]), "READOUT fails without q")
    close(delta, (2*rate+.7*rate**2)*tv**2, "READOUT joint price on 00")
    need(delta >= 2*rate*tv**2-1.e-12, "READOUT monotone lower bound")

    # JA40-44. The two inputs have the golden law. Their XOR does not.
    prior_uv = np.outer(pi, pi)
    parity = np.array([[0, 1], [1, 0]])
    close(prior_uv[parity == 1].sum(), 2*p**3, "JA40 parity weight")
    def odds(m):
        return np.log(m[0, 0]*m[1, 1]/(m[0, 1]*m[1, 0]))/(2*ell)

    def mixed_cost(a):
        return (a[0, 1]+a[1, 0]-a[0, 0]-a[1, 1])/2

    # Use the full four-way sum with distinct extra completions in each
    # arm. Recover the same odds without assuming any law on prefixes.
    fixed = -np.log(prior_uv)/ell
    splits = np.array([[.8, .35], [.6, .25]])
    suffix = np.stack([splits, 1-splits], axis=2)
    # Matching both marginals does not imply factorization.
    correlated = prior_uv+.025*(1-2*parity)
    close(correlated.sum(axis=0), pi, "JA40 first marginal")
    close(correlated.sum(axis=1), pi, "JA40 second marginal")
    need(odds(correlated) > 0, "JA40 hidden correlation")
    # Work on two active pairs, including both possible orders.
    m = 2
    words = np.arange(2**m)
    weight = np.kron(pair[1:], pair[1:])
    fee = tariff(m, words)
    adjusted = 0.
    for x in words:
        f = np.array([fee[x], fee[(2**m-1) ^ x]])[parity]
        full = f + fixed + np.array([[.25, .4], [.6, .2]])
        micro = np.exp(-ell*full[:, :, None])*suffix
        mass = micro.sum(axis=2)
        residual = -np.log(mass)/ell-f-fixed
        close(odds(mass)-mixed_cost(residual), mixed_cost(f), "JA41 odds")
        mean = -np.log(micro).mean(axis=2)/ell
        rhs = mean-f-fixed-log(2)/ell
        need(np.all(residual <= rhs+1.e-12), "JA42 cross-entropy bound")
        close(rhs-residual, -np.log(4*splits*(1-splits))/(2*ell), "JA42 KL")
        # JA44. Paying the exact surplus restores the two independent bits.
        surplus = f.max()-f
        compensated = np.exp(-ell*(fixed+f+surplus))
        close(compensated/compensated.sum(), prior_uv, "JA44 same address law")
        close(surplus[0, 0], max(0., mixed_cost(f)), "JA44 diagonal excess")
        adjusted += weight[x]*mixed_cost(f)
    close(adjusted, weight.sum()*(2+.7)*tv**2, "JA44 two active pairs")

    # A constant T=00 gives a spurious positive contrast.
    constant = tariff(2, [0, 3])
    false_gap = constant[1]-constant[0]
    need(false_gap > 0, "READOUT constant T gives a false signal")
    active_pair = law.ravel()[active]/rate
    prefix = np.kron(active_pair, active_pair)
    raw = (prior_uv*np.exp(-ell*constant[parity]))[:, :, None]*prefix
    joint = raw.sum(axis=2)/raw.sum()
    close(odds(joint), false_gap, "READOUT global normalization detects price")
    separate = prior_uv[:, :, None]*raw/raw.sum(axis=2, keepdims=True)
    close(separate, prior_uv[:, :, None]*prefix, "READOUT separate sums hide price")
    close(odds(separate.sum(axis=2)), 0., "READOUT erased signal")
    need(joint[parity == 1].sum() < 2*p**3, "READOUT incorrect independent inputs")


def crossed_heads(plus, minus):
    """Local-fee control. Four independent NPS2 heads and two selectors."""
    def pair(power):
        prob, residual = nps(power)
        # Retain event and first tail amplitudes. The head is still live.
        original = (np.sqrt(prob[:, None])*residual).ravel()
        blank = G.T@v
        close(blank, I[:, 0], "local-fee control clean target")
        # Use the exact zero from G^t v to keep forbidden branches dark.
        state = apply(tensor(original, I[:, 0], v), CX, 0, 3)
        # The copy has its own 0/10 tail. No readout of the other banks.
        for gate, loc in ((CX, (3, 4)), (G, (4,)), (CX, (3, 4))):
            state = apply(state, gate, *loc)
        block = state.reshape(2, 4, 2, 2).transpose(0, 2, 1, 3)
        close(block[0, 1], 0., "local-fee control copy of zero")
        close(block[1, 0], 0., "local-fee control copy of one")
        close(block[1, 1, :, 1], 0., "local-fee control no 11 on copy")
        for h in range(2):
            close(block[h, h], np.outer(original.reshape(2, 4)[h],
                                        (G@v if h == 0 else I[:, 0])),
                  "local-fee control old branch retained coherently")
        return prob, block.ravel()

    P, pos = pair(plus)
    M, neg = pair(minus)
    # Banks +0,+1,-0,-1. Keep original and copy axes of each until the
    # two local settings specify the four actual projectors.
    state = tensor(pos, pos, neg, neg).reshape((2, 2, 8)*4)
    dist = np.empty((2, 2, 4, 4))
    work = np.empty((2, 2))
    cross = np.empty((2, 2))
    entropy = np.empty((2, 2))
    exposed = np.empty((2, 2, 16))
    left = np.array([[.2, .3, .5, 2.4], [1.3, .1, .7, .4]])
    right = np.array([[.1, .7, .3, 1.6], [.8, .1, .4, .5]])
    for a0, b0 in arms:
        axes = [3*a0, 3*(2+a0), 3*b0+1, 3*(3-b0)+1]
        rest = [i for i in range(state.ndim) if i not in axes]
        cols = state.transpose(axes+rest).reshape(4, 4, -1)
        row = dist[a0, b0] = np.sum(cols**2, axis=2)
        close(row.sum(axis=1), np.kron(P, M), "local-fee control left local law")
        close(row.sum(axis=0), np.kron(P, M), "local-fee control right local law")
        p2 = np.diag(P) if a0 == b0 else np.outer(P, P)
        m2 = np.outer(M, M) if a0 == b0 else np.diag(M)
        close(row, np.kron(p2, m2), "local-fee control one shared head")
        entropy[a0, b0] = H(row)
        work[a0, b0] = np.sum(row*(left[a0, :, None]+right[b0]))
        # Hostile controls. Charge for unequal plus reports, or read every
        # original head, including the one not represented on either line.
        cross[a0, b0] = row[:2, 2:].sum()+row[2:, :2].sum()
        all_axes = axes+[i for i in (0, 3, 6, 9) if i not in axes]
        fine = state.transpose(all_axes+[i for i in rest if i not in all_axes])
        leaves = np.sum(fine.reshape(2**len(all_axes), -1)**2, axis=1)
        live = leaves[leaves > 0]
        need(len(live) == 16, "local-fee control exposed head count")
        exposed[a0, b0] = np.sort(live)
        close(exposed[a0, b0], np.sort(tensor(P, P, M, M)), "local-fee control exposed law")
        close(H(live), 2*(H(P)+H(M)), "local-fee control all heads remove contrast")
    signal = H(P)-H(M)
    close(mix(entropy), signal, "local-fee control mixed registered entropy")
    close(mix(work), 0., "local-fee control nonlinear separate fees")
    close(mix(cross), 2*P.prod(), "local-fee control extra joint charge")

    def derivative(record, cost):
        def price(t):
            u = np.array([-p, a])
            omega = (cos(t)*np.outer(v, v)+sin(t)*np.outer(u, u))**2
            full = omega[:, :, None]*record.reshape(2, 2, -1)
            return np.sum(omega*cost)-H(full)
        step = 1.e-5
        return (price(step)-price(-step))/(2*step)

    slope = derivative(dist, work)
    close(slope, 4*p**3*signal, "local-fee control IX5 derivative of W-H", 1.e-8)
    close(derivative(exposed, work), 0., "local-fee control all heads destroy response", 1.e-8)
    changed = derivative(dist, work+cross)
    close(changed, slope-8*p**3*P.prod(), "local-fee control joint charge changes slope", 1.e-8)
    need(changed < 0, "local-fee control joint charge overrides positive or null slope")
    if plus == minus:
        close(slope, 0., "local-fee control equal-bank null", 1.e-8)
    else:
        need((minus-plus)*slope > 0, "local-fee control opposite slopes on reversed orders")
    return slope


def parity_state(s):
    """Four IX1 pairs and two parity targets before any registration."""
    exact = np.array([a, 0., 0., p])
    close(CX@tensor(v, G.T@v), exact, "JA45 IX1 pair")
    close(G.T@v, I[:, 0], "JA45 blank parity target")
    state = tensor(exact, exact, exact, exact, I[:, 0], I[:, 0])
    for i in range(2):
        state = apply(state, CX, 1+2*i, 8+i)
        state = apply(state, CX, 5+2*(i ^ s), 8+i)
    return state


def parity_archive():
    """IX1 parities, registered before selecting either half for readout."""
    odd = 2*pi.prod()
    hc = binary(odd)
    h = 2*H(pi)-hc
    need(h > 0, "JA45 positive conditional entropy")
    # Archive[s,u,v,C0,C1,A_u,B_v]. C is registered before settings.
    archive = np.zeros((2,)*7)
    all_bits = np.empty((2, 4, 16))
    for s in range(2):
        state = parity_state(s)
        # Distinct C outcomes are different unnormalized branches. Keep
        # the unused IX1 halves as amplitudes up to the last projections.
        branches = state.reshape(256, 2, 2).transpose(1, 2, 0)
        for c0, c1 in arms:
            psi = branches[c0, c1].reshape((2,)*8)
            all_bits[s, 2*c0+c1] = np.sum(psi**2, axis=(1, 3, 5, 7)).ravel()
            for u, b in arms:
                axes = (2*u, 4+2*b)
                rest = tuple(i for i in range(8) if i not in axes)
                cols = psi.transpose(axes+rest).reshape(2, 2, -1)
                archive[s, u, b, c0, c1] = np.sum(cols**2, axis=2)
        close(all_bits[s].sum(axis=0), tensor(pi, pi, pi, pi), "JA45 all IX1 bits")
        for u, b in arms:
            row = archive[s, u, b]
            close(row.sum(axis=(2, 3)), np.outer([1-odd, odd], [1-odd, odd]),
                  "JA45 pre-setting parity distribution")
            close(row.sum(axis=(0, 1)), np.outer(pi, pi), "JA45 accessible A,B")
            close(H(row)-2*hc, (2-((u ^ b) == s))*h, "JA45 shared parity")
        close(H(all_bits[s]), 4*H(pi), "JA45 every bit revealed")
    return archive, all_bits, h


def parity_records(plus, minus):
    """JA45 ff. Both real bank outputs precede a fresh IX1 parity archive."""
    archive, all_bits, h = parity_archive()
    odd = 2*pi.prod()
    hc = binary(odd)

    # This is a classical control by two already registered 0/10 words.
    P, M = nps(plus)[0], nps(minus)[0]
    full = np.empty((2, 2, 2, 2, 4, 4, 4, 4))
    # Revealing all first halves adds no further randomness once y,A,B
    # are retained. Settings just select deterministic functions of them.
    exposed = np.empty((2, 2, 64, 64))
    for yp, ym in arms:
        exposed[yp, ym] = P[yp]*M[ym]*np.outer(all_bits[1-yp], all_bits[ym])
    expected = tensor(P, M, pi, pi, pi, pi).reshape(2, 2, 4, 4)
    fee = np.random.default_rng(33445).uniform(.1, 3., size=expected.shape)
    work, leaked, ent = np.empty((3, 2, 2))
    # Last two axes index (A+,A-) and (B+,B-). A meter also receiving
    # just C0+ can charge for C0+ != A+ xor B+.
    high = np.arange(4)//2
    mismatch = high[:, None, None] ^ high[None, :, None] ^ high[None, None, :]
    for u, b in arms:
        for yp, ym in arms:
            mass = P[yp]*M[ym]
            x, y = archive[1-yp, u, b], archive[ym, u, b]
            table = np.einsum("iab,jcd->ijacbd", x.reshape(4, 2, 2), y.reshape(4, 2, 2))
            full[u, b, yp, ym] = mass*table.reshape(4, 4, 4, 4)
            close(full[u, b, yp, ym].sum(axis=(2, 3)), exposed[yp, ym].reshape(
                4, 16, 4, 16).sum(axis=(1, 3)), "JA45 same original and parity registers")
        row = full[u, b]
        visible = row.sum(axis=(2, 3))
        close(visible, expected, "JA45 complete joint law without C")
        work[u, b] = np.sum(visible*fee)
        leaked[u, b] = np.sum(row.sum(axis=(0, 1, 3))*mismatch)
        ent[u, b] = H(row)
        # A match of the two selected halves eliminates one conditional
        # bit. The expected number of matches is 1 +/- (q_plus-q_minus).
        matches = P[1-(u ^ b)]+M[u ^ b]
        close(ent[u, b], H(P)+H(M)+4*hc+(4-matches)*h, "JA45 joint entropy")
    # IX11 halves the difference of two sums, each with two equal terms.
    contrast = 2*h*(P[1]-M[1])
    close(mix(ent), contrast, "JA45 IX11 entropy contrast")
    close(mix(work), 0., "JA45 arbitrary joint fee on visible data")
    close(mix(leaked), (2*P[1]-1)*odd**2, "JA45 one accessible parity")
    need(abs(mix(leaked)) > 1.e-4, "JA45 hidden-parity requirement")
    close(H(exposed), H(P)+H(M)+8*H(pi), "JA45 extra records erase signal")

    def price(t, extra=False, reveal=False):
        x = tensor(G, G)@CX@tensor(rot(t)@G.T@v, G.T@v)
        omega = x.reshape(2, 2)**2
        close(omega, (cos(t)*np.outer(v, v)+sin(t)*np.outer(G[:, 1], G[:, 1]))**2,
              "JA45 IX5 setting law")
        leaves = exposed.ravel() if reveal else full.reshape(2, 2, -1)
        return np.sum(omega*(work+extra*leaked))-H(omega[:, :, None]*leaves)

    def derivative(**options):
        t = 1.e-5
        return (price(t, **options)-price(-t, **options))/(2*t)

    slope = derivative()
    close(slope, 4*p**3*contrast, "JA45 full W-H derivative", 1.e-8)
    close(derivative(extra=True), slope-4*p**3*mix(leaked), "JA45 C leak", 1.e-8)
    close(derivative(reveal=True), 0., "JA45 all A,B revealed", 1.e-8)
    event = lambda power: (np.linalg.matrix_power(G, power)@v)[1]**2
    close(slope/(8*p**3*h*k), event(plus)-event(minus), "JA45 NPS2 calibration", 1.e-8)
    if plus == minus:
        close(slope, 0., "JA45 null slope", 1.e-8)
    else:
        need((minus-plus)*slope > 0, "JA45 strict sign under order reversal")
    return slope


def sam_bank(plus, minus):
    """Real continuous SAM rotation. Return amplitudes including the tail."""
    # SAM controls the event bank. No SAM or event outcome gets registered.
    bank = np.kron(np.diag([1., 0.]), np.linalg.matrix_power(G, plus))
    bank += np.kron(np.diag([0., 1.]), np.linalg.matrix_power(G, minus))
    columns = np.stack([nps(plus)[0], nps(minus)[0]])

    def amplitudes(t):
        sam = rot(t)@v
        psi = apply(tensor(sam, v, v, v), bank, 0, 1)
        event = np.sum(psi.reshape(2, 2, 4)[:, 1]**2)
        for gate, loc in ((CX, (1, 2)), (Z, (1,)), (bank.T, (0, 1)),
                          (CX, (2, 3)), (G, (3,)), (CX, (2, 3))):
            psi = apply(psi, gate, *loc)
        final = psi.reshape(4, 2, 2)
        close(final[:, 1, 1], 0., "JA49 no 11")
        prob = np.sum(final**2, axis=(0, 2))
        close(prob, np.sum(sam[:, None]**2*columns, axis=0), "JA49 controlled NPS2")
        close(prob[1], p*p+k*event, "JA49 event calibration")
        return final

    return amplitudes, 2*a*p*(columns[1, 1]-columns[0, 1])


def single_sam(plus, minus):
    """JA49 ff. One SAM and one actual bank report, with two paid flags.

    Admissibility of the continuous rotations and the full physical tariffs
    is not inferred here.
    """
    archive, _, h = parity_archive()
    amplitudes, dq = sam_bank(plus, minus)

    def report(t):
        return np.sum(amplitudes(t)**2, axis=(0, 2))

    centre = report(0.)
    active = 2*p**3
    close(np.array([pi[0]*pi[1], pi[1]*pi[0]]), active/2, "JA49 fair active f")
    rng = np.random.default_rng(33449)
    # Joint meter for (y,A_f,B_{1-y}), plus two separate meters for the
    # flags and the parities. Both flags are retained even when d=0.
    # Include all seven 0/10 lengths once, then add nonlinear surcharges.
    fee = 3+np.indices((2,)*3).sum(axis=0)+rng.uniform(.2, 3., size=(2, 2, 2))
    lengths = 2+np.indices((2, 2)).sum(axis=0)
    flags, parities = lengths+rng.uniform(.2, 3., size=(2, 2, 2))
    mismatch = np.array([[0., 1.], [1., 0.]])

    def execution(left, right):
        # The only registered variables are f,f',y,C0,C1,A_f,B_{1-y}.
        law = np.empty((2,)*7)
        reports = report(left), report(right)
        for f, other in arms:
            q = reports[f] if f != other else centre
            for y in range(2):
                law[f, other, y] = pi[f]*pi[other]*q[y]*archive[0, f, 1-y]
        early = law.sum(axis=(2, 5, 6))
        visible = law.sum(axis=(0, 1, 3, 4))
        flag_law = early.sum(axis=(2, 3))
        close(flag_law, np.outer(pi, pi), "JA49 two paid flags")
        close(np.sum(flag_law*mismatch), active, "JA49 activation")
        work = (np.sum(visible*fee)+np.sum(flag_law*flags)
                +np.sum(early.sum(axis=(0, 1))*parities))
        match = np.sum(law.sum(axis=(1, 3, 4, 5, 6))*mismatch)  # f=1-y
        info = H(law)
        expected = H(early)+(1-active)*H(centre)+active*sum(map(H, reports))/2
        close(info, expected+(2-match)*h, "JA49 full entropy chain rule")
        return work-info, visible, early, match

    for w in (.071, -.24, 1.e-5):
        pos, neg = execution(w, -w), execution(-w, w)
        close(pos[1], neg[1], "JA49 entire visible law")
        close(pos[2], neg[2], "JA49 early flags and C")
        diff = active*h*(report(w)[1]-report(-w)[1])
        close(diff, active*h*dq*sin(2*w), "JA49 finite SAM calibration")
        close(pos[0]-neg[0], diff, "JA49 odd W-H response")
        close(h*(pos[3]-neg[3]), diff, "JA49 match probability response")
        # A charge for a mismatch is a constant minus h times a match.
        # The opposite sign doubles the response instead of cancelling it.
        close((pos[0]+h*(1-pos[3]))-(neg[0]+h*(1-neg[3])), 0.,
              "JA49 hidden selector at meter erases signal")
        close((pos[0]+h*pos[3])-(neg[0]+h*neg[3]), 2*diff, "JA49 sign control")

    q0 = centre[1]
    price_y = np.sum(fee*np.outer(pi, pi), axis=(1, 2))
    common = active*dq*(price_y[1]-price_y[0]-log((1-q0)/q0)/ell)
    odd = active*h*dq
    step = 1.e-5
    for direction, expected in (((1, 1), common), ((1, -1), odd),
                                ((1, 0), (common+odd)/2), ((0, 1), (common-odd)/2)):
        x, y = np.array(direction)*step
        slope = (execution(x, y)[0]-execution(-x, -y)[0])/(2*step)
        close(slope, expected, "JA49 common, odd and independent derivatives", 1.e-8)
    close((report(step)[1]-report(-step)[1])/(2*step), dq, "JA49 SAM calibration", 1.e-8)
    if plus != minus:
        need((minus-plus)*odd < 0, "JA49 signed SAM response")
    else:
        close(odd, 0., "JA49 null SAM response")
    return odd


def star_triangle():
    """JA55 ff. The actual bank answer y chooses three classical comparisons.

    Four IX1 pairs, three zero targets and three E0 tails. No intermediate
    projection of an archive word until every comparison is complete.
    """
    zero = I[:, 0]
    pair = np.array([a, 0., 0., p])
    close(CX@tensor(v, G.T@v), pair, "JA55 IX1")
    close(G.T@v, zero, "JA55 zero target")
    start = tensor(pair, pair, pair, pair, zero, zero, zero, v, v, v)
    odd = 2*p**3
    rows = []
    for y in (0, 1):
        edges = [(0, 1), (1, 2), (2, 0) if y else (1, 3)]
        psi = start

        def local(sites, expected, name):
            axes = sites+tuple(i for i in range(14) if i not in sites)
            mat = psi.reshape((2,)*14).transpose(axes).reshape(2**len(sites), -1)
            close(mul(mat, mat.T), expected, name)

        for i, controls in enumerate(edges):
            for j, bit in enumerate(controls):
                sites = (2*bit, 8+i)
                target = pi if j else zero
                local(sites, np.diag(np.kron(pi, target)), "JA55 comparison CX input")
                psi = apply(psi, CX, *sites)
        for i in range(3):
            head, tail = 8+i, 11+i
            sites = (head, tail)
            rho = np.kron(np.diag([1-odd, odd]), np.outer(v, v))
            for gate, loc in ((CX, sites), (G, (tail,)), (CX, sites)):
                local(sites, rho, "JA55 E0 input including both CX gates")
                psi = apply(psi, gate, *loc)
                op = np.kron(I, G) if loc == (tail,) else CX
                rho = op@rho@op.T
            local(sites, rho, "JA55 encoded head and tail")
            close(rho[3, 3], 0., "JA55 no 11")
        # Do not read the sources, their partners, or the unused zero tails.
        probs = np.sum(psi.reshape(256, 8, 8)**2, axis=(0, 2)).reshape((2,)*3)
        exact = np.zeros_like(probs)
        for bits in product(range(2), repeat=4):
            outputs = tuple(bits[i] ^ bits[j] for i, j in edges)
            need(sum(outputs) % 2 == (0 if y else sum(bits) % 2), "JA55 XOR rule")
            exact[outputs] += np.prod(pi[list(bits)])
        close(probs, exact, "JA55 full registered archive law")
        close(probs.sum(), 1., "JA55 archive normalization")
        rows.append(probs)

    m0, m1 = p**4+p**8, p**3+p**6
    close([row.max() for row in rows], [m0, m1], "JA55 peak masses")
    h0, h1 = map(H, rows)
    gap = h0-h1
    need(gap > 1, "JA55 entropy slope exceeds worst binary gradient")
    violation = (1-(pi[0]-pi[1])**4)/2
    threshold = ell/log(m1/m0)
    need(0 < threshold < 1, "JA55 one block already selects triangle on the band")
    for n in (1, 2):
        size = 3*n
        x0, x1 = [tensor(*([row.ravel()]*n)).reshape((2,)*size) for row in rows]
        bits = np.indices(x0.shape)
        fee = size+bits.sum(axis=0).astype(float)
        rng = np.random.default_rng(33455+n)
        for i, j in combinations(range(size), 2):
            axes = tuple(k for k in range(size) if k not in (i, j))
            close(x0.sum(axis=axes), x1.sum(axis=axes), "JA55 every archive pair")
            fee += rng.uniform(.1, 3., (2, 2))[bits[i], bits[j]]
        close(np.sum((x0-x1)*fee), 0., "JA55 pair tariffs and actual lengths")
        count = sum(bits[i] ^ bits[i+1] ^ bits[i+2] for i in range(0, size, 3))
        close(np.sum(x0*count), n*violation, "JA55 star violations")
        close(np.sum(x1*count), 0., "JA55 triangle never violates")
        surcharge = count*(gap/violation)
        close(H(x0)-H(x1), n*gap, "JA55 product entropy gap")
        base = np.sum(x0*fee)-n*h0
        cutoff = m0**n/(m0**n+m1**n)
        close((1-cutoff)*m0**n, cutoff*m1**n, "JA55 peak switch")
        need(cutoff < p*p, "JA55 peak switch lies below NPS2 band")

        def price(q):
            law = np.stack([(1-q)*x0, q*x1])
            work = 1+q+np.sum(law*fee)
            value = work-H(law)
            close(value, 1+q+base+n*gap*q-binary(q), "JA55 W-H")
            close(value+np.sum(law*surcharge), 1+q+base+n*gap-binary(q),
                  "JA55 hostile triple cancels linear term")
            live = law[law > 0]
            expected = -np.sum(live*np.log(live))/ell
            peak = -log(law.max())/ell
            close(expected, binary(q)+n*(h0-gap*q), "JA55 expected -log P")
            close(peak, -log(q*m1**n)/ell, "JA55 -log peak")
            return np.array([value, expected, peak])

        for power in (1, 4):
            q = nps(power)[0][1]
            step = 1.e-5
            slopes = (price(q+step)-price(q-step))/(2*step)
            grad = log((1-q)/q)/ell
            close(slopes, [1+n*gap-grad, grad-n*gap, -1/(ell*q)],
                  "JA55 three distinct responses", 1.e-8)
            need(slopes[0] > 0 and slopes[1] < 0 and slopes[2] < 0, "JA55 opposite signs")
        price(p*p)
        price(p)
    return gap, np.stack(rows)


def parity_orders(star_rows):
    """JA59–60. One independent IX1 bit per subset of the first l-1 outputs."""
    for width in range(2, 7):
        index = np.arange(2**width)
        odd = np.array([bin(i).count("1") % 2 for i in index])
        sources = 2**(width-1)
        rows = np.zeros((2, len(index)))
        rows[:, 0] = 1.
        # The low bit encodes the last output. XOR convolution of each
        # independent input avoids enumerating 2**32 strings at width six.
        for subset in range(sources):
            for y in (0, 1):
                mask = 2*subset+int(odd[subset] == y)
                need(odd[mask] == 1-y, "JA59 total XOR of each source column")
                row = rows[y]
                row[:] = pi[0]*row+pi[1]*row[index ^ mask]
        table = rows.reshape((2,)+(2,)*width)
        if width == 3:
            close(table, star_rows, "JA59 full star and triangle distributions")
        for count in range(1, width+1):
            for omitted in combinations(range(width), count):
                close(table[0].sum(axis=omitted), table[1].sum(axis=omitted),
                      "JA59 every proper marginal")

        # Only y=0 uses the empty subset. Its independent bit bounds every
        # conditional probability of the last output given all others.
        first = rows[0].reshape(-1, 2).sum(axis=1)
        need(np.all(first > 0), "JA60 all proper prefixes occur")
        cond = rows[0].reshape(-1, 2)/first[:, None]
        need(cond.min() >= pi[1]-1.e-12 and cond.max() <= pi[0]+1.e-12,
             "JA60 independent empty-subset bit")
        close(H(rows[1]), H(first), "JA60 deterministic last output")
        gap = H(rows[0])-H(rows[1])
        close(gap, sum(weight*H(pair) for weight, pair in zip(first, cond)),
              "JA60 entropy gap is conditional entropy")
        need(gap >= H(pi)-1.e-12, "JA60 uniform entropy lower bound")
        need(rows[1].max()/rows[0].max() >= 1/p-1.e-12, "JA60 peak mass ratio")

        violation = (1-(pi[0]-pi[1])**sources)/2
        close(np.sum(rows*odd, axis=1), [violation, 0.], "JA60 parity violations")
        fee = (gap/violation)*odd
        close(np.sum((rows[0]-rows[1])*fee), gap,
              "JA60 full-width tariff cancels the linear term")


def same_past():
    """JA68–72. Exact directional derivatives of three complete prices."""
    # The three functions below are at most quadratic, so their symmetric
    # differences are exact over the rationals, with no floating tolerance.
    step = Fraction(1, 13)
    dq, L = Fraction(5, 17), Fraction(7, 3)

    def derivative(f):
        return (f(step)-f(-step))/(2*step)

    def rows(q, past, d1, d0, e1=0, e0=0):
        def prefix(t):
            return 9+past*t+3*t*t
        need(0 < q-step*dq < q+step*dq < 1, "JA68 interior comparison")
        stop = derivative(prefix)
        one = derivative(lambda t: prefix(t)+(q+t*dq)*(L+t*d1)+t*e1)
        zero = derivative(lambda t: prefix(t)+(1-q-t*dq)*(L+t*d0)+t*e0)
        return stop, one, zero

    for q in (Fraction(2, 5), Fraction(1, 2), Fraction(4, 7)):
        P, dL = Fraction(-7, 11), Fraction(13, 19)
        e1, e0 = Fraction(3, 7), Fraction(-2, 9)
        stop, one, zero = rows(q, P, dL, dL, e1, e0)
        need(stop == P and one == P+L*dq+q*dL+e1 and zero == P-L*dq+(1-q)*dL+e0,
             "JA68 shared prefix and fee derivatives")
        a1, a0 = one-stop-e1, zero-stop-e0
        need((1-q)*a1-q*a0 == L*dq and a1+a0 == dL, "JA69 recover both derivatives")
        raw = (1-q)*(one-stop)-q*(zero-stop)
        need(raw-L*dq == (1-q)*e1-q*e0, "JA70 exact error from remaining work")
        need(abs(raw-L*dq) <= (1-q)*abs(e1)+q*abs(e0), "JA70 weighted error bound")

        # Three different ways to lose the signal while dq stays nonzero.
        stop, one, zero = rows(q, 0, 0, 0)
        need(stop == (one+zero)/2 == 0 and one == -zero != 0,
             "JA71 a stationary uniform mixture loses the two rows")
        need(rows(q, 0, -L*dq/q, L*dq/(1-q)) == (0, 0, 0),
             "JA71 identical central fees but incompatible slopes")
        # Same earlier visible distribution, disjoint hidden prefixes.
        # f is the visible bit and i labels the actual hidden prefix.
        visible = [Fraction(3, 5), Fraction(2, 5)]
        laws = [{(f, i): mass for f, mass in enumerate(visible)} for i in range(3)]
        need(all([sum(w for (f, _), w in law.items() if f == j) for j in (0, 1)]
                 == visible for law in laws), "JA72 equal visible pasts")
        need(all(x.keys().isdisjoint(y) for x, y in combinations(laws, 2)),
             "JA72 no common hidden support")
        for branch, law in enumerate(laws):
            value = sum(w*rows(q, (0, -L*dq, L*dq)[i], 0, 0)[branch]
                        for (_, i), w in law.items())
            need(value == 0, "JA72 independent hidden pasts erase all three rows")


def positive_sums():
    """JA74–78. Exact stop and repeated positive weights with moving data."""
    T = np.array([[Fraction(1, 2), Fraction(1, 5)], [0, Fraction(1, 2)]])
    dT = np.array([[Fraction(1, 7), 0], [Fraction(2, 9), Fraction(-1, 8)]])
    need(np.any(dT@T != T@dT), "JA74 noncommuting perturbation")
    u, v0 = [np.array(row) for row in ((Fraction(2, 3), Fraction(1, 4)),
                                      (Fraction(3, 7), Fraction(4, 5)))]
    du = np.array([Fraction(-1, 4), Fraction(1, 6)])
    dv = np.array([Fraction(1, 9), Fraction(-2, 7)])
    a0, b0, da, db = (Fraction(7, 9), Fraction(3, 5), Fraction(5, 11), Fraction(-2, 9))
    W, dW = a0+b0, da+db
    q = b0/W
    need(b0 != u@v0 and 0 < q < 1, "JA74 distinct stop and zero repetitions")

    def characteristic(matrix):
        a, b, c, d = matrix.ravel()
        return np.array([a*d-b*c, -a-d, Fraction(1)])

    # Freeze the filter at the center. Coefficients are in ascending
    # powers starting at z^1, so no weight ever samples n=0.
    poly = characteristic(T)
    need(sum(poly) != 0, "JA75 no unit eigenvalue")
    simple = poly/sum(poly)
    coeff = np.convolve(simple, simple)
    need(sum(coeff) == 1 and np.any(coeff < 0), "JA75 signed normalized filter")
    power, tangent = np.eye(2, dtype=object), np.zeros((2, 2), dtype=object)
    weights, derivatives, powers, tangents = [], [], [], []
    for _ in coeff:
        power, tangent = power@T, tangent@T+power@dT
        powers.append(power)
        tangents.append(tangent)
        weights.append(a0+u@power@v0)
        derivatives.append(da+du@power@v0+u@tangent@v0+u@power@dv)
    need(min(weights) > 0, "JA75 every complete weight positive")

    def combine(c, seq):
        return sum(k*x for k, x in zip(c, seq))

    need(np.all(combine(coeff, powers) == 0) and np.all(combine(coeff, tangents) == 0),
         "JA76 frozen filter kills transfer and first variation")
    need(combine(coeff, weights) == a0 and combine(coeff, derivatives) == da,
         "JA76 recover the common weight and its derivative")
    recovered = ((1-q)*dW-combine(coeff, derivatives))/W
    need(recovered == (a0*db-b0*da)/W**2 != 0, "JA77 exact dq from full sums")

    need(combine(simple, weights) == a0 and combine(simple, derivatives) != da,
         "JA78 unsquared filter leaves the dT term")
    # A positive trapped channel leaves constant mass for every n. A
    # normalized filter preserving a0 must preserve that mass as well.
    trapped = np.array([[Fraction(1), 0], [0, Fraction(1, 2)]])
    need(sum(characteristic(trapped)) == 0, "JA78 unit eigenvalue blocks normalization")
    fixed = np.array([Fraction(1), Fraction(0)])
    need(np.all(trapped@fixed == fixed) and
         combine(coeff, [a0+u@fixed]*len(coeff)) != a0, "JA78 trapped mass survives")


def bell_return():
    """JA81–89. One fixed joint WORK readout for two real IZ37 copies."""
    import check_fixed_record as iz

    # Contract each physical IZ19 pointer with its passive input. The
    # WORK pair is kept out of this contraction until the joint turn.
    pointer = np.zeros(2)
    for z in (0, 1):
        psi = tensor(iz.E[:, z], I[:, 0], v)
        for op, sites in ((CX, (0, 5)), (CX, (4, 5)), (CX, (5, 6)),
                          (G, (6,)), (CX, (5, 6))):
            psi = apply(psi, op, *sites)
        view = psi.reshape(32, 2, 2)
        close(view[:, 1, 1], 0., "JA81 no 11")
        close(np.sum(view**2, axis=(0, 2)), I[z], "JA81 literal word")
        pointer[z] = v[z]*np.sum(view[:, z, :]*np.outer(iz.passive, v))
    b = pointer**2*np.sum(iz.ell**2)
    close(b, iz.single, "JA81 IZ19 weights")

    # Fixed inverse Bell preparation followed by two identical turns
    # towards the passive ray. No fitted principal axis enters this map.
    frame = rot(atan2(iz.ell[1], iz.ell[0]))
    turn = tensor(frame, frame)@(CX@tensor(rot(np.pi/4), I)).T
    passive = tensor(iz.passive, iz.passive)
    close(turn.T@turn, np.eye(4), "JA81 orthogonal joint map")
    phi = np.eye(2).ravel()/sqrt(2)
    close(turn.T@tensor(iz.ell, iz.ell), np.sum(iz.ell**2)*phi,
          "JA81 passive Bell pullback")

    def matrix(w):
        return (w*b)@w.T

    def value(x, y):
        # Work with normalized conditional columns. Each division by
        # the corresponding report probability has already been made.
        total = 0.
        for i, j in arms:
            work = iz.mv(iz.E2, turn@tensor(x[:, i], y[:, j]))
            amp = pointer[i]*pointer[j]*np.sum(work*passive)
            total += amp**2
        close(total, np.trace(matrix(x)@matrix(y))/2, "JA82 joint RC3", 1.e-16)
        return total

    event = np.array([.064, .171, .194, .105])
    sam = tensor(v, v)
    q = p*p+k*np.sum(sam**2*event)
    u, c = q*(1-q), a*p/2
    reports = np.array([1-q, q])

    def copy(t):
        # Two branches on the same SAM bank, no postselection of r.
        plus, minus = sam.copy(), sam.copy()
        plus[:2] = rot(t)@sam[:2]
        minus[:2] = rot(-t)@sam[:2]
        src = ((I+Z)[:, :, None]*plus+(I-Z)[:, :, None]*minus)/(2*sqrt(2))
        cols = iz.query(src, event, I, np.pi/2)
        gram = mul(cols.T, cols)
        qp, qm = np.sum(plus**2*event), np.sum(minus**2*event)
        close(gram[1, 1], p*p+k*(qp+qm)/2, "JA83 IZ37 probability")
        close(gram[0, 1], c*(1-qp+qm), "JA83 IZ37 overlap")
        # An isometry on the two-column span. The columns need not be
        # orthogonal and the physical probability of either word is kept.
        dense = np.linalg.cholesky(gram).T
        return dense/np.sqrt(np.diag(gram)), gram

    w, gram = copy(0.)
    close(np.diag(gram), reports, "JA83 identical report law")
    close(w.T@w, I+c*X/sqrt(u), "JA83 normalized WORK overlap")
    matched = np.sum(b**2)/2+b.prod()*c**2/u
    eig = np.linalg.eigvalsh(matrix(w))
    step = 1.e-5
    dc = -4*c*sam[0]*sam[1]*(event[1]-event[0])

    def derivative(fun):
        return (fun(step)-fun(-step))/(2*step)

    def vary(overlap):
        r = (c+overlap)/sqrt(u)
        return np.array([[1., r], [0., sqrt(1-r*r)]])

    close(derivative(lambda t: copy(t)[1][1, 1]), 0., "JA83 stationary q")
    close(derivative(lambda t: copy(t)[1][0, 1]), dc, "JA83 calibrated dc")
    for common in (.0, .37, -1.2):
        left = rot(common)@w
        close(value(left, left), matched, "JA83 common rotation", 1.e-16)
        for angle, sign in ((.0, 1), (np.pi/2, -1)):
            right = rot(angle)@left
            expected = np.sum(eig**2)/2 if sign == 1 else eig.prod()
            close(value(left, right), expected, "JA84 stationary axes", 1.e-16)

            for side in (0, 1):
                def single(change):
                    if side == 0:
                        return value(rot(common)@change, right)
                    return value(left, rot(angle)@rot(common)@change)

                close(derivative(lambda t: single(rot(t)@w)), 0.,
                      "JA84 free independent WORK rotation", 1.e-13)
                gain = sign*b.prod()*c/u
                close(derivative(lambda t: single(vary(t))), gain,
                      "JA85 one-copy c derivative", 1.e-13)
                close(derivative(lambda t: single(copy(t)[0])), gain*dc,
                      "JA85 physical IZ37 perturbation", 1.e-13)
        need(abs(derivative(lambda t: value(left, rot(.31+t)@left))) > 1.e-6,
             "JA85 oblique axes are not stationary")

    # Two orthogonal two-planes in dimension four. All real first
    # derivatives vanish because every Bell amplitude starts at zero.
    x = np.vstack([w, np.zeros_like(w)])
    y = np.vstack([np.zeros_like(w), w])
    close(x.T@x, y.T@y, "JA86 same calibrated Gram")
    close(x.T@y, 0., "JA86 every Bell amplitude vanishes")
    for i, j in combinations(range(4), 2):
        def separated(t):
            r = np.eye(4)
            r[np.ix_([i, j], [i, j])] = rot(t)
            return np.trace(matrix(r@x)@matrix(y))/4
        close(separated(0.), 0., "JA86 disjoint stationary value")
        close(derivative(separated), 0., "JA86 all independent planes")

    # Two bitwise Bell turns in WORK dimension four. Interleave the
    # copies for the gates, then restore the original wire order.
    d = 4
    bell = tensor(turn, turn).reshape((2,)*8).transpose(
        0, 2, 1, 3, 4, 6, 5, 7).reshape(d*d, d*d)
    ray = iz.ell/np.linalg.norm(iz.ell)
    pullback = bell.T@tensor(ray, ray, ray, ray)
    close(pullback, np.eye(d).ravel()/sqrt(d), "JA87 Bell dimension four")

    def full_return(first, second):
        # Same IZ19 b convention, with the passive WORK direction normalized.
        amps = first.T@pullback.reshape(d, d)@second
        result = np.sum(np.outer(b, b)*amps**2)
        close(result, np.trace(matrix(first)@matrix(second))/d,
              "JA87 uncompressed contraction", 1.e-16)
        return result

    def torque(first, second):
        # Test a basis of all skew generators on either copy separately.
        slopes = []
        for i, j in combinations(range(d), 2):
            def tilt(t):
                r = np.eye(d)
                r[np.ix_([i, j], [i, j])] = rot(t)
                return r
            left = derivative(lambda t: full_return(tilt(t)@first, second))
            right = derivative(lambda t: full_return(first, tilt(t)@second))
            close(left, -right, "JA88 independent torques", 1.e-13)
            slopes.append(left)
        return np.array(slopes)

    # The same isometry on both inputs. No projection back to the
    # occupied plane is performed by the joint readout.
    basis = np.linalg.qr(np.random.default_rng(33487).normal(size=(d, d)))[0]
    embed = basis[:, :2]
    same = embed@w
    close(same.T@same, w.T@w, "JA87 shared isometry")
    close(full_return(same, same), 2*matched/d, "JA87 matched value", 1.e-16)
    close(torque(same, same), 0., "JA87 including out-of-plane tilts", 1.e-13)
    gain4 = 2*b.prod()*c/(d*u)
    close(derivative(lambda t: full_return(embed@vary(t), same)),
          gain4, "JA87 one-copy c response", 1.e-13)

    # Place the two simple positive eigenaxes in every ordered pair of
    # four orthogonal directions. Include all four one-axis assignments.
    axes = np.linalg.eigh(matrix(w))[1]
    left_frame = embed@axes.T
    first = left_frame@w
    for i, j in product(range(d), repeat=2):
        if i == j:
            continue
        right_frame = basis[:, [i, j]]@axes.T
        second = right_frame@w
        overlap = [(r, s) for s, r in enumerate((i, j)) if r < 2]
        expected = sum(eig[r]*eig[s] for r, s in overlap)/d
        close(full_return(first, second), expected, "JA89 stationary value", 1.e-16)
        m1, m2 = matrix(first), matrix(second)
        close(m1@m2-m2@m1, 0., "JA88 commuting pair", 1.e-16)
        close(torque(first, second), 0., "JA89 independent stationary axes", 1.e-13)
        if overlap:
            need(expected > 0, "JA89 nonzero shared return")
        # The slope on one shared axis depends on the eigenvalue from
        # the untouched copy. Both shared axes recover the +/- gain.
        other = sum((2*r-1)*eig[s] for r, s in overlap)
        slope = derivative(lambda t: full_return(left_frame@vary(t), second))
        close(slope, gain4*other/(eig[1]-eig[0]), "JA89 shared-axis c slope", 1.e-13)
    oblique = basis[:, :2]@rot(.31)@axes.T@w
    need(np.linalg.norm(torque(first, oblique)) > 1.e-7,
         "JA88 noncommuting frames have nonzero torque")


def reversed_preparation():
    """JA90–99. One copied head, with the original pointer inside B^t."""
    old = tensor(v, v)  # event, original pointer r
    mu = np.array([p**2, p**3])
    blank = G.T@v
    close(blank, I[:, 0], "JA90 fresh blank pointer")
    close(mu[0]-mu[1], p**4, "JA90 passive gap")

    def bank(t):
        # Real two-wire NPS2 up to the only E0. t varies the event angle.
        R = rot(t)@G
        return tensor(R.T@Z, I)@CX@tensor(R, I)

    def row(U):
        return (U@old).reshape(2, 2).T

    def q(U):
        return np.sum(row(U)[1]**2)

    def value(F, B):
        psi = apply(tensor(old, blank, v), F, 0, 1)
        psi = apply(psi, CX, 1, 2)
        psi = apply(psi, B.T, 0, 1)
        for op, sites in ((CX, (2, 3)), (G, (3,)), (CX, (2, 3))):
            psi = apply(psi, op, *sites)
        outputs = psi.reshape(4, 2, 2).transpose(1, 0, 2)
        close(outputs[1, :, 1], 0., "JA90 impossible 11")
        forward, backward = row(F), row(B)
        prob = np.sum(forward**2, axis=1)
        need(np.all(prob > 0), "JA90 both leaves live")
        close(np.sum(outputs**2, axis=(1, 2)), prob, "JA90 sole 0/10 record")
        amp = v*np.sum(outputs*np.outer(old, v), axis=(1, 2))
        overlap = np.sum(forward*backward, axis=1)
        close(amp, np.sqrt(mu)*overlap, "JA91 physical passive overlaps")
        h = np.sum(amp**2/prob)
        close(h, np.sum(mu*overlap**2/prob), "JA91 normalized leaf return")
        residual = backward-(overlap/prob)[:, None]*forward
        limit = np.sum(mu*np.sum(backward**2, axis=1))
        close(limit-h, np.sum(mu[:, None]*residual**2), "JA92 exact deficit")
        need(h <= limit+1.e-12, "JA92 upper bound")
        return h

    centre = bank(0.)
    close(q(centre), nps(1)[0][1], "JA93 actual NPS2 head")
    close(value(centre, centre), mu[0]-p**4*q(centre), "JA93 matched return")

    def derivative(f):
        step = 1.e-5
        return (f(step)-f(-step))/(2*step)

    dq = derivative(lambda t: q(bank(t)))
    need(abs(dq) > .01, "JA94 nonzero bank variation")
    close(derivative(lambda t: value(bank(t), centre)), 0., "JA94 forward", 1.e-9)
    close(derivative(lambda t: value(centre, bank(t))), -p**4*dq, "JA94 backward", 1.e-9)
    close(derivative(lambda t: value(bank(t), bank(t))), -p**4*dq, "JA94 both", 1.e-9)

    # Distinct F and B on the same conditional rays. Rotate only the
    # two-dimensional span of the normalized conditional outputs.
    rays = np.diag(1/np.sqrt(np.sum(row(centre)**2, axis=1)))@row(centre)
    plane = np.stack([tensor(rays[i], I[:, i]) for i in range(2)], axis=1)

    def fixed(t):
        return (np.eye(4)+plane@(rot(t)-I)@plane.T)@centre

    F, B = fixed(-.12), fixed(.17)
    need(abs(q(F)-q(B)) > .1, "JA95 unequal head probabilities")
    close(value(F, B), mu[0]-p**4*q(B), "JA95 distinct fixed-ray equality")
    close(derivative(lambda t: value(fixed(-.12+t), B)), 0., "JA95 forward", 1.e-9)
    close(derivative(lambda t: value(F, fixed(.17+t))),
          -p**4*derivative(lambda t: q(fixed(.17+t))), "JA95 backward", 1.e-9)
    # Same bank head laws alone do not suffice. Move the residual on both
    # leaves while keeping the original pointer distribution unchanged.
    wrong = tensor(rot(.31), I)@centre
    close(q(wrong), q(centre), "JA96 unchanged head")
    close(value(centre, wrong), cos(.31)**2*value(centre, centre), "JA96 strict loss")
    need(abs(derivative(lambda t: value(tensor(rot(t), I)@centre, wrong))) > .1,
         "JA96 unmatched forward motion is visible")

    # JA97. Reapply F to K_i=B^t P_i F. Every column remains in the
    # same head sector, while a finer question on WORK detects the turn.
    projectors = [tensor(I, np.diag(bit)) for bit in I]
    need(value(centre, wrong) < value(centre, centre), "JA97 actual return loss")
    for i, proj in enumerate(projectors):
        K = wrong.T@proj@centre
        close(projectors[1-i]@centre@K, 0., "JA97 opposite head impossible")
        close(K.T@K, centre.T@proj@centre, "JA97 repeat succeeds on the whole sector")
        fine = tensor(np.diag([1., 0.]), I)
        before, after = proj@centre@old, centre@K@old
        need(abs(np.sum((fine@before)**2)-np.sum((fine@after)**2)) > 1.e-4,
             "JA97 computational WORK question distinguishes the residual")

    # JA98. The two computational vertices alone cannot fix their relative
    # sign. A G edge followed by the inverse G and a bit test can.
    edge = tensor(G, I)
    for i, proj in enumerate(projectors):
        for signs, reject in ((tensor(Z, I), 4*p**3), (tensor(I, Z), 0.)):
            replay = centre@(signs@centre).T@proj
            close(replay**2, proj, "JA98 indistinguishable computational vertices")
            test = edge.T@replay@edge
            close(test[2+i, i]**2, reject, "JA98 G-edge sign test")
    signed = tensor(I, Z)@centre
    close(value(centre, signed), value(centre, centre), "JA98 sector signs irrelevant")

    # JA99. Both fidelity tests use the actual x_i=P_i F j from the
    # same input j. Include a mismatch that also mixes the two sectors.
    for other in (centre, wrong, signed, tensor(Z, I)@centre, bank(.19),
                  tensor(rot(.002), rot(-.001))@centre):
        weighted = 0.
        for proj in projectors:
            x = proj@centre@old
            f = x@x
            eta = 1-((centre.T@x)@(other.T@x))**2/f**2
            need(-1.e-12 <= eta <= 1+1.e-12, "JA99 conditional infidelity")
            weighted += f*eta
        deficit = mu[0]-p**4*q(other)-value(centre, other)
        need(-1.e-12 <= deficit <= 4*p**2*weighted+1.e-12, "JA99 same-input deficit")


    # JA100–102. The all-zero test after G^{-1} on each live wire
    # uses the original j, without synthesizing a conditional projector.
    balanced = plane@np.array([1., 1.])/sqrt(2)
    mid = fixed(np.pi/4-atan2(sqrt(q(centre)), sqrt(1-q(centre))))
    close(mid@old, balanced, "JA101 equal frequencies")
    for F in (centre, mid):
        for B in (F, tensor(rot(.31), I)@F, tensor(I, Z)@F, bank(.19),
                  tensor(rot(.37), rot(.01))@F):
            freq = np.sum(row(F)**2, axis=1)
            target = freq@freq
            S = flip = gap = 0.
            for i, proj in enumerate(projectors):
                x = proj@F@old
                after = B.T@x
                S += (tensor(G.T, G.T)@after)[0]**2
                d = F@after
                flip += np.sum((projectors[1-i]@d)**2)
                gap += freq[i]**2-(x@d)**2
            if flip < 1.e-23:
                close(target-S, gap, "JA101 exact repeat")
                if gap < 1.e-12:
                    close(q(F), q(B), "JA101 same frequencies")
                    close(value(F, B), mu@freq, "JA101 calibrated return")
            error = abs(target-S)+2*sqrt(2*freq.prod()*flip)
            need(gap <= error+1.e-12, "JA102 two actual tests")
            need(mu[0]-p**4*q(B)-value(F, B) <= 4*p**2*error/min(freq)+1.e-12,
                 "JA102 robust return")


def protected_sam():
    """JA103–109. Three SAM wires, an event and its original pointer."""
    m, n = 3, 5
    old = tensor(*([v]*n))
    bank = [(CX, (0, 3)), (G, (3,)), (CX, (1, 3)), (G.T, (3,)), (CX, (2, 3))]
    inverse = lambda ops: [(g.T, wires) for g, wires in reversed(ops)]
    F = bank+[(CX, (3, 4)), (Z, (3,))]+inverse(bank)

    def run(state, ops):
        for g, wires in ops:
            state = apply(state, g, *wires)
        return state

    def moves(angles):
        return [(rot(t), (i,)) for i, t in enumerate(angles)]

    def local(state, j):
        mat = np.moveaxis(state.reshape((2,)*(state.size.bit_length()-1)), j, 0)
        mat = mat.reshape(2, -1)
        return mul(mat, mat.T)

    columns = run(old, F).reshape(-1, 2)
    prob = np.sum(columns**2, axis=0)
    q = prob[1]
    mu = np.array([p**2, p**3])
    # The fresh literal head goes through E0 once. Keep the unmeasured
    # zero tail when taking the passive overlap on that branch.
    physical = run(tensor(old, G.T@v, v), F+[(CX, (4, 5)), (CX, (5, 6)),
                    (G, (6,)), (CX, (5, 6))]+inverse(F)).reshape(32, 2, 2)
    close(physical[:, 1, 1], 0., "JA103 no 11")
    residual = []
    for i in (0, 1):
        x = tensor(columns[:, i], I[i])
        psi = run(x, inverse(F))/sqrt(prob[i])
        reduced = np.sum(physical[:, i, :]*v, axis=1)*v[i]
        close(reduced, sqrt(prob[i]*mu[i])*psi, "JA103 actual E0 calibration")
        need(np.linalg.matrix_rank(psi.reshape(8, 4)) > 1, "JA103 entangled SAM")
        close(run(psi, F), x/sqrt(prob[i]), "JA103 calibrated sector")
        residual.append(psi)

    # The data wires remain first. All source flags survive the XOR.
    cz = np.diag([1., 1., 1., -1.])
    key = n
    encode = [(gate, (key, j)) for j in range(m) for gate in (cz, CX)]+[(G, (key,))]
    signed = [apply(psi, tensor(*([X@Z]*m)), *range(m)) for psi in residual]
    angles = np.array([.17, -.28, .13])
    for psi, other in zip(residual, signed):
        code = run(tensor(psi, np.ones(2)/sqrt(2)), encode)
        close(code, (tensor(psi, v)+tensor(other, G[:, 1]))/sqrt(2), "JA103 encoding")
        for j in range(m):
            close(local(code, j), I/2, "JA103 fair local SAM input")
        close(run(code, moves(-angles)), run(tensor(run(psi, moves(-angles)),
              np.ones(2)/sqrt(2)), encode), "JA103 simultaneous rotations commute")

    def query(t):
        return np.sum(run(old, moves(t)+F).reshape(-1, 2)[:, 1]**2)

    dq = np.array([2*np.sum(columns[:, 1]*run(apply(old, X@Z, j), F).reshape(
        -1, 2)[:, 1]) for j in range(m)])
    need(np.all(np.abs(dq) > .01), "JA105 three active directions")
    step = 1.e-5
    for count in (1, 3, 5):
        flags = tensor(*([v]*count))
        fresh = tensor(G.T@v, flags)
        prepare = [(CX, (key+1+j, key)) for j in range(count)]+encode
        alpha = (1+p**(3*count))/2
        codes = [run(tensor(psi, fresh), prepare) for psi in residual]

        def height(t):
            actual, raw = 0., 0.
            for i, code in enumerate(codes):
                moved = run(code, moves(-t))
                plain = run(residual[i], moves(-t))
                shortened = np.sum(moved.reshape(2**n, -1)*tensor(v, flags), axis=1)
                close(shortened, alpha*plain, "JA104 passive key and flags")
                actual += mu[i]*np.sum(old*shortened)**2
                raw += mu[i]*np.sum(old*plain)**2
            close(actual, alpha**2*raw, "JA104 return attenuation")
            return actual

        for psi, code in zip(residual, codes):
            moved = run(code, moves(-angles))
            recovered = run(moved, inverse(prepare)+moves(angles))
            close(recovered, tensor(psi, fresh), "JA104 exact future inverse")
            for j in range(m):
                rho = local(psi, j)
                close(local(code, j), alpha*rho+(1-alpha)*(I-rho),
                      "JA104 golden parity local input")
        height(angles)
        close(height(np.zeros(m)), alpha**2*np.sum(mu*prob), "JA104 centre")
        for j, axis in enumerate(np.eye(m)):
            t = step*axis
            close((query(t)-query(-t))/(2*step), dq[j], "JA105 q derivative", 1.e-9)
            close((height(t)-height(-t))/(2*step), -alpha**2*p**4*dq[j],
                  "JA105 attenuated independent SAM derivative", 1.e-9)

    # JA108–109. Even one common reversible output completion can
    # neutralize the entire return. First vary the old pointer alone.
    event = np.sum(run(old, bank).reshape(8, 2, 2)[:, 1, :]**2)
    rate = 2*a*p*(1-2*event)
    close(q, p**2+p**3*event, "JA108 noisy pointer")
    need(abs(rate) > 1.e-4, "JA108 nonzero pointer row")
    def pointer(t):
        return sum(g*(old@apply(psi, rot(-t), 4))**2 for g, psi in zip(mu, residual))
    close((pointer(step)-pointer(-step))/(2*step), -p**4*rate,
          "JA108 unscaled independent row", 1.e-9)
    # Also take a constant field bank on which every SAM row vanishes.
    Q0 = p**2
    flat = [(CX, (3, 4)), (Z, (3,))]
    for axis in np.eye(m):
        out = run(old, moves(.37*axis)+flat).reshape(-1, 2)
        close(np.sum(out[:, 1]**2), p**2+p**3*Q0, "JA108 flat table")
    need(2*a*p*(1-2*Q0) > .1, "JA108 surviving pointer at zero field derivative")
    weighted = sum(g*np.outer(w, w) for g, w in zip(mu, residual))
    eigen = np.linalg.eigvalsh(weighted)
    close(eigen, np.r_[np.zeros(len(old)-2), mu[::-1]], "JA109 spectrum")
    diff = old-residual[0]
    U = np.eye(len(old))-2*np.outer(diff, diff)/(diff@diff)
    close(mul(U.T, U), np.eye(len(old)), "JA109 same unitary on both outcomes")
    close(np.einsum("i,ij,jk,lk,l->", old, U, weighted, U, old), p*p, "JA109 shared maximum")

    # JA106. Leave the SAM rotation in place for the original F test.
    # Undoing the key alone commutes with the rotation and gives this law.
    for j, axis in enumerate(np.eye(m)):
        for t in (.17, -.41):
            flip = 0.
            for i, psi in enumerate(residual):
                output = run(psi, moves(-t*axis)+F).reshape(-1, 2)
                flip += prob[i]*np.sum(output[:, 1-i]**2)
            bound = sin(t)**2*dq[j]**2/(4*q*(1-q))
            need(flip >= bound-1.e-12 and bound > 0, "JA106 no inverse loses repeat")
            # Also exercise a literal replay with the whole code intact.
            intact = 0.
            for i, code in enumerate(codes):
                out = run(code, moves(-t*axis)+F).reshape(16, 2, -1)
                intact += prob[i]*np.sum(out[:, 1-i]**2)
            need(intact >= alpha*flip-1.e-12, "JA106 intact key keeps its even contribution")
            need(intact >= bound-1.e-12, "JA106 intact replay on this fixture")


def reversible_records(P, order):
    """JA27–31. Only two independent 00 blocks. Target the first z."""
    close(order[1], order[0].reshape(2, 2).T.ravel(), "JA28 NPS2 orders")
    tv = np.abs(order[1]-order[0]).sum()/2
    conditional = P/P.sum(axis=2, keepdims=True)

    def rank_bound(matrix, n):
        total = matrix.max(axis=0).sum()
        close(total, (1+tv)**n, "JA27 sum of column maxima")
        rank = np.linalg.matrix_rank(matrix, tol=1.e-12)
        need(total <= rank+1.e-12, "JA27 conditional rank bound")
        if tv < 1.e-12:
            need(rank == 1, "JA27 equal banks give rank one")

    for channel in conditional:
        rank_bound(channel, 1)
    for r1, r2 in arms:
        rank_bound(np.kron(conditional[r1], conditional[r2]), 2)

    bias = order[1, 2]-order[0, 2]  # P(10 | K=1) - P(10 | K=0)
    close(abs(bias), tv, "JA28 informative order sign")
    mass = 2*p**3
    close(P[1].sum(axis=1), mass/2, "JA28 fair z at r=1")
    coding_price(P[1]/mass, tv)
    # Unpack each w into its two report heads, most significant first.
    law = np.multiply.outer(P, P).reshape((2,)*8)
    old = np.indices(law.shape).reshape(8, -1)
    fixed = [0, 2, 3, 4, 5, 6, 7]

    def score(r, z, left, right):
        return r*(2*(r ^ z)-1)*(left-right)

    def move(bits, sign):
        # Only fixed registers control the flip. In particular z1 is absent.
        test = (bits[2]-bits[3])*score(*bits[4:])
        out = bits.copy()
        out[1] ^= (bits[0] == 1) & (sign*test < 0)
        return out

    for d in (score(*old[:4]), score(*old[4:])):
        close(np.sum(law.ravel()*d), mass*bias, "JA28 signed E D")
    tied = (old[2] == old[3]) | (old[6] == old[7])
    final_readout(law, old, move(old, 1)[1], tv)
    for sign in (1, -1):  # Reverse the informative sign on just one block.
        new = move(old, sign)
        need(np.array_equal(old[fixed], new[fixed]), "JA29 fixed registers")
        need(np.array_equal(new[:, tied], old[:, tied]), "JA29 tied reports")
        need(np.array_equal(old, move(new, sign)), "JA29 recover all questions")
        # Round-trip every variable-length report stream, including its tails.
        words = ("0", "10")
        for row in new.T:
            stream = "".join(words[bit] for bit in row)
            parts = stream.split("0")
            need(parts.pop() == "" and all(x in ("", "1") for x in parts)
                 and list(map(len, parts)) == row.tolist(), "JA29 0/10 decoding")
        after = np.zeros_like(law)
        after[tuple(new)] = law.ravel()
        close(after.sum(axis=1), law.sum(axis=1), "JA30 joint law except z1")
        close(H(after), H(law), "JA30 full entropy")
        gain = np.sum(law.ravel()*(old[1]-new[1]))
        close(gain, sign*mass**2*tv**2/2, "JA31 mean z1 saving")
        close(np.sum(law.ravel()*(old-new).sum(axis=0)), gain, "JA31 full 0/10 saving")
        if tv > 1.e-10:
            need(sign*gain > 0, "JA31 reversed sign changes the saving")
        else:
            close(after, law, "JA31 equal banks give no signal")
            close(gain, 0., "JA31 zero saving without information")


def sealed(maps):
    # True input from two pairs R,K and R',K' plus S,T. Apply S -> R.
    pair = CX@tensor(v, G.T@v)
    # Exact inverse G^t v = |0>. Do not turn floating-point zeros into
    # spurious positive leaves when checking logarithms on the full tree.
    exact = np.array([a, 0., 0., p])
    close(pair, exact, "IX1 exact pair")
    pair = exact
    start = apply(tensor(pair, pair, v, v), CX, 4, 0)
    paths = start.reshape((2,)*6)
    P = np.sum(maps**2, axis=-1)
    bar = np.einsum("i,ij->j", pi, P)
    signal = H(bar)-sum(pi[i]*H(row) for i, row in enumerate(P))
    joint_key = np.zeros((2, 2, 2, 2, len(bar), 2))
    # Density of accessible K,K' conditional on r, leaving z on its own line.
    before = np.zeros((2, 2, 4, 4))
    for first, second in arms:
        for idx in product(range(2), repeat=6):
            r, i, _, j, mask, other = idx
            z = [mask, other][first]
            weights = paths[idx]*maps[[i, j][second]]
            joint_key[first, second, r, z, :, i] += np.sum(weights**2, axis=-1)
    tab = joint_key.sum(axis=-1)
    for first, second in arms:
        for r, z in arms:
            ref = (pi[r ^ z]*pi[z]*[P[r ^ z], bar][second] if first == 0 else
                   pi[z]*sum(pi[i]*pi[r ^ i]*[P[i], bar][second] for i in range(2)))
            close(tab[first, second, r, z], ref, "JA16")
    hidden = np.zeros((2, 2))
    accessible = np.zeros((2, 2))

    def weighted_purity(rho):
        # Subnormalized K,K' on a prefix. Charge only the K factor.
        reduced = np.trace(rho.reshape(2, 2, 2, 2), axis1=1, axis2=3)
        return np.sum(reduced**2)/np.trace(reduced)

    for first, r in arms:
        for z in (0, 1):
            cond = paths[r].copy()
            idx = [slice(None)]*5
            idx[3+first] = 1-z
            cond[tuple(idx)] = 0
            block = cond.transpose(0, 2, 1, 3, 4).reshape(4, -1)
            rho = mul(block, block.T)
            before[first, r] += rho
            hidden[first, 0] += weighted_purity(rho)
        accessible[first, 0] += weighted_purity(before[first, r])
    close(before[0], before[1], "same late input including quantum registers")
    close(mix(accessible), 0., "purity after summing out z")
    close(hidden[0, 0], 1., "pure K if r,z determine K")
    close(hidden[1, 0], accessible[1, 0], "independent z at a=1")
    need(mix(hidden) < -1.e-3, "nonlinear charge on hidden conditional states")
    visible = tab.sum(axis=3)
    close(visible[0], visible[1], "JA16 visible")
    ent = np.zeros((2, 2))
    for i, j in arms:
        ent[i, j] = H(tab[i, j])-H(tab[i, j].sum(axis=2))
    saved = 2*mix(ent)
    need((1-k)*signal-1.e-12 <= saved <= signal+1.e-12, "JA18")
    close(saved, signal-(H(bar)+H(visible[0, 0].sum(1))-H(visible[0, 0])), "JA17")
    # One nonlinear tariff couples all reports across two copies and knows b.
    rng = np.random.default_rng(375)
    fees = rng.normal(size=(2, visible[0, 0].size**2))
    work = np.zeros((2, 2))
    for i, j in arms:
        joint = tensor(visible[i, j].ravel(), visible[i, j].ravel())
        work[i, j] = np.dot(joint, fees[j])+i**2+j*.71
    close(mix(work), 0., "JA19 joint work")
    close(mix(2*ent), saved, "JA19 two blocks")
    # JA22. Two repeats, both complete z registers and one address pair.
    def settings(t):
        u = np.array([-p, a])
        return (cos(t)*np.outer(v, v)+sin(t)*np.outer(u, u))**2
    for t in (.02, -.1):
        plus, minus = settings(t), settings(-t)
        total = lambda w: (np.sum(w*work) -
                           H(np.stack([w[i, j]*tensor(tab[i, j].ravel(), tab[i, j].ravel())
                                       for i, j in arms])))
        close((total(plus)-total(minus))/(4*t),
              k*sin(2*t)*saved/t-(H(plus)-H(minus))/(4*t), "JA22")
    if signal > 1.e-8:
        need(max(abs(mix(tab[:, :, 0, 0, w])) for w in range(len(bar))) > 1.e-10,
             "counterexample when key exposed")
    additional_records(joint_key, saved)
    effective_price(tab[0, 0], saved)
    if len(bar) == 4:
        repeated_prefix(tab, signal)
        reversible_records(tab[0, 0], P)
    for n in (1, 2, 3):
        for price in (0., 1.):
            negative = bellman(tab, saved, n, price)
            if n == 3 and len(bar) == 2 and signal > 1.:
                need(negative > 0, "signed countermodel at actual b prefixes")
    return signal, saved


if __name__ == "__main__":
    comparison()
    deferred_readout()
    gap, stars = star_triangle()
    parity_orders(stars)
    same_past()
    positive_sums()
    bell_return()
    reversed_preparation()
    protected_sam()
    print(f"Star and triangle entropy gap={gap:.12f}. All proper marginals, widths 2–6 OK.")
    for i, j in ((1, 4), (4, 1), (1, 1)):
        base, retained = sealed(ordered(i, j))
        need((base > 1.e-8) == (i != j), "NPS2 informative and null controls")
        slope = crossed_heads(i, j)
        parity = parity_records(i, j)
        sam = single_sam(i, j)
        print(f"NPS2 powers {i},{j}: IX={base:.9f}, retained={retained:.9f},"
              f" crossed slope={slope:.9f}, parity slope={parity:.9f}, SAM slope={sam:.9f}")
    sealed(np.eye(2)[:, :, None])
    print("JA: literal comparison, curvature, joint payment, nonlinear hidden"
          " charge, full Bellman tree, extra records, thermal KL, swap and"
          " reversible 0/10 coding bounds, READOUT, crossed heads, parity archive"
          " and star/triangle readout, exact same-past derivatives, positive sums"
          " and Bell, reversed-preparation, common key and pointer checks OK."
          " GR_closed=false")
