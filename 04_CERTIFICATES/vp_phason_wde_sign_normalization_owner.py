#!/usr/bin/env python3
"""Book 08 §08.51. Conjugating the limiting number and conjugating each term."""
from golden_arithmetic import mul, positive, powphi, value
from vp_phason_wz_explicit_function import conjugate, ratio


def main():
    limit = powphi(-1)
    image = conjugate(limit)
    if not (positive(limit) and image == (0, -1) and image != (1, -1)
            and mul(image, conjugate(powphi(1))) == (1, 0)):
        raise AssertionError("Wrong conjugate of phi inverse")
    for n in range(1, 65):
        term = conjugate(ratio(n))
        if (conjugate(term) != ratio(n) or positive(term) != (n % 2 == 0)
                or abs(value(term)) > 2*value(powphi(1-n))):
            raise AssertionError(f"Wrong termwise conjugation at n={n}")
    if abs(value(conjugate(ratio(64)))) > 1e-12:
        raise AssertionError("Termwise control failed")
    print("PASS_CONJUGATE_OF_LIMIT", image, "termwise_n64", value(conjugate(ratio(64))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
