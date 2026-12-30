#!/usr/bin/env python3
"""Mutation and semantic regressions for immutable certificate artifacts."""
from __future__ import annotations

import csv
import importlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CERTIFICATES = ROOT / "04_CERTIFICATES"
sys.path.insert(0, str(CERTIFICATES))


def check_json_numeric_contract() -> None:
    import cert_runtime

    with tempfile.TemporaryDirectory(prefix="d0-json-freshness-") as temp:
        artifact = Path(temp) / "probe.json"
        artifact.write_text(
            json.dumps({"value": 1.0, "label": "fixed", "items": [1, True]}) + "\n",
            encoding="utf-8",
        )
        cert_runtime.assert_json_artifact_matches(
            artifact, {"value": 1.0 + 5.0e-13, "label": "fixed", "items": [1, True]}
        )
        try:
            cert_runtime.assert_json_artifact_matches(
                artifact, {"value": 1.0 + 1.0e-6, "label": "fixed", "items": [1, True]}
            )
        except AssertionError:
            pass
        else:
            raise AssertionError("meaningful numeric artifact drift was accepted")
    print("PASS_JSON_ARTIFACT_NUMERIC_CONTRACT")


def check_stale_artifacts_fail() -> None:
    import cert_runtime

    cases = (
        ("vp_d0_redshift_drift_direct", "VERDICT", None),
        ("vp_feedback_partition_function", "PASSPORT", "ROOT"),
        ("vp_redshift_drift_expansion_coupled", "VERDICT", None),
    )
    with tempfile.TemporaryDirectory(prefix="d0-cert-freshness-") as temp:
        temp_root = Path(temp)
        old_runtime_root = cert_runtime.ROOT
        try:
            for module_name, target_name, runtime_root_name in cases:
                module = importlib.import_module(module_name)
                artifact_dir = temp_root / module_name
                artifact_dir.mkdir(parents=True)
                artifact_name = (
                    "feedback_partition_function_summary.json"
                    if target_name == "PASSPORT"
                    else Path(getattr(module, target_name)).name
                )
                artifact = artifact_dir / artifact_name
                stale = '{"stale": true}\n'
                artifact.write_text(stale, encoding="utf-8")
                original_target = getattr(module, target_name)
                setattr(module, target_name, artifact_dir if target_name == "PASSPORT" else artifact)
                if runtime_root_name:
                    cert_runtime.ROOT = temp_root
                try:
                    try:
                        if module_name == "vp_redshift_drift_expansion_coupled" and not (
                            module.ROOT
                            / "05_EXPERIMENTS/_EXTERNAL_DATA_CACHE/desi_bao/desi_gaussian_bao_ALL_GCcomb_mean.txt"
                        ).is_file():
                            module.assert_json_artifact_matches(artifact, {"computed": True})
                        else:
                            module.main()
                    except AssertionError as error:
                        assert "tracked canonical artifact" in str(error)
                    else:
                        raise AssertionError(f"{module_name} accepted a stale artifact")
                    assert artifact.read_text(encoding="utf-8") == stale
                    print(f"PASS_MUTATION_STALE_ARTIFACT_REJECTED {module_name}")
                finally:
                    setattr(module, target_name, original_target)
                    cert_runtime.ROOT = old_runtime_root
        finally:
            cert_runtime.ROOT = old_runtime_root


