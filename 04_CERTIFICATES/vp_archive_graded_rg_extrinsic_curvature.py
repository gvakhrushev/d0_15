#!/usr/bin/env python3
"""Check isometric compression, then the actual unscaled cycle projection.

The orthogonal projector normalizes the duplicated vertex. Its discarded
part kills every lifted vertex column, so normalization on those columns
does not change the defect. The four-factor calculation uses the direct
sum of the four directional Gram terms.
"""
from fractions import Fraction
from itertools import product


def mat_mul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    C = [[Fraction(0) for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for p in range(k):
            if A[i][p]:
                for j in range(m):
                    C[i][j] += A[i][p] * B[p][j]
    return C


def mat_sub(A, B):
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_transpose(A):
    return [list(col) for col in zip(*A)]


def mat_trace(A):
    return sum(A[i][i] for i in range(len(A)))


def make_eye(n):
    return [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]


def test_rg_extrinsic_curvature_algebra():
    # Coarse space: dimension 2; fine space: dimension 3
    # Isometric embedding J : R^2 -> R^3
    J = [[Fraction(1), Fraction(0)],
         [Fraction(0), Fraction(1)],
         [Fraction(0), Fraction(0)]]
    JT = mat_transpose(J)
    I2 = make_eye(2)
    if not (mat_mul(JT, J) == I2):
        raise AssertionError("J* J != I")

    # Symmetric fine Dirac D_f (3x3)
    Df = [[Fraction(0), Fraction(1), Fraction(1)],
          [Fraction(1), Fraction(0), Fraction(0)],
          [Fraction(1), Fraction(0), Fraction(0)]]
    if not (mat_transpose(Df) == Df):
        raise AssertionError("D_f not symmetric")

    # R_RG = J* Df^2 J - (J* Df J)^2
    Df2 = mat_mul(Df, Df)
    JT_Df2_J = mat_mul(JT, mat_mul(Df2, J))
    Dc = mat_mul(JT, mat_mul(Df, J))
    Dc2 = mat_mul(Dc, Dc)
    R_RG = mat_sub(JT_Df2_J, Dc2)

    # Gram operator T* T where T = (I3 - J JT) Df J
    I3 = make_eye(3)
    P_perp = mat_sub(I3, mat_mul(J, JT))
    T = mat_mul(P_perp, mat_mul(Df, J))
    TT_T = mat_mul(mat_transpose(T), T)

    # Fundamental identity check
    if not (R_RG == TT_T):
        raise AssertionError("Fundamental identity R_RG == T* T failed")

    # Invariants for this 1D seam block:
    tr = mat_trace(R_RG)
    if R_RG != [[1, 0], [0, 0]] or tr != 1:
        raise AssertionError(f"Expected trace 1, got {tr}")

    # Mutation control: corrupt J so J* J != I
    J_mut = [[Fraction(2), Fraction(0)],
             [Fraction(0), Fraction(1)],
             [Fraction(0), Fraction(0)]]
    JT_mut = mat_transpose(J_mut)
    Dc_mut = mat_mul(JT_mut, mat_mul(Df, J_mut))
    R_RG_mut = mat_sub(mat_mul(JT_mut, mat_mul(Df2, J_mut)), mat_mul(Dc_mut, Dc_mut))
    T_mut = mat_mul(mat_sub(I3, mat_mul(J_mut, JT_mut)), mat_mul(Df, J_mut))
    TT_T_mut = mat_mul(mat_transpose(T_mut), T_mut)
    if not (R_RG_mut != TT_T_mut):
        raise AssertionError("Mutation control failed: non-isometry was not detected")


def cycle_defect(L):
    n = L + 1
    # Vertex block, then oriented edges. D is incidence plus its transpose.
    D = [[0] * (2*n) for _ in range(2*n)]
    B = [[0] * (2*L) for _ in range(2*n)]
    for i in range(n):
        D[n+i][i] = D[i][n+i] = -1
        j = (i + 1) % n
        D[n+i][j] = D[j][n+i] = 1
        B[i][i % L] = 1
        if i < L:
            B[n+i][L+i] = 1
    # P = B (Bᵀ B)⁻¹ Bᵀ, using the exact counting metric.
    inverse = make_eye(2*L)
    inverse[0][0] = Fraction(1, 2)
    P = mat_mul(mat_mul(B, inverse), mat_transpose(B))
    if mat_mul(P, P) != P or mat_transpose(P) != P:
        raise AssertionError("not an orthogonal projection")
    T = mat_mul(mat_sub(make_eye(2*n), P), mat_mul(D, B))
    endpoints = (L, 2*L-1)
    expected = [[Fraction((j in endpoints)*((i == L) - (i == 0)), 2)
                 for j in range(2*L)] for i in range(2*n)]
    if T != expected:
        raise AssertionError((L, "lost endpoint amplitude"))
    R = mat_mul(mat_transpose(T), T)
    row = [Fraction(j in endpoints, 2) for j in range(2*L)]
    if mat_trace(R) != 1 or R != [row if i in endpoints else [0]*(2*L) for i in range(2*L)]:
        raise AssertionError((L, "rank-one Gram"))
    return R


def test_product_trace_law():
    for L in (2, 3, 4, 5, 10):
        R = cycle_defect(L)
        diagonal = [int(2*row[i]) for i, row in enumerate(R)]
        # Visit the whole diagonal of the Kronecker sum.
        trace = Fraction(sum(map(sum, product(diagonal, repeat=4))), 2)
        if trace != 32*L**3 or trace / (2*L)**4 != Fraction(2, L):
            raise AssertionError((L, trace))


if __name__ == "__main__":
    test_rg_extrinsic_curvature_algebra()
    test_product_trace_law()
    print("PASS: vp_archive_graded_rg_extrinsic_curvature")
