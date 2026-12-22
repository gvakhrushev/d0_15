#!/usr/bin/env python3
"""Cross-check the Laplacian used for the spectrum against the history graph."""
from scene_history import A, check, degree, edges, vertices, zone
from vp_scene_laplacian_spectrum_forced import build_laplacian


def matches(m):
    return len(m) == len(vertices) and all(
        m[i] == [degree[i] * (i == j) - A[i][j] for j in vertices] for i in vertices)


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Compare operators entry by entry on the given graph.")
    adj, d, lap, parts = build_laplacian()
    check((adj, d, parts) == (A, degree, zone) and matches(lap), "different graph")
    sizes = [zone.count(i) for i in range(3)]
    check(sizes == [9, 11, 13] and len(vertices) == 33 and len(edges) == 2*359, "vertices and edges")
    check([33-n for n in sizes] == [24, 22, 20] and len(set(degree)) == 3, "degrees")
    print("PASS_SCENE_TYPED")
    bands = {33-n: n-1 for n in sizes}
    bands.update({0: 1, 33: 2})
    check(sum(bands.values()) == 33 and sum(k*v for k,v in bands.items()) == sum(degree) == 718,
          "spectral count or trace")
    check([s-1 for s in sizes] == [8, 10, 12] and 3 + sum(s-1 for s in sizes) == 33, "zone split")
    print("PASS_FINGERPRINT", bands)
    print("PASS_STRUCTURAL")
    check(not matches([[v / degree[i] for v in row] for i, row in enumerate(lap)]), "normalized accepted")
    print("FAIL_NORMALIZED_SUBSTITUTION_REJECTED")
    proxy = [r.copy() for r in lap]
    proxy[0][0] += 1
    proxy[1][1] -= 1
    check(not matches(proxy), "same-trace proxy accepted")
    print("FAIL_PROXY_OPERATOR_REJECTED")
    print("PASS_VNEXT2_SCENE_NATIVE_INPUT_AUDIT")


if __name__ == "__main__":
    main()
