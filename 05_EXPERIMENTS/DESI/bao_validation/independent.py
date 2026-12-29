"""Check the frozen fits and every deletion by the log-coordinate integration method.

Shares the pinned input gate only. The integration, likelihood, profiling and
omission loop here are separate from bao_fit.py. No reference is regenerated.
"""
from functools import lru_cache
from itertools import combinations
import math

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from bao_inputs import ORDER, Z, load, require

GOLD = (1 + math.sqrt(5)) / 2
D = math.sqrt(5) / 2 - 1
LEFT = 0.5 - math.sqrt(0.00625)
RIGHT = 1 - LEFT
A, B = math.log1p(GOLD * LEFT), math.log1p(GOLD * RIGHT)


def pair(u):
    return D * (math.exp(-(u-A)**2 / (2*D**2))
                - RIGHT * math.exp(-GOLD*(u-B)**2 / (2*D**2))) / math.sqrt(5)


@lru_cache(maxsize=2048)
def distances(omega, model):
    def radial(u, derivative):
        q = math.expm1(3*u)
        denom = 1 + omega*q
        w = 0 if model == "flat" else pair(0) * math.exp(-(math.expm1(u)*GOLD**5)**2) - pair(u)
        value = math.exp(w) / math.sqrt(denom)
        return -0.5*q*value/denom if derivative else value

    out = {}
    last = m = dm = 0.0
    for z in Z:
        stop = math.log1p(z)
        h, dh = radial(stop, False), radial(stop, True)

        def integrate(derivative):
            area, error = quad(lambda v: math.exp(v)*radial(v, derivative),
                               last, stop, epsrel=2e-13, epsabs=1e-14)
            require(error < 2e-13, "log-distance quadrature error")
            return area

        m += integrate(False)
        dm += integrate(True)
        out[z, "DM_over_rs"] = m, dm
        out[z, "DH_over_rs"] = h, dh
        dv = (z*h*m*m)**(1/3)
        out[z, "DV_over_rs"] = dv, dv*(dh/h + 2*dm/m)/3
        last = stop
    return np.array([out[key] for key in ORDER]).T


def independent(data, result):
    def ids(kept):
        return [i for i, (z, _) in enumerate(ORDER) if z in kept]

    @lru_cache(maxsize=None)
    def fit(model, free, train):
        i = ids(train)
        w = np.linalg.inv(data.cov[np.ix_(i, i)])

        def evaluate(om):
            vector, slope = distances(om, model)
            v, y = vector[i], data.y[i]
            scale = float((v @ w @ y) / (v @ w @ v))
            r = y - scale*v
            return float(r @ w @ r), om, scale, -2*scale*float(slope[i] @ w @ r)

        if not free:
            return evaluate(0.31559480312316)
        grid = np.linspace(0.05, 0.65, 31)
        options = [evaluate(float(q)) for q in grid]
        for x, y in zip(grid[:-1], grid[1:]):
            if evaluate(x)[3]*evaluate(y)[3] < 0:
                options.append(evaluate(brentq(lambda q: evaluate(q)[3], x, y, xtol=1e-15)))
        return min(options)

    def held(model, free, kept, test):
        cost, om, scale, _ = fit(model, free, tuple(z for z in kept if z != test))
        i = ids([test])
        residual = data.y[i] - scale * distances(om, model)[0][i]
        score = float(residual @ np.linalg.solve(data.cov[np.ix_(i, i)], residual))
        return cost, om, scale, score, *residual.tolist()

    errors = []
    for name, case in result["runs"].items():
        free = name.startswith("free")
        kept = tuple(z for z in Z if not (name.endswith("omit") and z == 0.706))
        for model in ("flat", "windows"):
            row = case[model]
            costs = [held(model, free, kept, z) for z in kept]
            obtained = (*fit(model, free, kept)[:3], math.fsum(x[3] for x in costs))
            target = (row["training_score"], row["omega_m"], row["scale"], row["total"])
            errors.append(max(abs(x-y) for x, y in zip(obtained, target)))
            for z, values in zip(kept, costs):
                f = row["folds"][str(z)]
                target = (f["training_score"], f["omega_m"], f["scale"], f["held_score"], *f["residuals"])
                require(len(values) == len(target), "missing residual")
                errors.append(max(abs(x-y) for x, y in zip(values, target)))
    deltas = []
    for mode, limit in (("fixed", 3), ("free", 2)):
        for n in range(1, limit+1):
            reported = result["deletion_checks"][mode]["evaluated"][str(n)]
            targets = {tuple(row["omitted"]): row["delta"] for row in reported}
            for remove in combinations(Z, n):
                kept = tuple(z for z in Z if z not in remove)
                scores = [math.fsum(held(model, mode == "free", kept, z)[3] for z in kept)
                          for model in ("flat", "windows")]
                deltas.append(abs(scores[1] - scores[0] - targets[remove]))
    require(len(errors) == 60 and len(deltas) == 91, "incomplete comparison")
    require(all(e <= 1e-8 for e in errors + deltas), "quadrature methods disagree")
    return {"fits": len(errors), "max_fit_error": max(errors),
            "deletions": len(deltas), "max_delta_error": max(deltas)}


if __name__ == "__main__":
    from check import report
    data = load()
    print(independent(data, report(data)))
