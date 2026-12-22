#!/usr/bin/env python3
"""Books 01 and 06. Nested projections, flux controls and a synthetic rotation."""
from functools import reduce
import numpy as np

PHI = (np.sqrt(5) + 1) / 2
LAMBDA_STAR = PHI ** -2


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def equal(a, b):
    np.testing.assert_allclose(a, b, atol=1e-11, rtol=1e-11)


def random_unitary(dim, seed=42):
    rng = np.random.default_rng(seed)
    z = rng.normal(size=(dim, dim)) + 1j * rng.normal(size=(dim, dim))
    q, r = np.linalg.qr(z)
    return q * np.conj(np.diag(r) / np.abs(np.diag(r)))


def multiply(*factors):
    return reduce(lambda a, b: np.einsum("ij,jk->ik", a, b), factors)


def leakage(u, p):
    return multiply(p, u.conj().T, np.eye(len(u)) - p, u, p)


def compare(u, p, q):
    """The lab q is inside p. The gap is a Gram matrix over the lost part."""
    equal(multiply(u.conj().T, u), np.eye(len(u)))
    for v in (p, q):
        equal(v, v.conj().T)
        equal(multiply(v, v), v)
    equal(multiply(q, p), q)
    gap = leakage(u, q) - multiply(q, leakage(u, p), q)
    v = multiply(p - q, u, q)
    equal(gap, multiply(v.conj().T, v))
    equal(gap, gap.conj().T)
    check(np.linalg.eigvalsh(gap).min() >= -1e-10, "negative leakage gap")
    equal(np.trace(gap), np.vdot(v, v))
    return np.trace(gap).real


def synthetic_rotation():
    n = np.arange(1, 65537)
    residual = np.mod(n * LAMBDA_STAR, 1.0) - 0.5
    centered = residual - residual.mean()
    kurtosis = np.mean(centered**4) / np.mean(centered**2)**2
    check(abs(kurtosis - 1.8) < 0.05 and abs(kurtosis - 3) > 0.5, "fourth moment")
    power = np.abs(np.fft.rfft(centered)[1:-1])**2
    median = np.median(power)
    for m in range(1, 5):
        frequency = (m * LAMBDA_STAR) % 1
        folded = min(frequency, 1 - frequency)
        index = round(folded * len(n)) - 1
        check(power[index] > 100 * median, f"weak harmonic {m}")
    print(f"PASS synthetic rotation, four enhanced bins and kurtosis {kurtosis:.5f}")


def run_quantum_metrology_limits_cert():
    synthetic_rotation()
    p = np.diag([1] * 15 + [0] * 15)
    q = np.diag([1] * 3 + [0] * 27)
    for seed in range(10):
        compare(random_unitary(30, seed), p, q)
    # On these permutations the matrices are integral. Moving a state
    # outside both projections can give leakage but no change of leakage.
    unit = np.eye(30, dtype=int)
    for j, lab, diff in [(0, 0, 0), (3, 1, 1), (15, 1, 0)]:
        u = unit.copy()
        u[[0, j]] = u[[j, 0]]
        equal(np.trace(leakage(u, q)), lab)
        equal(compare(u, p, q), diff)
    equal(np.trace(multiply(q, leakage(unit, p), q)), 0)
    # Without nesting the proposed difference identity can fail.
    outside = unit - p
    equal(np.trace(leakage(unit, outside) - multiply(outside, leakage(unit, p), outside)), 0)
    equal(np.trace(multiply(outside, p - outside, outside)), -15)
    # Imposing a sector floor gives this trace at saturation for either value.
    for value in (LAMBDA_STAR, 0.5):
        equal(np.trace(multiply(q, value * p, q)), 3 * value)
    print("PASS_QUANTUM_METROLOGY_LIMITS_OPERATOR_LEMMA_CERT")


if __name__ == "__main__":
    run_quantum_metrology_limits_cert()
