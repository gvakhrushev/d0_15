#!/usr/bin/env python3
"""D0-IM-PRED-001. Compare two observables on the same transfer."""
from math import exp, isclose, log, sqrt


def differences(xs):
    return [b - a for a, b in zip(xs, xs[1:])]


def evolution(q, n=30):
    active, archive = [1.], [0.]
    for _ in range(n):
        archive.append(archive[-1] + (1 - q) * active[-1])
        active.append(q * active[-1])
    return active, archive


def signs(active, archive):
    increments = differences(archive)
    ratio = [b/a for a, b in zip(active, archive)]
    return (all(d > 0 for d in increments)
            and all(d < 0 for d in differences(increments))
            and all(d > 0 for d in differences(differences(ratio))))


def main():
    phi = (1 + sqrt(5)) / 2
    q = 1 / phi
    active, archive = evolution(q)
    if not signs(active, archive) or signs(*evolution(2)) or signs(*evolution(1)):
        raise ArithmeticError("incorrect signs for absolute or relative growth")
    for n, a in enumerate(active):
        if a <= 0 or not isclose(a, exp(-n * log(phi)), rel_tol=2e-14):
            raise ArithmeticError(f"envelope failed at {n}")
    for n, d in enumerate(differences(archive)):
        if not isclose(d, q**(n+2), abs_tol=2e-15, rel_tol=0):
            raise ArithmeticError(f"wrong increment at {n}")
    if not signs(*evolution(0.75)) or isclose(1 - 0.75, 0.75**2):
        raise ArithmeticError("signs alone should allow a different rate")
    print("PASS opposite second differences on 30 steps, also at q=3/4")
    print("PASS archive increment q^(n+2) and scalar envelope for q=1/phi")


if __name__ == "__main__":
    main()
