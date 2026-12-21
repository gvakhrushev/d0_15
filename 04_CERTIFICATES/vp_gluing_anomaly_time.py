#!/usr/bin/env python3
"""The two matrix statements of D0.Claims.GluingAnomalyTime on the path P3."""
from sympy import Matrix, eye, zeros


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    fine = Matrix([[1, -1, 0], [-1, 2, -1], [0, -1, 1]])
    lift = Matrix([[1, 0], [1, 1], [0, 1]])
    coarse = lift.T * fine * lift
    assert coarse == eye(2)
    assert coarse * Matrix([1, 1]) != zeros(2, 1)
    print("PASS_GALERKIN_RG  B^T L B = I_2")
    seam = fine * lift - lift * coarse
    assert seam == Matrix([[-1, -1], [0, 0], [-1, -1]]) and seam.rank() == 1
    print("PASS_SEAM_ANOMALY_NONZERO  rank=1, C[0,0]=-1")

    # Control on the same path. Take the constant and the odd mode.
    # An intertwining map need not imply access to an external catalogue.
    other = Matrix([[1, 1], [1, 0], [1, -1]])
    reduced = (other.T * other).inv() * other.T * fine * other
    assert reduced == Matrix.diag(0, 1)
    assert fine * other == other * reduced
    assert other.T * fine * other != coarse
    edge = Matrix([[1, -1], [-1, 1]])
    assert edge * eye(2) == eye(2) * edge
    print("PASS_GLUING_ANOMALY_NEGATIVE_CONTROLS  changing the map changes the question")
    print("PASS_GLUING_ANOMALY_TIME")


if __name__ == "__main__":
    main()
