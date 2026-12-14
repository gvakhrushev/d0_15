"""Measured A67. Replay of the live HQ5 zero and paired sector rotations.

Five live bits, then r,t. Work at the completed macro boundaries. This is a
small numerical test of the symmetry, not a full bank or a heat calculation.
"""
from functools import lru_cache
from math import atan2, cos, sin, sqrt

import numpy as np


def need(ok, message):
    if not ok:
        raise ArithmeticError(message)


def close(x, y, message):
    need(np.max(np.abs(np.asarray(x)-y)) < 3.e-12, message)


p = (sqrt(5)-1)/2
a = sqrt(p)
v = np.array([a, p])
G = np.array([[a, -p], [p, a]])
theta = atan2(p, a)
zero, one = np.eye(2)
codes = np.arange(128) % 4  # 00,01 on label 0; 10 on label 1; 11 invalid


def tensor(*parts):
    out = np.array([1.])
    for part in parts:
        out = np.kron(out, part)
    return out


def hq5(sign=1):
    # In the G^{-1} basis each X...J is a signed permutation. Undo the
    # frame with five G gates. IF66's port and Spin are restored spectators.
    psi = tensor(*([G.T@v]*5))
    addresses = np.arange(32)
    for k, mask in enumerate((1, 2, 4, 7, 8, 16, 31)):
        target = 1 << (mask.bit_length()-1)
        axis = np.empty_like(psi)
        axis[addresses ^ mask] = np.where(addresses & target, -psi, psi)
        psi = a*psi+p*(sign if k == 6 else 1)*axis
    return np.einsum("ij,j->i", tensor(*([G]*5)), psi)


@lru_cache(maxsize=None)
def support(x, y, direction):
    # IF69 with six controls. Check the signed Walsh exponents on *every*
    # assignment, including addresses outside the requested sector.
    target = x ^ y
    need(target > 0 and target & (target-1) == 0 and x < y, "cube edge")
    controls = [i for i in range(128) if not i & target]
    signs = [2*direction*(-1)**bin(k & x).count("1") for k in controls]
    for u in controls:
        exponent = sum(m*(-1)**bin(k & u).count("1")
                       for k, m in zip(controls, signs))
        need(exponent == (128*direction if u == x else 0), "exact edge support")
    return 128*direction*theta


def word(label, edges, correction, complex_axes):
    # In this frame j_i is the basis state 00...0|00> or 00...0|10>.
    # No controlled odd power of G on the tail is used. In the 0 case
    # the two unconditional tail basis changes cancel on all other sectors.
    tail_frame = G if label == 0 else np.eye(2)
    frame = tensor(*([G]*5), np.eye(2), tail_frame)
    ref = 2*label
    W = np.eye(128, dtype=complex)
    for k, (x, y, direction) in enumerate(edges):
        inside = (0, 1) if label == 0 else (2,)
        need(codes[x] in inside and codes[y] in inside, "sector preserved")
        if correction == "all" or (correction == "incident" and ref in (x, y)):
            direction *= -1
        angle = support(x, y, direction)
        # NG24 conjugation by SourceI on the target wire. Its frame stays
        # unchanged when the sign of the supported rotation is reversed.
        phase = 1j if complex_axes and k % 3 == 0 else 1.
        c, s = cos(angle), sin(angle)
        rows = W[[x, y]]
        W[x] = c*rows[0]-np.conj(phase)*s*rows[1]
        W[y] = phase*s*rows[0]+c*rows[1]
    left = np.einsum("ij,jk->ik", frame, W)
    return np.einsum("ik,jk->ij", left, frame)


def measured(Y, q, refs):
    # RC3 on the two normalized occupied leaves. The final common helper
    # birth and identical terminal CXs have unit passive overlap.
    close(Y[codes == 3], 0., "invalid 11")
    sectors = (codes < 2, codes == 2)
    overlaps = []
    for keep, f, j in zip(sectors, (1-q, q), refs):
        branch = np.where(keep, Y, 0.)
        close(np.vdot(branch, branch), f, "unchanged report law")
        overlaps.append(np.vdot(j, branch)/sqrt(f))
    return np.array([p, p**3])@abs(np.array(overlaps))**2


def check(label, complex_axes):
    passive = tensor(*([v]*5))
    dark = hq5()
    close(np.vdot(dark, dark), 1., "HQ5 norm")
    close(passive@dark, 0., "HQ5 zero")
    close(passive@hq5(-1), 2*a**7*p, "IF66 wrong last sign")
    refs = (tensor(passive, zero, v), tensor(passive, one, zero))
    j = refs[label]
    q = p**2+p**3*.13
    Y = tensor(dark, sqrt(1-q)*tensor(zero, v)+sqrt(q)*tensor(one, zero))
    close(measured(Y, q, refs), 0., "both initial projections vanish")
    # Mix incident and other edges in a noncommuting word. The 0 sector
    # also uses the unread tail. The five helpers remain fully accessible.
    ref = 2*label
    edges = [(ref+x, ref+y, d) for x, y, d in
             ((4, 12, 1), (0, 4, 1), (8, 12, -1), (0, 8, -1),
              (16, 24, 1), (4, 20, -1), (0, 16, 1))]
    if label == 0:
        edges += [(0, 1, -1), (1, 5, 1), (4, 5, 1)]
    W = word(label, edges, "none", complex_axes)
    partner = word(label, edges, "incident", complex_axes)
    wrong = word(label, edges, "all", complex_axes)
    # D is used only as a proof oracle. The partner used no D gate.
    D = np.eye(128)-2*np.outer(j, j)
    close(partner, np.einsum("ij,jk->ik", np.einsum("ij,jk->ik", D, W), D),
          "reflected partner on all columns")
    close(np.einsum("ij,ik->jk", partner.conj(), partner), np.eye(128),
          "unitary partner")
    outside = codes >= 2 if label == 0 else codes != 2
    close(partner[:, outside], np.eye(128)[:, outside], "untouched sectors")

    def value(U, state=Y):
        return measured(np.einsum("ij,j->i", U, state), q, refs)

    h = value(W)
    need(h > 1.e-8, "the paired test opens a real passive projection")
    close(np.vdot(j, np.einsum("ij,j->i", W+partner, Y)), 0.,
          "opposite passive amplitudes")
    close(value(partner), h, "same measured return")
    need(abs(value(wrong)-h) > 1.e-8, "reversing every angle breaks equality")
    bright = tensor(hq5(-1), sqrt(1-q)*tensor(zero, v)+sqrt(q)*tensor(one, zero))
    need(abs(value(W, bright)-value(partner, bright)) > 1.e-8,
         "the dark input is essential")
    even = word(label, [edge for edge in edges if ref not in edge[:2]],
                "none", complex_axes)
    close(value(even), 0., "stabilizer preserves both zeros")
    return h


if __name__ == "__main__":
    for complex_axes in (False, True):
        h0, h1 = (check(label, complex_axes) for label in (0, 1))
        print(f"HQ5 live pair, complex axes={complex_axes},"
              f" h(0)={h0:.9g}, h(10)={h1:.9g}. GR_closed=false")
