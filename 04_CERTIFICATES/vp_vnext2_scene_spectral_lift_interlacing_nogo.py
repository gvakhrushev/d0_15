#!/usr/bin/env python3
"""Check isometric compression of the given 33-dimensional scene Laplacian.

For an ordered target prefix mu, the interlacing conditions for a k-dimensional
compression V* L V are d[i] <= mu[i] <= d[i+n-k]. They apply to one isometry
into this fixed space. General completely positive maps can use a larger space.

The first nonzero band at k >= 5 requires c >= 20/phi^2 and the next requires
c <= 33/phi^4. Compare the bounds exactly in Q(phi), including the controls.
"""
from collections import Counter

from golden_arithmetic import positive, powphi

SCENE = [0] + [20] * 12 + [22] * 10 + [24] * 8 + [33] * 2
# Target eigenvalues are zero followed by c*phi^e, with multiplicities 3, 8, 21.
EXPONENTS = [None] + [2] * 3 + [4] * 8 + [6] * 21


def scale_bound(value, exponent):
    """The bound value / phi^exponent on c in the basis (1, phi)."""
    a, b = powphi(-exponent)
    return value * a, value * b


def greater(x, y):
    return positive((x[0] - y[0], x[1] - y[1]))


def feasible(k, spectrum=SCENE):
    """Intersect the allowed scale intervals with c > 0."""
    d = sorted(spectrum)
    if not 1 <= k <= min(len(d), len(EXPONENTS)):
        raise ValueError("invalid target dimension")
    lo, hi = (0, 0), None
    for i, exponent in enumerate(EXPONENTS[:k]):
        left, right = d[i], d[i + len(d) - k]
        if exponent is None:
            if not left <= 0 <= right:
                return False
            continue
        lower = scale_bound(left, exponent)
        upper = scale_bound(right, exponent)
        if greater(lower, lo):
            lo = lower
        if hi is None or greater(hi, upper):
            hi = upper
    return hi is None or (positive(hi) and not greater(lo, hi))


def main() -> int:
    if not __debug__:
        raise RuntimeError("Run without -O so the certificate assertions are enabled")
    assert Counter(SCENE) == {0: 1, 20: 12, 22: 10, 24: 8, 33: 2}
    assert len(SCENE) == len(EXPONENTS) == 33
    print("PASS_SCENE_SPECTRUM  0^1, 20^12, 22^10, 24^8, 33^2")
    assert all(feasible(k) for k in range(1, 5))
    print("PASS_SMALL_CORNERS_EMBED  k=1..4")
    assert not feasible(5)
    print("PASS_K5_INFEASIBLE")
    assert greater(scale_bound(20, 2), scale_bound(33, 4))
    print("PASS_EXACT_EMPTINESS  20/phi^2 > 33/phi^4")
    assert all(not feasible(k) for k in range(5, 34))
    print("PASS_ALL_HIGH_CORNERS_INFEASIBLE  k=5..33")

    spread = [0] + [2] * 12 + [8] * 10 + [20] * 8 + [33] * 2
    inverted = [0] + [20] * 2 + [22] * 8 + [24] * 10 + [33] * 12
    assert feasible(5, spread)
    print("PASS_SPREAD_CONTROL_ADMITS  k=5")
    assert not feasible(5, inverted)
    print("PASS_INVERTED_MASS_STILL_BLOCKED  k=5")
    # The same range as the passing control can fail if the low band is too short.
    assert not feasible(5, [0, 2] + [20] * 29 + [33] * 2)
    assert feasible(2, [0, 20])  # a single positive scale, including both endpoints
    assert not feasible(2, [0, 0])  # c=0 is excluded
    assert not feasible(1, [1, 2])  # the target starts at zero
    print("PASS_VNEXT2_SCENE_SPECTRAL_LIFT_INTERLACING_NOGO  fixed-space isometric compressions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
