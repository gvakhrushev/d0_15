"""Check a previously reviewed, non-promoting delivery against the actual Git delta."""
from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path

import gr_firewall as guard

GUIDE = "02_REGISTRY/gr_assembly/README.md"
PACKAGE = guard.RESEARCH + "sources/d0_theory_closure_2026-12-25/"
MAPS = {guard.RESEARCH + name for name in ("README.md", "D0_RESEARCH_MAP_RU.md")}
NOTICE = "> **Исследовательский черновик.** Научной приёмки нет. `GR_closed=false`."
FIELD = re.compile(r"(?im)^Draft-Material:[ \t]*(.*?)[ \t]*\r?$")
KEY = re.compile(r"[a-z][a-z0-9-]{0,39}")


def declaration(body):
    fields = FIELD.findall(body or "")
    if not fields:
        return None
    if len(fields) != 1 or not KEY.fullmatch(fields[0]):
        raise ValueError("Use one Draft-Material field with a single batch name")
    return fields[0]


def receipt(root, base, ref):
    """Bind paths, old and new object IDs and modes. Include deletions and type changes."""
    raw = guard.git_bytes(root, "diff", "--raw", "-z", "--no-abbrev", "--no-renames",
                          "--no-ext-diff", "--ignore-submodules=none", base, ref, "--")
    fields = raw.split(b"\0")
    paths = {}
    for meta, path in zip(fields[::2], fields[1::2]):
        old, new, _, _, status = meta.decode("ascii").split()
        paths[path.decode("utf-8")] = old[1:], new, status
    return hashlib.sha256(raw).hexdigest(), paths


CORE_DIR = "03_FORMALIZATION/D0/GRClosure/"
CORE_NOTICE = CORE_DIR + "README.md"
CORE_REPORT = "02_REGISTRY/LEAN_DEPTH_CLASSIFICATION.md"
SUPPORT = "02_REGISTRY/formal_support.csv"
IMPORTS = "03_FORMALIZATION/D0/All.lean"


def check_core_paths(paths):
    """Only regular additions plus two restricted projections of the same module set."""
    addition = ("000000", "100644", "A")
    edit = ("100644", "100644", "M")
    modules = {p for p in paths if re.fullmatch(CORE_DIR + r"[A-Z][A-Za-z0-9]*\.lean", p)}
    scripts = {p for p in paths if re.fullmatch(r"04_CERTIFICATES/vp_[a-z0-9_]+\.py", p)}
    expected = {p: addition for p in modules | scripts | {CORE_NOTICE, CORE_REPORT}}
    expected.update({SUPPORT: edit, IMPORTS: edit})
    if (paths != expected or len(modules) != 15 or len(scripts) != 18
            or "04_CERTIFICATES/vp_lean_depth_audit.py" not in scripts):
        raise ValueError("Outside the reviewed Core Paper support files")
    return CORE_NOTICE


