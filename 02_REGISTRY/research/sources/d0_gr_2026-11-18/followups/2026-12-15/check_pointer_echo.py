"""Two-wire NPS2. A physical pointer outside the two IZ5 masks.

Use JB6 on both original wires after the reverse leg. No mask transfer on
the external head and no second registration. Finite checks, not a tariff.
"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-14"))
from check_mask_transfer import (CX, G, I, X, Z, apply, blocks, close, cz, front,
                                 half, mul, need, p, pair, prepare, tensor, v)


def power(n):
    return np.linalg.matrix_power(G, n)


def source(k, turn=None):
    """Generate all reference amplitudes before compressing orthogonal columns."""
    state = tensor(*([v]*(k+2)))
    for bit in (k, k+1):
        state = apply(state, G.T, bit)
    if turn is not None:
        state = apply(state, turn @ G.T, 0)
    for i in range(k):
        for bit in (k, k+1):
            state = apply(state, CX, i, bit)
    if turn is not None:
        state = apply(state, G @ turn.T, 0)
    for bit in (k, k+1):
        state = apply(state, G, bit)
    # Reference includes the untouched witness. Compress its two orthogonal
    # columns to a single spectator qubit; preserve its actual passive row.
    basis = state.reshape(-1, 2) @ G
    w = turn[:, 0]**2 if turn is not None else (1+p**(3*k)*np.array([1., -1.]))/2
    close(mul(basis.T, basis), np.diag(w), "full-rank reference columns")
    spectator = basis/np.sqrt(w)
    passive = tensor(*([v]*(k+1))) @ spectator
    close(passive, [np.sqrt(w[0]), 0.], "one passive column")
    return np.sqrt(w)[:, None]*G.T, passive, w[0]


def rotation(state, R):
    # IZ6 on event data at 8. Its current key pair is at 0 and 2.
    for op, sites in ((CX, (2, 0)), (CX, (0, 8)), (R, (8,)),
                      (CX, (0, 8)), (CX, (2, 0))):
        state = apply(state, op, *sites)
    return state


def bank(state, R, reverse=False):
    state = rotation(state, R)
    if reverse:
        state = apply(apply(state, Z, 0), Z, 8)
    for sites in ((8, 9), (0, 4), (1, 5), (6, 2), (7, 3)):
        state = apply(state, CX, *sites)
    if not reverse:
        state = apply(apply(state, Z, 0), Z, 8)
    return rotation(state, R.T)


def check_second(rho, turns, m, bias):
    # At the copied head x=x_e xor x_r. The current z_r is independent
    # of x. NPS2 leaves the off-diagonal head entry b sqrt(p) p unchanged.
    signs = [t[0, 0]**2-t[1, 0]**2 for t in turns]
    px = (1+signs[0]*signs[2]*np.array([1., -1.]))/2
    off = signs[3]*bias*v.prod()
    D = np.array([[1-m, off], [off, m]])
    actual = np.kron(np.diag([px[0], 0.]), D)+np.kron(np.diag([0., px[1]]), X @ D @ X)
    close(rho, actual, "second CX exact joint input")
    fair = .5*np.diag([1-m, m, m, 1-m])
    distance = np.sum(abs(np.linalg.eigvalsh(rho-fair)))
    need(distance <= abs(signs[0]*signs[2])+abs(signs[3])+1.e-11, "unequal key bound")


def physical(A):
    return np.kron(A.T @ Z, I) @ CX @ np.kron(A, I)


def check(n, reverse, turns):
    # Wires 0..7 old keys, 8/9 data, 10 external head, 11/12 spectators,
    # 13/14 shared parity source, 15 shared target. All are retained.
    event, pe, w = source(1, power(5))
    r, pr, s = source(2)
    bias = p**6
    delta = 1-w
    need(0 < delta <= .25, "weak mixing at n_WORK=2")
    alpha = s*w
    old = tensor(*([v]*8))
    initial = np.einsum("ie,jr->erij", event, r).ravel()
    state = tensor(old, initial, v, v, v, v)
    # Put the fresh head immediately after the two WORK wires.
    state = state.reshape(1024, 4, 2, 8).transpose(0, 2, 1, 3).ravel()
    state = prepare(apply(state, G.T, 10), turns)
    for x, z, b in blocks:
        state = apply(cz(state, z, b), CX, x, b)
    R, S = power(n), power(reverse)
    state = bank(state, R)
    first = pair(state, (4, 10))
    state = apply(state, CX, 4, 10)
    second = pair(state, (10, 9))
    state = apply(state, CX, 9, 10)
    state = bank(state, S, True)

    # The same logical CX occurs on each leg, so the old key permutation
    # has returned to the identity. Transfer both original wires via JB6.
    c = 15
    state = apply(state, G.T, c)
    for i in (13, 14):
        state = apply(state, CX, i, c)
    for x, z, b in blocks:
        state = apply(apply(state, CX, c, x), CX, c, z)
        state = apply(state, CX, x, b)
        state = cz(cz(state, z, b), c, z)
        state = apply(apply(state, CX, c, z), CX, c, x)
    state = apply(prepare(state, turns, reverse=True), G, c)
    state = state.reshape(256, -1)
    detached = np.einsum("i,ij->j", old, state)
    close(state, np.outer(old, detached), "all eight keys returned to v")
    output = tensor(detached, v)
    for op, sites in ((CX, (2, 8)), (G, (8,)), (CX, (2, 8))):
        output = apply(output, op, *sites)
    leaves, _ = front(output, [2])
    close(leaves[1, 1::2], 0., "11 never reached")
    actual = np.sum(leaves**2, axis=1)
    row = tensor(v, v, pe, pr, v, v, v, v)
    amp = v*(leaves @ row)

    q = p**2+p**3*(R @ v)[1]**2
    m = .5+bias*(1-2*delta)*(q-.5)
    close(actual, [1-m, m], "finite pointer mass")
    check_second(second, turns, m, bias)
    j = tensor(v, v)
    overlap = ((physical(R) @ j)*(physical(S) @ j)).reshape(2, 2).sum(axis=0)
    out = (1+p**6)/2
    mu = p*v**2
    close(amp, alpha*out*np.sqrt(mu)*overlap, "no JB9 readout factor")
    h = np.sum(amp**2/actual)
    scale = (alpha*out)**2
    close(h, scale*np.sum(mu*overlap**2/actual), "normalized return")
    if n == reverse:
        close(overlap, [1-q, q], "matched slots")
        ideal = 2*scale*np.sum(mu*overlap**2)
        need(abs(h-ideal) <= ideal*bias/(1-bias), "finite denominator bound")
        gain = 2*scale*p*(p-q)
        close(gain, 2*scale*(mu[0]*(1-q)-mu[1]*q), "uniform single-leg gain")
        need(gain > 0., "strict common orientation")
        # At matching each derivative of the squared numerator contributes
        # one q_i dq_i. Only the forward leg moves the observed denominator.
        x = overlap/actual
        backward = scale*(mu[0]*x[0]-mu[1]*x[1])
        forward = backward-scale*bias*(1-2*delta)*(mu[0]*x[0]**2-mu[1]*x[1]**2)
        error = scale*mu[0]*(2*bias/(1-bias)+4*bias/(1-bias)**2)
        need(max(abs(forward-gain), abs(backward-gain)) <= error,
             "finite deviations from ideal coefficient")
        need(min(forward, backward) > 0, "finite slopes on both legs")
    return first, second, m, h


if __name__ == "__main__":
    for keys in ([half]*4, [power(i) for i in (1, 2, 4, 5)]):
        f, x, m, h = check(8, 8, keys)
        g, y, t, other = check(9, 9, keys)
        close(f, g, "constant first copy input")
        close(np.sum(abs(np.linalg.eigvalsh(y-x))), 2*abs(t-m), "second CX tariff distance")
        need(h > other, "finite matched signal")
        check(8, 9, keys)
    print("Logical echo, direct physical pointer, full-rank input and JB6 exit. "
          "Both copy inputs checked. GR_closed=false")
