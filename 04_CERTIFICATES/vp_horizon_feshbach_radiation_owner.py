#!/usr/bin/env python3
"""D0-HORIZON-FESHBACH-RADIATION-OWNER-001. A prescribed finite off-diagonal block.

Exact rational test. The entry cap is a convention. A finite entry exceeding
one violates that convention but still defines a bounded operator.
"""
from fractions import Fraction as F

ACTIVE_RANK = 3
ARCHIVE_DIM = 30


def admissible(block):
    return (len(block) == ACTIVE_RANK and all(len(row) == ARCHIVE_DIM for row in block)
            and 0 < max(abs(x) for row in block for x in row) <= 1)


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    corner = [[F(1, 2), 0, F(1, 3)], [0, F(1, 4), 0], [F(1, 5), 0, 1]]
    block = [row + [0]*(ARCHIVE_DIM-len(row)) for row in corner]
    assert admissible(block) and not admissible(corner)
    # The middle row has a single nonzero entry, so this minor proves rank 3.
    a, b, c = block
    minor = b[1]*(a[0]*c[2]-a[2]*c[0])
    assert minor == F(13, 120)
    col_norm_sq = [sum(x*x for x in col) for col in zip(*block)]
    assert all(0 <= v <= ACTIVE_RANK for v in col_norm_sq)
    assert col_norm_sq[2] == F(10, 9) > 1   # the block is not a contraction
    assert sum(col_norm_sq) == F(5269, 3600)
    assert not admissible([[0]*ARCHIVE_DIM for _ in block])
    a[0] = 7
    assert not admissible(block)
    print("Rank 3, squared norm between 10/9 and 5269/3600. No radiation spectrum tested.")
    print("PASS_HORIZON_FESHBACH_RADIATION_OWNER")


if __name__ == "__main__":
    main()