TRACK_RUNNER = "04_CERTIFICATES/vp_run_all_core_tracks.py"
# Each batch pins the preceding runner entry as well as the permitted new entries.
TRACK_BATCHES = {
    "core-grid-heat": ((17, "vp_lean_depth_audit.py"), {
        18: ("vp_track18_noncomm_propinquity_heattrace.py",
             ("D0.Condensed.FiberSpectralPropinquity", "D0.GRClosure.HeatTraceWeylAsymptotics")),
        19: ("vp_track19_connes_latremoliere.py",
             ("D0.Condensed.LatremoliereBridgePropinquity", "D0.GRClosure.ConnesSpectralTripleTorus")),
    }),
    "core-flrw-series": ((19, "vp_track19_connes_latremoliere.py"), {
        20: ("vp_track20_curved_bianchi_seeley_dewitt.py",
             ("D0.GRClosure.CurvedLorentzianBianchi", "D0.GRClosure.SeeleyDeWittCurvature")),
    }),
    "core-typed-readings": ((20, "vp_track20_curved_bianchi_seeley_dewitt.py"), {
        21: ("vp_track21_typed_bridges_grfinish_wiring.py",
             ("D0.GRClosure.TypedBridgeInterfaces", "D0.GRClosure.GRFinishWiring")),
    }),
    "core-radial-action": ((21, "vp_track21_typed_bridges_grfinish_wiring.py"), {
        22: ("vp_track22_inhomogeneous_gr_spectral_action.py",
             ("D0.GRClosure.InhomogeneousLorentzianBianchi", "D0.GRClosure.CurvedSpectralAction")),
    }),
    "core-charged-series": ((22, "vp_track22_inhomogeneous_gr_spectral_action.py"), {
        23: ("vp_track23_einstein_maxwell_spectral_a4.py",
             ("D0.GRClosure.EinsteinMaxwellCoupling", "D0.GRClosure.CurvedSpectralActionA4")),
    }),
    "core-friedmann-scaling": ((23, "vp_track23_einstein_maxwell_spectral_a4.py"), {
        24: ("vp_track24_friedmann_gilkey_ym.py",
             ("D0.GRClosure.EinsteinFriedmannCosmology", "D0.GRClosure.SpectralActionGaugeCurvature")),
    }),
    "core-kottler-flow": ((24, "vp_track24_friedmann_gilkey_ym.py"), {
        25: ("vp_track25_kottler_sm_rg.py",
             ("D0.GRClosure.DeSitterBlackHoleHorizons", "D0.GRClosure.SpectralActionRenormFlow")),
    }),
    "core-rnds-quartic": ((25, "vp_track25_kottler_sm_rg.py"), {
        26: ("vp_track26_rnds_higgs_rg.py",
             ("D0.GRClosure.ReissnerNordstromDeSitterHorizons", "D0.GRClosure.HiggsQuarticStabilityRG")),
    }),
    "core-charge-rates": ((26, "vp_track26_rnds_higgs_rg.py"), {
        27: ("vp_track27_rn_thermo_qcd_rg.py",
             ("D0.GRClosure.RNdSThermodynamicsExtremal", "D0.GRClosure.TwoLoopSMBetaInvariants")),
    }),
    "core-condensed-metrics": ((27, "vp_track27_rn_thermo_qcd_rg.py"), {
        28: ("vp_track28_condensed_liquid_propinquity.py",
             ("D0.Condensed.CondensedLiquidCompleteness", "D0.Condensed.CondensedQuantumPropinquity")),
    }),
    "core-descent-and-metrics": ((28, "vp_track28_condensed_liquid_propinquity.py"), {
        29: ("vp_track29_condensed_to_gr.py",
             ("D0.Condensed.CondensedEinsteinBianchi", "D0.Condensed.CondensedLorentzianDescent")),
    }),
    "core-variation-focusing-and-mass": ((29, "vp_track29_condensed_to_gr.py"), {
        30: ("vp_track30_condensed_variational_gr_wave.py",
             ("D0.Condensed.CondensedLorentzianCausalWave", "D0.Condensed.CondensedSpectralActionGravity")),
        31: ("vp_track31_condensed_adm_raychaudhuri.py",
             ("D0.Condensed.CondensedADMHamiltonianGR", "D0.Condensed.CondensedGeodesicRaychaudhuri")),
        32: ("vp_track32_condensed_positive_energy_kerr_newman.py",
             ("D0.Condensed.CondensedKerrNewmanBH", "D0.Condensed.CondensedPositiveEnergyADM")),
    }),
    "core-agreement-and-row-error": ((32, "vp_track32_condensed_positive_energy_kerr_newman.py"), {
        33: ("vp_track33_two_verifier_condensed_gr_finish.py",
             ("D0.Condensed.TwoVerifierReproducibilityDescent", "D0.Condensed.CondensedGRFinishRealization")),
    }),
    "core-comparison-boundaries": ((33, "vp_track33_two_verifier_condensed_gr_finish.py"), {
        34: ("vp_track34_two_verifier_contradiction_seams.py",
             ("D0.Condensed.TwoVerifierContradictionSeams",)),
    }),
    "core-local-evidence": ((34, "vp_track34_two_verifier_contradiction_seams.py"), {
        35: ("vp_track35_resource_closure_and_42_realization.py",
             ("D0.Condensed.ResourceClosedChannelBound", "D0.Condensed.CondensedGRFinish42Realization")),
    }),
    "core-frame-response": ((35, "vp_track35_resource_closure_and_42_realization.py"), {
        36: ("vp_track36_missing_energy_and_master_bridge.py",
             ("D0.Condensed.MissingEnergyBianchiClosure", "D0.Condensed.CondensedTwoVerifierGRMasterBridge")),
        37: ("vp_track37_causal_interval_and_geodesic_closure.py",
             ("D0.Condensed.CausalIntervalAndGeodesicCurvatureClosure",)),
    }),
    "core-fixed-grid-readout": ((37, "vp_track37_causal_interval_and_geodesic_closure.py"), {
        38: ("vp_track38_genuine_latremoliere_propinquity.py",
             ("D0.Condensed.GenuineLatremolierePropinquity",)),
    }),
}


