#!/usr/bin/env python3
"""Test a Neumann remainder and construct an actual unitary feedback example."""
import numpy as np


def verify(matrix, z, depth):
    identity = np.eye(len(matrix))
    step = z*matrix
    ratio = np.linalg.norm(step, ord=np.inf)
    if ratio >= 1:
        raise ValueError("This geometric tail bound requires norm below one")
    term = identity
    total = term
    for _ in range(depth):
        term = term @ step
        total = total + term
    residual = identity - (identity-step) @ total
    if not np.allclose(residual, term @ step, atol=1e-14, rtol=0):
        raise AssertionError("incorrect finite Neumann remainder")
    error = np.linalg.norm(np.linalg.inv(identity-step)-total, ord=np.inf)
    if error > ratio**(depth+1)/(1-ratio)+1e-14:
        raise AssertionError("tail bound violated")


def main():
    # Preserve the old nonsymmetric numerical test as a generic resolvent.
    verify(np.array([[.1, .2, 0], [.15, .05, .1], [0, .1, .2]]), .7, 15)
    # In three orthogonal planes rotate two coordinates and fix the third pair.
    c, s = np.diag([3/5, 12/13, 1]), np.diag([4/5, 5/13, 0])
    u = np.block([[c, -s], [s, c]])
    p = np.diag([1]*3+[0]*3)
    q = np.eye(6)-p
    f = p @ u.T @ q @ u @ p
    expected = np.diag([16/25, 25/169, 0, 0, 0, 0])
    if not (np.allclose(u.T @ u, np.eye(6)) and np.allclose(f, expected)):
        raise AssertionError("bad split, rotation or feedback operator")
    verify(f, .7, 15)
    if np.allclose(f, p @ u.T @ p @ u @ p):
        raise AssertionError("complement control failed")
    print("PASS_INTERNAL_FEEDBACK_RESOLVENT")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
