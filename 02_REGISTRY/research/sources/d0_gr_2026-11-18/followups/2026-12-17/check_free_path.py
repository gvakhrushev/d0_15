"""Deterministic float64 checks, not a proof or a synthesis of the LB267 device.

Four coherent LB267 inputs, two spectator bits, one output. Spin is an exact
fourfold tensor multiplicity. We use a real dilation of the prescribed effect.
The empty and marked inputs do not have permanent individual classical copies.
"""
import numpy as np

N, SPIN, L = 4, 4, 5
K, D, M = L + 3, 8 * N, 4
P = (np.sqrt(5.) - 1) / 2
I = np.eye(D)
H, HP, B0 = I[:, ::8], I[:, 6::8], I[:, ::2]
B = np.diag(np.arange(D) % 2 == 0).astype(float)
G = np.array([[np.sqrt(P), -P], [P, np.sqrt(P)]])


def mat(a, *others):
    # Explicit contractions also work on Accelerate under -W error.
    for b in others:
        a = np.einsum("...ij,...jk->...ik", a, b)
    return a


def check(got, want, what, tol=3e-11):
    err = float(np.max(np.abs(got - want)))
    if not err <= tol:
        raise ArithmeticError(f"{what}: error {err:g}")


def require(ok, what):
    if not ok:
        raise ArithmeticError(what)


def closure():
    # ZC12c separately on every old label, with both total parities.
    g1, g2, shift = (np.zeros_like(I) for _ in range(3))
    for y in range(N):
        def pair(j):
            i = 8 * y + 2 * j
            b = bin(i).count("1") % 2
            return [i + b, i + 1 - b]
        for j in range(M):
            a, c = pair(j), pair((j + 1) % M)
            g1[np.ix_(a, a)] = G
            g2[np.ix_(a, a)] = G if j == 0 else G.T
            shift[np.ix_(c, a)] = np.eye(2)
    return [g1, g2, shift]


