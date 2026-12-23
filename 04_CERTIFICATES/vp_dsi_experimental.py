#!/usr/bin/env python3
"""D0-DSI-EXPERIMENTAL-001. Published peak summaries and one common calibration.

The observable is fixed first. Adjacent magnetoresistance peaks give a
larger/smaller FIELD ratio. The intervals are the authors' rounded translations
of FFT full widths at half maximum, not confidence limits or raw spectra.
Only the arithmetic and the finite comparison are certified here.
"""
from __future__ import annotations

from fractions import Fraction as Q
import math


# Values printed in the text. Do not re-estimate them from rounded frequencies.
# Wang et al., https://doi.org/10.1126/sciadv.aau5096 p. 4, discussion of Fig. 2D
# Wang et al., https://doi.org/10.1093/nsr/nwz110 p. 916, caption of Fig. 2d
# Liu et al., https://doi.org/10.1038/s41535-020-00290-6 Figs. 2d, 3b and text
BANDS = {
    "2018 ZrTe5 s6": ("2.30", "4.00"),
    "2018 ZrTe5 s7": ("2.38", "5.80"),
    "2018 ZrTe5 s9": ("2.4", "5.30"),
    "2019 HfTe5 combined": ("2.5", "5.9"),
    "2020 ZrTe5 s1": ("2.58", "5.98"),
    "2020 ZrTe5 s2": ("1.45", "3.61"),
}
FIELD_PERIOD = Q("0.50")  # decades, 2018
THICK, THIN = Q("3.38"), Q("1.60")  # reported MR ratios, 2020


def log_period(lam: float) -> float:
    return math.log(lam)


def calibration(steps):
    """Least relative step error and one nondecreasing log readout in target units.

    Supply pairs (lower, higher) of positive fields for consecutive peaks.
    Equal fields share one value, even across lists. Only their order matters.
    """
    steps = tuple(steps)
    if not steps or any(not 0 < x < y for x, y in steps):
        raise ValueError("need increasing pairs of positive readings")
    points = sorted({x for pair in steps for x in pair})
    # y[v] <= y[u] + w. Consecutive observed steps have increments in [1, R].
    fixed = [(v, u, 0) for u, v in zip(points, points[1:])]
    fixed.extend((v, u, -1) for u, v in steps)

    def solve(ratio):
        edges = fixed + [(u, v, ratio) for u, v in steps]
        y = dict.fromkeys(points, Q(0))
        for _ in points:
            changed = False
            for u, v, weight in edges:
                if y[v] > y[u] + weight:
                    y[v] = y[u] + weight
                    changed = True
            if not changed:
                return y
        return None

    # A maximal simple cycle has q reverse steps, f forward and q+f <= |V|.
    n = len(points)
    candidates = sorted({Q(q, f) for f in range(1, n // 2 + 1)
                         for q in range(f, n - f + 1)})
    lo, hi = -1, len(candidates) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if solve(candidates[mid]) is None:
            lo = mid
        else:
            hi = mid
    ratio = candidates[hi]
    y = solve(ratio)
    assert y is not None
    error = (ratio - 1) / (ratio + 1)
    return error, {x: (v - y[points[0]]) * (1 - error) for x, v in y.items()}


def main() -> int:
    phi = (1 + math.sqrt(5)) / 2
    h = log_period(phi)
    assert abs(h - 0.4812118) < 1e-7
    assert all(abs(log_period(phi**k) - k * h) < 1e-14 for k in range(6))
    print("STRUCTURE_FIXED_BEFORE_NUMBER  compare field and inverse magnetic length separately")
    print(f"PASS_LOG_PERIODIC_FORM  ln(phi) = {h:.7f}")
    # 0.50 decades gives sqrt(10), not exp(0.50).
    assert FIELD_PERIOD == Q(1, 2) and Q("3.155")**2 < 10 < Q("3.165")**2
    print(f"ZrTe5 2018  {float(FIELD_PERIOD):.2f} decades, ln(r) = {float(FIELD_PERIOD)*math.log(10):.6f}")
    # phi and phi^2 are the roots > 1 of x^2 - x - 1 and x^2 - 3x + 1.
    hits = []
    intervals = []
    for name, (left, right) in BANDS.items():
        a, b = Q(left), Q(right)
        assert 1 < a < b
        intervals.append((a, b))
        field = a*a - a - 1 < 0 < b*b - b - 1
        length = a*a - 3*a + 1 < 0 < b*b - 3*b + 1
        if field:
            hits.append(name)
        assert length
        print(f"{name}  [{left}, {right}]  phi={field}  phi^2={length}")
    assert len(intervals) == 6 and THIN**2 < THICK < THIN**3 and THIN**5 < THICK**2
    assert hits == ["2020 ZrTe5 s2"]
    left = max(a for a, _ in intervals)
    right = min(b for _, b in intervals)
    assert (left, right) == (Q("2.58"), Q("3.61"))
    assert right < 4  # phi > 3/2, so phi^3 = 2 phi + 1 > 4
    # Shared anchor, geometric steps IF the two printed ratios were exact.
    for a, b, n, m, expected in (
        (THICK, THIN, 1, 2, Q(1, 3)),
        (THICK, THIN, 2, 5, Q(3, 7)),
        (left, left, 2, 5, Q(0)),
    ):
        steps = [(r**i, r**(i+1)) for r, count in ((a, n), (b, m)) for i in range(count)]
        error, y = calibration(steps)
        assert error == expected
        assert all(y[u] <= y[v] for u, v in zip(sorted(y), sorted(y)[1:]))
        assert max(abs(y[v] - y[u] - 1) for u, v in steps) == error
        print(f"CONDITIONAL  {n} steps of {float(a):.2f}, {m} of {float(b):.2f}  min relative error={error}")
    # Unequal origins. A step from 1 to 5 spans two disjoint smaller steps.
    assert calibration([(1, 5), (2, 3), (3, 4)])[0] == Q(1, 3)
    assert calibration([(1, 5), (2, 3), (4, 6)])[0] == 0
    print("PASS_DSI_EXPERIMENTAL  published summaries only. Raw peak lists and physical mapping remain open.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
