#!/usr/bin/env python3
"""D0-GAUGE-MASS-GAP-PLAQUETTE-001. Two commutators and one step cost."""
from fractions import Fraction as F

from golden_arithmetic import positive, powphi


def comm(A, B):
    # 2x2 commutator [A,B] = AB - BA
    def mm(X, Y):
        return [[X[0][0] * Y[0][0] + X[0][1] * Y[1][0], X[0][0] * Y[0][1] + X[0][1] * Y[1][1]],
                [X[1][0] * Y[0][0] + X[1][1] * Y[1][0], X[1][0] * Y[0][1] + X[1][1] * Y[1][1]]]
    AB, BA = mm(A, B), mm(B, A)
    return [[AB[i][j] - BA[i][j] for j in range(2)] for i in range(2)]


def frobsq(M):
    return sum(M[i][j] ** 2 for i in range(2) for j in range(2))


def main() -> int:
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    I = [[1, 0], [0, 1]]
    B = [[0, 1], [0, 0]]
    J = [[0, 0], [1, 0]]
    # off-kernel gap: commuting -> 0, non-commuting -> 2
    g_comm = frobsq(comm(B, I))
    g_off = frobsq(comm(B, J))
    assert g_comm == 0, f"commuting seam must have zero cost: {g_comm}"
    assert g_off == 2 and g_off > 0, f"off-kernel non-abelian seam must have positive cost 2: {g_off}"
    assert frobsq(comm(I, J)) == 0
    p, step = powphi(-1), powphi(-2)
    assert positive(p) and positive(step) and tuple(x+y for x, y in zip(p, step)) == (1, 0)
    # If rescalings are allowed, noncommutation still permits smaller costs.
    scaled = [[0, 0], [F(1, 10), 0]]
    assert frobsq(comm(B, scaled)) == F(1, 50)
    print("Two prescribed seams and a positive cost. No Hamiltonian gap is tested.")
    print("PASS_GAUGE_MASS_GAP_PLAQUETTE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
