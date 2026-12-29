"""Minimum number of complete block deletions that reverses the held-loss ordering."""
from itertools import combinations
import math

from bao_fit import Basis, MODELS, Training, held_result
from bao_inputs import Z, require
from range_check import check_range


def deletions(data, free, order=96):
    # Training coefficients are reused iff exactly the same set of answers is visible.
    bases = {model: Basis(model, order) for model in MODELS}
    cache = {}

    def loss(model, kept):
        basis = bases[model]
        scores = []
        for held in kept:
            train = tuple(z for z in kept if z != held)
            key = (model, train)
            if key not in cache:
                sample = Training(data.select(train), basis)
                fit = sample.solve(free)
                if free:
                    check_range(sample, fit)
                cache[key] = fit
            scores.append(held_result(data, basis, cache[key], held)["held_score"])
        return math.fsum(scores)

    layers = {}
    # Look only as far as the first reversal. No favourable subset is selected for a fit.
    for count in range(1, 4):
        results = []
        for omitted in combinations(Z, count):
            kept = tuple(z for z in Z if z not in omitted)
            delta = loss("windows", kept) - loss("flat", kept)
            require(abs(delta) > 1e-5, "near tie requires a higher-precision comparison")
            results.append(dict(omitted=list(omitted), delta=delta))
        layers[str(count)] = results
        if any(row["delta"] > 0 for row in results):
            return dict(minimum=count, reversals=[row for row in results if row["delta"] > 0],
                        evaluated=layers)
    raise ValueError("no reversal within three omissions on the pinned data")
