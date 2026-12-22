#!/usr/bin/env python3
"""Book 00 §00.16. Test unique decoding on the four admitted E3 alternatives."""
from itertools import product
from sympy import Rational, simplify

from golden_arithmetic import powphi
from vp_logdet_window_scale_owner import LOWER, UPPER
from vp_phason_thawing import archive


def alternatives():
    roots = ((LOWER, UPPER), (UPPER, LOWER))
    clocks = (archive(1), powphi(0))
    if clocks[0] != powphi(-1) or clocks[0] == clocks[1]:
        raise ValueError("wrong clock pair")
    out = []
    for (a, b), t in product(roots, clocks):
        fixed = simplify(a * b)
        if fixed != Rational(359, 160):
            raise ValueError("root product changed")
        out.append(((fixed, a, t), (simplify(a / b), t)))
    if len({v for _, v in out}) != 4:
        raise ValueError("four distinct answers required")
    return out


def decode_or_pair(rows, keep):
    """A decoder on realized records or a pair witnessing its impossibility."""
    source = {}
    for row in rows:
        key, answer = row
        record = tuple(key[i] for i in keep)
        if record in source and source[record][1] != answer:
            return None, (source[record], row)
        source[record] = row
    return {r: v for r, (_, v) in source.items()}, None


def main():
    rows = alternatives()
    for keep in [(0,), (0, 1), (0, 2), (0, 1, 2)]:
        decoder, pair = decode_or_pair(rows, keep)
        if len(keep) == 3:
            if pair is not None or decoder != dict(rows):
                raise AssertionError("the two missing choices should suffice")
        else:
            (r, a), (s, b) = pair
            if decoder is not None or a == b or any(r[i] != s[i] for i in keep):
                raise AssertionError("separating pair must agree on the retained record")
    print("PASS_COMPLETION_ADMISSIBILITY  E3 requires both root assignment and clock")


if __name__ == "__main__":
    main()
