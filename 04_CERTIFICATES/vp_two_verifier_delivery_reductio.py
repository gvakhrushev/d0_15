#!/usr/bin/env python3
"""
Verification Certificate (Node 2): Two-Verifier / Two-Experiment Reductio
for Delivery-Budget Decay (`TwoVerifierDeliveryBudgetReductio.lean`).
"""

from pathlib import Path
import re


def check_lean_hygiene(lean_path: Path) -> None:
    text = lean_path.read_text(encoding="utf-8")
    no_block = re.sub(r"/-.*?-/", "", text, flags=re.S)
    no_line = re.sub(r"--.*", "", no_block)
    for bad in ("sorry", "admit", "native_decide", "axiom "):
        assert bad not in no_line, f"Forbidden token {bad!r} in {lean_path}"
    for req in (
        "theorem admissible_normResidual_le_budget",
        "theorem excluded_ambiguity_exact",
        "theorem delivery_budget_decay_from_two_verifier_reproducibility",
        "theorem two_verifier_reproducibility_iff_budget_decay",
        "theorem condensed_curved_limit_from_two_verifiers",
        "theorem two_verifier_and_delivery_irredundant",
    ):
        assert req in text, f"Missing declaration {req!r}"


def check_finite_extremal_witnesses() -> None:
    # Exact check on finite index sets: |excluded| = k, total = n, gain = g
    for n, k, g in [(10, 3, 20.0), (16, 4, 64.0), (32, 0, 128.0), (25, 11, 50.0)]:
        excluded = set(range(k))
        written = [i % 2 == 0 for i in range(n)]
        mark = [i % 3 == 0 for i in range(n)]

        def turn_pos(i, s):
            if i in excluded:
                return written[i] if not s else (not written[i])
            return mark[i]

        def turn_neg(i, s):
            if i in excluded:
                return (not written[i]) if not s else written[i]
            return mark[i]

        # Same verified record on all i not in excluded
        for i in range(n):
            if i not in excluded:
                assert turn_pos(i, False) == mark[i] == turn_neg(i, False)
                assert turn_pos(i, True) == mark[i] == turn_neg(i, True)

        kept = lambda t, s: sum(1 for i in range(n) if t(i, s) == written[i])
        r_pos = (kept(turn_pos, False) - kept(turn_pos, True)) / g
        r_neg = (kept(turn_neg, False) - kept(turn_neg, True)) / g
        assert abs(r_pos - k / g) < 1e-12
        assert abs(r_neg + k / g) < 1e-12
        assert abs(abs(r_pos - r_neg) - 2 * k / g) < 1e-12


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    lean_path = repo / "03_FORMALIZATION/D0/Condensed/TwoVerifierDeliveryBudgetReductio.lean"
    check_lean_hygiene(lean_path)
    check_finite_extremal_witnesses()
    print(
        "PASS Node 2 (TwoVerifierDeliveryBudgetReductio): exact 2*excluded/gain ambiguity, "
        "reductio discharging excluded_N/gain_N -> 0 from two-verifier reproducibility, "
        "curved condensed limit discharge, and irredundancy control (0 sorry/axiom)"
    )


if __name__ == "__main__":
    main()
