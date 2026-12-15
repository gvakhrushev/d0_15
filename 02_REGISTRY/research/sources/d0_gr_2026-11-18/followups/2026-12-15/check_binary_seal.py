"""Single native flag for the four parity columns. All eight leaves are kept.

The exhaustive small trial keeps all 2^(4k) original reference amplitudes.
The larger trials group orthogonal reference strings by their four parities.
"""
import numpy as np

from check_marked_input import CX, G, Z, close, entropy, mul, need, p, power, v
from check_sealed_register import clock, d, passive, prices, references, rows


m = 7
inverse = mul(Z, mul(G, Z))


def error_interval():
    """cos(2 theta)=p^3, so 2 epsilon - 1 = T_(2dm)(2p-1) in Z[p]."""
    a, b, c, e = 1, 0, -1, 2  # T0=a+bp and T1=c+ep
    for _ in range(1, 2*d*m):
        a, b, c, e = c, e, 2*(2*e-c)-a, 2*(2*c-3*e)-b

    def above(n):
        # Sign of 10^12 * [2(1+c) - e + e sqrt(5)] - 4n.
        x, y = 10**12*(2*(1+c)-e)-4*n, 10**12*e
        if y >= 0:
            return x >= 0 or 5*y*y > x*x
        return x > 0 and x*x > 5*y*y

    need(above(143557447) and not above(143557448), "exact nonzero error interval")


def bits(width):
    return np.array(list(np.ndindex(*(2,)*width)))


