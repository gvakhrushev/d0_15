#!/usr/bin/env python3
"""The fixed eight-point law of FiniteArchiveMeasure.lean. See Book 06 §06.26."""

from __future__ import annotations

import numpy as np

DIM = 4
RADIUS = 1 / 5
TOL = 5e-12


def cross(dim: int = DIM, radius: float = RADIUS) -> np.ndarray:
    """Atoms in the Lean order +e₁, −e₁, … . Uniform weights, independent of stage."""
    return (radius * np.eye(dim)[:, None, :] * np.array([1., -1.])[None, :, None]).reshape(2*dim, dim)


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def admissible(points: np.ndarray, sigma: float) -> bool:
    """Finite regression for the all-projection chord bound proved in Lean."""
    if points.shape != (8, DIM) or not np.isfinite(points).all() or sigma < 0:
        return False
    if np.max(np.abs(points.mean(axis=0))) > TOL or np.linalg.matrix_rank(points) != DIM:
        return False
    if np.linalg.norm(points, axis=1).max() > sigma + TOL:
        return False
    rng = np.random.default_rng(2718)
    v = np.vstack((np.eye(DIM), rng.normal(size=(96, DIM))))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    projections = np.einsum("ik,jk->ij", points, v)
    for t in np.linspace(-8., 8., 65):
        if np.max(np.exp(t * projections).mean(axis=0)) > np.exp((sigma*t)**2 / 2) + TOL:
            return False
    return True


def main() -> None:
    x = cross()
    require(admissible(x, RADIUS) and admissible(x, 0.5), "projection bound")
    require(np.allclose(np.einsum("ik,il->kl", x, x) / 8, np.eye(DIM) / 100, rtol=0, atol=TOL), "covariance")
    for bad in (cross(3), cross(5), x + 0.03, x[:, [0, 1, 2, 2]]):
        require(not admissible(bad, 0.5), "shape, mean or affine span")
    require(not admissible(x, 0.05), "underestimated width")
    print("Fixed cross in R^4, covariance I/100, radius 1/5. Physical realization open.")
    print("PASS_ARCHIVE_SUBGAUSSIAN_HST_ADMISSIBILITY")


if __name__ == "__main__":
    main()
