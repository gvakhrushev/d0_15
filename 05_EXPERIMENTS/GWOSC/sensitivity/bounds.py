"""Integer enclosures for the fixed-catalog comparison. No floating point."""
from fractions import Fraction as F
from math import isqrt
from typing import NamedTuple

UNIT = 10**50                 # denominator for predictions and observations
SQUARE = UNIT**2              # denominator for errors squared and their differences
PRIMARY = "1/phi"
CONTROLS = ("0", "1/2", "5/8", "2/3")


class Bounds(NamedTuple):
    lo: int
    hi: int

    def __neg__(self):
        return Bounds(-self.hi, -self.lo)

    def __sub__(self, other):
        return Bounds(self.lo - other.hi, self.hi - other.lo)


def total(rows):
    lo = hi = 0
    for row in rows:
        if row.lo > row.hi:
            raise ArithmeticError("reversed bounds")
        lo += row.lo
        hi += row.hi
    return Bounds(lo, hi)


def root(x):
    """Enclose UNIT * sqrt(x), exactly at grid points."""
    n = x * SQUARE
    lower = isqrt(n.numerator // n.denominator)
    return Bounds(lower, lower + (lower * lower < n))


def predictions(a, b, spin):
    """Enclose UNIT * predicted loss. None denotes a proved domain failure."""
    spin = F(spin)
    eta = F(a * b, (a + b)**2)
    base = F(3, 8) + spin / 8 + spin**2 / 3
    # The coefficient of k is nonpositive. The prediction is increasing in xi.
    result = {}
    for key in (PRIMARY, *CONTROLS):
        if key == PRIMARY:
            lo, hi = (F(x - UNIT, 2 * UNIT) for x in root(F(5)))
        else:
            lo = hi = F(key)
        lower = eta * (base + hi * (4 * eta - 1))
        upper = eta * (base + lo * (4 * eta - 1))
        if upper < 0 or lower >= 1:
            result[key] = None
        elif 0 <= lower <= upper < 1:
            result[key] = Bounds(UNIT - root(1 - lower).hi, UNIT - root(1 - upper).lo)
        else:
            raise ArithmeticError(f"unresolved prediction domain for {key}")
    return result


def squared_error(p, y):
    """Square an enclosed residual, including intervals that straddle zero."""
    whole, remainder = divmod(UNIT * y.numerator, y.denominator)
    lo, hi = p - Bounds(whole, whole + bool(remainder))
    return Bounds(0 if lo <= 0 <= hi else min(lo**2, hi**2), max(lo**2, hi**2))


def rmse(errors):
    """Certify rounding to 12 decimal places across the entire enclosure."""
    def rounded(s):
        twice = isqrt((4 * 10**24 * s) // (len(errors) * SQUARE))
        return (twice + 1) // 2

    lo, hi = total(errors)
    digits = rounded(lo)
    if digits != rounded(hi):
        raise ArithmeticError("unresolved RMSE rounding")
    whole, fraction = divmod(digits, 10**12)
    return f"{whole}.{fraction:012d}"


def sign(rows):
    lo, hi = total(rows.values())
    if lo > 0:
        return 1
    if hi < 0:
        return -1
    raise ArithmeticError("unresolved initial order")


def minimum(original, alternative):
    """Prove the least number of paired changes making the sum negative.

    Inputs are keyed by the same event IDs, oriented to a positive original
    sum. A zero alternative means removal from BOTH squared-error sums.
    """
    if original.keys() != alternative.keys() or sign(original) != 1:
        raise ArithmeticError("expected matched keys and a positive starting sum")
    start = total(original.values())
    gains = {i: original[i] - alternative[i] for i in original}
    order = sorted(gains, key=lambda i: (-gains[i].lo, i))
    # The upper-bound ordering can differ. Ignoring negative gains also
    # bounds changes of any smaller cardinality, including the empty set.
    upper = sorted((max(0, g.hi) for g in gains.values()), reverse=True)
    achieved = 0
    for m, key in enumerate(order, 1):
        achieved += gains[key].lo
        if achieved > start.hi:
            prior = start.lo - sum(upper[:m - 1])
            witness = set(order[:m])
            after = total(alternative[i] if i in witness else original[i] for i in original)
            if prior <= 0 or after.hi >= 0:
                raise ArithmeticError("unresolved strict minimum")
            return sorted(witness), prior, -after.hi
    raise ArithmeticError("no certified strict reversal")


def switches(a, b, rival):
    """Apply the same decision to both orientations and both removals."""
    if sign(a) == sign(b):
        raise ArithmeticError(f"no reversal for {rival}")
    report, witnesses = {}, {}
    for label, start, other in (("A", a, b), ("B", b, a)):
        if sign(start) < 0:
            report["winner_" + label] = PRIMARY
            start, other = ({i: -x for i, x in rows.items()} for rows in (start, other))
        else:
            report["winner_" + label] = rival
        zeros = {i: Bounds(0, 0) for i in start}
        for action, target in (("replace_", other), ("drop_", zeros)):
            ids, prior, crossed = minimum(start, target)
            name = action + label
            witnesses[name] = ids
            report[name] = {
                "minimum": len(ids),
                "prior_e18": prior * 10**18 // SQUARE,
                "crossed_e18": crossed * 10**18 // SQUARE,
            }
            if min(report[name].values()) <= 0:
                raise ArithmeticError("insufficient displayed margin")
    return report, witnesses