def check_track_paths(batch, paths):
    """Only the named modules, their checks and five reviewed index or guide edits."""
    _, tracks = TRACK_BATCHES[batch]
    addition = ("000000", "100644", "A")
    expected = {p: ("100644", "100644", "M")
                for p in (SUPPORT, IMPORTS, CORE_REPORT, CORE_NOTICE, TRACK_RUNNER)}
    for script, modules in tracks.values():
        expected["04_CERTIFICATES/" + script] = addition
        for name in modules:
            expected["03_FORMALIZATION/" + name.replace(".", "/") + ".lean"] = addition
    if paths != expected:
        raise ValueError("Outside the reviewed example files")
    return CORE_NOTICE


def check_track_indexes(batch, old, new):
    (number, script), tracks = TRACK_BATCHES[batch]
    check_module_indexes([(name, script) for script, names in tracks.values()
                          for name in names], old, new)
    rows = "".join(f'    ("Track {i}", "{script}"),\n' for i, (script, _) in tracks.items())
    anchor = f'    ("Track {number}", "{script}"),\n'
    runner = old(TRACK_RUNNER)
    if runner.count(anchor) != 1 or new(TRACK_RUNNER) != runner.replace(anchor, anchor + rows):
        raise ValueError("Only the reviewed checks may be added to the runner")
    # Preserve the previous text on both sides of the new sections.
    start, marker, end = old(CORE_NOTICE).partition("## Воспроизведение из корня репозитория\n")
    notice = new(CORE_NOTICE)
    if not marker or not notice.startswith(start) or not notice.endswith(marker + end):
        raise ValueError("The original draft guide must be preserved")


def check_core_indexes(paths, old, new):
    names = sorted(Path(p).stem for p in paths if p.startswith(CORE_DIR) and p.endswith(".lean"))
    check_module_indexes([("D0.GRClosure." + name, "vp_lean_depth_audit.py") for name in names], old, new)


def check_module_indexes(entries, old, new):
    rows = "".join(f'{name},{name.replace(".", "/")}.lean,EXPLICIT_SUPPORT,'
                   f'04_CERTIFICATES/{script}\n' for name, script in entries)
    if new(SUPPORT) != old(SUPPORT) + rows:
        raise ValueError("Only the new EXPLICIT_SUPPORT rows may be appended")
    # Keep existing lines byte-for-byte, including order. The generated-view
    # validator checks the position of the additional imports in All.lean.
    imports = {f"import {name}\n" for name, _ in entries}
    lines = new(IMPORTS).splitlines(keepends=True)
    if (sorted(s for s in lines if s in imports) != sorted(imports)
            or "".join(s for s in lines if s not in imports) != old(IMPORTS)):
        raise ValueError("Only imports of the new supporting modules may be added")


B409 = PACKAGE + "work/B4-09/"
B_NOTICE = PACKAGE + "DRAFT_B_RU.md"