def check_wave_plans() -> None:
    """Exercise the file reader used by the three registered GW entry points."""
    from unittest.mock import patch

    import gw_protocols as gw

    archive = gw.PROTOCOLS
    with tempfile.TemporaryDirectory(prefix="d0-wave-plan-") as temp, \
            patch.object(gw, "PROTOCOLS", Path(temp)):
        for key, flag in (("ECHO", "delay_tuned_post_hoc"), ("HORIZON_HUM", "raw_frequency_ratio")):
            doc = Path(temp) / f"{key}_PRE_REGISTRATION.json"
            matrix = Path(temp) / f"{key}_NEGATIVE_CONTROL_MATRIX.csv"
            text = (archive / doc.name).read_text(encoding="utf-8")
            data = json.loads(text)
            with (archive / matrix.name).open(encoding="utf-8", newline="") as f:
                header, *rows = csv.reader(f)

            def run(document=text, fields=header, controls=rows):
                doc.write_text(document, encoding="utf-8")
                with matrix.open("w", encoding="utf-8", newline="") as f:
                    csv.writer(f).writerows([fields, *controls])
                if gw.check(key) != 0:
                    raise AssertionError(f"{key} check did not complete")

            def reject(label, **changes):
                try:
                    run(**changes)
                except ValueError:
                    return
                raise AssertionError(f"{key} accepted {label}")

            run()
            # Equivalent encodings, including an extra trailing decimal zero.
            number = str(data["decimal"])
            reordered = json.dumps(data, sort_keys=True).replace(number, number + "0")
            run(reordered, header[::-1], [r[::-1] for r in rows])
            reject("two flag values", document=text.replace("{", '{"' + flag + '":true,', 1))
            reject("repeated header", fields=["type", *header],
                   controls=[["calibration", *r] for r in rows])
            reject("extra column", controls=[[*rows[0], "surplus"], *rows[1:]])
            reject("short row", controls=[rows[0][:-1], *rows[1:]])
            reject("changed decision", document=json.dumps({**data, "pass_fail": "always pass"}))
            reject("changed assumptions", document=json.dumps({**data, "frozen_input": "fit to event"}))
            altered = [r[:] for r in rows]
            altered[0][header.index("role")] = "accept the false positive"
            reject("inverted control", controls=altered)
            if key == "ECHO":
                altered = [r[:] for r in rows]
                altered[0][header.index("expectation_at_2.2885")] = "echo required"
                reject("inverted expectation", controls=altered)
            close = number + "00000000000000000001"
            if float(close) != float(number):
                raise AssertionError("Drift case must round to the original float")
            reject("rounded-away change", document=text.replace(number, close))
    print("PASS_WAVE_PROPOSAL_INPUTS")


def check_gravity_core_semantics() -> None:
    with (ROOT / "02_REGISTRY/claims.csv").open(encoding="utf-8-sig", newline="") as stream:
        claim_rows = {row["claim_id"]: row for row in csv.DictReader(stream)}
    expected_anchors = {
        "D0-TYPED-ROLE-OPPOSITE-CUT-WELD-001": "not a physical-dynamics selection",
        "D0-DIAGONAL-ROLE-HODGE-SYMMETRY-001": "commutes with d, d dagger, D_H, and D_H squared",
        "D0-HODGE-GRADING-SYMMETRY-001": "occupation is not a symmetry of D_H",
        "D0-SPATIAL-HODGE-SHELL-OPERATOR-001": "not the BOOK finite feedback operator",
        "D0-MOVING-GRADED-DIFFERENTIAL-001": "No analytic exponential and no physical action are used",
        "D0-PRIMAL-DUAL-MOVING-ACTION-001": "not a constitutive selector",
        "D0-PATH-HODGE-STABILIZER-001": "No constitutive kernel is selected",
        "D0-MOVING-D-PARENT-WARD-001": "does not conclude divergence-free stress",
        "D0-RADIUS-ONE-WARD-KERNEL-001": "not local Lorentz covariance",
        "D0-CONSTITUTIVE-KERNEL-FAMILY-001": "no alpha is selected",
        "D0-CONSTITUTIVE-HOLONOMY-COMPATIBILITY-001": "This does not select a connection",
        "D0-AFFINE-CARTAN-PATH-CLOSURE-001": "No physical Hodge kernel or constitutive action is selected",
    }
    for claim_id, anchor in expected_anchors.items():
        row = claim_rows[claim_id]
        assert row["lean_status"] == "LEAN_PROVED", claim_id
        assert row["release_status"] == "CORE-FORMALIZED", claim_id
        assert not row["python_cert"].strip(), f"CORE owner unexpectedly cert-backed: {claim_id}"
        assert anchor in row["notes"], f"semantic boundary changed for {claim_id}: {anchor}"

    rules = json.loads(
        (ROOT / "02_REGISTRY/claim_strength_rules.json").read_text(encoding="utf-8")
    )
    by_id = {rule["id"]: rule for rule in rules["rules"]}
    shell_rule = by_id["shell-compression-is-book-feedback"]
    assert "spatialShellFluxCompression" in shell_rule["pattern"]
    assert "BOOK finite feedback operator F_N" in shell_rule["message"]
    reverse_rule = by_id["reverse-star-negates-located-j"]
    assert "located two-color J" in reverse_rule["message"]
    print(f"PASS_GRAVITY_CORE_SEMANTICS_PROTECTED claims={len(expected_anchors)}")


