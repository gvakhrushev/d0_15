#!/usr/bin/env python3
"""D0-GENERATIVE-DYNAMICS-001 (A.1). Exact 3+2 example for Book 06 §06.34a.

Elimination is valid off the spectrum of D. At a pole of W_eff the
full determinant may be regular and nonzero. The geometric expansion
counts powers of D, with a coupling at each end even in the first term.
"""
from sympy import Matrix, cancel, eye, symbols, zeros


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    A = Matrix([[2, 0, -1], [0, 2, -1], [-1, -1, 2]])
    D = Matrix([[1, 1], [0, 1]])
    B = Matrix([[1, 0], [0, 1], [1, 1]])
    C = B.T
    z = symbols("z")
    M = A.row_join(B).col_join(C.row_join(D))
    W_eff = A - B * (D - z * eye(2)).inv() * C
    full = (M - z * eye(5)).det()
    block = (D - z * eye(2)).det()
    reduced = (W_eff - z * eye(3)).det()
    assert cancel(full - block * reduced) == 0
    assert full.subs(z, 10) == -38149 and block.subs(z, 10) == 81
    print("PASS_SCHUR_DETERMINANT_IDENTITY", full)

    # The (0,1) entry has a double pole at 1, but 1 is outside spec(M).
    assert cancel((z - 1)**2 * W_eff[0, 1]) == 1
    assert block.subs(z, 1) == 0 and full.subs(z, 1) == 11
    print("PASS_ARCHIVE_POLE_CONTROL  det(M-I)=11")
    # With no coupling the full matrix can instead retain archive roots.
    uncoupled = A.row_join(zeros(3, 2)).col_join(zeros(2, 3).row_join(D))
    assert A - zeros(3, 2) * (D - z * eye(2)).inv() * zeros(2, 3) == A
    assert (uncoupled - eye(5)).det() == 0 and (A - eye(3)).det() != 0
    assert B*C != zeros(3, 3)
    print("PASS_FESHBACH_NEGATIVE_CONTROLS")

    energy, terms = 10, 40
    series = zeros(3, 3)
    for k in range(terms):
        series += B * D**k * C / energy**(k + 1)
    error = W_eff.subs(z, energy) - A - series
    exact_tail = B * (D/energy)**terms * (energy*eye(2) - D).inv() * C
    assert error == exact_tail and 0 < max(map(abs, error)) < 10**-9
    print(f"PASS_FESHBACH_SERIES_EXCURSIONS  error={float(max(map(abs, error))):.3e}")
    print("PASS_FESHBACH_SCHUR_DYNAMICS")


if __name__ == "__main__":
    main()
