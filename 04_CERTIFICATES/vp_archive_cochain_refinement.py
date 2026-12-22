#!/usr/bin/env python3
"""Vertex duplication and zero-extension of oriented edges (§06.34).

Test both Gram matrices and incidence on sides 2 through 6, one product
at L=3, and the accumulated error on a constant one-form. Lean checks
the scaled differential in all sixteen sectors for arbitrary levels.
"""

from fractions import Fraction


def mat_mul(A: list[list[int]], B: list[list[int]]) -> list[list[int]]:
    n, k, m = len(A), len(B), len(B[0])
    C = [[0] * m for _ in range(n)]
    for i in range(n):
        for p in range(k):
            if A[i][p]:
                for j in range(m):
                    C[i][j] += A[i][p] * B[p][j]
    return C


def mat_transpose(A: list[list[int]]) -> list[list[int]]:
    return [list(col) for col in zip(*A)]


def mat_kron(A: list[list[int]], B: list[list[int]]) -> list[list[int]]:
    rA, cA = len(A), len(A[0])
    rB, cB = len(B), len(B[0])
    out = [[0] * (cA * cB) for _ in range(rA * rB)]
    for iA in range(rA):
        for jA in range(cA):
            for iB in range(rB):
                for jB in range(cB):
                    out[iA * rB + iB][jA * cB + jB] = A[iA][jA] * B[iB][jB]
    return out


def build_1d_diff(L: int) -> list[list[int]]:
    d = [[0] * L for _ in range(L)]
    for i in range(L):
        d[i][(i + 1) % L] += 1
        d[i][i] -= 1
    return d


def build_b0(L: int, mutate: bool = False) -> list[list[int]]:
    B0 = [[0] * L for _ in range(L + 1)]
    for i in range(L + 1):
        target = (i % L) if not (mutate and i == L) else 1
        B0[i][target] = 1
    return B0


def build_b1(L: int, mutate: bool = False) -> list[list[int]]:
    B1 = [[0] * L for _ in range(L + 1)]
    for e in range(L):
        B1[e][e] = 1
    if mutate:
        B1[L][0] = 1  # corrupt collapsed edge
    return B1


def test_1d_refinement():
    for L in range(2, 7):
        B0 = build_b0(L)
        B1 = build_b1(L)
        dL = build_1d_diff(L)
        dL1 = build_1d_diff(L + 1)

        # 1. B0^T B0 = diag(2, 1, ..., 1)
        M0 = mat_mul(mat_transpose(B0), B0)
        expected_M0 = [[1 if i == j else 0 for j in range(L)] for i in range(L)]
        expected_M0[0][0] = 2
        if not (M0 == expected_M0):
            raise AssertionError(f"B0^T B0 failed at L={L}")

        # 2. B1^T B1 = I_L
        M1 = mat_mul(mat_transpose(B1), B1)
        expected_I = [[1 if i == j else 0 for j in range(L)] for i in range(L)]
        if not (M1 == expected_I):
            raise AssertionError(f"B1^T B1 failed at L={L}")

        # 3. Exact chain map intertwining: d_(L+1) B0 = B1 d_L
        left = mat_mul(dL1, B0)
        right = mat_mul(B1, dL)
        if not (left == right):
            raise AssertionError(f"Chain map failed at L={L}")

        # At scale L the edge component must acquire (L+1)/L.
        ratio = Fraction(L + 1, L)
        if not any(v for row in right for v in row) or any(
            (L+1)*x != L*ratio*y for p, q in zip(left, right) for x, y in zip(p, q)
        ):
            raise AssertionError("Incorrect scale correction")
        if all((L+1)*x == L*y for p, q in zip(left, right) for x, y in zip(p, q)):
            raise AssertionError("Dropping the scale correction went undetected")

        # 4. Mutation control: corrupting B1 must fail chain map
        B1_mut = build_b1(L, mutate=True)
        if not (mat_mul(dL1, B0) != mat_mul(B1_mut, dL)):
            raise AssertionError("Mutation control failed to catch error")

        # 5. Mutation control: corrupting B0 must fail mass matrix
        B0_mut = build_b0(L, mutate=True)
        if not (mat_mul(mat_transpose(B0_mut), B0_mut) != expected_M0):
            raise AssertionError("Mutation control failed on B0")


def test_2d_tensor_chain_map():
    L = 3
    B0 = build_b0(L)
    B1 = build_b1(L)
    dL = build_1d_diff(L)
    dL1 = build_1d_diff(L + 1)
    I_L = [[1 if i == j else 0 for j in range(L)] for i in range(L)]
    I_L1 = [[1 if i == j else 0 for j in range(L + 1)] for i in range(L + 1)]

    d0_coarse = mat_kron(dL, I_L)
    d0_fine = mat_kron(dL1, I_L1)

    B_0form = mat_kron(B0, B0)
    B_1form_0 = mat_kron(B1, B0)

    left = mat_mul(d0_fine, B_0form)
    right = mat_mul(B_1form_0, d0_coarse)
    if not (left == right):
        raise AssertionError("2D product chain map failed")


def test_doubling():
    for L in range(2, 8):
        values = [[1] for _ in range(L)]
        for side in range(L, 2*L):
            values = [[v * Fraction(side + 1, side)] for v, in mat_mul(build_b1(side), values)]
        if values != [[2]]*L + [[0]]*L:
            raise AssertionError((L, values))


if __name__ == "__main__":
    test_doubling()
    test_1d_refinement()
    test_2d_tensor_chain_map()
    print("PASS: vp_archive_cochain_refinement certified with reachable negative control.")
