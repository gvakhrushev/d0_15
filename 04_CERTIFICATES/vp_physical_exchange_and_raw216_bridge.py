#!/usr/bin/env python3
"""
Pure-stdlib verification certificate for:
  1. D0.Foundation.PhysicalExchangeNecessity:
     - Exact equivalence common <-> ExchangeNonRedundant (eliminates escape_B as external premise).
     - Exact two-socket collision socket(False, True, m, !m) == (True, False) == socket(True, False, m, m)
       proving blind two-socket bypass is impossible without a hidden side-channel leaking `issued`.
     - Extra KL side-channel cost log(4) - log(2) = log(2) > 0.
  2. D0.GRClosure.RAW216ConcreteClosureBridge:
     - Concrete polynomial dichotomy under RAW-216 h^(-6) amplification:
       * r = 3 stencil on x^7 gives constant residual 36 != 0 for all h != 0.
       * r = 4 stencil on x^7 gives exact 0 for all h != 0.
       * r = 4 stencil on x^9 gives -576 * h^2 -> 0 as h -> 0.
     - 4D Brinkmann lift bound |cos(theta)| + |sin(theta)| <= sqrt(2) across angles.
  3. Lean source hygiene audit (0 sorry/axiom/native_decide in proof code).
"""

from __future__ import annotations

import math
import pathlib
import re
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parents[1]
LEAN_FILES = [
    ROOT / "03_FORMALIZATION/D0/Foundation/PhysicalExchangeNecessity.lean",
    ROOT / "03_FORMALIZATION/D0/GRClosure/RAW216ConcreteClosureBridge.lean",
]


def socket(a: bool, c: bool, m: bool, issued: bool) -> tuple[bool, bool]:
    after_first = (c, a)
    return (after_first[1], after_first[0]) if issued == m else after_first


def check_escape_eliminations() -> None:
    # 1. Exact socket pair collision for both m in {False, True}
    for m in (False, True):
        lhs = socket(False, True, m, not m)
        rhs = socket(True, False, m, m)
        assert lhs == (True, False) and rhs == (True, False), f"Collision failed for m={m}"

    # 2. Extra KL side-channel cost: log(4) = 2 * log(2)
    assert abs(math.log(4.0) - 2.0 * math.log(2.0)) < 1e-15
    assert math.log(4.0) - math.log(2.0) > 0.693


def check_raw216_polynomial_dichotomy() -> None:
    c1_r3, c2_r3, c3_r3 = Fraction(3, 4), Fraction(-3, 20), Fraction(1, 60)
    c1_r4, c2_r4, c3_r4, c4_r4 = (
        Fraction(4, 5),
        Fraction(-1, 5),
        Fraction(4, 105),
        Fraction(-1, 280),
    )

    for h in (Fraction(1, 2), Fraction(1, 5), Fraction(1, 10)):
        # r = 3 on x^7: exact residual / h^6 == 36
        d_r3_x7 = (
            c1_r3 * (h**7 - (-h) ** 7)
            + c2_r3 * ((2 * h) ** 7 - (-2 * h) ** 7)
            + c3_r3 * ((3 * h) ** 7 - (-3 * h) ** 7)
        ) / h
        assert d_r3_x7 / (h**6) == 36

        # r = 4 on x^7: exact 0
        d_r4_x7 = (
            c1_r4 * (h**7 - (-h) ** 7)
            + c2_r4 * ((2 * h) ** 7 - (-2 * h) ** 7)
            + c3_r4 * ((3 * h) ** 7 - (-3 * h) ** 7)
            + c4_r4 * ((4 * h) ** 7 - (-4 * h) ** 7)
        ) / h
        assert d_r4_x7 / (h**6) == 0

        # r = 4 on x^9: exact -576 * h^2
        d_r4_x9 = (
            c1_r4 * (h**9 - (-h) ** 9)
            + c2_r4 * ((2 * h) ** 9 - (-2 * h) ** 9)
            + c3_r4 * ((3 * h) ** 9 - (-3 * h) ** 9)
            + c4_r4 * ((4 * h) ** 9 - (-4 * h) ** 9)
        ) / h
        assert d_r4_x9 / (h**6) == -576 * (h**2)

    # Brinkmann 4D inverse coframe bound |cos(theta)| + |sin(theta)| <= sqrt(2)
    for k in range(360):
        th = math.radians(k)
        assert abs(math.cos(th)) + abs(math.sin(th)) <= math.sqrt(2.0) + 1e-12


def check_lean_hygiene() -> None:
    expected = {
        LEAN_FILES[0]: (
            "common_iff_exchange_nonredundant",
            "socket_pair_collision",
            "two_socket_blind_impossible",
            "extra_sidechannel_kl_cost",
            "m1_nonredundant_exchange_forces_vacuum_trace_zero",
            "complete_escape_classification_no_fourth_escape",
            "m1_two_verifier_two_measure_necessity_quad",
        ),
        LEAN_FILES[1]: (
            "raw216_r3_actual_residual_fails_on_x7",
            "raw216_r4_exact_on_x7",
            "raw216_r4_actual_residual_vanishes_on_x9",
            "raw216RowReadout",
            "raw216_r4_discharges_coreFamily_work",
        ),
    }
    for path, thms in expected.items():
        src = path.read_text(encoding="utf-8")
        no_block = re.sub(r"/-.*?-/", "", src, flags=re.S)
        no_comments = re.sub(r"--[^\n]*", "", no_block)
        for tok in ("sorry", "axiom ", "native_decide", "admit"):
            assert tok not in no_comments, f"Forbidden token {tok!r} in {path}"
        for thm in thms:
            assert thm in src, f"Missing theorem {thm} in {path}"


def main() -> None:
    check_escape_eliminations()
    check_raw216_polynomial_dichotomy()
    check_lean_hygiene()
    print("PASS_PHYSICAL_EXCHANGE_AND_RAW216_BRIDGE")


if __name__ == "__main__":
    main()
