"""JB6–8. Two real IZ5 blocks, a spectator and a shared JA104 key.

Finite circuit identities only. No claim about physical access or total cost.
"""
from pathlib import Path

import numpy as np

from check_fixed_record import (CX, G, I, X, Z, apply, close, front, mul,
                                need, p, prior, rot, tensor, v)

need(prior.blob(Path(__file__).with_name("check_fixed_record.py")) ==
     "d3ffaa3a2a8a87bdb7d3949a0924590aeaf03434", "IZ input")

# Each entry gives the first x, first z and data wire. Copies are at x+1,z+1.
blocks = ((0, 2, 8), (4, 6, 9))
S = np.diag([1., 1j])
half = rot(np.pi/4)


def cz(state, left, right):
    # SourceI in one complex sector. The conjugate sector gives the same CZ.
    for gate, sites in ((S, (left,)), (S, (right,)), (CX, (left, right)),
                        (S.conj(), (right,)), (CX, (left, right))):
        state = apply(state, gate, *sites)
    close(state.imag, 0., "JB6 real sign")
    return state.real.copy()


def prepare(state, turns, reverse=False):
    tape = []
    for i, turn in enumerate(turns):
        j = 2*i
        tape.extend([(G.T, (j,)), (G.T, (j+1,)), (turn, (j,)), (CX, (j, j+1))])
    for gate, sites in (reversed(tape) if reverse else tape):
        state = apply(state, gate.T if reverse else gate, *sites)
    return state


def pair(state, sites):
    mat, _ = front(state, sites)
    return mul(mat, mat.T)


def transfer(psi, k, equal_keys, omit_phase=False, omit_copy=False):
    # Wires 0..7 are the old keys, 8..10 the logical input and reference.
    # The next k births feed the final parity wire. For k=0 use an ideal
    # fair seed. Its untouched copy dephases c on every key-control pair.
    c = 11+max(1, k)
    seeds = tensor(*([v]*k)) if k else half[:, 0]
    bias = p**(3*k) if k else 0.
    alpha = (1+bias)/2 if k else 1/np.sqrt(2)
    old = tensor(*([v]*8))
    turns = [half]*4 if equal_keys else [np.linalg.matrix_power(G, i)
                                         for i in (1, 2, 4, 5)]
    state = prepare(tensor(old, psi, seeds, v), turns)
    for x, z, b in blocks:
        state = apply(cz(state, z, b), CX, x, b)

    # Two oppositely directed logical CXs give a non-involutive permutation.
    permutation = []
    for i, j in ((0, 1), (1, 0)):
        xi, zi, bi = blocks[i]
        xj, zj, bj = blocks[j]
        state = apply(state, CX, bi, bj)
        psi = apply(psi, CX, i, j)
        for a, b in ((xi, xj), (zj, zi)):
            for offset in (0, 1):
                permutation.append((a+offset, b+offset))
                state = apply(state, CX, *permutation[-1])

    state = apply(state, G.T, c)
    if omit_copy:
        need(not k and equal_keys, "unprotected fair control")
        state = apply(state, half, c)
    else:
        for j in range(11, c):
            state = apply(state, CX, j, c)
        if not k:
            state = apply(state, G, 11)

    def key_gate(state, gate, key):
        if equal_keys and not omit_copy:
            control = np.diag([(1+bias)/2, (1-bias)/2])
            close(pair(state, (c, key)), np.kron(control, I/2),
                  ("JB7 key control", c, key))
        return gate(state, c, key)

    def flip(state, left, right):
        return apply(state, CX, left, right)

    for x, z, b in blocks:
        state = key_gate(state, flip, x)
        state = key_gate(state, flip, z)
        for key in (x, z):  # s before CX, t after CX and before CZ
            if equal_keys:
                rho = pair(state, (key, b))
                err = np.abs(np.linalg.eigvalsh(rho-np.eye(4)/4)).sum()
                need(err <= bias+1.e-11, ("JB7 local trace norm", key, b, err))
                if not k:
                    close(rho, np.eye(4)/4, ("JB7 ideal pair", key, b))
            state = apply(state, CX, key, b) if key == x else cz(state, key, b)
        if not omit_phase:
            state = key_gate(state, cz, z)  # Z^t X^s X^x Z^z = (-1)^(ct) D^c
        state = key_gate(state, flip, z)
        if omit_copy and x == blocks[-1][0]:
            # With a bare fair control the last CX can see the data overlap.
            observed = pair(state, (c, x))[0, 3]
            expected = psi@apply(apply(psi, X@Z, 0), X@Z, 1)/4
            close(observed, expected, "JB7 missing copy leaks overlap")
            need(abs(observed) > .01, "nontrivial leakage witness")
            return
        state = key_gate(state, flip, x)

    if not equal_keys:
        wrong = prepare(state, turns, reverse=True).reshape(256, -1)
        projected = np.einsum("i,ij->j", old, wrong)
        need(projected@projected < .99, "JB8 old permutation matters")
    for sites in reversed(permutation):
        state = apply(state, CX, *sites)
    state = prepare(state, turns, reverse=True)
    state = apply(state, G, c)

    # Independent output built directly from the parities, with no old keys.
    masked = apply(apply(psi, X@Z, 0), X@Z, 1)
    if k:
        target = np.empty((8, len(seeds), 2))
        for label, amp in enumerate(seeds):
            bit = bin(label).count("1") % 2
            target[:, label, :] = amp*np.outer(masked if bit else psi, G[:, bit])
    else:
        target = (tensor(psi, v, v)+tensor(masked, G[:, 1], G[:, 1]))/np.sqrt(2)
    expected = tensor(old, target.ravel())
    if omit_phase:
        need(np.max(np.abs(state-expected)) > 1.e-3, "JB6 phase matters")
        return
    close(state, expected, "JB6/8 shared key, full reference and restored births")
    new = np.einsum("i,ij->j", old, state.reshape(256, -1))
    passive = np.einsum("ij,j->i", new.reshape(8, -1), tensor(*([v]*(c-10))))
    close(passive, alpha*psi, "JB8 passive amplitude")
    need(passive@passive >= .25-1.e-11, "JB8 passive mass")


def check():
    psi = apply(tensor(v, G@v, G.T@v), CX, 0, 1)
    psi = apply(psi, CX, 1, 2)
    need(all(np.linalg.det(pair(psi, (j,))) > .01 for j in range(3)),
         "entangled test input")
    transfer(psi, 0, True)
    transfer(psi, 0, True, omit_phase=True)
    transfer(tensor(I[0], half[:, 0], v), 0, True, omit_copy=True)
    for k in (1, 3, 5):
        for equal_keys in (True, False):
            transfer(psi, k, equal_keys)


if __name__ == "__main__":
    check()
    print("JB6–8: masked pairs, parity, phase, reversed key permutation and"
          " passive return OK. GR_closed=false")
