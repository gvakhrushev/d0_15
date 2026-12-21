#!/usr/bin/env python3
"""Eliminate the last zone in K(a,b,c) at a fixed spectral parameter.

Book 02 §02.15.3 compares a Schur complement inside one scene with a
proposed identification of two different carriers.
"""
from sympy import Matrix, Rational, eye, ones

from scene_history import check, tripartite


def spectrum(H, expected):
    """Exact nullities with a full dimension check, including merged bands."""
    actual = {x: H.cols - (H-x*eye(H.cols)).to_DM().rank() for x in expected}
    check(actual == expected and sum(actual.values()) == H.cols, (expected, actual))
    return actual


def reduce_last(sizes, original, compressed):
    a, b, c = sizes
    n, k = sum(sizes), a+b
    A, degrees, zone, _ = tripartite(sizes)
    L = Matrix.diag(*degrees) - Matrix(A)
    check(all(A[i] == A[zone.index(j)] for i, j in enumerate(zone)), "neighborhoods")
    spectrum(L, original)
    bulk, boundary, B = L[:k, :k], L[k:, k:], L[:k, k:]
    check(boundary == k*eye(c) and B == -ones(k, c), "trace block")

    def schur(z):
        W = bulk - B * (boundary - z*eye(c)).inv() * B.T
        check(W == bulk - Rational(c, k-z)*ones(k), "rank-one correction")
        check(W * ones(k, 1) == Rational(-c*z, k-z)*ones(k, 1), "constant mode")
        contrast = Matrix([b]*a + [-a]*b)
        check(W * contrast == n * contrast, "kept contrast")
        return W

    W = schur(0)
    spectrum(W, compressed)
    shifted = schur(1)
    check(shifted != W, "lost spectral parameter")
    changed = dict(compressed)
    changed[Rational(-c, k-1)] = changed.pop(0)
    spectrum(shifted, changed)
    return L, degrees


def main():
    full = {0: 1, 20: 12, 22: 10, 24: 8, 33: 2}
    kept = {0: 1, 22: 10, 24: 8, 33: 1}
    L, degrees = reduce_last((9, 11, 13), full, kept)
    check(set(degrees) == {20, 22, 24}, "zones must be recognizable by degree")
    check(set(full) - set(kept) == {20}, "missing band")
    bad = list(range(20, 32)) + [0]
    check(L.extract(bad, bad) != 20*eye(13), "accepted a mixed boundary")
    print("PASS_D_TT_EXACT 20 I_13")
    print("PASS_WEFF_SPECTRUM", kept, "constant eigenvalue at z=1 is -13/19")
    # Equal sizes keep the distinct values, while the multiplicities still change.
    full = {0: 1, 22: 30, 33: 2}
    kept = {0: 1, 22: 20, 33: 1}
    reduce_last((11, 11, 11), full, kept)
    check(full.keys() == kept.keys() and full != kept, "equal-size control")
    print("PASS_VNEXT_SCENE_FESHBACH_COMPRESSION_OWNER")


if __name__ == "__main__":
    main()
