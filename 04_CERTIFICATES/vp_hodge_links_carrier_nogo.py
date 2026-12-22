#!/usr/bin/env python3
"""Book 07 §07.41. The trace projection of 2L depends on its complement.

The historical filename is retained for citations. A-GRAV withdrew the
projection-independent inference. This check has no tangent indices and
cannot decide the two-polarization readout in D0-HODGE-LINKS-001.
"""
from fractions import Fraction

import numpy as np

from vp_g_a2_einstein_obstruction import N, scene_edges


def conserved_completion(edges):
    """The off-diagonal entries fix every diagonal once the row sums vanish."""
    assert np.array_equal(edges, edges.T) and not np.any(edges.diagonal())
    result = edges - np.diag(edges.sum(axis=1))
    assert not np.any(result.sum(axis=1))
    assert np.array_equal(result - np.diag(result.diagonal()), edges)
    return result


def remove_trace(matrix, complement):
    """Return tr(C) times the projection along C, keeping integer arithmetic."""
    assert complement.trace() != 0
    result = complement.trace()*matrix - matrix.trace()*complement
    assert result.trace() == 0 and not np.any(result.sum(axis=1))
    assert np.array_equal(result, result.T)
    return result


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    adjacency = np.zeros((N, N), dtype=np.int64)
    for i, j in scene_edges():
        adjacency[i, j] = adjacency[j, i] = 1
    lap = -conserved_completion(adjacency)
    response = 2*lap
    assert response.trace() == 4*len(scene_edges()) == 1436
    # Row-sum-zero symmetric matrices are symmetric forms on 1-perp.
    # Trace imposes one further independent restriction since tr(L) != 0.
    assert (N-1)*N//2 - 1 == 527

    # The first section is oblique and kills its own direction by construction.
    assert not np.any(remove_trace(response, lap))
    # N times the projector onto 1-perp represents trace there up to scale.
    center = N*np.eye(N, dtype=np.int64) - np.ones_like(lap)
    residual = remove_trace(response, center)
    assert np.sum(center*residual) == 0
    norm_sq = Fraction(int(np.sum(residual**2)), int(center.trace())**2)
    assert norm_sq == Fraction(2527, 2)
    assert np.any(remove_trace(residual, lap))  # already traceless
    # A single edge gives a second conserved response outside both directions.
    pair = np.zeros_like(lap)
    i, j = scene_edges()[0]
    pair[i, j] = pair[j, i] = 1
    stress = conserved_completion(pair)
    assert np.any(remove_trace(stress, lap))
    assert np.any(remove_trace(stress, center))
    print(f"Trace removal along L gives zero. Orthogonal squared norm = {norm_sq}.")
    print("PASS_HODGE_LINKS_PROJECTION_COMPARISON")


if __name__ == "__main__":
    main()
