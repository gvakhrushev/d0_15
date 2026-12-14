"""JA1–31, JA33–37. Late queries and joint payment on actual NPS2 outputs.

The script checks finite identities, including the Bellman countermodel.
It does not identify the physical price or supply a refining spacetime.
"""
from itertools import product
from math import atan2, cos, log, sin, sqrt
from pathlib import Path

import numpy as np

from check_fixed_record import (CX, G, I, X, Z, a, apply, close, k, mul,
                                need, p, prior, rot, tensor, v)
from check_paired_settings import H, arms, ell, mix, ordered, pi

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
    for i, j in ((1, 4), (4, 1), (1, 1)):
        base, retained = sealed(ordered(i, j))
        need((base > 1.e-8) == (i != j), "NPS2 informative and null controls")
        print(f"NPS2 powers {i},{j}: IX={base:.9f}, retained={retained:.9f}")
    sealed(np.eye(2)[:, :, None])
    print("JA: literal comparison, curvature, joint payment, nonlinear hidden"
          " charge, full Bellman tree, extra records, thermal KL, swap and"
          " reversible 0/10 coding bounds OK."
          " GR_closed=false")