def check_b409_sources(old, new):
    """Freeze the level calculation and the other two one-coordinate modes."""
    if NOTICE not in new(B_NOTICE).splitlines():
        raise ValueError("Keep the series B draft status")
    levels = B409 + "levels.py"
    one = B409 + "one_coord.py"
    program, marker, main = old(levels).partition("if __name__ == '__main__':")
    if not (marker and new(levels).startswith(program) and new(levels).endswith(marker + main)):
        raise ValueError("Keep the existing levels program intact")
    before, check, rest = old(one).partition("def ricci_check():")
    _, modes, after = rest.partition("def modes():")
    if not (check and modes and new(one).startswith(before) and new(one).endswith(modes + after)):
        raise ValueError("Only the Ricci check may change in one_coord.py")


ADDITIONS_NOTICE = PACKAGE + "DRAFT_ADDITIONS_RU.md"
ADDITIONS = {
    ADDITIONS_NOTICE, PACKAGE + "replay_additions.py",
    *(PACKAGE + "work/C3/" + name for name in (
        "EXCHANGE_BEAT_RU.md", "EXCHANGE_BEAT_RAYS_RU.md", "EXCHANGE_BEAT_TRANSPORT_RU.md",
        "EXCHANGE_BEAT_READ_RU.md", "exchange_beat.py")),
    *(PACKAGE + "work/D8/" + name for name in ("GRID_RU.md", "check_grid.py")),
    *(PACKAGE + "work/D10-D23/roles/" + name for name in (
        "PRICE_SUPPORT_RU.md", "check_price_support.py", "price_support_expected.txt")),
}


WIDTH_NOTICE = "90_ARCHIVE/d0_consolidation_2026_12_23/GR_WIDTH_RU.md"
# This exact commit retains the three historical parents, including the seven
# original width files. Copying the page alone cannot deliver the programs.
WIDTH_MERGE = "138f34311367dd34e9aae856a6bc237e08b9517b"


LINK_REPAIRS = (
    "B24/RESULT", "B4-09/B43_CHECK", "B4-09/B46_CHECK", "B4-09/FORWARD",
    "B4-09/FOUR_FULL", "B4-09/HIDDEN", "B4-09/LARGE_STEP", "B4-09/RECODE_BOUND",
    "B4-09/ROAD", "B4-09/SEAMS", "B55/RESULT", "C3/EXCHANGE_POWER",
    "C6/TRANSFER_SITES", "D4/ADJACENT", "D4/RESULT", "D4/SPACE_TIME",
)


D18_D19_NOTICE = PACKAGE + "DRAFT_D18_D19_RU.md"
D18_D19_ORIGINALS = "7621042d20d584ad1a559f29506fade9b1ca5848"
D18_D19 = {
    D18_D19_NOTICE, PACKAGE + "replay_d18_d19.py",
    PACKAGE + "work/D10-D23/loop/PURE_SLICE_RU.md",
    PACKAGE + "work/D10-D23/wave_planes/FORM_WALL_RU.md",
} | {
    PACKAGE + f"work/D10-D23/{group}/{file}"
    for group, cases in (
        ("loop", ("angle_pair", "start_contact", "thin_angles", "rare_ends")),
        ("wave_planes", ("short_block", "form_active", "form_addresses",
                         "form_removal", "pair_contact")),
    )
    for name in cases
    for file in (name.upper() + "_RU.md", f"check_{name}.py", f"{name}_expected.txt")
}


OBSERVATIONS_535 = {
    guard.RESEARCH + "sources/d0_condensed_observations_2026-12-29/" + name
    for name in (
        "HANDOVERS_RU.md", "LOCAL_BALANCE_RU.md", "ONE_COMPARISON_RU.md", "PRECISION_COST_RU.md",
        "PREPARATION_RU.md", "PRICE_OF_ORDER_RU.md", "READINESS_RU.md", "SCALE_MEMORY_RU.md",
        "ArchiveReadiness.lean", "BalanceBridge.lean", "ComparisonLaw.lean",
        "ComparisonMemory.lean", "ComparisonOrigin.lean", "ComparisonStorage.lean",
        "Continuation.lean", "ContinuationArchive.lean", "Handover.lean", "LocalBalance.lean",
        "PrecisionPrice.lean", "Preparation.lean", "PriceCalibration.lean",
        "ProspectiveReadiness.lean", "Readiness.lean", "SensorBridge.lean",
        "check_balance.py", "check_comparison_memory.py", "check_continuation.py",
        "check_handovers.py", "check_identification.py", "check_old_comparison.py",
        "check_order_price.py", "check_origin_speed.py", "check_precision_cost.py",
        "check_preparation.py", "check_scale_memory.py", "measure_comparison.py", "origin_test.py",
        "replay_bridge.py",
        "comparison_trials.csv", "register_trials.csv",
    )
}


