#!/usr/bin/env python3
"""Finite windows of the rotation coding 1[{i*phi} < phi-1]."""

import json
from math import isqrt

from cert_runtime import output_path

STATUS = "PASS_D0_TILING_HULL"


def prefix(n):
    """The jth bit is floor(j*p)-floor((j-1)*p), p=(sqrt(5)-1)/2.

    A rotation wraps precisely when its new fractional part is strictly
    below p. Use integer square roots so the equality at j=1 is exact.
    """
    heights = [-1] + [(isqrt(5*j*j)-j)//2 for j in range(n)]
    return tuple(b-a for a, b in zip(heights, heights[1:]))


def run_certificate():
    word = prefix(100)
    assert word[:5] == (1, 0, 1, 0, 1)
    assert set(word) == {0, 1}
    periods = range(1, 20)
    for p in periods:
        assert word[:-p] != word[p:], p

    width = 5
    patches = [word[i:i+width] for i in range(len(word)-width+1)]
    assert len(set(patches)) == width + 1
    horizon = 24
    for i in range(len(patches)-horizon):
        assert patches[i] in patches[i+1:i+1+horizon], i

    manifest = {
        "sequence_len": len(word),
        "excluded_prefix_periods": list(periods),
        "patch_length": width,
        "distinct_patches": len(set(patches)),
        "return_search_horizon": horizon,
        "starts_with_full_horizon": len(patches)-horizon,
    }
    output_path(__file__, "hull_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest))
    print(STATUS)


if __name__ == "__main__":
    run_certificate()
