#!/usr/bin/env python3
"""Finite quadrature check of the exact cross calculation in Book 06 §06.26."""

from __future__ import annotations

import numpy as np
from numpy.polynomial.hermite import hermgauss

from vp_archive_subgaussian_hst_admissibility import DIM, RADIUS, cross, require

TOL = 2e-9


def gaussian_grid(order: int):
    nodes, weights = hermgauss(order)
    selectors = np.indices((order,) * DIM).reshape(DIM, -1).T
    return np.sqrt(2.) * nodes[selectors], (weights[selectors] / np.sqrt(np.pi)).prod(axis=1)


def softmax(scores):
    e = np.exp(scores - scores.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


def feasible(q, x, y, w):
    return (x.shape == (8, DIM) and q.shape == (len(y), 8) and np.all(q >= 0)
            and np.max(np.abs(q.sum(axis=1) - 1)) < TOL
            and np.max(np.abs(8 * (np.einsum("n,ni->i", w, q)) - 1)) < TOL
            and np.max(np.abs(8 * (np.einsum("ni,n,nk->ik", q, w, y)) - x)) < TOL)


def curvature(q, y, w):
    """Hessian of the negative dual on logits modulo a common affine shift."""
    features = np.column_stack((np.ones(len(y)), y))
    cov = q[:, :, None] * (np.eye(8)[None, :, :] - q[:, None, :])
    # Seven independent contrasts remove the five common affine directions.
    contrast = np.eye(8)[:, :7] - np.ones((8, 7)) / 8
    cov = np.einsum("ia,nij,jb->nab", contrast, cov, contrast, optimize=False)
    blocks = np.einsum("n,nij,na,nb->iajb", w, cov, features, features, optimize=False)
    return np.linalg.eigvalsh(blocks.reshape(35, 35))[0]


def check(order: int) -> float:
    x = cross()
    y, w = gaussian_grid(order)
    a = np.einsum("nk,ik->ni", y, x)
    target = RADIUS**2

    def slope(beta):
        return np.einsum("n,ni,ni->", w, softmax(beta * a), a)

    lo, hi = 0., 8.
    require(slope(lo) < target < slope(hi), "unbracketed moment")
    for _ in range(52):
        mid = (lo + hi) / 2
        if slope(mid) < target:
            lo = mid
        else:
            hi = mid
    beta = (lo + hi) / 2
    q = softmax(beta * a)
    require(feasible(q, x, y, w), "softmax moments or masses")
    require(not feasible(softmax(0.9 * beta * a), x, y, w), "wrong temperature")
    require(not feasible(q, cross(3), y, w), "wrong dimension")
    require(not feasible(q, cross(radius=1.5), y, w), "incorrect atom radius")
    shifted = softmax(beta * a + 0.1 + 0.1 * y.sum(axis=1, keepdims=True))
    require(np.max(np.abs(shifted - q)) < TOL, "gauge changed the kernel")
    # A distinct feasible competitor on this grid. Its excess information
    # is exactly the KL divergence in the analytic entropy identity.
    abs_mean = np.sum(w * np.abs(y[:, 0]))
    p = (1 + np.einsum("nk,ik->ni", np.sign(y), x) / abs_mean) / 8
    require(feasible(p, x, y, w) and np.all(p > 0), "competitor")
    loss = np.einsum("n,ni->", w, p * np.log(p) - q * np.log(q))
    kl = np.einsum("n,ni->", w, p * (np.log(p) - np.log(q)))
    require(kl > 1e-5 and abs(loss - kl) < TOL, "strict entropy gap")
    if order == 7:
        require(curvature(q, y, w) > 1e-6, "projected curvature")
    print(f"order={order}, beta={beta:.12g}, moment residual={slope(beta)-target:.2g}, KL={kl:.9g}")
    return beta


def main() -> None:
    require(abs(check(7) - check(11)) < 1e-6, "quadrature sensitivity")
    print("PASS_ARCHIVE_ENTROPY_COUPLING")


if __name__ == "__main__":
    main()
