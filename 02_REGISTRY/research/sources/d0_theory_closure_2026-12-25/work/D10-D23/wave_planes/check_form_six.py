"""Exact scale checks for FORM_SIX, separate from its analytic argument."""

from fractions import Fraction as Q
from math import floor


def at_alpha(alpha):
    assert 0 < alpha <= Q(1, 2)
    kappa = alpha / 2
    coarse = 1 + (1 + kappa) * (alpha - 1)
    length = (1 + kappa) * (1 - kappa / 2) - 1
    ratio = (1 + kappa) * kappa / 2
    residual = (1 + kappa) * (alpha - kappa / 2)
    assert coarse == alpha * (1 + alpha) / 2
    assert length == kappa * (1 - kappa) / 2
    assert residual == Q(3, 4) * alpha * (1 + kappa)
    assert min(coarse, length, ratio, residual, alpha, kappa) > 2 * alpha / 32
    m = floor(1 / alpha) + 1
    assert (m - 1) * alpha <= 1 < m * alpha
    return (coarse, length, ratio, residual, m)


def interval(lam):
    a = 8 + 16 / lam
    offset = lam / 6 + (1 + lam) / a
    assert lam / 2 - offset == lam * (5 * lam + 13) / (24 * (lam + 2))
    assert lam / 2 - offset > 5 * lam / 24
    for depth in (0, 1, 3, 9, 71):
        # Ratio of the penalised step counts, in base-two logarithms.
        assert -(a + 1) * depth - 2 + depth + a * depth == -2


def volume():
    for n in (1, 2, 4, 8):
        # Each fine site occurs once across all classes in the old cells.
        sites = {(parent * n + phase) % (5 * n)
                 for parent in range(5) for phase in range(n)}
        assert len(sites) == 5 * n
        assert Q(1, n) ** 3 * n**3 == 1
    assert Q(1, 2) - Q(3, 6) == 0
    assert Q(1, 2) - Q(3, 4) < 0
    print("zoom exponent 6 = 0, 4 = -1/4")


def scales():
    for lam in (Q(1, 64), Q(1), Q(3, 2), Q(8), Q(256)):
        interval(lam)
    print("distance from either endpoint > 5*lambda*J/24 up to rounding")
    for alpha in (Q(1, 256), Q(1, 14), Q(1, 3), Q(7, 16), Q(1, 2)):
        print("alpha", alpha, "coarse H/r h/H tail m", *at_alpha(alpha))
    for q in (Q(601, 100), Q(7), Q(12), Q(48)):
        alpha = Q(1, 2) - 3 / q
        assert 1 - 6 / q == 2 * alpha
        at_alpha(alpha)


def price():
    # For alpha=a/b split the smaller dyadic scales into b residue classes.
    for a, b in ((1, 2), (1, 256), (7, 16), (11, 37)):
        t = Q(1, 2**a)
        for blocks in (1, 4, 17):
            bound = sum(b * t**j for j in range(blocks))
            assert (1 - t) * bound == b * (1 - t**blocks)
            assert bound < b / (1 - t)
    print("price: sum of normalized alpha errors <= b/(1-2^(-a))")


if __name__ == "__main__":
    volume()
    scales()
    price()
