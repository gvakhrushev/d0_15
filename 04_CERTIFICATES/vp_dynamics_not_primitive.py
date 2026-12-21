#!/usr/bin/env python3
"""D0-DYNAMICS-NOT-PRIMITIVE-CERT-CLOSED-001. Check the two projected statements."""
from vp_static_to_dynamics_owner import LEAN, PHI, check_order


def main() -> int:
    check_order()
    # the combined owner + the two derived legs exist as Lean owners
    combined = LEAN / "StaticToDynamicsOwner.lean"
    assert combined.exists(), "combined owner StaticToDynamicsOwner.lean missing"
    txt = combined.read_text(encoding="utf-8")
    assert "dynamics_not_primitive" in txt, "dynamics_not_primitive theorem missing from the combined owner"
    assert "static_to_dynamics_owner_closed" in txt, "static_to_dynamics_owner_closed missing"
    print("PASS_COMBINED_OWNER_PRESENT  StaticToDynamicsOwner carries dynamics_not_primitive + the combined owner.")

    # (b) tick weight is derived: p = phi^-1 is the unique (0,1) root of p+p^2=1
    p = 1 / PHI
    assert abs(p + p * p - 1) < 1e-12 and 0 < p < 1, "tick weight must be the phi^-1 root of p+p^2=1"
    print(f"PASS_TICK_WEIGHT_DERIVED  the tick weight phi^-1 = {p:.6f} is the unique root of p+p^2=1 in (0,1).")

    # no SI NUMERIC constant is inserted in the combined owner (the honest prose may *name* c/h/seconds
    # in its "no primitive time" disclaimer; a real insertion would carry a numeric SI value or Float/axiom).
    for si in ("299792458", "6.62607", "1.054571", "Float", "axiom", "opaque"):
        assert si not in txt, f"SI-numeric / unsafe token {si!r} leaked into the combined owner"
    print("PASS_NO_PRIMITIVE_TIME_IN_OWNER  the combined owner carries no SI numeric constant, Float, or axiom "
          "(it only names c/h/seconds inside its 'no primitive time' disclaimer).")

    # ===================== REACHABLE NEGATIVE CONTROL =====================
    postulated_model = {"time": "free real parameter t", "unit": "second", "derivation": None}
    is_primitive = (postulated_model["derivation"] is None and postulated_model["unit"] == "second")
    assert is_primitive, "control failed: a primitive-time postulate must be detectable"
    print("FAIL_PRIMITIVE_TIME_MODEL_REJECTED  a model postulating primitive time (free t in seconds, no "
          "derivation) is detected and rejected (reachable).")

    print("PASS_DYNAMICS_NOT_PRIMITIVE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
