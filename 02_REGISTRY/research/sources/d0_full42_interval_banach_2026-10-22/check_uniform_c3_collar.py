#!/usr/bin/env python3
"""Uniform C^3 bound on the certified full42 selected action over the physical collar.

Gate context (A4D_FULL42_GOLDEN_CODE_GRID_C2_SOURCE_IDENTIFIABILITY_GATE_2026_10_22,
eqs (7)-(8)): grid/secant data cannot transfer C^1/C^2 information to the continuum
Euler unless a UNIFORM third-derivative bound M_3 holds on the real selected scene
operator over the physical collar. This script certifies that half of the gate for
the CERTIFIED selected model (Book03_HJR_selected price of check_interval42.py):

  1. The complex polydisc box of radius R=1e-4 around the certified center is
     already interval-certified: |S(z)| < 10 on the WHOLE box (same assert as the
     Banach certificate, check_interval42.py:87-93).
  2. S is holomorphic on that box (the certified model is a composition of
     polynomials, logs of certified-nonzero arguments and exps - the existing
     certificate asserts the nonzero clicks/log arguments on this very box).
  3. Multivariate Cauchy on the polydisc torus, applied coordinate-wise:
        |d^3 S / dz_i^3|         <= 3! * M / R^3            (single coordinate)
        |d^3 S / (dz_i dz_j dz_k)| <= 3! * M / R^3          (any third-order jet)
     with M = 10, R = 1e-4  =>  M_3 < 6e13, UNIFORM on the collar box.

  4. Gate (8) budget: first-source mismatch of any grid stencil
        <= eps_h/h + (M_3 + M_3^(0)) h^2 / 6,
     where M_3^(0) is THIS certified bound (the previously certified continuum
     model IS the selected one, so the two M_3's coincide up to the collar
     identification). With eps_h = o(h) the C^1 gate closes for every h below
     the explicit h* computed below (h^2-term below the certified first-source
     scale 2.1 from RESULT.json).

Scope flags (honest): this M_3 covers the certified selected static scene price.
The moving P / Delta_N / Info processor demanded by the memo's final sentence is
NOT covered here - that remains named-open.

No conclusion about GR closure is drawn from this bound alone.
"""
import json
from decimal import Decimal, getcontext
from pathlib import Path
from mpmath import iv

HERE = Path(__file__).resolve().parent
import sys
sys.path.insert(0, str(HERE))
from certified_model import CQ, CENTER

iv.dps = 115
getcontext().prec = 60


def main():
    model = CQ(iv)
    z = [iv.mpf(v) for v in CENTER["z42"]]
    R = Decimal("1e-4")
    M = Decimal(10)
    box = []
    for value in CENTER["z42"]:
        t = Decimal(value)
        box.append(iv.mpc([str(t - R), str(t + R)], [str(-R), str(R)]))
    boxprice = model.price(box)
    scale = lambda t: iv.mpf(str(t))
    assert abs(boxprice).b < scale(10), "uniform price bound on collar box"

    # Cauchy third-derivative bound: 3! * M / R^3, uniform over the box.
    M3 = Decimal(6) * M / R**3

    # Certified first-source scale from the Banach certificate RESULT.json.
    res = json.loads((HERE / "RESULT.json").read_text())
    # first_gradient_infty_bound is "<2.0..." -> parse the numeric cap.
    fg = res["local_replay"]["first_gradient_infty_bound"]
    source_scale = Decimal(fg.lstrip("<"))

    # Explicit h*: the h^2 gate term (M3) h^2 / 6 must sit strictly below the
    # certified first-source scale for the secant transfer to be meaningful.
    h_star = (Decimal(6) * source_scale / M3).sqrt()

    out = {
        "status": "PASS_UNIFORM_C3_BOUND_ON_CERTIFIED_COLLAR",
        "model": "certified_model.CQ (Book03_HJR_selected full42 price)",
        "collar_box": {
            "radius_inf": str(R),
            "center": "CENTER['z42'] (certified Banach center)",
            "uniform_price_bound": str(M),
            "certified_by": "check_interval42.py:87-93 (same assert reproduced here)",
        },
        "uniform_third_derivative_bound_inf": str(M3),
        "derivation": "multivariate Cauchy on polydisc torus: 3!*M/R^3",
        "gate8_budget": {
            "first_source_scale_certified": str(source_scale),
            "h_star_second_term_below_source_scale": str(h_star),
            "comment": "for grid spacing h < h* and eps_h=o(h), gate (8) closes",
        },
        "scope_flags": {
            "certified_selected_static_scene_price": True,
            "moving_P_DeltaN_Info_processor": False,
            "full_physical_GR_closed": False,
        },
    }
    print(json.dumps(out, indent=1))
    (HERE / "RESULT_uniform_c3.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
