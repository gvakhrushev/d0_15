"""Read the failed part of the ordered comparison in Book 03, §03.27.4.

The caller supplies *first* returns on the same schedule. No field equation,
price, gain, or input from the second pass is provided to the search.
"""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Reading:
    marks: int
    calls: int
    # Inclusive endpoints for |W| divided by the allowance.
    minimum: Fraction
    maximum: Fraction
    # Sign of the W response, opposite to the charge. None if unavailable.
    sign: int | None


def read(length, g, probe, *, refine=False):
    """Ask probe(u, r) for (old letter changed, b differs from m).

    The second item can be None. Use the two AB switches, unequal a and c,
    correct format, all other old bits correct, and version 1. Both items
    are observations, not instructions to the early holder. Only use an
    already known polarity. A different matching order invalidates the search.
    """
    if type(length) is not int or length < 2 or type(g) is not int or g < 1:
        raise ValueError("need a scale with an interior and positive block size")

    calls = 0
    sign = None

    def hit(distance):
        nonlocal calls, sign
        # distance=1 is the last rank before the final, untested mark.
        mark, r = divmod((length-1)*g - distance, g)
        changed, different = probe(mark, r)
        calls += 1
        if type(changed) is not bool or (different is not None and type(different) is not bool):
            raise ValueError("expected a first-return bit and optional polarity comparison")
        if changed and different is not None:
            observed = 1 if different else -1
            if sign is not None and sign != observed:
                raise ValueError("inconsistent polarities in the unmatched pairs")
            sign = observed
        return changed

    if not hit(1):
        # All gaps from zero through one full block have this same answer.
        return Reading(0, calls, Fraction(0), Fraction(1), None)

    # The last rank of the kth interior mark from the end changes iff H > k*g.
    lo, hi = 1, 2
    while hi < length and hit((hi-1)*g+1):
        lo, hi = hi, 2*hi
    hi = min(hi, length)
    while lo+1 < hi:
        mid = (lo+hi)//2
        if hit((mid-1)*g+1):
            lo = mid
        else:
            hi = mid
    marks = lo
    # Number of changed interior ranks is in [(marks-1)*g+1, marks*g].
    a, b = (marks-1)*g+1, marks*g
    if refine:
        while a < b:
            mid = (a+b+1)//2
            if hit(mid):
                a = mid
            else:
                b = mid-1
    return Reading(marks, calls, 1+Fraction(a, g), 1+Fraction(b, g), sign)
