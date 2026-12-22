#!/usr/bin/env python3
"""Use the actual Laplacian and successive algebra dimensions in the band test."""
from sympy import Matrix

from scene_history import A, check, degree
from vp_vnext_af_scene_anchor_dimension_audit import dimension
from vp_vnext_scene_feshbach_compression_owner import spectrum


def profiles():
    levels = [1] + [dimension(i) for i in range(4)]
    increments = tuple(b-a for a, b in zip(levels, levels[1:]))
    L = Matrix.diag(*degree) - Matrix(A)
    mults = spectrum(L, {0: 1, 20: 12, 22: 10, 24: 8, 33: 2})
    check(sum(k*v for k, v in mults.items()) == L.trace() == 718, "trace")
    return increments, tuple(sorted(mults.values()))


def main():
    af, scene = profiles()
    check(af == (1, 3, 8, 21) and scene == (1, 2, 8, 10, 12), "multiplicities")
    check(sum(af) == sum(scene) == 33, "dimensions")
    check(af != scene and len(af) != len(scene), "equal dimensions mistaken for equal spectra")
    print("PASS_VNEXT_AF_D0_SPECTRAL_INVARIANT_COMPARISON", af, scene)


if __name__ == "__main__":
    main()