def check_archive_references(example, script) -> None:
    """Validate the two recovery pointers against the local branch manifest."""
    import gzip

    archive = "90_ARCHIVE/d0_branch_recovery_2026_12_04"
    branch = "archive-d0v15-main"
    commit = "a66b2e73421a3cf476c90e0e74a32f2bb21a8a1f"
    prefix = f"{archive}/snapshots/{branch}/"
    snapshot = f"https://github.com/gvakhrushev/d0_15/tree/{commit}/{prefix.rstrip('/')}"
    with gzip.open(ROOT / archive / "branch_manifest.json.gz", "rt", encoding="utf-8") as stream:
        entry, = [row for row in json.load(stream)["branches"] if row["name"] == branch]
    for ref, name, blob in [
        (example, "EchoCapacityHorizon.lean", "cf28aff6bc7481959d598994f4815e75d29484c4"),
        (script, "vp_spectral_action_einstein_tensor_response.py",
         "06e58282273f1b6f6e7f14582388e03a01a12121"),
    ]:
        matches = [row for row in entry["changes"] if Path(row["path"]).name == name]
        if (ref != {"snapshot": snapshot, "filename": name, "git_blob": blob}
                or len(matches) != 1 or matches[0]["head"] != blob
                or matches[0]["archive_path"] != prefix + matches[0]["path"]):
            raise AssertionError(f"wrong recovery pointer for {name}")


