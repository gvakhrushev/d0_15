"""Three live bits, one calibrated frame. Numerical checks of dark address
tests and the reached JC2 overlap, conditional on a common gate alphabet.
"""
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-14"))
from check_common_reader import G, a, close, mul, need, p, proj, tensor, unit, v


rng = np.random.default_rng(334)
I = np.eye(8)
zero = I[:, 0]
born = tensor(v, v, v)
# Address order is event/port, r, t. In 0 the tail remains quantum.
addresses = [np.diag(np.tile(bits, 2)) for bits in
             ([1, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1])]


def alphabet():
    idx = np.arange(8)
    gates = {"S": np.diag([1.]*4+[1j]*4)}
    for j in range(3):
        gates[j] = tensor(np.eye(2**j), G, np.eye(4 >> j))
        for k in range(3):
            if j != k:
                gates[j, k] = I[idx ^ ((idx >> (2-j) & 1) << (2-k))]
    return gates


def swap(i, j):
    return [(i, j), (j, i), (i, j)]


def sign(j):
    route = swap(j, 0) if j else []
    return route+["S", "S"]+route


def inverse(j):
    return sign(j)+[j]+sign(j)


def word(gates, steps):
    U = I
    for g in steps:
        U = mul(gates[g], U)
    return U


def transport(gates, W, anti):
    out = {}
    for label, U in gates.items():
        rotated = mul(W, mul(U.conj() if anti else U, W.conj().T))
        out[label] = np.exp(1j*rng.uniform(-np.pi, np.pi))*rotated
    return out


def complement(states, rank):
    # A positive effect with zero expectation on every column kills their span.
    cols = np.column_stack(states)
    u, s, _ = np.linalg.svd(cols, full_matrices=True)
    need(sum(s > 1.e-10) == 8-rank, "dark span dimension")
    return mul(u[:, -rank:], u[:, -rank:].conj().T)


def dark_tests(gates, W, passive, expected):
    # Z masks remove off-diagonal entries. This CX word is the seven-cycle
    # (x,y,z) -> (y,z,x xor y) on the nonzero strings.
    cycle = [(1, 0)]+swap(0, 1)+swap(1, 2)
    masks = [sum((sign(j) for j in active), []) for active in subsets()]
    orbit = [word(gates, mask+cycle*k) for mask in masks for k in range(7)]
    initial = mul(word(gates, inverse(0)+inverse(1)+inverse(2)), passive)
    target = mul(W, zero)
    P = proj(target)
    # Also test a mixed input with no calibration of its coherent phases.
    A = rng.normal(size=(8, 5))+1j*rng.normal(size=(8, 5))
    for calibrated, rho in ((True, proj(initial)), (False, mul(unit(A), unit(A).conj().T))):
        avg = sum(mul(U, mul(rho, U.conj().T)) for U in orbit)/len(orbit)
        q = np.vdot(P, rho).real
        close(avg, q*P+(1-q)*(I-P)/7, "monomial average")
        fail = np.vdot(I-expected[0], avg).real
        need(fail >= 3*(1-q)/7-1.e-12, "rank-four failure bound")
        if calibrated:
            close(fail, 0., "dark r=1 after every monomial")
            close(rho, P, "unique zero ray")
        else:
            need(fail > .01, "hostile mixed input")
    close(proj(initial), P, "inverse births and common passive axis")
    close(complement([mul(U, mul(W, I[:, 1])) for U in orbit], 1), P,
          "nonzero orbit spans the complement")

    prepared = [(s, mul(word(gates, s), initial)) for s in subsets()]
    # G on every subset omitting r spans P0. Omitting r or t spans I-P11.
    no_head = [x for s, x in prepared if 1 not in s]
    no_pair = [x for s, x in prepared if 1 not in s or 2 not in s]
    close(mul(I-expected[0], np.column_stack(no_head)), 0., "subset dark r=1")
    close(mul(expected[2], np.column_stack(no_pair)), 0., "subset dark 11")
    P0 = I-complement(no_head, 4)
    P11 = complement(no_pair, 2)
    recovered = [P0, I-P0-P11, P11]
    close(recovered, expected, "recovered 0, 10 and 11 at the specified ranks")
    return recovered


def subsets():
    return [[j for j in range(3) if bits[j]] for bits in product((0, 1), repeat=3)]


def hit(state, passive, sectors):
    leaves = [mul(P, state) for P in sectors]
    masses = [np.vdot(y, y).real for y in leaves]
    close(masses[2], 0., "unoccupied 11")
    h = sum(abs(np.vdot(passive, unit(y)))**2 for y in leaves[:2])
    return masses, h


def main():
    base = alphabet()
    # Matched one-bit event, controlled pointer and sign, return, then E0.
    load = [0]*8
    steps = load+[(0, 1)]+sign(0)+inverse(0)*8+[(1, 2), 2, (1, 2)]
    event = mul(word(base, load), born)[4:]
    Q = np.vdot(event, event).real
    need(.064 < Q < .194, "JC1 interval")
    q = p*p+p**3*Q
    expected_h = np.array([p*p, p**3])@((v-(a+p)*Q)**2/[1-q, q])
    for anti in (False, True):
        W, _ = np.linalg.qr(rng.normal(size=(8, 8))+1j*rng.normal(size=(8, 8)))
        gates = transport(base, W, anti)
        passive = mul(W, born)
        expected = [mul(W, mul(P, W.conj().T)) for P in addresses]
        sectors = dark_tests(gates, W, passive, expected)
        # One complex intermediate column distinguishes the two conventions.
        native = mul(base["S"], born)
        close(proj(mul(gates["S"], passive)), proj(mul(W, native.conj() if anti else native)),
              "SourceI in the chosen frame")
        state = mul(word(gates, steps), passive)
        masses, h = hit(state, passive, sectors)
        close(masses, [1-q, q, 0.], "NPS2 law")
        close(h, expected_h, "JC2 overlap in a common frame")
        # Only the passive anchor drifts. The addressed input and every
        # terminal frequency are unchanged, yet the clock overlap moves.
        shifted = mul(W, tensor(G[:, 1], v, v))
        same, wrong = hit(state, shifted, sectors)
        close(same, masses, "same registered output")
        need(abs(h-wrong) > .1, "independent passive anchor")
    print(f"Three-bit dark tests, both frames: Q={Q:.8f}, JC2 h={expected_h:.8f}")


if __name__ == "__main__":
    main()
