#!/usr/bin/env python3
"""D0-HIGGS-RETURN-QUOTIENT-ACTION-OWNER-001. Integer and modular returns."""

I = (1, 0, 0, 1)
T = (0, 1, 1, -1)
T_INV = (1, 1, 1, 0)
MOD = 44


def mul(left, right, modulus=MOD):
    """Two by two matrices in row order, using Python integers."""
    a, b, c, d = left
    e, f, g, h = right
    out = a*e + b*g, a*f + b*h, c*e + d*g, c*f + d*h
    return out if modulus is None else tuple(x % modulus for x in out)


def power(n, modulus=MOD):
    result = I
    for _ in range(n):
        result = mul(result, T, modulus)
    return result


def order_mod(m):
    """The invertible matrix returns to I in its finite residue group."""
    if m < 2:
        raise ValueError("modulus must be at least two")
    x = mul(I, T, m)
    n = 1
    while x != I:
        x = mul(x, T, m)
        n += 1
    return n


def main():
    if mul(T, T_INV, None) != I or mul(T_INV, T, None) != I:
        raise ValueError("integer inverse")
    # A determinant-one real 2x2 matrix of trace > 2 has an eigenvalue > 1.
    # Its characteristic polynomial is negative at 1 and positive at infinity.
    a, b, c, d = power(2, None)
    if a*d - b*c != 1 or a + d != 3:
        raise ValueError("T squared must have characteristic polynomial x² - 3x + 1")
    if power(44, None) == I:
        raise ValueError("unexpected integer return")
    if order_mod(MOD) != 30 or power(44) != power(14) or power(44) == I:
        raise ValueError("modular period or remainder")
    print("T² has a real eigenvalue above one. The integer order is infinite.")
    print("Modulo 44 the first return is 30 and T^44 = T^14 differs from I.")
    print("PASS_HIGGS_RETURN_QUOTIENT_ACTION")


if __name__ == "__main__":
    main()
