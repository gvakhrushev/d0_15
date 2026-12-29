"""Two fixed distance laws. Learn a positive scale and, optionally, the flat background."""
from __future__ import annotations

from dataclasses import dataclass, asdict
import math

import numpy as np
from scipy.linalg import solve_triangular
from scipy.optimize import brentq
from scipy.special import roots_legendre

from bao_inputs import ORDER, REDSHIFT, Z, require

OMEGA = 0.31559480312316
LOW, HIGH = 0.05, 0.65
MODELS = ("flat", "windows")
REST = tuple(z for z in Z if z != 0.706)
RUNS = {"fixed": (Z, False), "free": (Z, True),
        "fixed_omit": (REST, False), "free_omit": (REST, True)}


def theta(z):
    phi = (1 + math.sqrt(5)) / 2
    width = (math.sqrt(5) - 2) / 2
    offset = math.sqrt(10) / 40
    a, b = np.log1p(phi * np.array([0.5 - offset, 0.5 + offset]))

    def pair(u):
        left = np.exp(-0.5 * ((u - a) / width) ** 2)
        right = np.exp(-0.5 * phi * ((u - b) / width) ** 2)
        return width / math.sqrt(5) * (left - (0.5 + offset) * right)

    return pair(np.log1p(z)) - pair(0.0) * np.exp(-(phi**5 * z)**2)


class Basis:
    """Gauss-Legendre integration in z. No measured answer enters this object."""
    def __init__(self, model, order):
        require(model in MODELS and isinstance(order, int) and order > 0, "invalid response")
        nodes, weights = roots_legendre(order)
        z = REDSHIFT[:, None]
        # Last column is a point evaluation for DH, not an integration node.
        t = np.column_stack((0.5 * z * (nodes + 1), z))
        self.radial_factor = np.exp(-theta(t)) if model == "windows" else np.ones_like(t)
        self.background = (1 + t)**3 - 1
        self.weights = z * weights / 2
        self.dh = np.array([kind == "DH_over_rs" for _, kind in ORDER])
        self.cache = {}

    def __call__(self, omega):
        require(LOW <= omega <= HIGH, "matter fraction outside the profile")
        if omega not in self.cache:
            denom = 1 + omega * self.background
            value = self.radial_factor / np.sqrt(denom)
            slope = -0.5 * value * self.background / denom
            h, hp = value[:, -1], slope[:, -1]
            m = (self.weights * value[:, :-1]).sum(axis=1)
            mp = (self.weights * slope[:, :-1]).sum(axis=1)
            v, dv = np.where(self.dh, h, m), np.where(self.dh, hp, mp)
            v[0] = np.cbrt(REDSHIFT[0] * h[0] * m[0]**2)
            dv[0] = v[0] * (hp[0]/h[0] + 2*mp[0]/m[0]) / 3
            require(np.isfinite(v).all() and (v > 0).all() and np.isfinite(dv).all(),
                    "invalid distance or derivative")
            self.cache[omega] = v, dv
        return self.cache[omega]


@dataclass(frozen=True)
class Fit:
    omega_m: float
    scale: float
    training_score: float


class Training:
    """Whiten only the training submatrix. The held block is absent."""
    def __init__(self, sample, basis):
        self.ids, values, cov = sample
        self.basis = basis
        self.whiten = solve_triangular(np.linalg.cholesky(cov), np.eye(len(values)), lower=True)
        self.y = self.whiten @ values

    def ray(self, omega):
        v, derivative = self.basis(omega)
        return self.whiten @ v[self.ids], self.whiten @ derivative[self.ids]

    def profile(self, omega):
        g, gp = self.ray(omega)
        scale = float((self.y @ g) / (g @ g))
        residual = self.y - scale * g
        cost = float(residual @ residual)
        # The derivative of the scale drops out by orthogonality to g.
        slope = float(-2 * scale * (residual @ gp))
        require(scale > 0 and all(math.isfinite(a) for a in (scale, cost, slope)), "bad fit")
        return Fit(float(omega), scale, cost), slope

    def solve(self, free):
        if not free:
            return self.profile(OMEGA)[0]
        grid = np.linspace(LOW, HIGH, 65)
        probes = [self.profile(x) for x in grid]
        candidates = [probes[0][0], probes[-1][0]]
        for a, b, (_, left), (fit, right) in zip(grid[:-1], grid[1:], probes[:-1], probes[1:]):
            if right == 0:
                candidates.append(fit)
            elif left < 0 < right:
                root = brentq(lambda x: self.profile(x)[1], a, b, xtol=1e-14)
                candidates.append(self.profile(root)[0])
        best = min(candidates, key=lambda fit: fit.training_score)
        require(best.training_score <= min(v.training_score for v, _ in probes) + 1e-10,
                "a sampled value beats the returned fit")
        return best


def evaluate(data, basis, redshifts, free, held=None):
    require(held is None or held in redshifts, "held-out block outside selection")
    train = tuple(z for z in redshifts if z != held)
    fit = Training(data.select(train), basis).solve(free)
    result = asdict(fit)
    if held is not None:
        result.update(held_result(data, basis, fit, held))
    return result


def held_result(data, basis, fit, held):
    ids, observed, cov = data.select((held,))
    predicted = fit.scale * basis(fit.omega_m)[0][ids]
    errors = observed - predicted
    whitened = solve_triangular(np.linalg.cholesky(cov), errors, lower=True)
    score = float(whitened @ whitened)
    require(math.isfinite(score), "non-finite held loss")
    return dict(held_score=score, residuals=errors.tolist(), predictions=predicted.tolist(),
                rows=[ORDER[i][1] for i in ids])


def compute(data, order):
    bases = {m: Basis(m, order) for m in MODELS}
    runs = {}
    for key, (redshifts, free) in RUNS.items():
        results = {}
        for model, basis in bases.items():
            full = evaluate(data, basis, redshifts, free)
            folds = {str(z): evaluate(data, basis, redshifts, free, z) for z in redshifts}
            total = math.fsum(f["held_score"] for f in folds.values())
            results[model] = dict(full, folds=folds, total=total)
        lhs, rhs = results["windows"], results["flat"]
        deltas = {z: f["held_score"] - rhs["folds"][z]["held_score"] for z, f in lhs["folds"].items()}
        results.update(delta_training=lhs["training_score"] - rhs["training_score"],
                       delta_held=lhs["total"] - rhs["total"], by_block=deltas,
                       wins=sum(delta < 0 for delta in deltas.values()))
        runs[key] = results
    return runs
