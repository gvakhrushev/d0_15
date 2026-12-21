#!/usr/bin/env python3
"""D0-BLACK-HOLE-INFORMATION-UNITARITY-OWNER-001. Dimension balance and its limits."""

import numpy as np

from vp_page_turning_point_rank import rank_support


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    D = 8
    history = [(a, D-a) for a in range(D+1)]
    assert all(a+e == D and rank_support(a, D) <= D for a, e in history)
    assert all((b-a, f-e) == (1, -1) for (a, e), (b, f) in zip(history, history[1:]))
    assert (4, 3) not in history and (3, 4) not in history

    # Same dimensions in all cases. Only an actual operator tests unitarity.
    identity = np.eye(D, dtype=int)
    shift = np.roll(identity, 1, axis=0)
    dilation = 2*identity
    assert np.array_equal(shift.T @ shift, identity)
    assert np.array_equal(dilation.T @ dilation, 4*identity)
    assert not np.array_equal(dilation.T @ dilation, identity)
    # A singular map on that same space can erase a distinction.
    erase = identity.copy()
    erase[:, 1] = erase[:, 0]
    assert np.array_equal(erase @ identity[0], erase @ identity[1])
    assert not np.array_equal(shift @ identity[0], shift @ identity[1])
    print("A fixed total dimension permits a unitary, a dilation and a many-to-one map.")
    print("PASS_BLACK_HOLE_INFORMATION_UNITARITY_OWNER")


if __name__ == "__main__":
    main()