def word(delta):
    # LB266 with scene dimension 1, memory dimension 2, W_table=1,
    # mu=1, k=p^2/8. F=cos(delta)^2. LB267 is the effect of output 1.
    u, k, q0 = np.cos(delta), P**2 / 8, 2 * P**3
    q = q0 * (1 + P * (P * u + k * u**2))
    g = np.array([0., -1., 1., 0.]) * np.sin(delta) * (P + 2 * k * u)
    e = np.outer(np.eye(N)[0], g)
    effect = q * np.eye(N) + (q0 * P**2 / 8) * (e + e.T)
    lam, v = np.linalg.eigh(effect)
    require(.1 < lam.min() < lam.max() < .9, "nonconstant effect")
    theta = np.arcsin(np.sqrt(lam))
    # A reversible probe copy of one input bit is undone before mixing.
    cx = I[:, [j ^ ((j // 8) & 1) for j in range(D)]]
    mix = np.kron(v, np.eye(8))
    rot = np.zeros_like(I)
    for j, t in enumerate(theta):
        c, s = np.cos(t), np.sin(t)
        sl = slice(8 * j, 8 * (j + 1))
        rot[sl, sl] = np.kron(np.eye(M), [[c, -s], [s, c]])
    return effect, v, theta, [cx, cx.T, mix.T, rot, mix]


def bridge(x, frame, theta, steps, rng):
    # Work in the common frame. Extra axes grow as arbitrary nested subspaces
    # of im(B') perpendicular to the principal planes. Endpoints are exact.
    y = mat(frame, mat(frame.T, x)) / np.cos(theta)
    normal = (y - x * np.cos(theta)) / np.sin(theta)
    c = frame.shape[1] - N
    extra = mat(frame, np.linalg.svd(mat(y.T, frame), full_matrices=True)[2][N:].T)
    extra = mat(extra, np.linalg.qr(rng.standard_normal((c, c)))[0])
    check(mat(x.T, extra), 0, "perpendicular extras")
    count = [0, *sorted(rng.choice(np.arange(1, c), steps - 1, replace=False)), c]
    cuts = []
    for j, size in enumerate(count):
        t = theta * j / steps
        a = np.column_stack((x * np.cos(t) + normal * np.sin(t), extra[:, :size]))
        check(mat(a.T, a), np.eye(a.shape[1]), "orthonormal active frame")
        cuts.append(mat(a, a.T))
    check(cuts[-1], mat(frame, frame.T), "boundary")
    return cuts, y


def channels(gates, cuts, x, target, theta):
    # Sum all 2^L histories including failed intermediate projections.
    histories = x[None, :, :]
    transport = x
    for j, u in enumerate(gates):
        p = cuts[j + 1]
        moved = mat(u, histories)
        histories = np.concatenate((mat(p, moved), mat(I - p, moved)))
        a, s, b = np.linalg.svd(mat(p, u, cuts[j]))
        transport = mat(a * (s > 1e-09), b, transport)
    check(transport, target, "product of partial polar isometries")
    check(histories[0], target * np.cos(theta / L)**L, "all accepted")
    check(np.einsum("kai,kaj->ij", histories, histories), np.eye(N), "all records")
    same = mat(target.T, mat(B, histories))
    check(mat(B, histories), mat(target, same), "no input reaches extra active axes")
    t, u = theta[:, None], theta[None, :]
    kernel = (np.cos((t - u) / L)**L + np.cos((t + u) / L)**L) / 2
    check(kernel.diagonal(), (1 + np.cos(2 * theta / L)**L) / 2, "diagonals")
    # Choi coefficients for every i,j. Divide by trace only after selecting B.
    check(np.einsum("kai,kbj->abij", same, same),
          np.einsum("ai,bj,ij->abij", np.eye(N), np.eye(N), kernel), "coherences")
    other = mat(I-B, *reversed(gates), x) / np.sin(theta)
    check(mat(other.T, other), np.eye(N), "negative isometry")
    neg = mat(other.T, mat(I-B, histories))
    check(mat(I-B, histories), mat(other, neg), "negative support")
    refused = (np.cos((t - u) / L)**L - np.cos((t + u) / L)**L) / 2
    check(np.einsum("kai,kbj->abij", neg, neg),
          np.einsum("ai,bj,ij->abij", np.eye(N), np.eye(N), refused), "negative coherences")
    check(refused.diagonal() + kernel.diagonal(), 1, "two answers")
    require(np.max(np.abs(kernel.diagonal() - np.cos(theta)**2)) > .01,
            "measurement changes the bare issue probability")


def heat(clock):
    freq = np.linalg.eigvalsh(clock + clock.T)
    periods = (L + K) * M
    angles = (np.arange(periods)[:, None] * 2 * np.pi +
              np.array([-2., 2.]) * np.arccos(np.sqrt(P))) / periods
    check(freq, np.sort(np.repeat(2 * np.cos(angles), N)), "full clock spectrum")
    group = np.repeat(np.arange(3), [9, 11, 13])
    adj = (group[:, None] != group[None, :]).astype(float)
    check(adj.sum(), 718, "K(9,11,13)")
    c = 1 / (adj.sum(axis=0) + 2)
    spatial = np.eye(33) - adj * np.sqrt(np.outer(c, c))
    spec = np.linalg.eigvalsh(spatial - freq[:, None, None] * np.diag(c))
    beta = 2 * P**2
    z01 = SPIN * (2 * np.exp(-beta * spec).sum() + 359 * len(clock))
    return spec, np.log(z01) / beta


def loss(eigs, z):
    return -np.log1p(-z * eigs).sum()


def trial(delta, seed):
    rng = np.random.default_rng(seed)
    e, v, theta, forward = word(delta)
    gates = forward + [a.T for a in reversed(forward)] + closure()
    prefixes = [I]
    require(len(forward) == L and len(gates) == L + K, "lengths")
    clock = np.zeros((len(gates) * D,) * 2)
    for j, u in enumerate(gates):
        check(mat(u.T, u), I, "complete unitary step")
        prefixes.append(mat(u, prefixes[-1]))
        i = (j + 1) % len(gates)
        clock[D*i:D*(i+1), D*j:D*(j+1)] = u
    w, m = prefixes[L], prefixes[-1]
    check(mat(m.T, H), HP, "both root parities")
    orbit = np.hstack([mat(*([m] * j + [H])) for j in range(2 * M)])
    gram = np.kron([[1., P**3], [P**3, 1.]], np.eye(N * M))
    check(mat(orbit.T, orbit), gram, "cyclic root ZC12c")
    one = mat(w.T, I - B, w)
    for h in (H, HP):
        check(mat(h.T, one, h), e, "same effect and angles")
    recorded = np.vstack([H * row for row in np.eye(N)])
    copied = mat(recorded.T, np.kron(np.eye(N), one), recorded)
    check(copied, np.diag(e.diagonal()), "permanent copy removes off-diagonals")
    require(np.linalg.norm(copied - e) > 1.e-3, "copy control")

    front, y = bridge(mat(H, v), mat(w.T, B0), theta, L, rng)
    back, yp = bridge(mat(HP, v), mat(w.T, B0), theta, K, rng)
    cuts = [mat(u, p, u.T) for u, p in zip(prefixes, front + back[-2::-1])]
    check(cuts[0], cuts[-1], "cycle")
    check(cuts[L], B, "issue")
    channels(forward, cuts, mat(H, v), mat(w, y), theta)
    suffix = B
    for j in range(L, L + K):
        suffix = mat(cuts[j + 1], gates[j], suffix)
    check(suffix, mat(mat(H, v) * np.cos(theta / K) ** K, mat(w, yp).T), "tail and dropped axes")

    active = np.zeros_like(clock)
    for i, p in enumerate(cuts[:-1]):
        active[D*i:D*(i+1), D*i:D*(i+1)] = p
    leak = mat(np.eye(len(clock)) - active, clock, active)
    f = mat(leak.T, leak)
    spectrum = np.concatenate((np.ones(B0.shape[1] - N),
                               np.tile(np.sin(theta / L)**2, L),
                               np.tile(np.sin(theta / K)**2, K)))
    check(np.linalg.eigvalsh(f), np.sort(np.pad(spectrum, (0, len(f)-len(spectrum)))),
          "full spectrum with all archive losses")
    for z in (2.**-20, .31):
        chol = np.linalg.cholesky(np.eye(len(f)) - z * f)
        ld = 2 * np.log(np.diag(chol)).sum()
        check(-SPIN * ld, SPIN * loss(spectrum, z), "full determinant")
    for mode in range(12):
        # Arbitrary intermediate ranks, including zero. Identity transport
        # of the root until issue is deliberately suboptimal.
        pc = [mat(H, H.T)]
        for _ in range(1, L):
            a = np.linalg.qr(rng.standard_normal((D, int(rng.integers(D+1)))))[0]
            pc.append(mat(a, a.T) if mode else pc[0])
        pc.append(mat(w.T, B, w))
        cost = sum(loss(np.linalg.eigvalsh(mat(a, I - b, a)), z)
                   for a, b in zip(pc, pc[1:]))
        require(cost > L * loss(np.sin(theta / L)**2, z) + 1.e-6, "hostile path")
    spec, hval = heat(clock)
    return spec, hval, -SPIN * ld


def main():
    a, h, j = trial(.63, 7)
    b, k, l = trial(1.74, 13)
    check(a, b, "heat spectrum across settings")
    check(h, k, "G12-G14 full heat")
    require(abs(j - l) > 1.e-3, "feedback should vary")
    print(f"OK rank {SPIN*N} -> {SPIN*D//2} -> {SPIN*N}, L={L} K={K}, "
          f"heat={h:.10f}, J(.31)={j:.10f},{l:.10f}")


if __name__ == "__main__":
    main()
