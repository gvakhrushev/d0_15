"""Measured RC1. Accumulated leakage and the RC3 determinant on the same cut.

One real logical block, one copy per untouched spectator. The density has
trace one at each stage. Its sum counts visits without averaging over time.
"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-14"))
from check_common_reader import close, mul, need, p, proj, tensor, z
from check_measured_heat import I, birth, born, cx, helper, measured, recovered, router, sectors


sizes = [1, 2, 4, 8, 8, 24, 48, 48]
edges = np.cumsum([0]+sizes)
N = int(edges[-1])
slots = [slice(i, j) for i, j in zip(edges, edges[1:])]


def clock(U):
    """Close the actual last CX by pulling its output back one stage at a time."""
    refs = [birth(1), birth(2), birth(4), I, router, helper, np.eye(48)]
    calls = [*refs[:3], U, router, helper, cx]
    T = np.zeros((N, N))
    for i, op in enumerate(calls):
        T[slots[i+1], slots[i]] = op
    residual = cx
    for i in reversed(range(len(refs))):
        parent = mul(refs[i].T, residual)
        T[slots[i+1], slots[-1]] = residual-mul(refs[i], parent)
        residual = parent
    T[slots[0], slots[-1]] = residual
    close(mul(T.T, T), np.eye(N), "full measured unitary including 11")
    return T


def cut_and_visits(T, q):
    """Keep the recorded addresses separate from the router onwards."""
    P = np.zeros_like(T)
    visits = np.zeros_like(T)
    state = np.eye(N)[:, 0]
    for i, slot in enumerate(slots):
        pieces = state[slot].reshape(1 if i < 5 else 3, -1)
        masses = np.sum(pieces**2, axis=1)
        close(masses, [1.] if i < 5 else [1-q, q, 0.], "true stage law")
        for j, x in enumerate(pieces[:2]):
            start = slot.start+j*len(x)
            sub = slice(start, start+len(x))
            visits[sub, sub] = proj(x)
            P[sub, sub] = proj(x)/masses[j]
        if i+1 < len(slots):
            state = mul(T, state)
    close(np.trace(P), 5+3*2, "retained rank")
    close(mul(P, P), P, "retained projection")
    close(np.trace(visits), len(slots), "one unit of mass per stage")
    close(mul(P, visits), visits, "no loss before closure")
    return P, visits, state


def check(U, q, overlaps, aligned=False):
    T = clock(U)
    if aligned:
        close(T, measured(U, q), "independent RC1 closure")
    P, visits, leaf = cut_and_visits(T, q)
    leakage = mul(np.eye(N)-P, mul(T, P))
    close(leakage[:, :slots[-1].start], 0., "only final columns leak")
    F = mul(leakage.T, leakage)
    ledger = np.trace(mul(F, visits))
    returns = np.array([p, p**3])*overlaps
    masses = np.array([1-q, q])
    close(ledger, 1-masses@returns, "accumulated Tr(F rho)")

    # RC3 uses the normalized occupied spaces even when their masses differ.
    root = T[0, slots[-1]]
    h = root@mul(P[slots[-1], slots[-1]], root)
    close(h, sum(returns), "CC* in RC3")
    spectrum = np.linalg.eigvalsh(F)
    need(min(spectrum) >= -1.e-12 and max(spectrum) <= 1+1.e-12, "leakage spectrum")
    for rate in (z, .25):
        logdet = np.sum(np.log1p(-rate*spectrum))
        close(logdet, np.log1p(-rate)+np.log1p(-rate*(1-h)), "RC3 log determinant")
        close(np.prod(1-rate*spectrum), (1-rate)*(1-rate+rate*h), "RC3 denominator")
        if rate == z:
            J = -logdet

    if aligned:
        coherent = leaf@mul(F, leaf)
        close(coherent, 1-np.sum(np.sqrt(masses*returns))**2, "erased address")
        need(abs(coherent-ledger) > .1, "coherent leaf is a different reading")
        need(abs((1-returns.mean())-ledger) > .01, "uniform occupied leaves are wrong")
        squared = masses**2/np.sum(masses**2)
        need(abs((1-squared@returns)-ledger) > .01, "counting probabilities twice")
        need(abs((1-ledger)-h) > .1, "probabilities cannot normalize the RC3 cut")
    return ledger, J


def main():
    base, q = recovered(8)
    axes = [mul(E, born)/np.linalg.norm(mul(E, born)) for E in sectors[:2]]
    close(mul(base, born), np.sqrt(1-q)*axes[0]+np.sqrt(q)*axes[1], "aligned input")
    check(base, q, np.ones(2), True)
    # Genuine within-label rotations of WORK, different in 0 and 10.
    angles = np.array([.43, -.72])
    rotation = sectors[2].copy()
    for theta, E in zip(angles, sectors[:2]):
        c, s = np.cos(theta), np.sin(theta)
        rotation += mul(tensor(np.array([[c, -s], [s, c]]), np.eye(4)), E)
    check(mul(rotation, base), q, np.cos(angles)**2)

    # Move only the mixing angle. Both occupied leaf directions stay fixed.
    step = .001
    rows = []
    for target in (q-step, q+step):
        theta = np.arcsin(np.sqrt(target))-np.arcsin(np.sqrt(q))
        u, w = axes
        turn = I+(np.cos(theta)-1)*(proj(u)+proj(w))
        turn += np.sin(theta)*(np.outer(w, u)-np.outer(u, w))
        rows.append(check(mul(turn, base), target, np.ones(2), True))
    slope = (np.array(rows[1])-rows[0])/(2*step)
    close(slope, [p**2, 0.], "aligned ledger vs J", 2.e-10)
    print(f"RC1 D={N}, 0/10/11, ledger slope={slope[0]:.12f}, J slope={slope[1]:.2g}. "
          "GR_closed=false")


if __name__ == "__main__":
    main()
