#!/usr/bin/env python3
"""Separate exact 2-cochain pairing from H1. No inference about particle content."""

from sympy import Matrix

from vp_finite_hodge_complex_core import FACES, boundaries, require


def betti1(faces):
    d1, d2 = boundaries(faces)
    require((d1 * d2).is_zero_matrix, "invalid chain complex")
    return d1.cols - d1.rank() - d2.rank()


def main() -> int:
    # The coboundary is d2.T. Testing each edge computes its whole left kernel.
    _, d2 = boundaries()
    theta = Matrix([-1, 1, -1, 1])
    require((theta.T * d2.T).is_zero_matrix, "oriented cycle fails cancellation")
    require(d2.cols - d2.rank() == 1, "unexpected dimension of annihilator")
    other = theta.copy()
    other[0] += 1
    require((other.T * d2.T)[0, 0] == 1, "edge 01 must see the changed weight")

    # Deleting just one face leaves a disk. The complete graph alone has three cycles.
    b1 = tuple(betti1(FACES[:k]) for k in (4, 3, 2, 0))
    require(b1 == (0, 0, 1, 3), "wrong first Betti numbers")
    print("b1 for 4, 3, 2, 0 faces =", b1, "and dim ker(boundary2) = 1 for 4 faces")
    print("PASS_NO_AXION_FINITE_COCHAIN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
