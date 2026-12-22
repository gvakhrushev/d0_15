#!/usr/bin/env python3
"""Construct the scene Laplacian and check the integer spectrum and heat traces."""
from collections import Counter
import math

import numpy as np
from sympy import Matrix
from sympy.polys.matrices import DomainMatrix

from vp_connectivity_threshold_owner import adjacency, isolate_vertex


def laplacian(a):
    return np.diag(a.sum(axis=1))-a


def scene_spectrum(sizes=(9, 11, 13)):
    """Complete multipartite spectrum, verified on an integer eigenbasis."""
    blocks = np.repeat(range(len(sizes)), sizes)
    n = sum(sizes)
    basis = [np.ones(n, dtype=int)]
    levels = [0]
    for j, size in enumerate(sizes):
        indices = np.flatnonzero(blocks == j)
        for i in indices[1:]:
            v = np.zeros(n, dtype=int)
            v[i], v[indices[0]] = 1, -1
            basis.append(v)
            levels.append(n-size)
        if j:
            # A zone-constant vector of total sum zero.
            basis.append(sizes[0]*(blocks == j) - size*(blocks == 0))
            levels.append(n)
    x = np.stack(basis, axis=1)
    matrix = laplacian(adjacency(sizes))
    if (x.shape != (n, n) or Matrix(x.tolist()).det(method="domain-ge") == 0
            or not np.array_equal(matrix @ x, x*np.array(levels))):
        raise AssertionError("Invalid Laplacian eigenbasis")
    return dict(sorted(Counter(levels).items()))


def heat(u, spectrum):
    return math.fsum(m*math.exp(-u*lam) for lam, m in spectrum.items())


def main():
    a = adjacency()
    spectrum = scene_spectrum()
    expected = {0: 1, 20: 12, 22: 10, 24: 8, 33: 2}
    if spectrum != expected or sum(spectrum.values()) != 33 or sum(k*m for k, m in spectrum.items()) != 718:
        raise AssertionError("Wrong spectral multiplicities")
    for graph, zeros in ((np.zeros_like(a), 33), (a, 1), (isolate_vertex(a), 2)):
        if len(graph)-DomainMatrix.from_Matrix(Matrix(laplacian(graph).tolist())).rank() != zeros:
            raise AssertionError("Wrong Laplacian nullity")
    if (heat(0, spectrum) != 33 or abs(heat(.1, spectrum)-4.5316) > .001
            or any(not (1 < heat(u, spectrum) < heat(u, {0: 33}) == 33)
                   for u in (.001, .01, .1, .5, 1))):
        raise AssertionError("Wrong heat traces")
    print("PASS_REHEATING_HEAT_TRACE_JUMP", spectrum)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
