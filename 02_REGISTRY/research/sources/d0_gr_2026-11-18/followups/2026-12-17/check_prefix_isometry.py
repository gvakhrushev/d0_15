"""Finite test of unconditional prefix comparisons, including ZC12c.

The test assumes one boundary accounting for both stopping times. It does
not derive access to these probes or their physical pricing from unitarity.
"""
import numpy as np


p = (np.sqrt(5.)-1)/2
G = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
r, m = 4, 4
words = np.arange(2*m)
eye = np.eye(2*m*r)
root = eye[:, :r]


def check(x, y, label):
    np.testing.assert_allclose(x, y, rtol=2e-12, atol=2e-13, err_msg=label)


def mul(left, right):
    return np.einsum("ij,jk->ik", left, right)


def spin(u):
    return np.kron(u, np.eye(r))


def rotation(bit):
    u = np.zeros((2*m, 2*m))
    for j in words:
        if not (j & bit):
            pair = [j, j | bit]
            u[np.ix_(pair, pair)] = G
    return spin(u)


def cx(control, target):
    return spin(np.eye(2*m)[:, words ^ ((words & control != 0)*target)])


def clock():
    # Physical b,t,u with the terminal three CX of ZC2, then the full adjoint.
    w = [rotation(4), rotation(4).T, rotation(1), rotation(2), cx(1, 2),
         rotation(2), cx(1, 2), cx(2, 4), cx(4, 2), cx(2, 4)]
    # The second port index is total word parity, not the low bit.
    ports = [2*j + (b ^ (bin(j).count("1") % 2)) for j in range(m) for b in (0, 1)]
    change = spin(np.eye(2*m)[:, ports])
    first = np.kron(np.eye(m), G)
    second = first.T.copy()
    second[:2, :2] = G
    shift = np.kron(np.roll(np.eye(m), 1, axis=0), np.eye(2))
    archive = [mul(mul(change, spin(u)), change.T) for u in (first, second, shift)]
    expected = np.eye(2*m)
    expected[:2, :2] = mul(G, G)
    monodromy = mul(mul(change, spin(mul(shift, expected))), change.T)
    return w + [u.T for u in reversed(w)] + archive, monodromy


def product(layers):
    v = eye
    for u in layers:
        v = mul(u, v)
    return v


def paid(layers, offsets):
    """Integer edge prices and the actual D factors at every interface."""
    initial = np.repeat([2 + bin(j).count("1") % 2 for j in words], r)
    info = initial
    out = []
    check(len(layers), len(offsets), "offsets cover all stages")
    for u, extra in zip(layers, offsets):
        j, i = np.nonzero(u)
        k = np.where(np.abs(u[j, i]) == 1, 0, np.where(j == i, 1, 2))
        check(u[j, i]**2, p**k, "isolated conditional letters")
        after = np.zeros_like(info)
        after[j] = 2 + (info[i]+k) % 2
        c = (k + info[i] + after[j])//2 + extra
        check(2*(c-extra), k+info[i]+after[j], "one consistent output frame")
        if np.min(c) <= 0:
            raise ArithmeticError("nonpositive gross cost")
        raw = np.zeros_like(u)
        raw[j, i] = np.sign(u[j, i]) * p**(c-info[i]-after[j])
        # Each pair of inner half frames contributes one D^{-1}.
        L = p**(after[:, None]/2) * raw * p**(info[None, :]/2)
        check(L/p**extra, u, "same signed normalized columns")
        out.append(L)
        info = after
    check(info, initial, "cyclic boundary")
    return out


def first_returns(layers):
    # No renormalization on survival. Keep a distinct record at each hit.
    x = root
    hits = []
    for _ in range(2*m):
        for L in layers:
            x = mul(L, x)
        amplitude = mul(root.T, x)
        hits.append(mul(amplitude.T, amplitude))
        x = x - mul(root, amplitude)
    return np.array(hits), mul(x.T, x)


def main():
    layers, M = clock()
    n = len(layers)
    check(product(layers[:-3]), eye, "W* W on all columns")
    check(product(layers), M, "ZC12c monodromy")
    target = np.zeros(2*m)
    target[m-1], target[-1] = p**6, (1-p**6)**2
    hits, left = first_returns(layers)
    check(hits, target[:, None, None]*np.eye(r), "two first-hit masses")
    check(hits.sum(axis=0)+left, np.eye(r), "including the unfinished branch")

    reciprocal = np.zeros(n, dtype=int)
    reciprocal[[0, n-4]] = 1
    reciprocal[[1, n-5]] = -1  # matching offsets on reflected gates
    for name, shifts in (("unit", np.zeros(n, dtype=int)),
                         ("common", np.ones(n, dtype=int)),
                         ("reciprocal", reciprocal)):
        actual = paid(layers, shifts)
        # One protected bit chooses stop (identity in the same frame) or
        # continuation. Its unnormalized odds on y are <y,L*Ly>/<y,y>.
        gram = np.array([mul(L.T, L) for L in actual])
        check(gram, (p**(2*shifts))[:, None, None]*eye, "all prefix odds")
        changed = np.max(abs(gram-eye), axis=(1, 2)) > 1e-8
        check(changed, shifts != 0, "individual stop tests detect each offset")
        # At equal length a protected bit can compare inputs at two clock
        # phases. Reciprocal offsets are observable here if this is allowed.
        weights = gram[:, 0, 0]
        old_bit = weights/(weights+weights[2])
        check(max(abs(old_bit-.5)) > 1e-8, name == "reciprocal", "cross-phase probe")
        check(product(actual)/p**sum(shifts), M, "conditional one-turn map")
        raw, _ = first_returns(actual)
        mass = np.trace(raw, axis1=1, axis2=2)/r
        ratio = (mass[-1]/mass[m-1])/(target[-1]/target[m-1])
        # Divide first: even very small nonzero masses must pass relatively.
        check(ratio / p**(2*m*sum(shifts)), 1., "two-term odds distortion")
        check(abs(ratio-1.) > 1e-8, name == "common", "whole turns see only product")
        print(f"{name}: return odds factor {ratio:.12g}, changed prefixes {changed.sum()}/{n}")


if __name__ == "__main__":
    main()
