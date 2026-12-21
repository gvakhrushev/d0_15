#!/usr/bin/env python3
"""The orientation and calibration of a linear detector determine the sine channel."""
import numpy as np
from scipy.linalg import expm


def generator(a):
    """Left multiplication in (1,i,j,k), with a,b,c in cyclic order."""
    b, c = 1 + a % 3, 1 + (a+1) % 3
    G = np.zeros((4, 4), dtype=np.int64)
    G[a, 0] = G[c, b] = 1
    G[0, a] = G[b, c] = -1
    return G


def main():
    I = np.eye(4, dtype=np.int64)
    axes = [generator(a) for a in (1, 2, 3)]
    if not np.array_equal(axes[0] @ axes[1], axes[2]):
        raise AssertionError("i times j")
    theta = 12 / 5
    for a, G in enumerate(axes, 1):
        if not np.array_equal(G @ G, -I):
            raise AssertionError("generator square")
        U = np.cos(theta)*I + np.sin(theta)*G
        product = lambda A, B: np.einsum("ij,jk->ik", A, B)
        for left, right in ((U, expm(theta*G)), (product(U, U.T), I),
                            (product(U, G), product(G, U))):
            np.testing.assert_allclose(left, right, rtol=0, atol=2e-14)
        np.testing.assert_allclose([U[0, 0], U[a, 0], U[0, a]],
                                   [np.cos(theta), np.sin(theta), -np.sin(theta)], rtol=0, atol=2e-14)
        near = np.cos(1e-3)*I + np.sin(1e-3)*G
        if abs(near[a, 0]) <= 10*abs(1-near[0, 0]):
            raise AssertionError("small-angle separation")
    print("PASS_Q8_SIN_CHANNEL: opposite oriented entries have opposite signs")


if __name__ == "__main__":
    main()
