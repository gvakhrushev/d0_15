#!/usr/bin/env python3
"""Book 04 finite wall labels and a 50-site fluctuation example."""
from itertools import permutations, product

import numpy as np


def spectrum(gradient):
    """Dirichlet chain with the declared diagonal profile."""
    neighbor = np.diag(np.ones(len(gradient)-1), k=1)
    return np.linalg.eigvalsh(np.diag(2 + gradient) - neighbor - neighbor.T)


def run_certificate():
    walls = set(permutations(range(3), 2))
    lifted = set(product(walls, range(3)))
    if len(walls) != 6 or len(lifted) != 18 or any(i == j for i, j in walls):
        raise AssertionError("wrong oriented wall or generation count")
    print("PASS finite directed walls and generation labels", len(walls), len(lifted))

    grid = np.linspace(0, np.pi, 50)
    levels = spectrum(np.sin(grid))
    if not np.all(np.isfinite(levels)) or not np.all(levels > 0):
        raise AssertionError("invalid positive Dirichlet spectrum")
    gaps = np.flatnonzero(np.diff(levels) > 0.05)
    if not len(gaps):
        raise AssertionError("no gap above the chosen threshold")
    # Both examples have the same scalar tension seed. The gradient is additional data.
    seed = 400
    other = spectrum(np.zeros_like(grid))
    if np.isclose(seed * levels[0], seed * other[0]):
        raise AssertionError("gradient control failed to change the first level")
    print("PASS finite spacings above 0.05 at N=50", len(gaps))
    print("OPEN D0-MESON-K0-001. Stability and topological gap labels require a separate construction.")


if __name__ == "__main__":
    run_certificate()
