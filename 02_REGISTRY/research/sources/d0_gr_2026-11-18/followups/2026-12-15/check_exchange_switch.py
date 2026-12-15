"""JT. A paid, reversible switch AFTER the real SC6 event and BEFORE its sign.

The old event e and private computational addresses stay live, unchanged
controls. A fresh mutable SourceI port is separate from e, Spin and oldRIGHT.
Any move to free that port, address generation, SC6 and its reverse, the
readout tail, births and closing clock cost extra. No guard, controller,
calibration, gate availability or price invariance follows from this test.
"""
from pathlib import Path
import sys

from mpmath import iv
import numpy as np
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[3] /
                       "d0_native_execution_domain_2026-10-24"))
import native_execution as nt


def need(ok, message):
    if not ok:
        raise ValueError(message)


def gray_word(table, multiple):
    """For any Boolean table on d controls emit a literal forward word.

    On control x, the Gray walk toggles the target by x dot gray(j).
    X G X = G^-1 and character orthogonality give net exponent
    2^d * multiple * table[x]. Signed powers use Z G^k Z, Z=SourceI².
    Returns the actual inverse in reverse block order, with negated powers.
    """
    n = len(table)
    d = n.bit_length()-1
    need(d > 0 and n == 1 << d and set(table) <= {0, 1}, "Boolean table")
    need(type(multiple) is int and multiple > 0, "positive multiple")
    g = (nt.Gate("G", (d,)),)
    z = (nt.Gate("SourceI", (d, d+2, d+3)),)*2

    def power(c):
        return g*c if c >= 0 else z + g*(-c) + z

    blocks = []
    for j in range(n):
        mask = j ^ (j >> 1)
        k = (j+1) % n
        flip = mask ^ k ^ (k >> 1)
        need(bin(flip).count("1") == 1, "one cyclic Gray edge")
        c = multiple*sum((-1)**bin(x & mask).count("1")*value
                         for x, value in enumerate(table))
        edge = nt.Gate("CX", (flip.bit_length()-1, d))
        blocks.append((c, edge))
    forward = tuple(a for c, edge in blocks for a in (*power(c), edge))
    reverse = tuple(a for c, edge in reversed(blocks) for a in (edge, *power(-c)))
    return forward, reverse


def columns(word, d, x):
    """Exact action G^n X^a Z^b (-1)^s on BOTH target columns, any Spin."""
    n = a = b = sign = 0
    i = 0
    while i < len(word):
        gate = word[i]
        i += 1
        if gate.op == "G":
            need(gate.wires == (d,), "rotation on scratch only")
            n += 1
        elif gate.op == "CX":
            c, target = gate.wires
            need(c < d and target == d, "read-only address")
            if (x >> c) & 1:
                n, a = -n, a ^ 1
        else:
            need(gate == nt.Gate("SourceI", (d, d+2, d+3)) and
                 i < len(word) and word[i] == gate, "paired common-port phase")
            i += 1
            n, b, sign = -n, b ^ 1, sign ^ a
    need(not (a or b or sign), "residual X, Z or relative phase")
    return n


