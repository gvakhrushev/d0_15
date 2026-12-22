#!/usr/bin/env python3
"""Rational replay of Book 04 §04.15 on four edges and three generations.

The spin response acts on edges. The earlier 3×3 input is retained as
a dimension control. Lean proves positivity for arbitrary sizes and masks
in D0.Matter.MesonDefectTransferOrigin.
"""
from sympy import Matrix, diag, eye, kronecker_product as kron, ones, zeros


def check(ok, reason):
    if not ok:
        raise AssertionError(reason)


def assemble(L, C, V, F, P):
    e, g = L.rows, F.rows
    if any(A.shape != (e, e) for A in (L, C, V)) or F.cols != g or P.shape != (e*g, e*g):
        raise ValueError("expected three edge responses, one generation response and a common mask")
    if P.T != P or P*P != P:
        raise ValueError("orthogonal support required")
    return P*(kron(L+C+V, eye(g)) + kron(eye(e), F))*P


def main():
    # Preserve the original rational L, chiral and flavour responses.
    L = Matrix([[21, 5, 1, 0], [5, 16, 3, 1], [1, 3, 19, 4], [0, 1, 4, 13]])/10
    C = (diag(16, 14, 18, 12) + ones(4))/20
    F = Matrix([[23, 4, 1], [4, 19, 3], [1, 3, 21]])/20
    # An explicit edge square for the fourth term.
    spin = Matrix([[1, -1, 0, 0], [0, 1, -1, 0], [0, 0, 1, -1], [-1, 0, 0, 1]])
    V = spin.T*spin
    for A in (L, C, F):
        check(A == A.T and A.is_positive_definite, "input response")
    S = assemble(L, C, V, F, eye(12))
    # Independent entry law for flattened (edge, generation) indices.
    for i in range(12):
        for j in range(12):
            e, g = divmod(i, 3)
            d, h = divmod(j, 3)
            expected = (L[e,d]+C[e,d]+V[e,d] if g == h else 0) + (F[g,h] if e == d else 0)
            check(S[i,j] == expected, ("wrong tensor factor", i, j))
    check(S == S.T and S.is_positive_definite, "uncut transfer")
    P = kron(diag(1, 0, 1, 1), eye(3))
    cut = assemble(L, C, V, F, P)
    check(cut == P*S*P and cut.is_positive_semidefinite and cut.rank() == 9, "support")
    check(cut[0,0]-cut[1,1] == F[0,0]-F[1,1] != 0, "flavour splitting")
    plain = assemble(400*eye(4), zeros(4), zeros(4), zeros(3), P)
    check(plain == 400*P and plain[0,0] == plain[1,1], "blind seed")

    old_spin = (diag(60, 55, 65) + 3*ones(3))/100
    for args in [(L, C, old_spin, F, P), (L, C, F, V, P), (L, C, V, F, 2*P)]:
        try:
            assemble(*args)
        except ValueError:
            continue
        raise AssertionError("invalid spin, flavour or support was accepted")
    check(assemble(-eye(4), zeros(4), zeros(4), zeros(3), P)[0,0] < 0,
          "positivity requires a hypothesis on the seed")
    print("PASS_MESON_TYPED_CARRIER_FIN_E_X_GEN dimension=12 compressed_rank=9")
    print("PASS_MESON_TRANSFER_OPERATOR_POSITIVE only flavour acts on generations")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