def flag(y):
    """One row per unchanged reference string. CX gates act on the flag."""
    close(mul(inverse, v), [1., 0.], "one fresh flag")
    state = np.tile(mul(inverse, v), (len(y), 1))
    exponents = np.zeros(len(y), dtype=int)
    rotations = (power(G, 2*m*(d-1)), power(inverse, 2*m))
    # Native CX is block diagonal in the unchanged control.
    gates = np.stack([CX[:2, :2], CX[2:, 2:]])

    def controlled(x, line):
        return np.einsum("nij,nj->ni", gates[y[:, line]], x)

    for j, mask in enumerate(bits(4)):
        controls = np.flatnonzero(np.repeat(mask, y.shape[1]//4))
        # Each selected group contributes its k original controls. No
        # intermediate parity is measured. Conjugating a rotation by X
        # reverses its angle while leaving the controlling bit unchanged.
        for line in controls:
            state = controlled(state, line)
        state = mul(rotations[int(j != 0)], state.T).T
        for line in controls[::-1]:
            state = controlled(state, line)
        parity = y[:, controls].sum(axis=1) % 2
        exponents += (d-1 if j == 0 else -1)*(1-2*parity)
    dirty = np.any(y.reshape(len(y), 4, -1).sum(axis=2) % 2, axis=1)
    need(np.array_equal(exponents, d*dirty), "exact Walsh exponent on every row")
    target = power(G, 2*d*m)[:, 0]
    close(state, np.where(dirty[:, None], target, [1., 0.]), "literal CX word")
    return state.T


def register(cols, weights, overlaps, marker):
    """Mass, passive amplitude and entropy of each actual (B,R) block."""
    masses, amplitudes = np.zeros((2, 4)), np.zeros((2, 4))
    cq = 0.
    for b in range(2):
        for i, idx in enumerate(rows):
            V = cols[idx]*marker[b]
            block = mul(V*weights, V.T)
            masses[b, i] = np.trace(block)
            amplitudes[b, i] = v[b]*(passive[idx] @ mul(V, overlaps))
            cq += entropy(np.linalg.eigvalsh(block))
    close(masses.sum(), 1., "no postselection")
    need(masses.min() > 0, "all eight outcomes occupied")
    return masses, amplitudes, cq


def exhaustive(cols, expected):
    k = 2
    y = bits(4*k)
    groups = y.reshape(len(y), 4, k)
    u = (groups.sum(axis=2) % 2) @ np.array([8, 4, 2, 1])
    weights = np.prod(v[y]**2, axis=1)
    overlaps = weights*(-1.)**groups[:, :, :k//2].sum(axis=(1, 2))
    trial = register(cols[:, u], weights, overlaps, flag(y))
    for a, b in zip(trial, expected):
        close(a, b, "all original reference columns vs parity compression")
    # Omit one y control wherever it should occur. The true input columns
    # and their Z signs are unchanged, but the flag can now see which
    # representative of a parity was used. Passive cancellation fails.
    incomplete = y.copy()
    incomplete[:, -1] = 0
    bad, leak, _ = register(cols[:, u], weights, overlaps, flag(incomplete))
    need(np.max(abs(bad-expected[0])) > 1.e-4, "missing physical control changes masses")
    need(np.linalg.norm(leak[1]) > 1.e-7, "dirty flag has a passive amplitude")


def check(data, k, marker, epsilon):
    cols, _, q, _ = data
    weights, overlaps = references(k)
    alpha = weights[0]
    f = np.array([p*(1-q), p**2*(1-q), q, 0.])
    ideal_prices, _, ideal = prices(data, weights)
    clean, rest = ideal
    close(clean, alpha*f, "true fresh input")
    expected = np.stack([clean+epsilon*rest, (1-epsilon)*rest])
    trial = register(cols, weights, overlaps, marker)
    law, amplitudes, cq = trial
    close(law, expected, "noisy binary flag joint weights")
    close(law.sum(axis=0), ideal.sum(axis=0), "unconditional report unchanged")
    if k == 2:
        exhaustive(cols, trial)
    # Only the clean input returns. The denominators are the actual
    # measured masses, including false positives in B=0.
    raw = np.array([passive[idx] @ cols[idx, 0] for idx in rows])
    gain = p**(12*k+1)
    close(amplitudes/np.sqrt(gain), np.stack([raw, np.zeros(4)]), "passive contraction")
    h = np.sum(amplitudes**2/law)
    close(h/gain, raw**2 @ (1/expected[0]), "normalized RC3 return")
    need(0 < h/gain < raw[:3]**2 @ (1/clean[:3]), "positive dilution of the return")

    # The full state is pure before registration. With the references
    # traced, the input entropy is H(weights), and dephasing the flag
    # alone increases it by (1-alpha) h(epsilon).
    binary = entropy([epsilon, 1-epsilon])
    full = entropy(law.ravel())
    hidden = sum(total*entropy([a/total, epsilon*r/total])
                 for a, r, total in zip(clean, rest, expected[0]))
    close(full, entropy(ideal.ravel())+(1-alpha)*binary-hidden,
          "joint registration with all references kept")
    # Resolving B on the reduced WORK gives a pair of commuting blocks
    # before R, since the true clean and dirty subspaces are orthogonal.
    flag_only = 0.
    for amplitudes_b in marker:
        block = mul(cols*(weights*amplitudes_b**2), cols.T)
        flag_only += entropy(np.linalg.eigvalsh(block))
    close(flag_only-entropy(weights), (1-alpha)*binary, "flag-only dephasing")
    clean_post = alpha/law[0].sum()
    ambiguity = law[0].sum()*entropy([clean_post, 1-clean_post])
    close(entropy(law.sum(axis=1)), entropy([alpha, 1-alpha])+(1-alpha)*binary-ambiguity,
          "conditional ambiguity of the ideal tag")
    measured = np.array([cq-flag_only,
                         full-entropy(law.sum(axis=1))])
    # Forgetting the true tag lowers dephasing cost by convexity but
    # raises conditional report entropy. Both changes are at most H(tag|B).
    error = (measured-ideal_prices)*np.array([-1, 1])
    need(min(error) >= -1.e-11 and max(error) <= ambiguity+1.e-11,
         "conditional entropy interval")


if __name__ == "__main__":
    error_interval()
    compressed = flag(bits(4))
    eps = compressed[0, 1]**2
    need(.000143557447 < eps < .000143557448, "realized error")
    for n in (3, 4, 8, 9):
        for length in (2, 4, 10):
            check(clock(power(G, n)), length, compressed, eps)
    print(f"One fresh flag, m={m}, epsilon={eps:.12g}. Eight leaves, "
          "passive return, entropy and omitted control. GR_closed=false")