def sample():
    # Address bits from low to high: live, U, V, actual SC6 bit e.
    # Use e on live disagreements. Otherwise force U, even on nonclicks.
    # This operates on e as supplied, including any visibility/failure.
    d, multiple = 4, 131
    desired = [((x >> 3) if x & 1 and ((x >> 1) ^ (x >> 2)) & 1
                else ((x >> 1) & 1)) for x in range(16)]
    toggle = [goal ^ (x >> 3) for x, goal in enumerate(desired)]
    fwd, rev = gray_word(toggle, multiple)
    spin = (d+2, d+3)
    z = (nt.Gate("SourceI", (d, *spin)),)*2
    g = (nt.Gate("G", (d,)),)
    copy = (nt.Gate("CX", (d-1, d)),)
    mark = (nt.Gate("CX", (d, d+1)),)
    # Fresh v -> 0; compute toggle; copy e into it; CX to old r; sign;
    # erase e from scratch; actual inverse toggle; restore the birth.
    # Uncomputation is exact as a word inverse, not a clean reset after
    # interaction. The small coherent residue stays on the clock.
    body = z+g+z+fwd+copy+mark+z+copy+rev+g
    need(nt.SOURCE_I_LOCAL**2 == sp.diag(sp.eye(4), -sp.eye(4)), "actual Spin")
    for word, counts in ((fwd, (3144, 16, 16)), (rev, (3144, 16, 16)),
                         (body, (6290, 35, 38))):
        spec = nt.Execution(d+4, (d,), (), word, nt.G_CX_SOURCE_I, d, spin)
        inv = nt.inventory(spec, max_qubits=d+4, max_expanded_stages=6363)
        need((inv.g_count, inv.cx_count, inv.source_i_count) == counts, "raw inventory")
        need(all(a.wires[0] == d if a.op != "CX" else a.wires[1] >= d
                 for a in word), "no address is a target")

    # Interval proof of a small but nonzero error, without reducing angles.
    iv.dps = 50
    p_iv = (iv.sqrt(5)-1)/2
    exponent = multiple << d
    amp = (iv.sqrt(p_iv)+1j*p_iv)**exponent
    err = abs(amp-1j)
    need(err > iv.mpf("0.00008401635") and err < iv.mpf("0.00008401636"),
         "signed quarter-turn approximation")
    eps = 0.00008401636
    p = float(nt.P)
    G = np.array(nt.G_LOCAL, dtype=float)
    v = G[:, 0]
    X = np.array([[0., 1.], [1., 0.]])
    J = np.array([[0., -1.], [1., 0.]])
    I = np.eye(2)
    # The actual central CX followed by Z is diag(I,-X) on scratch,r.
    middle = np.diag([1., 1., -1., -1.]) @ np.block([[I, 0*I], [0*I, X]])
    error = 0.
    chances = []
    for x, switch in enumerate(toggle):
        n = columns(fwd, d, x)
        need(n == exponent*switch and columns(rev, d, x) == -n, "all control words")
        rot = np.linalg.matrix_power(G, n)
        ideal = J if switch else I
        need(np.linalg.norm(rot-ideal, 2) <= eps, "all columns, signed X")
        copy_e = X if x >> 3 else I
        actual = np.kron(copy_e @ rot @ G.T, I)
        wanted = np.kron(copy_e @ ideal @ G.T, I)
        delta = actual.T @ middle @ actual - wanted.T @ middle @ wanted
        error = max(error, np.linalg.norm(delta, 2))
        need(error <= 2*eps, "full echo, including dirty columns")
        clean = np.kron(v[:, None], I)
        goal = desired[x]
        need(np.linalg.norm(wanted.T @ middle @ wanted @ clean -
                            clean @ (-X if goal else I)) < 1e-14, "clean sign and CX")
        wrong = abs((copy_e @ rot)[1-goal, 0])**2
        chances.append(abs((copy_e @ rot)[1, 0])**2)
        need(wrong <= eps**2, "event error, including rejected labels")
        for r in (np.array([1., 0.]), v):
            got = (middle @ actual @ clean @ r).reshape(2, 2)
            expected = r[1-goal]**2
            need(abs(np.linalg.norm(got[:, 1])**2-expected) <= eps**2+1e-14,
                 "plain and noisy CX readout")
    need(error > eps, "coherent echo error need not be quadratic")
    # For any upstream detector isometry D, pullback D* diag(chances) D
    # preserves the operator interval [-eps² I, eps² I]. Sample a complex
    # isometry on both columns, with independent coherent private keys.
    raw = np.array([[1, 2j], [2, 1], [1j, 3], [4, -1j]])
    detector, _ = np.linalg.qr(raw)
    key = np.kron(v, np.kron(v, v))
    embedded = np.kron(detector.reshape(2, 2, 2)[:, :, None, :],
                       key[:, None]).reshape(2, 2, 8, 2)
    delta = np.reshape(np.subtract(chances, desired), (2, 1, 8, 1))
    pullback = embedded.reshape(-1, 2).conj().T @ (delta*embedded).reshape(-1, 2)
    need(0 < np.linalg.norm(pullback, 2) <= eps**2, "arbitrary pre-sign detector")
    print(f"JT: {len(toggle)} addresses x both targets x all Spin, "
          f"m={multiple}, exponent={exponent}, forward/reverse 3144 G + 16 CX + 16 SourceI each. "
          f"Full switch {len(body)} calls, event error <= {eps**2:.10g}, "
          f"coherent echo norm {error:.10g} <= {2*eps:.10g}.")


if __name__ == "__main__":
    # Direct sum over unchanged controls gives operator norm max_x, even
    # tensored with arbitrary references. For N switches, telescoping gives
    # <= sum eps_j per direction and <= 2 sum eps_j for a matched echo.
    # Fixed isometries before/after do not increase this bound. The stronger
    # quadratic readout bound uses only this clean switch and diagonal event
    # at the cut. A detector need not be ideal, but it must be upstream,
    # unable to access the private keys or change between comparisons.
    sample()
