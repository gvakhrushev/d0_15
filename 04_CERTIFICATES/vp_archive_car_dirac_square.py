#!/usr/bin/env python3
"""Exact finite matrices for the oriented Hodge difference and the distinct hopping operator.

Row x of U reads the value at x+e_r. Sites precede the four occupation bits.
The largest test has 4096 components, eight shifts per site and scale 4.
Every integer product and sum here fits well inside int64.
"""

from itertools import product

import numpy as np
from scipy import sparse

from vp_archive_car_relations import FOCK_DIM, ROLES, construct_annihilation_matrix


def identity(n):
    return sparse.eye(n, dtype=np.int64, format="csr")


def tensor(a, b):
    return sparse.kron(a, b, format="csr")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def operators(side):
    sites = list(product(range(side), repeat=len(ROLES)))
    indices = {x: i for i, x in enumerate(sites)}
    spatial, fibre = identity(len(sites)), identity(FOCK_DIM)
    lap = 0 * spatial
    graph = 0 * spatial
    hodge = 0 * tensor(spatial, fibre)
    twice_hop = hodge.copy()
    # Mutate exactly one role-dependent sign as in the old Fourier test.
    bad = hodge.copy()

    shifts = []
    for r in ROLES:
        cols = [indices[x[:r] + ((x[r] + 1) % side,) + x[r + 1:]] for x in sites]
        shift = spatial[cols, :]
        shifts.append(shift)
        c = sparse.csr_matrix(construct_annihilation_matrix(r), dtype=np.int64)
        grad = side * (shift - spatial)
        term = tensor(grad, c.T)
        hodge += term + term.T

        if r == 2:
            sign = sparse.diags([1 - 2 * (k & 1) for k in range(FOCK_DIM)], dtype=np.int64)
            term = tensor(grad, (c @ sign).T)
        bad += term + term.T

        # Count oriented shifts in Δ. The simple graph merges equal neighbours.
        lap += side**2 * (2 * spatial - shift - shift.T)
        adj = shift.maximum(shift.T)
        degree = np.asarray(adj.sum(axis=1)).ravel()
        graph += side**2 * (sparse.diags(degree, dtype=np.int64) - adj)
        twice_hop += tensor(side * adj, c + c.T)

    return sites, shifts, hodge, lap, twice_hop, graph, bad


def check_level(side):
    _, _, hodge, lap, twice_hop, graph, bad = operators(side)
    target = tensor(lap, identity(FOCK_DIM))
    require((hodge - hodge.T).count_nonzero() == 0, "adjoint")
    require((hodge @ hodge - target).count_nonzero() == 0, "Hodge square")
    require((bad @ bad - target).count_nonzero() > 0, "changed sign went undetected")
    require((lap - (2 if side == 2 else 1) * graph).count_nonzero() == 0, "edge counting")
    hop_square = twice_hop @ twice_hop
    require((hop_square - 4 * target).count_nonzero() > 0, "hopping substituted for Hodge")
    if side == 2:
        require((hop_square - 16 * identity(hodge.shape[0])).count_nonzero() == 0,
                "D_hop^2 must equal 4I on the two-site cycle")
    print(f"L={side}   matrix size={hodge.shape[0]}   oriented/simple={2 if side == 2 else 1}")


def main() -> int:
    for side in (2, 3, 4):
        check_level(side)
    print("operator_source: D0.Geometry.hodgeCarDirac")
    print("laplacian_source: D0.Geometry.scalarDifferenceLaplacian")
    print("PASS_CANONICAL_CAR_SQUARE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