AFFINE_REPLAYS = {
    guard.RESEARCH + "certificates/a4d_" + name + "_check.py"
    for name in ("affine_relative_solder_action_completion",
                 "affine_translation_curvature_action_completion",
                 "checkerboard_nonlinear_lift_obstruction")
}


def check_paths(batch, paths):
    if batch == "comparison-receipts":
        # The bill revisions have their own digest but the same four paths as the reserve.
        return check_paths("comparison-reserve", paths)
    if batch == "comparison-clocks":
        folder = guard.RESEARCH + "sources/d0_condensed_observations_2026-12-29/"
        additions = (
            "check_archive_clock.py", "check_order_origin.py", "check_order_stream.py",
            "check_scene_clock.py", "check_service_clock.py", "order_stream.py",
        )
        revisions = (
            "ComparisonStorage.lean", "Preparation.lean", "replay_bridge.py",
            "LOCAL_BALANCE_RU.md", "ONE_COMPARISON_RU.md", "PRECISION_COST_RU.md",
            "PREPARATION_RU.md", "PRICE_OF_ORDER_RU.md",
        )
        expected = {folder + p: ("000000", "100644", "A") for p in additions}
        expected.update({folder + p: ("100644", "100644", "M") for p in revisions})
        if paths != expected:
            raise ValueError("Expected the six new files and eight clock revisions from PR 535")
        return GUIDE
    if batch == "december-d18-d19":
        if paths != {p: ("000000", "100644", "A") for p in D18_D19}:
            raise ValueError("Only the reviewed D18 and D19 additions may be delivered")
        return D18_D19_NOTICE
    if batch == "experiment-references":
        files = (
            "04_CERTIFICATES/vp_critical_collapse_dss_echo_lattice.py",
            "05_EXPERIMENTS/BlackHoleCapacity/bh_capacity_manifest.json",
            "05_EXPERIMENTS/BlackHoleCapacity/bh_capacity_summary.json",
            "05_EXPERIMENTS/CriticalCollapseDSS/dss_echo_lattice_summary.json",
            "05_EXPERIMENTS/CriticalCollapseDSS/dss_prl2026_manifest.json",
            "05_EXPERIMENTS/FiniteHodgeComplex/finite_hodge_manifest.json",
            "05_EXPERIMENTS/FiniteHodgeComplex/finite_hodge_summary.json",
            "05_EXPERIMENTS/FiniteHodgeComplex/no_axion_finite_cochain_summary.json",
            "05_EXPERIMENTS/GravityEH/eh_response_manifest.json",
            "05_EXPERIMENTS/GravityEH/eh_response_summary.json",
            "tools/test_cert_artifact_freshness.py",
        )
        if paths != {p: ("100644", "100644", "M") for p in files}:
            raise ValueError("Expected nine experiment records, the DSS reader and its regression tests")
        return GUIDE
    if batch == "affine-replay":
        if paths != {p: ("100644", "100644", "M") for p in AFFINE_REPLAYS}:
            raise ValueError("Only the three pinned research replay repairs may change")
        # The three programs retain their Research-only docstrings. The detailed
        # notice in the guide is pinned before delivery and cannot be edited here.
        return GUIDE
    if batch == "comparison-funding":
        # The paths match the previous revision. verify() checks each receipt under its own name.
        return check_paths("comparison-reserve", paths)
    if batch == "comparison-reserve":
        folder = guard.RESEARCH + "sources/d0_condensed_observations_2026-12-29/"
        files = ("PRECISION_COST_RU.md", "PRICE_OF_ORDER_RU.md",
                 "Preparation.lean", "check_scene_clock.py")
        if paths != {folder + p: ("100644", "100644", "M") for p in files}:
            raise ValueError("Expected only the four late comparison revisions from PR 535")
        return GUIDE
    if batch == "comparison-carry":
        # Reuse the path check only. The carry receipt binds its own before and after blobs.
        return check_paths("comparison-reserve", paths)
    if batch == "comparison-observers":
        # Same four files as comparison-carry, with a distinct pair of versions.
        return check_paths("comparison-reserve", paths)
    if batch == "december-links":
        expected = {PACKAGE + "work/" + name + "_RU.md": ("100644", "100644", "M")
                    for name in LINK_REPAIRS}
        if paths != expected:
            raise ValueError("Only the sixteen reviewed documents may receive link fixes")
        return B_NOTICE
    if batch == "core-published-examples":
        if paths != {CORE_NOTICE: ("100644", "100644", "M")}:
            raise ValueError("Only the reviewed source links in the core guide may change")
        return CORE_NOTICE
    if batch == "core-prefix-arithmetic":
        files = ("04_CERTIFICATES/vp_track28_condensed_liquid_propinquity.py",
                 "04_CERTIFICATES/vp_track29_condensed_to_gr.py")
        if paths != {p: ("100644", "100644", "M") for p in files}:
            raise ValueError("Only the two reviewed Track 28 and 29 programs may change")
        return CORE_NOTICE
    if batch == "core-regressions":
        files = (CORE_NOTICE, CORE_REPORT, CORE_DIR + "R5CliffordFockDichotomy.lean",
                 "04_CERTIFICATES/vp_track10_r5_selection_boundary.py",
                 "04_CERTIFICATES/vp_track21_typed_bridges_grfinish_wiring.py",
                 "04_CERTIFICATES/vp_track22_inhomogeneous_gr_spectral_action.py",
                 "04_CERTIFICATES/vp_track23_einstein_maxwell_spectral_a4.py")
        if paths != {p: ("100644", "100644", "M") for p in files}:
            raise ValueError("Only the R5 proofs, four checks, guide and inventory may change")
        return CORE_NOTICE
    if batch == "comparison-archive":
        if paths != {p: ("000000", "100644", "A") for p in OBSERVATIONS_535}:
            raise ValueError("Only the forty reviewed additions from PR 535 may be delivered")
        return GUIDE
    if batch in {"december-m1-repetition", "december-m1-carried"}:
        folder = PACKAGE + "work/D8/M1/"
        names = (("REPEAT_ORIGIN_RU.md", "check_repeat_origin.py")
                 if batch == "december-m1-repetition" else
                 ("CARRIED_RU.md", "check_carried.py", "carried.txt"))
        if paths != {folder + name: ("000000", "100644", "A") for name in names}:
            raise ValueError("Only the additions for the selected D8 study may be delivered")
        return GUIDE
    if batch == "december-m1-two-signs":
        folder = PACKAGE + "work/D8/M1/"
        names = ("TWO_SIGNS_RU.md", "check_two_signs.py", "two_signs.txt")
        if paths != {folder + name: ("000000", "100644", "A") for name in names}:
            raise ValueError("Only the three additions for the D8 two-sign test may be delivered")
        return GUIDE
    if batch == "december-m1-finite-trials":
        folder = PACKAGE + "work/D8/M1/"
        names = ("FINITE_TRIALS_RU.md", "check_finite_trials.py", "finite_trials.txt")
        if paths != {folder + name: ("000000", "100644", "A") for name in names}:
            raise ValueError("Expected only the finite sampling note, its check and its transcript")
        return GUIDE
    if batch == "december-m1-substitution":
        folder = PACKAGE + "work/D8/M1/"
        names = ("SUBSTITUTION_RU.md", "check_substitution.py", "substitution.txt")
        if paths != {folder + name: ("000000", "100644", "A") for name in names}:
            raise ValueError("Only the D8 substitution note, its check and its transcript may be added")
        return GUIDE
    if batch == "december-m1-jump":
        folder = PACKAGE + "work/D8/M1/"
        edits = ("M1_LEDGER_RU.md", "check_m1.py", "replay.txt")
        expected = {folder + p: ("100644", "100644", "M") for p in edits}
        for script in ("check_jump_profile.py", "check_paid_lift.py"):
            expected[folder + script] = ("000000", "100644", "A")
        if paths != expected:
            raise ValueError("Expected only the M1 jump argument, checks and replay in D8")
        return GUIDE
    if batch == "december-b10c":
        work = PACKAGE + "work/"
        expected = {work + f: ("100644", "100644", "M")
                    for f in ("B9/jitter.py", "B10c/tree.py", "B10c/RESULT_RU.md")}
        expected[work + "B10c/test_tree.py"] = ("000000", "100644", "A")
        if paths != expected:
            raise ValueError("Only the B10c replay, input reader, tests and draft note may change")
        return work + "B10c/RESULT_RU.md"
    comparisons = {
        "december-m1-one-reading": ("ONE_READING_RU.md", "check_one_reading.py", "one_reading.txt"),
        "december-m1-fixed-comparison": ("FIXED_COMPARISON_RU.md", "check_fixed_comparison.py"),
        "december-m1-handover": ("HANDOVER_RU.md", "check_handover.py"),
        "december-m1-first-event": ("FIRST_EVENT_RU.md", "check_first_event.py"),
    }
    if batch in comparisons:
        folder = PACKAGE + "work/D8/M1/"
        names = comparisons[batch]
        if paths != {folder + name: ("000000", "100644", "A") for name in names}:
            raise ValueError("Expected only the reviewed additions for this D8 comparison")
        return GUIDE
    if batch == "december-m1-amplitude":
        folder = PACKAGE + "work/D8/M1/"
        names = ("AMPLITUDE_RU.md", "check_amplitude.py", "amplitude.txt")
        if paths != {folder + name: ("000000", "100644", "A") for name in names}:
            raise ValueError("Only the D8 amplitude note, its check and its transcript may be added")
        return GUIDE
    if batch == "december-b42":
        folder = PACKAGE + "work/B42/"
        expected = {folder + f: ("100644", "100644", "M")
                    for f in ("RESULT_RU.md", "margin_near.py")}
        if paths != expected:
            raise ValueError("Only the B42 margin command and its replay instructions may change")
        return folder + "RESULT_RU.md"
    if batch == "december-checks":
        scripts = PACKAGE + "scripts/"
        names = ("README.md", "run.py", "test_replay.py", "lattice_modes.py",
                 "length_test.py", "order_names.py", "order_question.py", "repaired_star.py",
                 "repo_crosscheck.py", "retained_letters.py", "skew.py", "staggered.py",
                 "weak_limit.py")
        if paths != {scripts + f: ("100644", "100644", "M") for f in names}:
            raise ValueError("Only the December runner, guide, tests and ten checks may change")
        return scripts + "README.md"
    if batch == "december-replay":
        scripts = PACKAGE + "scripts/"
        expected = {scripts + f: ("100644", "100644", "M")
                    for f in ("README.md", "lattice_spectrum.py", "run.py")}
        expected[scripts + "test_replay.py"] = ("000000", "100644", "A")
        if paths != expected:
            raise ValueError("Outside the four approved December replay files")
        return scripts + "README.md"
    if batch == "book-review":
        journal = guard.RESEARCH + "sources/d0_books_maintenance/REVIEW_RU.md"
        if paths != {journal: ("000000", "100644", "A")}:
            raise ValueError("Only the new book review journal from PR 532 may be delivered")
        return GUIDE
    if batch == "book-review-sources":
        journal = guard.RESEARCH + "sources/d0_books_maintenance/REVIEW_RU.md"
        if paths != {journal: ("100644", "100644", "M")}:
            raise ValueError("Expected only the seven pinned citations in the existing review journal")
        return GUIDE
    if batch == "december-width":
        if paths != {WIDTH_NOTICE: ("000000", "100644", "A")}:
            raise ValueError("Only the historical width notice may enter the checkout")
        return WIDTH_NOTICE
    if batch == "december-additions":
        if paths != {p: ("000000", "100644", "A") for p in ADDITIONS}:
            raise ValueError("Outside the fixed C3, D8 and D10 additions")
        return ADDITIONS_NOTICE
    if batch == "december-b409":
        notice = B409 + "README.md"
        edit = ("100644", "100644", "M")
        if paths != {notice: ("000000", "100644", "A"), B_NOTICE: edit,
                     B409 + "levels.py": edit, B409 + "one_coord.py": edit}:
            raise ValueError("Outside the reviewed B4-09 repair")
        return notice
    if batch == "core-support":
        return check_core_paths(paths)
    if batch in TRACK_BATCHES:
        return check_track_paths(batch, paths)
    if batch not in {"december-b", "december-c", "december-d"}:
        raise ValueError("Unknown draft delivery")
    series = batch[-1].upper()
    notice = PACKAGE + f"DRAFT_{series}_RU.md"
    if notice not in paths or len(paths) < 2:
        raise ValueError("Missing draft notice or sources")
    for path, mode in paths.items():
        if series == "B" and path in MAPS and mode == ("100644", "100644", "M"):
            continue
        if not path.startswith(PACKAGE) or mode != ("000000", "100644", "A"):
            raise ValueError(f"Outside the additive draft package: {path}")
        rel = path[len(PACKAGE):]
        if path == notice:
            continue
        group = re.match(r"work/([A-Z])[^/]*/", rel)
        if (group.group(1) if group else "B") != series:
            raise ValueError(f"Wrong series for {path}")
    return notice


