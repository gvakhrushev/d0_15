#!/usr/bin/env python3
"""Replay finite examples and source checks.

Research draft. Run each script in its own process with warnings promoted to errors. Lean proofs
require the separate compiler run. No scientific status changes follow from the
exit codes.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("The draft checks require assertions. Run without -O.")

import os
import subprocess
import sys
import time
from pathlib import Path

CERT_DIR = Path(__file__).resolve().parent

CORE_TRACK_CERTIFICATES: list[tuple[str, str]] = [
    ("Phase 5", "vp_core_gr_family_transport.py"),
    ("Track 1", "vp_track1_m1_base_fiber_refinement.py"),
    ("Track 2", "vp_track2_gr_ym_global_closure.py"),
    ("Track 3", "vp_track3_endogenous_action_unification.py"),
    ("Track 4", "vp_track4_root_frontier_q8_resolution.py"),
    ("Track 5", "vp_track5_nonlinear_curved_mesh_lift.py"),
    ("Track 6", "vp_track6_raw216_superconvergent_lift.py"),
    ("Track 7A", "vp_track7a_4d_raw216_coframe_lift.py"),
    ("Track 7B", "vp_track7b_r5_clifford_fock_dichotomy.py"),
    ("Stage 2", "vp_assumptions_stratification_audit.py"),
    ("Track 10", "vp_track10_r5_selection_boundary.py"),
    ("Track 11", "vp_track11_light_condensed_audit.py"),
    ("Track 12", "vp_track12_curved_4d_realization.py"),
    ("Track 13", "vp_track13_compact_infsup_and_condensed.py"),
    ("Track 14", "vp_track14_core_advancement.py"),
    ("Track 15", "vp_track15_core_closure.py"),
    ("Track 16", "vp_track16_class_a_bridges.py"),
    ("Track 17", "vp_lean_depth_audit.py"),
    ("Track 18", "vp_track18_noncomm_propinquity_heattrace.py"),
    ("Track 19", "vp_track19_connes_latremoliere.py"),
    ("Track 20", "vp_track20_curved_bianchi_seeley_dewitt.py"),
    ("Track 21", "vp_track21_typed_bridges_grfinish_wiring.py"),
    ("Track 22", "vp_track22_inhomogeneous_gr_spectral_action.py"),
    ("Track 23", "vp_track23_einstein_maxwell_spectral_a4.py"),
    ("Track 24", "vp_track24_friedmann_gilkey_ym.py"),
    ("Track 25", "vp_track25_kottler_sm_rg.py"),
    ("Track 26", "vp_track26_rnds_higgs_rg.py"),
    ("Track 27", "vp_track27_rn_thermo_qcd_rg.py"),
    ("Track 28", "vp_track28_condensed_liquid_propinquity.py"),
    ("Track 29", "vp_track29_condensed_to_gr.py"),
    ("Track 30", "vp_track30_condensed_variational_gr_wave.py"),
    ("Track 31", "vp_track31_condensed_adm_raychaudhuri.py"),
    ("Track 32", "vp_track32_condensed_positive_energy_kerr_newman.py"),
    ("Track 33", "vp_track33_two_verifier_condensed_gr_finish.py"),
    ("Track 34", "vp_track34_two_verifier_contradiction_seams.py"),
    ("Track 35", "vp_track35_resource_closure_and_42_realization.py"),
    ("Track 36", "vp_track36_missing_energy_and_master_bridge.py"),
    ("Track 37", "vp_track37_causal_interval_and_geodesic_closure.py"),
    ("Track 38", "vp_track38_genuine_latremoliere_propinquity.py"),
    ("Track 39", "vp_track39_noncommutative_dirac_propinquity.py"),
    ("Track 40", "vp_track40_continuum_spin_dirac_spectral_limit.py"),
    ("GR Lib", "vp_refactored_gr_geometry_ode.py"),
    ("Bridge", "vp_m1_condensed_gr_bridge.py"),
    ("Node 1", "vp_curved_coframe_propinquity.py"),
    ("Node 2", "vp_two_verifier_delivery_reductio.py"),
    ("Node 3", "vp_einstein_spectral_closure_and_scalars.py"),
    ("Wave 1", "vp_wave1_foundation_execution_and_74_bridge.py"),
    ("Wave 2", "vp_wave2_curved_spin_dirac_lichnerowicz.py"),
    ("Wave 3", "vp_wave3_prospective_dynamics_and_sm_ward.py"),
    ("Step 2", "vp_step2_operational_work_from_m1.py"),
    ("Step 3", "vp_step3_newton_g_anomaly_audit.py"),
    ("Forced", "vp_forced_exchange_and_unified_price.py"),
    ("RAW216", "vp_physical_exchange_and_raw216_bridge.py"),
    ("Audit74", "vp_coupled74_transducer_and_assembly_audit.py"),
    ("Wave 6", "vp_wave6_multirow74_spindirac_s3_albert27.py"),
    ("LitBridge", "vp_external_literature_bridges.py"),
    ("CutEdge26", "vp_cutting_edge_2026_bridges.py"),
    ("HardTgt", "vp_hard_targets_dixmier_symplectic_inductive.py"),
    ("ADM_TCD", "vp_adm_propagation_and_tcd_stability.py"),
    ("Cl10S3", "vp_clifford10_electroweak_s3.py"),
    ("Deg6Prb", "vp_double_null_degree6_probe.py"),
    ("NewtG1L", "vp_newton_g_radiative_bounds.py"),
    ("YukPhas", "vp_s3_yukawa_nogo_and_phason_logdet.py"),
    ("Rev26", "vp_unimodular_cartan_measured_order_bridges.py"),
    ("WitJac", "vp_witten_positive_mass_and_jacobi_congruence.py"),
    ("CplTrk", "vp_coupled_einstein_and_trek_metric.py"),
    ("NCMat", "vp_noncommutative_matrix_propinquity.py"),
    ("NCCont", "vp_noncommutative_continuum_convergence.py"),
    ("GaussFlux", "vp_discrete_gauss_flux_refutation.py"),
    ("NCTgt", "vp_noncommutative_continuum_target.py"),
    ("CurvNC", "vp_curved_dirac_continuum_propinquity.py"),
    ("Deg6Wrd", "vp_double_null_degree6_ward_closure.py"),
    ("Cl10Yuk", "vp_clifford10_s3_yukawa_bridge.py"),
    ("ADMWard", "vp_nonlinear_adm_ward_bridge.py"),
    ("S3Jarl", "vp_s3_jarlskog_cp_and_rank_one.py"),
    ("LorKrn", "vp_lorentzian_twisted_krein_triple.py"),
    ("ACKrnHg", "vp_almost_commutative_krein_higgs.py"),
    ("LiqHaar", "vp_liquid_haar_continuum_limit.py"),
    ("FibDix", "vp_integer_fibonacci_dixmier_bridge.py"),
    ("KrnYM", "vp_krein_yang_mills_curvature.py"),
    ("LiqH4D", "vp_liquid_haar_continuum_limit_4d.py"),
    ("KrnEYMH", "vp_krein_eymh_unified_action.py"),
    ("CrvLiq4D", "vp_curved_liquid_riemann_haar_4d.py"),
    ("HdgHyp", "vp_hodge_hypercharge_graph_bridge.py"),
    ("ZnFork", "vp_zone_tower_reading_fork_bridge.py"),
    ("KrnEYMHVar", "vp_krein_eymh_euler_lagrange.py"),
    ("CndEYMH4D", "vp_condensed_curved_eymh_limit_4d.py"),
]


def main() -> int:
    results: list[tuple[str, str, bool, float, str]] = []
    total_start = time.perf_counter()

    for label, filename in CORE_TRACK_CERTIFICATES:
        script_path = CERT_DIR / filename
        if not script_path.is_file():
            results.append((label, filename, False, 0.0, "MISSING FILE"))
            continue

        t0 = time.perf_counter()
        proc = subprocess.run(
            [sys.executable, "-B", "-W", "error", str(script_path)],
            cwd=str(CERT_DIR.parent),
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
        elapsed = time.perf_counter() - t0
        ok = proc.returncode == 0
        detail = "" if ok else (proc.stderr.strip() or proc.stdout.strip() or f"exit={proc.returncode}")
        results.append((label, filename, ok, elapsed, detail))

    total_elapsed = time.perf_counter() - total_start
    passed = sum(1 for _, _, ok, _, _ in results if ok)
    total = len(results)

    print(f"D0 draft replay ({passed}/{total} PASS, {total_elapsed:.2f}s)")
    print("-" * 76)
    for label, filename, ok, elapsed, detail in results:
        status = "PASS" if ok else "FAIL"
        print(f"{label:<9} | {status:<4} | {elapsed:6.2f}s | {filename}")
        if detail:
            for line in detail.splitlines()[-12:]:
                print(f"          |      |         |   {line}")
    print("-" * 76)

    if passed != total:
        print(f"FAILED: {total - passed} certificate(s) did not pass.", file=sys.stderr)
        return 1

    print("All finite and source checks passed. Lean and scientific review are separate.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
