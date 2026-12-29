"""Д9. Калибровка, знаки и отказ исходного вычислителя на границе шкалы."""

import sys
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import isqrt
from pathlib import Path

import sympy as sp

sources = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(sources / "d0_gr_2026-11-18" / "followups" / "2026-12-18"))
import check_gr_execution as old  # noqa: E402

axes = range(4)
unit = sp.eye(4)
eta = sp.diag(1, -1, -1, -1)
walsh = sp.Matrix([[1, 1, 1, 1], [1, -1, 1, -1], [1, 1, -1, -1], [1, -1, -1, 1]]) / 2
assert walsh.det() == 1 and walsh * walsh.T == unit
markers = old.late_marker_table()
generators = [sp.Matrix(a.astype(int).tolist()) for a in old.scene.old.bases]


def frame(name, t):
    if name == "constant":
        return unit
    if name == "compression":
        return sp.diag((3 * t - 1) ** 2, 1, 1, 1)
    if name == "conformal":
        return (1 + t) * walsh / 64
    if name == "singular":
        a = 3 * t - 1
        return walsh * sp.Matrix([[a, 0, 0, 0], [1, a, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]) * walsh
    raise ValueError(name)


def input_field(name, n, small=False):
    m = n**6
    centre = (n - 1) // 3 if name in ("compression", "singular") else 0

    @lru_cache(None)
    def read_at(offset):
        t = sp.Rational(2 * centre + offset, 2 * n)
        e = frame(name, t)
        assert all(x.is_integer for x in m * e)
        assert e.det() > 0
        values = [0] * 74
        values[:16] = [int(x) for x in m * e]
        values[64] = values[65] = 2 if small else m
        return tuple(values)

    return lambda x: read_at(x[0])


def actual(name, n, expected=None, small=False):
    m = n**6
    threshold = n**12 * isqrt(n)
    try:
        rows = old.issued_differences(
            n, input_field(name, n, small), markers, widths=(m, threshold)
        )
    except AssertionError as error:
        if expected is None or str(error) != expected:
            raise
        print(f"n={n} {name}: original guard = {error}")
        return
    assert expected is None
    assert len(rows) == 74 and all(pair == [0, 0] for pair in rows)
    print(f"n={n} {name}, t={2 if small else m}/M: 148 original integer differences = 0")


def plateau(name, n):
    """Enclose all 148 independent perturbations on all possibly affected plaquettes.

    Each word has at most one changed edge. With y=0 all shifts disappear.
    With a y-probe the unchanged affine frame gives the exact circulation.
    Only the base time can affect the frame in these two records.
    """
    t0 = sp.Rational((n - 1) // 3, n) if name == "singular" else sp.Rational(0)
    h = sp.Rational(1, n)
    step = h**6
    derivative = frame(name, 1) - frame(name, 0)
    reserve = sp.oo
    controls = 0

    def compare(test, signs):
        nonlocal controls, reserve
        bound = min(x * s for x, s in zip(test, signs))
        assert bound > 8
        reserve = min(reserve, bound)
        controls += 1

    spins = []
    for gen, side in product(generators, [-1, 1]):
        k = step * side * gen / 2
        rot = (unit - k).inv() * (unit + k)
        assert rot.T * eta * rot == eta
        spins.append(rot)
    for t in (t0 - h, t0, t0 + h):
        e = frame(name, t)
        v = eta * e.inv().T
        signs = v.applyfunc(sp.sign)
        compare(v, signs)
        for rot in spins:
            compare(rot * v, signs)
        # Even when the K-probe is on an incoming or transversed edge,
        # the two signs of the Cayley matrix covered above suffice.
        if t == t0:
            for i, j, s in product(axes, axes, [-1, 1]):
                changed = e + s * step * unit[:, i] * unit[j, :]
                assert changed.det() > 0
                compare(eta * changed.inv().T, signs)
            for r, p in permutations(axes, 2):
                area = h * h * (int(r == 0) * derivative[:, p] - int(p == 0) * derivative[:, r])
                for i, s in product(axes, [-1, 1]):
                    compare((eta + area * unit[i, :] * s * step) * e.inv().T, signs)

        # Every component now hits the same extreme threshold at this
        # base for all words, regardless of the K, e, y or ruler sign.
        for r, p in permutations(axes, 2):
            for i in (r, p):
                signed = sp.zeros(4, 1)
                for s, u in product([-1, 1], repeat=2):
                    j, sign = markers[(r, s), (p, u), i]
                    signed += sign * signs[:, j]
                assert signed == sp.zeros(4, 1)
    print(
        f"n={n} {name}: {controls} exact output matrices, min |v|>{int(reserve) - 1}, "
        "all saturated signs cancel"
    )


def secants():
    cases = 0
    for m in (64**6, 256**6):
        delta = Q(1, m)
        for a, b, c, k in product((0, 7), (-11, 1), (-5, 0, 13), (2, 3, 8, m // 2, m)):
            t = Q(k, m)

            def price(x):
                return a + b * x + c / x

            p = (price(t + delta) - price(t)) / delta
            q = (price(t) - price(t - delta)) / delta
            assert ((t + delta) * p + (t - delta) * q) / 2 == b * t - c / t
            cases += 1
    print(f"{cases} exact pairs of secants including t=2/M")


def main():
    secants()
    for n in (64, 256):
        actual("constant", n, small=True)
        for name in ("compression", "singular", "conformal"):
            actual(name, n, "threshold reserve")
            if name != "compression":
                plateau(name, n)
    wide = 4**42
    assert (wide**12 * isqrt(wide)).bit_length() > 1024
    actual("constant", wide, small=True)
    actual("compression", wide, "inlet bound")


if __name__ == "__main__":
    main()
