#!/usr/bin/env python3
"""D0-MASTER-EVOLUTION-001. Finite tests of the signed two-state evolution."""

from sympy import Matrix, diag, eye, lucas, totient


def run_certificate():
    tick = Matrix([[0, 1], [1, -1]])
    identity = eye(2)
    heat = tick**2
    if heat + tick != identity or tick.det() != -1:
        raise AssertionError("orientation or quadratic identity")
    detector = diag(2, 3)
    seed = Matrix([1, 2])
    state = seed
    readings = set()
    counts = {}
    for n in range(21):
        step = tick**n
        if step.trace() != (-1)**n * lucas(n) or step.det() != (-1)**n:
            raise AssertionError(("trace or determinant", n))
        if sum((-1)**k for k in range(2*n)) != 0:
            raise AssertionError(("even window", n))
        if n % 2 == 0 and (step != heat**(n // 2) or step.trace() != lucas(n)):
            raise AssertionError(("heat moment", n))
        if 3 <= n <= 6:
            counts[n] = abs((step + identity).det())

        # Apply one fixed quadratic form to the recurrent state and compare
        # with the form transported back to the initial state.
        if n < 8:
            observed = (state.T * detector * state)[0]
            pulled = (seed.T * step.T * detector * step * seed)[0]
            if state != step * seed or observed != pulled:
                raise AssertionError(("fixed detector", n))
            readings.add(observed)
            x, y = state
            state = Matrix([y, x - y])

    if counts != {3: 4, 4: 9, 5: 11, 6: 20} or counts[3] + counts[4] != 13:
        raise AssertionError(counts)
    if len(readings) < 2 or (totient(44), totient(710)) != (20, 280):
        raise AssertionError("detector or return quotients")
    print(f"Signed traces through 20, anti-periodic counts {counts}, {len(readings)} readings")
    print("PASS_MASTER_EVOLUTION_THEOREM")


if __name__ == "__main__":
    run_certificate()
