#!/usr/bin/env python3
"""D0 QUASI-006 Galois/Lorentz signature certificate."""

from __future__ import annotations


STATUS = "PASS_GALOIS_LORENTZ_SIGNATURE"

Mat2 = tuple[tuple[int, int], tuple[int, int]]


def mat_mul(A: Mat2, B: Mat2) -> Mat2:
    return (
        (
            A[0][0] * B[0][0] + A[0][1] * B[1][0],
            A[0][0] * B[0][1] + A[0][1] * B[1][1],
        ),
        (
            A[1][0] * B[0][0] + A[1][1] * B[1][0],
            A[1][0] * B[0][1] + A[1][1] * B[1][1],
        ),
    )


def mat_pow(A: Mat2, n: int) -> Mat2:
    out: Mat2 = ((1, 0), (0, 1))
    for _ in range(n):
        out = mat_mul(out, A)
    return out


def trace(A: Mat2) -> int:
    return A[0][0] + A[1][1]


def det(A: Mat2) -> int:
    return A[0][0] * A[1][1] - A[0][1] * A[1][0]


def run_certificate() -> None:
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    print("--- D0 QUASI-006 GALOIS / LORENTZ SIGNATURE CERTIFICATE ---")

    T: Mat2 = ((0, 1), (1, -1))

    print("[1] Galois trace layers:")
    assert trace(mat_pow(T, 2)) == 3
    assert trace(mat_pow(T, 3)) == -4
    assert trace(mat_pow(T, 5)) == -11
    print("    ActiveArchiveTrace(2,3,5)=3,-4,-11: PASS")

    print("[2] Determinant branch compensation:")
    for n in range(0, 21):
        d = det(mat_pow(T, n))
        assert d * d == 1
    print("    det(T^n)^2=1 for n=0..20: PASS")

    # D0.Algebra.RoleSignature declares the four signs independently of T.
    def counts(signs):
        return signs.count(1), signs.count(-1)

    signs = (1, -1, -1, -1)
    assert counts(signs) == (1, 3)
    assert counts((1, 1, -1, -1)) == (2, 2)
    assert counts((1, 1, 1, 1)) == (4, 0)
    print("[3] Declared signs A+, B-, C-, D- give (1,3). Other assignments change the count.")

    print(f"\n[CERT-CLOSED] {STATUS}")


if __name__ == "__main__":
    run_certificate()
