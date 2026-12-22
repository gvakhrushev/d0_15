"""Replay only named, hash-bound inputs of the pre-refactor receipts.

No additional source tree is stored. A detached worktree supplies the current
checker and receipt. Both must still match the selected Git revision exactly.
Only an input already pinned by that receipt is read from history. Current
Lean builds and the registered Python checks never use these replacements.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

from historical_book_inputs import Overlay, digest, read

REVISION = "be88bf4e895fbc15e12269d47662cc7f318efdf3"
MODULE = "tools/receipt_inputs.py"
DIR = "02_REGISTRY/research/certificates/"
SELECTION_INPUTS = {
    MODULE, "tools/historical_book_inputs.py", "tools/run_research_certs.py",
    "tools/test_run_research_certs.py", "tools/research_input_closure.py",
}

# Each entry is one existing receipt and the exact subset of its pins
# affected by the source refactor. There is no fallback to other revisions.
RECEIPTS = {
    "a4d_finite_probe_golden_detector_results": ("03_FORMALIZATION/D0/Core/BornFiniteEffects.lean",),
    "a4d_native_addressed_third_role_results": (
        "03_FORMALIZATION/D0/Core/BornFinite.lean",
        "03_FORMALIZATION/D0/Core/BornFiniteEffects.lean",
        "03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",
    ),
    "a4d_native_af_hodge_expansion_boundary_results": ("03_FORMALIZATION/D0/Algebra/FibonacciAFTower.lean",),
    "a4d_native_af_scene_heat_comparison_results": ("03_FORMALIZATION/D0/Algebra/FibonacciAFTower.lean",),
    "a4d_native_af_scene_heat_comparison_certificate": (
        "03_FORMALIZATION/D0/Spectral/CanonicalRefinementScaleFlow.lean",
        "03_FORMALIZATION/D0/Spectral/DarkArchiveStructure.lean",
        "03_FORMALIZATION/D0/VNext/AFD0LaplacianComparisonNoGo.lean",
        "03_FORMALIZATION/D0/VNext/AFMartingaleDiracScaleNoGo.lean",
        "03_FORMALIZATION/D0/VNext/CanonicalMartingaleDiracScale.lean",
        "03_FORMALIZATION/D0/VNext/FibonacciAFAlgebra.lean",
        "04_CERTIFICATES/vp_vnext_dirac_laplacian_compatibility.py",
    ),
    "a4d_native_af_trace_preparation_results": ("03_FORMALIZATION/D0/Algebra/FibonacciAFTower.lean",),
    "a4d_native_archive_apparatus_realization_results": (
        "03_FORMALIZATION/D0/Core/BornFinite.lean",
        "03_FORMALIZATION/D0/Core/BornFiniteEffects.lean",
        "03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",
        "03_FORMALIZATION/D0/SelfReading/RawSceneGraph.lean",
        "03_FORMALIZATION/D0/Spectral/DarkArchiveStructure.lean",
        "03_FORMALIZATION/D0/VNext2/SceneNativeRefinementClassification.lean",
    ),
    "a4d_native_composed_feedback_dynamics_results": (
        "03_FORMALIZATION/D0/Core/BornFinite.lean",
        "03_FORMALIZATION/D0/Core/BornFiniteEffects.lean",
        "03_FORMALIZATION/D0/Spectral/DarkArchiveStructure.lean",
    ),
    "a4d_native_condensed_price_naturality_results": ("03_FORMALIZATION/D0/Spectral/CanonicalRefinementScaleFlow.lean",),
    "a4d_native_connection_action_results": ("03_FORMALIZATION/D0/Gauge/YangMillsKillingPositivity.lean",),
    "a4d_native_coupled_hodge_scale_results": ("03_FORMALIZATION/D0/Gauge/YangMillsKillingPositivity.lean",),
    "a4d_native_fibonacci_record_activation_certificate": (
        "03_FORMALIZATION/D0/Algebra/FibonacciAFTower.lean",
        "03_FORMALIZATION/D0/Geometry/FibonacciBratteliRefinement.lean",
        "03_FORMALIZATION/D0/VNext/PerronGNSTower.lean",
    ),
    "a4d_native_full_preparation_fiber_certificate": ("03_FORMALIZATION/D0/Algebra/FibonacciAFTower.lean",),
    "a4d_native_golden_cost_refinement_results": ("03_FORMALIZATION/D0/Algebra/FibonacciAFTower.lean",),
    "a4d_native_golden_cost_refinement_certificate": ("03_FORMALIZATION/D0/Geometry/FibonacciBratteliRefinement.lean",),
    "a4d_native_golden_fixed_calibration_results": ("03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",),
    "a4d_native_golden_history_preparation_results": ("03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",),
    "a4d_native_golden_hodge_state_separation_certificate": (
        "03_FORMALIZATION/D0/Core/BornFinite.lean",
        "03_FORMALIZATION/D0/Core/BornFiniteEffects.lean",
        "03_FORMALIZATION/D0/Spectral/DarkArchiveStructure.lean",
    ),
    "a4d_native_golden_program_compilation_results": ("03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",),
    "a4d_native_history_action_results": (
        "03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",
        "03_FORMALIZATION/D0/SelfReading/RawSceneGraph.lean",
        "03_FORMALIZATION/D0/VNext2/SceneNativeRefinementClassification.lean",
    ),
    "a4d_native_history_spectral_completion_results": (
        "03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",
        "03_FORMALIZATION/D0/SelfReading/RawSceneGraph.lean",
        "03_FORMALIZATION/D0/Spectral/DarkArchiveStructure.lean",
        "03_FORMALIZATION/D0/VNext2/SceneNativeRefinementClassification.lean",
    ),
    "a4d_native_jones_record_transport_certificate": (
        "03_FORMALIZATION/D0/Algebra/FibonacciAFTower.lean",
        "03_FORMALIZATION/D0/VNext/PerronGNSTower.lean",
    ),
    "a4d_native_modular_preparation_boundary_results": (
        "03_FORMALIZATION/D0/Bridge/TomitaTakesakiBridge.lean",
        "03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",
    ),
    "a4d_native_partition_corrected_branch_info_certificate": (
        "03_FORMALIZATION/D0/Core/BornFiniteEffects.lean",
    ),
    "a4d_native_positive_heat_radial_balance_results": (
        "03_FORMALIZATION/D0/Core/BornFinite.lean",
        "03_FORMALIZATION/D0/Core/BornFiniteEffects.lean",
        "03_FORMALIZATION/D0/Spectral/DarkArchiveStructure.lean",
    ),
    "a4d_native_q8_af_spinor_seed_results": ("03_FORMALIZATION/D0/Algebra/FibonacciAFTower.lean",),
    "a4d_native_retained_record_admission_results": ("03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",),
    "a4d_native_scene_history_feedback_results": (
        "03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",
        "03_FORMALIZATION/D0/SelfReading/RawSceneGraph.lean",
        "03_FORMALIZATION/D0/Spectral/DarkArchiveStructure.lean",
        "03_FORMALIZATION/D0/VNext2/SceneNativeRefinementClassification.lean",
    ),
    "a4d_native_scene_af_metric_refinement_certificate": (
        "04_CERTIFICATES/vp_compositional_closure_spectral_limit.py",
    ),
    "a4d_native_scene_payload_action_results": (
        "03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",
        "03_FORMALIZATION/D0/SelfReading/RawSceneGraph.lean",
        "03_FORMALIZATION/D0/VNext2/SceneNativeRefinementClassification.lean",
    ),
    "a4d_native_shared_scene_price_source_results": (
        "03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",
        "03_FORMALIZATION/D0/SelfReading/RawSceneGraph.lean",
        "03_FORMALIZATION/D0/Spectral/DarkArchiveStructure.lean",
        "03_FORMALIZATION/D0/VNext2/SceneNativeRefinementClassification.lean",
    ),
    "a4d_native_time_field_intertwiner_results": ("03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",),
    "a4d_native_uniform_memory_actuation_results": (
        "03_FORMALIZATION/D0/Core/BornFinite.lean",
        "03_FORMALIZATION/D0/Core/BornFiniteEffects.lean",
        "03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",
    ),
    "a4d_native_verified_archive_actuation_results": ("03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean",),
}


def bindings():
    result = {}
    for stem, targets in RECEIPTS.items():
        checker = DIR + stem.rsplit("_", 1)[0] + "_check.py"
        receipt = DIR + stem + ".json"
        result.setdefault(checker, {})[receipt] = targets
    # A reader can check another program's pins without recording them
    # again in its own receipt. The Jones tail checks both parents.
    for child, parents in {
        "jones_record_transport": ("fibonacci_record_activation",),
        "full_preparation_fiber": ("jones_record_transport",),
        "activation_jones_tail": ("fibonacci_record_activation", "jones_record_transport"),
    }.items():
        checker = DIR + "a4d_native_" + child + "_check.py"
        bindings = result.setdefault(checker, {})
        seen = set().union(*bindings.values())
        for parent in parents:
            stem = "a4d_native_" + parent + "_certificate"
            bindings[DIR + stem + ".json"] = tuple(p for p in RECEIPTS[stem] if p not in seen)
            seen.update(RECEIPTS[stem])
    return result


ENTRYPOINTS = bindings()


def archived(root: Path, path: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(root), "cat-file", "blob", REVISION + ":" + path])


def unchanged(path, data, original):
    if data is None or data != original:
        raise ValueError("Review changed historical checker or receipt: " + path)
    return data


def checked(root: Path, path: str) -> bytes:
    return unchanged(path, read(root, path), archived(root, path))


def verified_sources(entrypoint, current, original):
    """Check the immutable entry point, its receipts and all source hashes before use."""
    unchanged(entrypoint, current(entrypoint), original(entrypoint))
    for path, targets in ENTRYPOINTS[entrypoint].items():
        receipt = unchanged(path, current(path), original(path))
        fields = json.loads(receipt)
        for target in targets:
            if not target.startswith(("03_FORMALIZATION/D0/", "04_CERTIFICATES/")):
                raise ValueError("Unexpected receipt target: " + target)
            source = original(target)
            if path == DIR + "a4d_native_partition_corrected_branch_info_certificate.json":
                # This original reader calls git hash-object, not sha256.
                blob = hashlib.sha1(b"blob %d\0" % len(source) + source).hexdigest()
                if fields["source_blobs"].get(target) != blob:
                    raise ValueError("Missing matching Git blob pin in " + path + ": " + target)
                yield path, receipt, target, source
                continue
            expected = digest(source)
            pins = [group[target] for group in fields.values()
                    if isinstance(group, dict) and target in group]
            if not any(pin == expected or isinstance(pin, dict) and pin.get("sha256") == expected
                       for pin in pins):
                raise ValueError("Missing matching SHA-256 pin in " + path + ": " + target)
            yield path, receipt, target, source


def apply(root: Path, entrypoint: str) -> Overlay | None:
    if entrypoint not in ENTRYPOINTS or not (root / MODULE).exists():
        return None
    entries = []
    sources = []
    checker = read(root, entrypoint)

    def current(path):
        return checker if path == entrypoint else read(root, path)

    for path, receipt, target, source in verified_sources(entrypoint, current, lambda p: archived(root, p)):
        maintained = read(root, target)
        entries.append((root / target, maintained, source))
        sources.append({"path": target, "maintained_sha256": digest(maintained),
                        "historical_sha256": digest(source), "receipt": path,
                        "receipt_sha256": digest(receipt)})
    return Overlay(entries, {
        "mode": "HISTORICAL_RECEIPT_INPUTS_NOT_CURRENT_SOURCE_PROOF",
        "source_commit": REVISION, "entrypoint": entrypoint,
        "checker_sha256": digest(checker), "inputs": sources,
    }).install()


# These original programs pass a mirrored input root to their own readers.
# No file is replaced here. The caller and its source manifest must still be
# the reviewed versions. A digest match elsewhere in the tree is insufficient.
CLOCK = ("minimality_closure", "INPUT_SNAPSHOTS.json",
         ("geometry/check_source_moment_collapse.py", "book_price/check_coherent_return_pressure.py"))
PACKETS = {
    "clock_price_source": CLOCK,
    "complete_price_selection": CLOCK,  # Transitive pins on the earlier packet.
    "gr_completion_synthesis": ("gr_completion_synthesis", "INPUT_SNAPSHOTS.json",
                                ("book_source/check_book_source_binding.py", "execution/check_return_cost_and_stopping.py")),
    "joint_field_minimum": ("joint_field_minimum", "SOURCE_INPUTS.json", ("check_prospective_field_bridge.py",)),
}


def packet_sources(entrypoint, current, original):
    """Resolve pins of the specific frozen readers invoked with a snapshot root."""
    prefix = DIR + "a4d_native_"
    key = entrypoint.removeprefix(prefix).removesuffix("_check.py")
    if key not in PACKETS or entrypoint != prefix + key + "_check.py":
        return {}
    packet, manifest, readers = PACKETS[key]
    root = "02_REGISTRY/research/sources/d0_native_" + packet + "_2026-10-20/"

    def frozen(path):
        return unchanged(path, current(path), original(path))

    frozen(entrypoint)
    if key == "complete_price_selection":
        # This certificate also pins the earlier clock packet.
        frozen(DIR + "a4d_native_clock_price_source_check.py")
    if key == "joint_field_minimum":
        frozen(root + "replay_packet.py")
        frozen(root + "SHA256SUMS.json")
    data = json.loads(frozen(root + manifest))
    paths = {}
    for row in data.get("inputs", data.get("files")):
        source = row.get("original_path") or row.get("source_path") or row["path"]
        path = row.get("snapshot_path") or row["snapshot"]
        if path.startswith("inputs/"):
            path = root + path
        if not path.startswith(root + "inputs/") or source in paths or digest(current(path)) != row["sha256"]:
            raise ValueError("Invalid historical packet mapping: " + path)
        paths[source] = path
    for reader in readers:
        frozen(root + reader)
    return {root + reader: paths for reader in readers}
