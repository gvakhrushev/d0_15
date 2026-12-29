"""Independent numerical guard for the closed matter-fraction range at fixed quadrature.

The scale is positive. All fitted distance components are decreasing and convex
in omega. The same holds after whitening here because the triangular inverse is
entrywise nonnegative. See README for the interpolation bound and its scope.
"""
import math

import numpy as np

from bao_fit import HIGH, LOW
from bao_inputs import require


def check_range(training, fit, allowance=1e-7):
    """Exclude an improvement exceeding allowance, subject to floating point error."""
    require(np.min(training.whiten) >= 0, "whitening is not monotone")
    y = training.y
    y_norm = np.linalg.norm(y)
    need = math.sqrt(max(0, fit.training_score - allowance))

    def sample(x):
        g, gp = training.ray(x)
        require((g > 0).all() and (gp < 0).all(), "invalid ray")
        error = y - (g @ y) / (g @ g) * g
        magnitude = np.linalg.norm(error)
        require(magnitude >= need, "a training scale improves the reported profile")
        return g, gp, error / magnitude

    if need == 0:
        return 0
    peak = sample(fit.omega_m)
    intervals = [(LOW, HIGH, sample(LOW), sample(HIGH), 0)]
    leaves = 0
    while intervals:
        a, b, left, right, depth = intervals.pop()
        g, dg, e_left = left
        h, dh, e_right = right
        require((g >= h).all() and (dh >= dg).all(), "lost convexity")
        # Any unit vector gives a lower bound via the scalar projection.
        direction = e_left if fit.omega_m <= a else e_right if fit.omega_m >= b else peak[2]
        gap = (b - a) * np.linalg.norm(dh - dg) / 4
        max_scale = y_norm / np.linalg.norm(h)
        lower = direction @ y - max_scale * (max(0.0, direction @ g, direction @ h) + gap)
        if lower >= need:
            leaves += 1
            continue
        require(depth < 28, "unresolved interval in omega")
        middle = (a + b) / 2
        probe = sample(middle)
        intervals.extend([(a, middle, left, probe, depth + 1), (middle, b, probe, right, depth + 1)])
    return leaves


def verify_ranges(data, runs, order):
    """Test the actual reported fits, including each fold of the reduced study."""
    from bao_fit import Basis, Fit, MODELS, RUNS, Training

    checks = []
    for model in MODELS:
        basis = Basis(model, order)
        for name, (zs, free) in RUNS.items():
            if free:
                results = runs[name][model]
                for held in (None, *zs):
                    train = tuple(z for z in zs if z != held)
                    training = Training(data.select(train), basis)
                    row = results if held is None else results["folds"][str(held)]
                    fit = Fit(row["omega_m"], row["scale"], row["training_score"])
                    checks.append(check_range(training, fit))
    return dict(profiles=len(checks), intervals=sum(checks), training_tolerance=1e-7)
