#!/usr/bin/env python3
"""D0-HIGGS-PHASON-ORBIT-TRIVIAL-NOGO-001. Conjugation in Z/44."""
from vp_higgs_return_quotient_action import I, MOD, T, T_INV, mul, order_mod

QNC = (1, 0, 0, 0)


def orbit(q):
    current = q
    states = set()
    for _ in range(order_mod(MOD)):
        states.add(current)
        current = mul(mul(T, current), T_INV)
    if current != q:
        raise ValueError("the matrix period must also return its conjugates")
    return states


def main():
    if mul(T, T_INV) != I or mul(T, I) != mul(I, T) or orbit(I) != {I}:
        raise ValueError("identity control")
    if mul(QNC, QNC) != QNC or mul(T, QNC) == mul(QNC, T):
        raise ValueError("expected a noncommuting idempotent")
    states = orbit(QNC)
    if len(states) != 30 or any(mul(q, q) != q for q in states):
        raise ValueError("the chosen projector must have 30 distinct idempotent conjugates")
    print("Identity orbit 1. The chosen diag(1,0) orbit has 30 members.")
    print("The calculation supplies no selection rule for the initial projector.")
    print("PASS_HIGGS_PHASON_ORBIT_NONTRIVIALITY")


if __name__ == "__main__":
    main()