def check_experiment_references() -> None:
    """Compare the live labels with the actual local checks and the registry."""
    import subprocess
    import vp_critical_collapse_dss_echo_lattice as dss

    def read(name):
        return json.loads((ROOT / "05_EXPERIMENTS" / name).read_text(encoding="utf-8"))

    with (ROOT / "02_REGISTRY/claims.csv").open(encoding="utf-8-sig", newline="") as stream:
        claims = {r["claim_id"]: r for r in csv.DictReader(stream)}
    for ident, path, script in [
        ("D0-BH-CAPACITY-A4-001", "BlackHoleCapacity/bh_capacity",
         "vp_black_hole_capacity_a4_witness.py"),
        ("D0-HODGE-001", "FiniteHodgeComplex/finite_hodge", "vp_finite_hodge_complex_core.py"),
        ("D0-NOAXION-001", "FiniteHodgeComplex/no_axion_finite_cochain", "vp_no_axion_finite_cochain.py"),
        ("D0-CRITICAL-COLLAPSE-001", "CriticalCollapseDSS/dss_echo_lattice",
         "vp_critical_collapse_dss_echo_lattice.py"),
    ]:
        summary = read(path + "_summary.json")
        if ident == "D0-CRITICAL-COLLAPSE-001":
            manifest = dss.read_manifest(dss.MANIFEST)
            check_archive_references(manifest["archived_example"],
                                     read("GravityEH/eh_response_manifest.json")["historical_script"])
            if (summary["arxiv"], summary["doi"]) != (dss.ARXIV_ID, dss.DOI):
                raise AssertionError("DSS citations diverged")
            for owner in manifest["lean_owners"]:
                if not (ROOT / "03_FORMALIZATION" / (owner.replace(".", "/") + ".lean")).is_file():
                    raise AssertionError(f"missing Lean module {owner}")
        elif ident == "D0-NOAXION-001":
            manifest = summary
        else:
            manifest = read(path + "_manifest.json")
        cert = manifest.get("cert", manifest.get("cert_script"))
        if (summary["claim_id"] != ident or manifest["claim_id"] != ident
                or claims[ident]["python_cert"] != script or cert != "04_CERTIFICATES/" + script):
            raise AssertionError(f"broken experiment reference {ident}")
        output = subprocess.check_output([sys.executable, "-E", "-B", str(CERTIFICATES / script)],
                                         cwd=ROOT, text=True, timeout=30)
        tokens = [s.split()[0] for s in output.splitlines() if s.startswith(("PASS_", "SKIP_"))]
        if ident == "D0-CRITICAL-COLLAPSE-001":
            expected = dss.STATUS
            if (manifest["notebook_repro"] != "SKIP_DSS_NOTEBOOK_REPRODUCTION_TOOL_REQUIRED"
                    or [t for t in tokens if t.startswith("SKIP_")] != [manifest["notebook_repro"]]):
                raise AssertionError("missing or contradictory DSS notebook skip")
        else:
            expected = tokens[0]
        if (tokens != summary["tokens"] or summary["status"] != expected
                or manifest["status"] != expected):
            raise AssertionError(f"stale experiment result {ident}")
    related = ["D0-SPECTRAL-EINSTEIN-001", "D0-A2-EINSTEIN-DIVERGENCE-OBSTRUCTION-NOGO-001"]
    for suffix in ("manifest", "summary"):
        item = read(f"GravityEH/eh_response_{suffix}.json")
        if (item["related_claim_ids"] != related or any(i not in claims for i in related)
                or {"cert", "cert_script", "status", "tokens"} & item.keys()):
            raise AssertionError("archived Einstein proposal treated as a live certificate")
    print("PASS_EXPERIMENT_REFERENCES")


def check_dss_rejections() -> None:
    import vp_critical_collapse_dss_echo_lattice as dss

    original = dss.read_manifest(dss.MANIFEST)
    raw = json.dumps(original)
    cases = [
        "invalid JSON " + dss.ARXIV_ID, "[]", raw[:-1] + ', "other": NaN}',
        '{"arxiv":"wrong",' + raw[1:],
        json.dumps(dict(original, arxiv="wrong", notes=dss.ARXIV_ID)),
        json.dumps(dict(original, pinned_artifacts=[dss.NOTEBOOK])),
        json.dumps(dict(original, notebook_repro="PASS")),
        json.dumps(dict(original, passport_id="D0-GRAV-DSS-002")),
        json.dumps(dict(original, year=2026.0)),
    ]
    for key in ("arxiv", "doi", "title", "authors", "notebook", "passport_id", "claim_id", "cert_script",
                "source_type", "status", "notebook_repro", "lean_owners", "pinned_artifacts"):
        cases.append(json.dumps({k: v for k, v in original.items() if k != key}))
    with tempfile.TemporaryDirectory(prefix="d0-dss-") as tmp:
        path = Path(tmp) / dss.MANIFEST.name
        for index, payload in enumerate(cases):
            path.write_text(payload, encoding="utf-8")
            try:
                dss.read_manifest(path)
            except ValueError:
                continue
            raise AssertionError(f"accepted DSS mutation {index}")
    print(f"PASS_DSS_FIELD_REJECTIONS cases={len(cases)}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run artifact checks without -O or PYTHONOPTIMIZE")
    check_json_numeric_contract()
    check_experiment_references()
    check_dss_rejections()
    check_stale_artifacts_fail()
    check_wave_plans()
    check_gravity_core_semantics()
