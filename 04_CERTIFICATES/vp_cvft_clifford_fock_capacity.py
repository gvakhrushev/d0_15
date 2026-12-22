#!/usr/bin/env python3
"""D0-DIXMIER-RESIDUE-OWNER-001. Finite dimension input only."""
from math import comb


def lucas(n):
    a, b = 2, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def exterior_dim(n):
    """Sum the dimensions of the exterior powers including degree zero."""
    return sum(comb(n, k) for k in range(n + 1))


def main():
    n = lucas(5)
    if n != 11 or exterior_dim(n) != 2**n or exterior_dim(n) != 2048:
        raise ValueError("full exterior space on eleven labels")
    if (exterior_dim(9), exterior_dim(13)) != (512, 8192):
        raise ValueError("other zone sizes")
    # Usual complex spin module dimension in the odd case 2k+1.
    k, odd = divmod(n, 2)
    if odd != 1 or 2**k != 32 or 2**k == exterior_dim(n):
        raise ValueError("spinor and exterior dimensions")
    print("The full exterior space has 2048 basis vectors. The spin module has 32.")
    print("A physical trace, its normalization and its operator remain separate inputs.")
    print("PASS_CVFT_CLIFFORD_FOCK_CAPACITY")


if __name__ == "__main__":
    main()
