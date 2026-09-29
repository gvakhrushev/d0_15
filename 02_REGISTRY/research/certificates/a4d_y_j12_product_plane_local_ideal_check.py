#!/usr/bin/env python3
"""Exact local J12 product-plane Euler ideal check for PR #310.

This certificate uses the owned literal Euler implementation.  It treats the
four solder values at a site and its three backward spatial neighbours as
independent real symbols.  The phase-0 temporal link is

    C_Y(1) C_B(-d) C_J12(rho),

with identity spatial links and the period-four phase convention from the Y
owners.  The main identity is a linear combination of the three boost rows.
It proves the local squared-profile Laplace equation except at the single
real parameter point d=0, rho=4.  That exceptional local role-0 component is
then checked against selected spatial connection rows on the homogeneous
phase-link slice.  This is finite exact evidence, not a global classification
for arbitrary sitewise link parameters or a PR terminal.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
import sys

import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import a4d_y_slow_exact_plane_check as owner

OUT = HERE / "a4d_y_j12_product_plane_local_ideal_results.json"

Y = owner.GEN[3] - owner.GEN[4] + owner.GEN[5]
B = owner.GEN[0] + owner.GEN[1] + owner.GEN[2]
J12 = owner.GEN[3]
P_PERP = -Y**2 / 3


def check(name: str, ok: bool) -> None:
    if not ok:
        raise AssertionError(name)
    print("PASS_" + name, flush=True)


def run(write: bool = False) -> dict:
    d, rho = sp.symbols("d rho", real=True)
    f0, f1, f2, f3 = sp.symbols("f0 f1 f2 f3", real=True)
    solder_values = {
        (0, 0, 0): f0,
        (-1, 0, 0): f1,
        (0, -1, 0): f2,
        (0, 0, -1): f3,
    }

    @lru_cache(None)
    def solder(site: tuple[int, ...]) -> sp.Matrix:
        f = solder_values.get(tuple(site[1:]), sp.Symbol("f_" + "_".join(map(str, site[1:]))))
        return owner.I4 + (f - 1) * P_PERP

    @lru_cache(None)
    def link(site: tuple[int, ...], role: int) -> sp.Matrix:
        if role != 0:
            return owner.I4
        phase = sum(site) % 4
        if phase == 0:
            return (owner.cayley_simple(Y, 3, sp.Integer(1))
                    * owner.cayley_simple(B, -3, -d)
                    * owner.cayley_simple(J12, 1, rho))
        if phase == 2:
            tau = sp.Symbol("tau", real=True)
            return owner.cayley_simple(Y, 3, sp.Integer(-1)) * owner.cayley_simple(J12, 1, tau)
        return owner.I4

    site = (0, 0, 0, 0)
    boost_rows = [owner.edge_euler(solder, link, site, 0, owner.GEN[j]) for j in range(3)]
    spin_rows = [owner.edge_euler(solder, link, site, 0, owner.GEN[j]) for j in (3, 4, 5)]
    lap = 3 * f0**2 - f1**2 - f2**2 - f3**2

    # Clearing the boost-row Cayley denominators gives a polynomial identity.
    den = 3 * d**4 * (rho + 3)**2 + 4 * (rho - 4)**2
    n0 = (9*d**4*rho**2 + 9*d**4*rho - 54*d**4 - 42*d**2*rho**2
          - 84*d**2*rho - 16*rho**2 + 96*rho - 128)
    n1 = (9*d**4*rho**2 + 45*d**4*rho + 54*d**4 + 42*d**2*rho**2
          - 84*d**2*rho - 16*rho**2 + 32*rho + 128)
    n2 = (9*d**4*rho**2 + 36*d**4*rho + 27*d**4 + 12*rho**2 - 64*rho + 64)
    alpha = [
        (3*d**2 - 4) * n0 / (2 * (3*d**2 + 4)),
        -(3*d**2 - 4) * n1 / (2 * (3*d**2 + 4)),
        -(3*d**2 - 4) * n2 / (3*d**2 + 4),
    ]
    identity = sp.factor(sum(alpha[j] * boost_rows[j] for j in range(3)) - den * lap)
    check("BOOST_COMBINATION_EQUALS_D_TIMES_LAPLACIAN", identity == 0)
    check("DENOMINATOR_IS_EXACT_SUM_OF_SQUARES",
          sp.expand(den - (3*d**4*(rho + 3)**2 + 4*(rho - 4)**2)) == 0)
    check("ONLY_REAL_EXCEPTION_IS_D_ZERO_RHO_FOUR",
          den.subs({d: 0, rho: 4}) == 0 and
          sp.factor(den.subs(d, 0)) == 4*(rho - 4)**2 and
          sp.factor(den.subs(rho, 4)) == 147*d**4)
    check("SPIN_ROLE0_ROWS_VANISH_AT_D_ZERO",
          all(sp.factor(v.subs(d, 0)) == 0 for v in spin_rows))

    # At the exceptional point the boost rows have a real nonconstant local
    # component.  Keep it as evidence; do not mistake it for a full solution.
    exceptional = {d: 0, rho: 4}
    exceptional_rows = [sp.factor(v.subs(exceptional)) for v in boost_rows]
    obstruction = 21*f0**2 - 7*f1**2 + 10*f1 - 7*f2**2 - 2*f2 - 7*f3**2 - 8*f3
    check("EXCEPTIONAL_BOOST_ROWS_REDUCE_TO_ONE_EQUATION",
          [sp.factor(v - c*obstruction) for v, c in zip(
              exceptional_rows, (-sp.Rational(1, 105), sp.Rational(1, 35), sp.Rational(1, 21)))]
          == [0, 0, 0])
    witness = {f0: 1, f1: sp.Rational(3, 7), f2: 1, f3: 1}
    check("POSITIVE_NONCONSTANT_ROLE0_WITNESS",
          obstruction.subs(witness) == 0 and lap.subs(witness) == sp.Rational(40, 49)
          and all(v.subs(exceptional).subs(witness) == 0 for v in boost_rows + spin_rows))

    # Full spatial-edge control on the homogeneous phase-link slice at the
    # exceptional point.  tau is an independent phase-2 J12 parameter.
    e_role1_j12 = owner.edge_euler(solder, link, site, 1, J12)
    e_role1_j23 = owner.edge_euler(solder, link, site, 1, owner.GEN[5])
    e_role2_j13 = owner.edge_euler(solder, link, site, 2, owner.GEN[4])
    spatial_rows = [sp.factor(v.subs(exceptional)) for v in
                    (e_role1_j12, e_role1_j23, e_role2_j13)]
    expected_spatial = [
        (3*f0 - 2*f2 - f3)/3,
        (f2 - f3)/3,
        (f1 - f3)/3,
    ]
    check("EXCEPTIONAL_SPATIAL_ROWS_MATCH_EXACT_FORMULAS",
          all(sp.factor(a - b) == 0 for a, b in zip(spatial_rows, expected_spatial)))
    check("EXCEPTIONAL_FULL_LOCAL_CONNECTION_BLOCK_FORCES_EQUAL_NEIGHBOURS",
          sp.solve(expected_spatial, [f0, f1, f2], dict=True) == [{f0: f3, f1: f3, f2: f3}])
    check("EXCEPTIONAL_ROLE0_WITNESS_FAILS_FULL_CONNECTION_BLOCK",
          spatial_rows[2].subs(witness) == -sp.Rational(4, 21))

    result = {
        "schema": "a4d-y-j12-product-plane-local-ideal-v1",
        "owner": "a4d_y_slow_exact_plane_check.py::edge_euler",
        "ansatz": "phase-0 K0=CY(1) CB(-d) CJ12(rho); spatial links identity; f is time-independent",
        "variables": ["f0=f(x)", "f1=f(x-e1)", "f2=f(x-e2)", "f3=f(x-e3)"],
        "role0_boost_combination": "sum_i alpha_i*E_Ki = D*(3*f0^2-f1^2-f2^2-f3^2)",
        "D": "3*d^4*(rho+3)^2 + 4*(rho-4)^2",
        "chart": "real d,rho; 3*d^2 != 4; rho^2+4 > 0",
        "generic_consequence": "the role-0 boost Euler block forces the squared-profile Laplacian to vanish except at (d,rho)=(0,4); in particular for every allowed d!=0, all real rho are covered",
        "rho_4_over_3": "not exceptional; D(0,4/3)=256/9",
        "exceptional_role0_real_component": {
            "equation": "21*f0^2-7*f1^2+10*f1-7*f2^2-2*f2-7*f3^2-8*f3=0",
            "positive_witness": ["1", "3/7", "1", "1"],
            "laplacian_at_witness": "40/49",
        },
        "exceptional_full_local_control": {
            "phase2_link": "CY(-1) CJ12(tau), arbitrary real tau, homogeneous over spatial sites",
            "spatial_rows": ["E_(role1,J12)=(3*f0-2*f2-f3)/3",
                             "E_(role1,J23)=(f2-f3)/3",
                             "E_(role2,J13)=(f1-f3)/3"],
            "consequence": "these full-connection rows force f0=f1=f2=f3 on this homogeneous phase-link slice",
            "limitation": "not checked for arbitrary sitewise phase-0 link parameters; the nonconstant role-0 witness is not a joint stationary branch",
        },
        "scope": "exact finite local Euler ideal; no global PR terminal, metric closure, or refinement-uniform theorem",
    }
    if write:
        OUT.write_text(json.dumps(result, indent=2) + "\n")
        print("WROTE", OUT, flush=True)
    else:
        check("RESULTS_MATCH_PINNED_JSON", result == json.loads(OUT.read_text()))
    print("TERMINAL A4D-Y-J12-PRODUCT-PLANE-LOCAL-IDEAL", flush=True)
    return result


if __name__ == "__main__":
    run("--write" in sys.argv[1:])
