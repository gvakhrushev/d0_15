"""Shared exact operations for the comparison arguments in Books 00–02."""
from fractions import Fraction as F


def constrained_partitions(total, squares, lower=1):
    """Positive sizes in nondecreasing order with given sum and sum of squares."""
    if total == 0:
        if squares == 0:
            yield ()
        return
    if squares < total * lower or squares > total * total:
        return
    for first in range(lower, total + 1):
        if first * first > squares:
            break
        for rest in constrained_partitions(total - first, squares - first * first, first):
            yield (first,) + rest


def probabilities(parts):
    n = sum(parts)
    return tuple(F(x, n) for x in parts)


def moment(weights, degree):
    return sum(w**degree for w in weights)


def predicted_variance(weights, sample_size):
    """Variance of the mean of equality indicators over all unordered pairs."""
    p2, p3 = moment(weights, 2), moment(weights, 3)
    n = sample_size
    if n < 2:
        raise ValueError("need a pair")
    return (2 * p2 * (1 - p2) + 4 * (n - 2) * (p3 - p2*p2)) * F(1, n*(n-1))


def require(condition, reason):
    if not condition:
        raise ArithmeticError(reason)