def verify(root, change, batch, task):
    if task != "CONTROL-PLANE" or change["scope"] not in {"GR research", "GR dependency", "outside"}:
        raise ValueError("Draft delivery is separate from execution and proof applications")
    if (not change["before"]["assembly_complete"] or change["before"] != change["after"]
            or change["gained"] or change["lost"] or change["reviewed_exclusions"]):
        raise ValueError("The completed assembly and its decisions must stay identical")
    base, ref = change["base"], change["ref"]
    digest, paths = receipt(root, base, ref)
    notice = check_paths(batch, paths)
    if batch == "december-d18-d19" and guard.git(
            root, "rev-list", "--max-count=1", D18_D19_ORIGINALS, "--not", ref).strip():
        raise ValueError("Missing the original D18 and D19 checks before the mode guards")
    if batch == "december-width" and guard.git(
            root, "rev-list", "--max-count=1", WIDTH_MERGE, "--not", ref).strip():
        raise ValueError("Missing the reviewed width history and original inputs")
    old, new = guard.GitTree(root, base), guard.GitTree(root, ref)
    if batch == "core-support":
        check_core_indexes(paths, old, new)
    if batch in TRACK_BATCHES:
        check_track_indexes(batch, old, new)
    if batch == "december-b409":
        check_b409_sources(old, new)
    if NOTICE not in new(notice).splitlines():
        raise ValueError("The material must state the scientific boundary")
    # An intake PR can neither grant its own permission nor alter the gate.
    approvals = re.findall(r"^\| `" + re.escape(batch) + r"` \| `([0-9a-f]{64})` \|", old(GUIDE), re.M)
    if approvals != [digest]:
        raise ValueError(f"Delta differs from the single receipt on the base for {batch}: {digest}")
    return {"batch": batch, "receipt": digest, "paths": len(paths), "notice": notice}


if __name__ == "__main__":
    from gr_progress import compare

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch")
    parser.add_argument("--base", required=True)
    parser.add_argument("--ref", default="HEAD")
    args = parser.parse_args()
    here = Path(__file__).resolve().parents[1]
    try:
        result = compare(here, args.base, args.ref, task="CONTROL-PLANE")
        print(verify(here, result, args.batch, "CONTROL-PLANE"))
    except ValueError as exc:
        parser.error(str(exc))
