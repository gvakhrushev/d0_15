#!/usr/bin/env python3
"""Fast fixture-repository controls for snapshot isolation and replay failures."""
from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

import run_research_certs as runner
import native_checkpoint_inputs as historical


class ExecutionProfileTest(unittest.TestCase):
    def test_head_blob_receipt_uses_its_declared_historical_commit(self):
        root = Path(__file__).resolve().parents[1]
        cert = runner.CERT_DIR + "/a4d_native_engine_correlated_current_extension_check.py"
        if not (root / cert).exists():
            self.skipTest("historical engine is absent")
        commit = runner.git(root, "rev-parse", "HEAD").decode().strip()
        self.assertEqual(runner.execution_snapshot(root, commit, cert),
                         "0be0e3be90b038198ca012874499b51638d44c06")
        self.assertEqual(runner.execution_snapshot(root, commit, "other.py"), commit)

    def test_receipt_bindings_are_disjoint_and_include_previous_digests(self):
        receipts = runner.receipt_inputs
        for key, bindings in receipts.ENTRYPOINTS.items():
            files = [file for group in bindings.values() for file in group]
            self.assertEqual(len(files), len(set(files)), key)
        for child, parent in [
            ("jones_record_transport", "fibonacci_record_activation"),
            ("full_preparation_fiber", "jones_record_transport"),
        ]:
            checker = receipts.DIR + "a4d_native_" + child + "_check.py"
            targets = set().union(*receipts.ENTRYPOINTS[checker].values())
            for stem in (parent, child):
                self.assertLessEqual(set(receipts.RECEIPTS["a4d_native_" + stem + "_certificate"]),
                                     targets, checker)

    def test_tail_reads_both_parents_without_duplicating_their_inputs(self):
        r = runner.receipt_inputs
        prefix = r.DIR + "a4d_native_"
        key = prefix + "activation_jones_tail_check.py"
        parents = ("fibonacci_record_activation", "jones_record_transport")
        self.assertEqual(set(r.ENTRYPOINTS[key]),
                         {prefix + p + "_certificate.json" for p in parents})
        self.assertEqual(set().union(*r.ENTRYPOINTS[key].values()), set().union(
            *(r.RECEIPTS["a4d_native_" + p + "_certificate"] for p in parents)))

    def test_partition_receipt_checks_the_exact_original_git_blob(self):
        r = runner.receipt_inputs
        root = Path(__file__).resolve().parents[1]
        name = r.DIR + "a4d_native_partition_corrected_branch_info"
        cert = name + "_check.py"
        receipt = name + "_certificate.json"
        path = "03_FORMALIZATION/D0/Core/BornFiniteEffects.lean"
        original = lambda p: r.archived(root, p)
        expected = original(path)
        self.assertEqual(list(r.verified_sources(cert, original, original)),
                         [(receipt, original(receipt), path, expected)])
        def altered(p):
            return expected + b"\n" if p == path else original(p)
        with self.assertRaisesRegex(ValueError, "Git blob pin"):
            list(r.verified_sources(cert, original, altered))

    def test_scene_heat_and_phase_use_the_live_composition_interface(self):
        # The historical receipt also pins a particular Book 02 and Python blob.
        # Test the maintained entry points separately without any overlay.
        root = Path(__file__).resolve().parents[1]
        cert = runner.CERT_DIR + "/a4d_native_scene_af_metric_refinement_check.py"
        self.assertIn(cert, runner.receipt_inputs.ENTRYPOINTS)
        receipt = cert.removesuffix("_check.py") + "_certificate.json"
        self.assertEqual(json.loads((root / receipt).read_text())["new_Lean_propositions"], 0)
        import check_native_checkpoint_compatibility as current
        self.assertNotIn(cert.removesuffix("_check.py") + ".lean", current.receipt_proofs())
        for mode, label in (("--heat-only", "PASS_AF_HEAT_CONTROLS 121"),
                            ("--phase-only", "PASS_AF_PHASE_CONTROLS 136")):
            with self.subTest(mode=mode):
                result = subprocess.run([sys.executable, "-I", "-B", cert, mode], cwd=root,
                                        capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(label, result.stdout)

    def test_native_axioms_are_scoped_to_their_original_proofs(self):
        import check_native_checkpoint_compatibility as current
        original = current.historical.CERT + "a4d_native_af_hodge_expansion_boundary.lean"
        self.assertTrue(current.native_dependencies(original))
        self.assertEqual(current.native_dependencies("any_other_capsule.lean"), set())
        self.assertNotIn("sorryAx", current.native_dependencies(original))
        self.assertEqual(current.dependencies("result depends on axioms: [propext,\n sorryAx]"),
                         {"propext", "sorryAx"})

    def test_profiles_apply_only_to_the_exact_pinned_checkers(self):
        root = Path(__file__).resolve().parents[1]
        for name, timeout, backend in (
            ("a4d_native_pure_field_check.py", 1200, None),
            ("a4d_y232_amplitude_exception_root_check.py", 1200, None),
            ("a4d_native_golden_channel_endogenous_preparation_check.py", 1200, None),
            ("a4d_diagonal_microstructure_connection_stationary_slow_lift_check.py", 1200, None),
            ("a4d_y232_designated_warp_amplitude_generic_check.py", 1200, None),
            ("a4d_y232_firstslow_laurent_scale_check.py", 1200, None),
            ("a4d_resolved_curved_stationary_e2_support7_main_branch_check.py", 1200, None),
            ("a4d_resolved_curved_stationary_e2_stationarity_deg_reduce_check.py", 1200, None),
            ("a4d_resolved_curved_stationary_e2_role01_e3_ka_affine4_check.py", 1200, None),
            ("a4d_resolved_curved_stationary_e2_kernel_field_rank_affine4_check.py", 1200, None),
            ("a4d_resolved_curved_stationary_e2_stationarity_polys_check.py", 1200, None),
            ("a4d_resolved_curved_stationary_e2_lean_nf_du1_subqr8_check.py", 1200, None),
            ("a4d_resolved_curved_stationary_f4_check.py", 1800, None),
            ("a4d_native_golden_channel_hs_contraction_check.py", 600, "python"),
        ):
            path = runner.CERT_DIR + "/" + name
            if not (root / path).exists():
                continue
            source = (root / path).read_text(encoding="utf-8")
            seconds, env = runner.execution_profile(path, source)
            self.assertEqual(seconds, timeout)
            self.assertEqual(env.get("SYMPY_GROUND_TYPES"), backend)
            changed_seconds, changed_env = runner.execution_profile(path, source + "\n")
            self.assertEqual(changed_seconds, runner.certificate_timeout(source + "\n"))
            self.assertNotIn("SYMPY_GROUND_TYPES", changed_env)

    def test_f4_cache_is_bound_to_exact_owner_and_present_helper(self):
        root = Path(__file__).resolve().parents[1]
        cert = runner.CERT_DIR + "/a4d_resolved_curved_stationary_f4_check.py"
        source = (root / cert).read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            sandbox = Path(temp)
            command, mode = runner.certificate_command(sandbox, cert, source)
            self.assertIsNone(mode)
            self.assertEqual(command[-1], str(sandbox / cert))
            helper = sandbox / "tools/replay_f4_cached.py"
            helper.parent.mkdir()
            helper.write_text("fixture")
            command, mode = runner.certificate_command(sandbox, cert, source)
            self.assertEqual(mode, "PINNED_F4_EXACT_MEMOIZATION")
            self.assertEqual(command[-1], str(helper))
            self.assertIsNone(runner.certificate_command(sandbox, cert, source + "\n")[1])
            self.assertIsNone(runner.certificate_command(sandbox, "other.py", source)[1])

    def test_live_lean_cache_is_isolated_and_requires_matching_inputs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, sandbox = root / "source", root / "sandbox"
            for base in (source, sandbox):
                (base / "03_FORMALIZATION").mkdir(parents=True)
                for name in ("lean-toolchain", "lake-manifest.json", "lakefile.lean"):
                    (base / "03_FORMALIZATION" / name).write_text(name)
            cache = source / "03_FORMALIZATION/.lake"
            cache.mkdir()
            (cache / "witness").write_text("original")
            cert = runner.CERT_DIR + "/a4d_native_shift_readout_refinement_check.py"
            self.assertFalse(runner.prepare_lean_cache(source, sandbox, "other.py"))
            (sandbox / "03_FORMALIZATION/lean-toolchain").write_text("other")
            with self.assertRaisesRegex(ValueError, "does not match"):
                runner.prepare_lean_cache(source, sandbox, cert)
            (sandbox / "03_FORMALIZATION/lean-toolchain").write_text("lean-toolchain")
            self.assertTrue(runner.prepare_lean_cache(source, sandbox, cert))
            (sandbox / "03_FORMALIZATION/.lake/witness").write_text("changed")
            self.assertEqual((cache / "witness").read_text(), "original")


class ReplayTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="d0-replay-tests-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "user.name", "Replay fixture")
        (self.repo / "tracked.txt").write_text("original\n")
        self.cert_dir = self.repo / runner.CERT_DIR
        self.cert_dir.mkdir(parents=True)
        self.commit()

    def git(self, *args: str) -> str:
        return runner.git(self.repo, *args).decode().strip()

    def commit(self) -> str:
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def certificate(self, name: str, body: str) -> str:
        path = self.cert_dir / name
        path.write_text(body, encoding="utf-8")
        return str(path.relative_to(self.repo))

    def run_one(self, name: str, body: str) -> tuple[dict, Path]:
        cert = self.certificate(name, body)
        commit = self.commit()
        logs = self.root / f"logs-{name}"
        logs.mkdir()
        result = runner.run_certificate(self.repo, commit, cert, logs)
        # Only the source fixture checkout survives, including on failure.
        self.assertEqual(self.git("worktree", "list", "--porcelain").count("worktree "), 1)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual((self.repo / "tracked.txt").read_text(), "original\n")
        return result, Path(result["logs"])

    def receipt_replay(self, change=""):
        """A real Git revision, one pinned input and one live input."""
        binding = runner.receipt_inputs
        checker = self.cert_dir / "finite_check.py"
        receipt = self.cert_dir / "finite_results.json"
        module = self.repo / binding.MODULE
        module.parent.mkdir()
        module.write_text("fixture")
        path = "03_FORMALIZATION/D0/Finite.lean"
        source = self.repo / path
        source.parent.mkdir(parents=True)
        source.write_text("pinned")
        sha = binding.digest(source.read_bytes()) if change != "pin" else "0" * 64
        receipt.write_text(json.dumps({"inputs": {path: sha}}))
        body = ("from pathlib import Path\n"
                f"p = Path({path!r})\n"
                "assert p.read_text() == 'pinned'\n"
                "assert Path('tracked.txt').read_text() == 'current'\n")
        if change == "write":
            body += "p.write_text('mutated')\n"
        checker.write_text(body)
        ref = self.commit()
        source.write_text("maintained")
        (self.repo / "tracked.txt").write_text("current")
        if change in {"checker", "receipt"}:
            target = checker if change == "checker" else receipt
            target.write_text(target.read_text() + "\n")
        head = self.commit()
        cert = checker.relative_to(self.repo).as_posix()
        rule = {cert: {receipt.relative_to(self.repo).as_posix(): (path,)}}
        with patch.object(binding, "REVISION", ref), patch.object(binding, "ENTRYPOINTS", rule):
            result = runner.run_certificate(self.repo, head, cert, self.root / "receipt-logs")
            if not change:
                import research_input_closure
                selected = research_input_closure.select(self.repo, head, ref)["selected"]
                self.assertIn("historical-receipt-input-binding", selected[0]["reasons"])
        self.assertEqual(source.read_text(), "maintained")
        self.assertEqual(self.git("status", "--porcelain"), "")
        return result

    def test_receipt_replay_reads_only_bound_source_and_logs_both_hashes(self):
        result = self.receipt_replay()
        self.assertEqual(result["status"], "PASS", result)
        self.assertFalse(result["historical_receipt_input_mutation"])
        evidence = Path(result["logs"]) / "historical-receipt-inputs.json"
        original, = json.loads(evidence.read_text())["inputs"]
        self.assertEqual(original["maintained_sha256"], runner.receipt_inputs.digest(b"maintained"))
        self.assertEqual(original["historical_sha256"], runner.receipt_inputs.digest(b"pinned"))

    def test_receipt_does_not_cover_edited_checker(self):
        self.assertEqual(self.receipt_replay("checker")["status"], "ERROR")

    def test_receipt_cannot_be_edited(self):
        self.assertEqual(self.receipt_replay("receipt")["status"], "ERROR")

    def test_receipt_pin_must_equal_historical_file(self):
        self.assertEqual(self.receipt_replay("pin")["status"], "ERROR")

    def test_historical_source_write_is_detected(self):
        result = self.receipt_replay("write")
        self.assertTrue(result["historical_receipt_input_mutation"])
        self.assertEqual(result["status"], "MUTATION")

    def test_exit_failure_preserves_both_output_streams(self) -> None:
        result, logs = self.run_one("failure.py", "import os\nos.write(1, b'out\\x00\\n')\nos.write(2, b'err\\xff\\n')\nraise SystemExit(7)\n")
        self.assertEqual((result["status"], result["returncode"]), ("FAIL", 7), result)
        self.assertEqual((logs / "stdout.log").read_bytes(), b"out\x00\n")
        self.assertEqual((logs / "stderr.log").read_bytes(), b"err\xff\n")

    def test_timeout_keeps_output_and_removes_worktree(self) -> None:
        with patch.object(runner, "certificate_timeout", return_value=0.15):
            result, logs = self.run_one("slow.py", "import time\nprint('before timeout', flush=True)\ntime.sleep(30)\n")
        self.assertEqual((result["status"], result["returncode"]), ("TIMEOUT", 124))
        self.assertIn(b"before timeout", (logs / "stdout.log").read_bytes())

    def test_tracked_and_index_mutations_fail_with_diagnostics(self) -> None:
        for staged in (False, True):
            with self.subTest(staged=staged):
                body = "from pathlib import Path\nPath('tracked.txt').write_text('changed\\n')\n"
                if staged:
                    body += "import subprocess\nsubprocess.run(['git', 'add', 'tracked.txt'], check=True)\n"
                result, logs = self.run_one(f"mutate_{int(staged)}.py", body)
                self.assertEqual(result["status"], "MUTATION")
                self.assertEqual(result["execution_status"], "PASS")
                self.assertIn(b"changed", (logs / "tracked.patch").read_bytes())
                self.assertTrue((logs / "tracked-status.txt").read_bytes())
                if staged:
                    self.assertIn(b"changed", (logs / "index.patch").read_bytes())

    def test_committing_a_mutation_cannot_hide_it(self) -> None:
        result, logs = self.run_one("commit.py", "import subprocess\nfrom pathlib import Path\nPath('tracked.txt').write_text('committed change\\n')\nsubprocess.run(['git', 'add', '.'], check=True)\nsubprocess.run(['git', 'commit', '-qm', 'hidden mutation'], check=True)\n")
        self.assertEqual(result["status"], "MUTATION")
        self.assertNotEqual(result["head_after"], result["commit"])
        self.assertIn(b"committed change", (logs / "tracked.patch").read_bytes())

    def test_worktree_changes_are_serialized_even_on_certificate_failure(self) -> None:
        original_git = runner.git
        operations = []

        def observe(repo, *args):
            if args[:2] in (("worktree", "add"), ("worktree", "remove")):
                operations.append((args[1], runner._WORKTREE_LOCK.locked()))
            return original_git(repo, *args)

        with patch.object(runner, "git", observe):
            result, _ = self.run_one("fail.py", "raise SystemExit(7)\n")
        self.assertEqual((result["status"], result["returncode"]), ("FAIL", 7), result)
        self.assertEqual(operations, [("add", True), ("remove", True)])
        self.assertFalse(runner._WORKTREE_LOCK.locked())

    def test_cancelled_waiter_does_not_register_a_worktree(self) -> None:
        cert = self.certificate("waiting.py", "raise SystemExit(1)\n")
        commit = self.commit()
        cancelled = threading.Event()

        @contextlib.contextmanager
        def cancel_before_checkout():
            cancelled.set()
            yield

        with patch.object(runner, "_WORKTREE_LOCK", cancel_before_checkout()), \
                patch.object(runner, "git", wraps=runner.git) as calls:
            result = runner.run_certificate(self.repo, commit, cert, self.root / "logs", cancelled)
        self.assertEqual(result["status"], "CANCELLED", result)
        self.assertFalse(any(call.args[1:3] == ("worktree", "add") for call in calls.call_args_list))

    def test_parallel_generators_have_independent_products(self) -> None:
        barrier = self.root / "barrier"
        barrier.mkdir()
        certs = []
        for name, partner in (("a", "b"), ("b", "a")):
            body = (
                "from pathlib import Path\nimport time\n"
                "with open('common-product.json', 'x') as output: output.write('isolated')\n"
                f"barrier = Path({str(barrier)!r})\n"
                f"(barrier / {name!r}).touch()\n"
                "deadline = time.monotonic() + 3\n"
                f"while not (barrier / {partner!r}).exists():\n"
                "    assert time.monotonic() < deadline, 'not parallel'\n"
                "    time.sleep(0.01)\n"
                "print('parallel isolated pass')\n"
            )
            certs.append(self.certificate(f"{name}.py", body))
        commit = self.commit()
        logs = self.root / "parallel-logs"
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            results = runner.replay(self.repo, commit, certs, 2, logs)
        self.assertEqual([result["status"] for result in results], ["PASS", "PASS"], results)
        self.assertFalse((self.repo / "common-product.json").exists())
        self.assertEqual(json.loads((logs / "results.json").read_text())["commit"], commit)
        self.assertEqual(self.git("worktree", "list", "--porcelain").count("worktree "), 1)

    def test_selection_and_execution_use_exact_committed_snapshot(self) -> None:
        base = self.git("rev-parse", "HEAD")
        cert = self.certificate("snapshot.py", "print('committed snapshot')\n")
        commit = self.commit()
        (self.cert_dir / "snapshot.py").write_text("raise RuntimeError('working edit')\n")
        self.certificate("untracked.py", "raise RuntimeError('untracked')\n")
        self.assertEqual(runner.select_certificates(self.repo, commit, base), [cert])
        self.assertEqual(runner.select_certificates(self.repo, commit, None), [cert])
        logs = self.root / "snapshot-logs"
        logs.mkdir()
        result = runner.run_certificate(self.repo, commit, cert, logs)
        self.assertEqual(result["status"], "PASS")
        self.assertIn(b"committed snapshot", (Path(result["logs"]) / "stdout.log").read_bytes())

    def historical_fixture(self, body: str) -> tuple[str, dict]:
        real = Path(__file__).resolve().parents[1]
        manifest = json.loads((real / historical.MANIFEST).read_text())
        paths = ({historical.MANIFEST, historical.SNAPSHOT, historical.TARGET,
                  historical.REPORT_SNAPSHOT, historical.REPORT_TARGET}
                 | set(manifest["entrypoints"]) | set(manifest["receipts"])
                 | set(manifest["compatibility_capsules"]) | historical.REPORT_RECEIPTS
                 | historical.REPORT_ENTRYPOINTS | {historical.SUPPORT_MANIFEST}
                 | set(historical.SUPPORT_INPUTS)
                 | {item["snapshot_path"] for item in historical.SUPPORT_INPUTS.values()})
        for name in paths:
            target = self.repo / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((real / name).read_bytes())
        name = "a4d_native_history_action_check.py"
        entry = historical.CERT + name
        (self.repo / entry).write_text(body)
        manifest["entrypoints"][entry]["sha256"] = historical.sha(body.encode())
        manifest["report_input"]["entrypoint_sha256"][entry] = historical.sha(body.encode())
        (self.repo / historical.MANIFEST).write_text(json.dumps(manifest))
        return name, manifest

    def historical_body(self) -> str:
        return ("from pathlib import Path\nimport hashlib\n"
                f"assert hashlib.sha256(Path({historical.TARGET!r}).read_bytes()).hexdigest() == {historical.SOURCE_SHA256!r}\n"
                f"assert hashlib.sha256(Path({historical.REPORT_TARGET!r}).read_bytes()).hexdigest() == {historical.REPORT_SHA256!r}\n"
                "print('executed declared historical input')\n")

    def test_scoped_historical_input_is_logged_and_never_changes_main(self) -> None:
        body = self.historical_body()
        name, _ = self.historical_fixture(body)
        maintained = (self.repo / historical.TARGET).read_bytes()
        report_maintained = (self.repo / historical.REPORT_TARGET).read_bytes()
        result, logs = self.run_one(name, body)
        self.assertEqual(result["status"], "PASS", result)
        self.assertFalse(result["tracked_mutation"])
        self.assertFalse(result["historical_input_mutation"])
        self.assertEqual((self.repo / historical.TARGET).read_bytes(), maintained)
        self.assertEqual((self.repo / historical.REPORT_TARGET).read_bytes(), report_maintained)
        evidence = json.loads((logs / "historical-input.json").read_text())
        self.assertEqual(evidence["historical_sha256"], historical.SOURCE_SHA256)
        self.assertEqual(evidence["maintained_sha256"], historical.sha(maintained))
        self.assertIn("NOT_CURRENT_SOURCE_PROOF", evidence["mode"])
        self.assertEqual(evidence["report_input"]["historical_sha256"], historical.REPORT_SHA256)
        self.assertEqual(evidence["report_input"]["maintained_sha256"], historical.sha(report_maintained))
        self.assertEqual(evidence["report_input"]["mode"], "HISTORICAL_REPORT_INPUT_NOT_CURRENT_ROUTE")

    def test_historical_snapshot_corruption_fails_before_execution(self) -> None:
        body = self.historical_body()
        name, _ = self.historical_fixture(body)
        (self.repo / historical.SNAPSHOT).write_text("wrong source\n")
        result, logs = self.run_one(name, body)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("snapshot hash mismatch", result["error"])
        self.assertFalse((logs / "stdout.log").exists())

    def test_historical_undeclared_target_is_rejected(self) -> None:
        body = self.historical_body()
        name, manifest = self.historical_fixture(body)
        manifest["target_path"] = "tracked.txt"
        (self.repo / historical.MANIFEST).write_text(json.dumps(manifest))
        result, _ = self.run_one(name, body)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("scope, source or path", result["error"])

    def test_historical_entrypoint_mismatch_is_rejected(self) -> None:
        body = self.historical_body()
        name, _ = self.historical_fixture(body)
        result, _ = self.run_one(name, body + "# altered entrypoint\n")
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("entrypoint binding mismatch", result["error"])

    def test_historical_receipt_mismatch_is_rejected(self) -> None:
        body = self.historical_body()
        name, _ = self.historical_fixture(body)
        receipt = sorted(historical.RECEIPTS)[0]
        (self.repo / receipt).write_text("{}\n")
        result, _ = self.run_one(name, body)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("artifact binding mismatch", result["error"])

    def test_historical_overlay_mutation_is_not_hidden_by_restoration(self) -> None:
        body = self.historical_body() + f"Path({historical.TARGET!r}).write_text('mutated source\\n')\n"
        name, _ = self.historical_fixture(body)
        maintained = (self.repo / historical.TARGET).read_bytes()
        report_maintained = (self.repo / historical.REPORT_TARGET).read_bytes()
        result, logs = self.run_one(name, body)
        self.assertEqual(result["status"], "MUTATION")
        self.assertTrue(result["historical_input_mutation"])
        self.assertIn(b"mutated source", (logs / "tracked.patch").read_bytes())
        self.assertNotIn(historical.REPORT_TARGET.encode(), (logs / "tracked.patch").read_bytes())
        self.assertEqual((self.repo / historical.TARGET).read_bytes(), maintained)
        self.assertEqual((self.repo / historical.REPORT_TARGET).read_bytes(), report_maintained)

    def test_historical_report_snapshot_corruption_fails_before_execution(self) -> None:
        body = self.historical_body()
        name, _ = self.historical_fixture(body)
        (self.repo / historical.REPORT_SNAPSHOT).write_text("wrong report\n")
        result, logs = self.run_one(name, body)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("report snapshot hash mismatch", result["error"])
        self.assertFalse((logs / "stdout.log").exists())

    def test_historical_report_extra_entrypoint_is_rejected(self) -> None:
        body = self.historical_body()
        name, manifest = self.historical_fixture(body)
        manifest["report_input"]["entrypoints"][historical.CERT + "undeclared_check.py"] = sorted(historical.REPORT_RECEIPTS)[0]
        (self.repo / historical.MANIFEST).write_text(json.dumps(manifest))
        result, _ = self.run_one(name, body)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("report scope, source, path or entrypoint set", result["error"])

    def test_historical_report_undeclared_target_is_rejected(self) -> None:
        body = self.historical_body()
        name, manifest = self.historical_fixture(body)
        manifest["report_input"]["target_path"] = "tracked.txt"
        (self.repo / historical.MANIFEST).write_text(json.dumps(manifest))
        result, _ = self.run_one(name, body)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("report scope, source, path or entrypoint set", result["error"])

    def test_historical_report_receipt_mismatch_is_rejected(self) -> None:
        body = self.historical_body()
        name, _ = self.historical_fixture(body)
        (self.repo / sorted(historical.REPORT_RECEIPTS)[0]).write_text("{}\n")
        result, _ = self.run_one(name, body)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("report receipt binding mismatch", result["error"])

    def test_historical_report_overlay_mutation_is_not_hidden_by_restoration(self) -> None:
        body = self.historical_body() + f"Path({historical.REPORT_TARGET!r}).write_text('mutated report\\n')\n"
        name, _ = self.historical_fixture(body)
        maintained = (self.repo / historical.TARGET).read_bytes()
        report_maintained = (self.repo / historical.REPORT_TARGET).read_bytes()
        result, logs = self.run_one(name, body)
        self.assertEqual(result["status"], "MUTATION")
        self.assertTrue(result["historical_input_mutation"])
        self.assertIn(b"mutated report", (logs / "tracked.patch").read_bytes())
        self.assertNotIn(historical.TARGET.encode(), (logs / "tracked.patch").read_bytes())
        self.assertEqual((self.repo / historical.TARGET).read_bytes(), maintained)
        self.assertEqual((self.repo / historical.REPORT_TARGET).read_bytes(), report_maintained)

    def test_source_only_entry_does_not_receive_historical_report(self) -> None:
        self.historical_fixture(self.historical_body())
        name = "a4d_native_history_field_coupling_check.py"
        entry = historical.CERT + name
        current = historical.sha((self.repo / historical.REPORT_TARGET).read_bytes())
        body = ("from pathlib import Path\nimport hashlib\n"
                f"assert hashlib.sha256(Path({historical.TARGET!r}).read_bytes()).hexdigest() == {historical.SOURCE_SHA256!r}\n"
                f"assert hashlib.sha256(Path({historical.REPORT_TARGET!r}).read_bytes()).hexdigest() == {current!r}\n")
        manifest = json.loads((self.repo / historical.MANIFEST).read_text())
        manifest["entrypoints"][entry]["sha256"] = historical.sha(body.encode())
        (self.repo / historical.MANIFEST).write_text(json.dumps(manifest))
        result, _ = self.run_one(name, body)
        self.assertEqual(result["status"], "PASS", result)
        self.assertNotIn("report_input", result["historical_input"])

    def historical_support_fixture(self, name: str, tail: str = "") -> str:
        self.historical_fixture(self.historical_body())
        entry = historical.CERT + name
        body = ("from pathlib import Path\nimport hashlib\n"
                f"assert hashlib.sha256(Path({historical.TARGET!r}).read_bytes()).hexdigest() == {historical.SOURCE_SHA256!r}\n")
        for target, binding in historical.SUPPORT_INPUTS.items():
            expected = (binding["snapshot_sha256"] if target in historical.SUPPORT_BINDINGS.get(entry, [])
                        else historical.sha((self.repo / target).read_bytes()))
            body += f"assert hashlib.sha256(Path({target!r}).read_bytes()).hexdigest() == {expected!r}\n"
        body += "print('checked scoped support inputs')\n" + tail
        manifest = json.loads((self.repo / historical.MANIFEST).read_text())
        manifest["entrypoints"][entry]["sha256"] = historical.sha(body.encode())
        if entry in historical.REPORT_ENTRYPOINTS:
            manifest["report_input"]["entrypoint_sha256"][entry] = historical.sha(body.encode())
        (self.repo / historical.MANIFEST).write_text(json.dumps(manifest))
        return body

    def test_support_overlay_is_scoped_to_exactly_three_consumers(self) -> None:
        entries = sorted(historical.SUPPORT_ENTRYPOINTS) + [historical.CERT + "a4d_native_history_action_check.py"]
        self.assertEqual(len(historical.SUPPORT_ENTRYPOINTS), 3)
        for entry in entries:
            with self.subTest(entry=entry):
                name = Path(entry).name
                body = self.historical_support_fixture(name)
                maintained = {p: (self.repo / p).read_bytes() for p in historical.SUPPORT_INPUTS}
                result, logs = self.run_one(name, body)
                self.assertEqual(result["status"], "PASS", result)
                evidence = json.loads((logs / "historical-input.json").read_text())
                inputs = evidence.get("support_inputs", [])
                self.assertEqual([x["target_path"] for x in inputs], historical.SUPPORT_BINDINGS.get(entry, []))
                for target, before in maintained.items():
                    self.assertEqual((self.repo / target).read_bytes(), before)
                for item in inputs:
                    self.assertEqual(item["source_head"], historical.SUPPORT_SOURCE_HEAD)
                    self.assertEqual(item["maintained_sha256"], historical.sha(maintained[item["target_path"]]))
                self.assertFalse(result["historical_input_mutation"])

    def test_support_overlay_recursive_mutation_is_exposed_and_not_overwritten(self) -> None:
        name = "a4d_native_prepared_action_check.py"
        targets = historical.SUPPORT_BINDINGS[historical.CERT + name]
        tail = "".join(f"Path({target!r}).write_text('mutated support {index}\\n')\n"
                       for index, target in enumerate(targets))
        body = self.historical_support_fixture(name, tail)
        maintained = {p: (self.repo / p).read_bytes() for p in targets}
        result, logs = self.run_one(name, body)
        self.assertEqual(result["status"], "MUTATION", result)
        self.assertTrue(result["historical_input_mutation"])
        patch = (logs / "tracked.patch").read_bytes()
        for index, target in enumerate(targets):
            self.assertIn(f"mutated support {index}".encode(), patch)
            self.assertEqual((self.repo / target).read_bytes(), maintained[target])
        self.assertNotIn(historical.TARGET.encode(), patch)

    def test_support_snapshot_and_reinterpreted_entrypoint_are_rejected(self) -> None:
        self.historical_fixture(self.historical_body())
        manifest_path = self.repo / historical.SUPPORT_MANIFEST
        original_manifest = manifest_path.read_bytes()
        for entry_change in (False, True):
            with self.subTest(entry_change=entry_change):
                if entry_change:
                    data = json.loads(original_manifest)
                    data["entrypoints"][historical.CERT + "a4d_native_history_action_check.py"] = []
                    manifest_path.write_text(json.dumps(data))
                    with self.assertRaisesRegex(ValueError, "source, paths or entrypoint set"):
                        historical.validate(self.repo)
                    manifest_path.write_bytes(original_manifest)
                else:
                    snapshot = self.repo / next(iter(historical.SUPPORT_INPUTS.values()))["snapshot_path"]
                    original = snapshot.read_bytes()
                    snapshot.write_bytes(original + b"\n")
                    with self.assertRaisesRegex(ValueError, "support snapshot hash mismatch"):
                        historical.validate(self.repo)
                    snapshot.write_bytes(original)

    def test_support_binding_change_selects_exactly_three_consumers(self) -> None:
        import research_input_closure as closure
        self.historical_fixture(self.historical_body())
        base = self.commit()
        snapshot = self.repo / next(iter(historical.SUPPORT_INPUTS.values()))["snapshot_path"]
        snapshot.write_bytes(snapshot.read_bytes() + b"\n")
        report = closure.select(self.repo, self.commit(), base)
        bound = {row["certificate"] for row in report["selected"]
                 if "historical-support-input-binding" in row["reasons"]}
        self.assertEqual(bound, historical.SUPPORT_ENTRYPOINTS)

    def test_pre_support_main_snapshot_requires_exact_original_inputs(self) -> None:
        self.historical_fixture(self.historical_body())
        (self.repo / historical.SUPPORT_MANIFEST).unlink()
        with self.assertRaisesRegex(ValueError, "support manifest required"):
            historical.validate(self.repo)
        for target, binding in historical.SUPPORT_INPUTS.items():
            (self.repo / target).write_bytes((self.repo / binding["snapshot_path"]).read_bytes())
        historical.validate(self.repo)
        overlay = historical.apply(self.repo, historical.CERT + "a4d_native_prepared_action_check.py")
        self.assertNotIn("support_inputs", overlay.provenance)
        self.assertFalse(overlay.restore())

    def historical_report_only_fixture(self, tail: str = "") -> tuple[str, str]:
        real = Path(__file__).resolve().parents[1]
        manifest = json.loads((real / historical.MANIFEST).read_text())
        paths = ({historical.MANIFEST, historical.REPORT_SNAPSHOT, historical.REPORT_TARGET}
                 | historical.REPORT_RECEIPTS | historical.REPORT_ENTRYPOINTS)
        for name in paths:
            target = self.repo / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((real / name).read_bytes())
        # No historical Quantum snapshot, capsules or action declarations exist.
        maintained = self.repo / historical.TARGET
        maintained.parent.mkdir(parents=True, exist_ok=True)
        maintained.write_text("unrelated maintained Quantum fixture\n")
        name = "a4d_native_time_field_intertwiner_check.py"
        entry = historical.CERT + name
        body = ("from pathlib import Path\nimport hashlib\n"
                f"assert hashlib.sha256(Path({historical.REPORT_TARGET!r}).read_bytes()).hexdigest() == {historical.REPORT_SHA256!r}\n"
                f"assert Path({historical.TARGET!r}).read_text() == 'unrelated maintained Quantum fixture\\n'\n"
                "print('executed report-only input')\n" + tail)
        (self.repo / entry).write_text(body)
        manifest["report_input"]["entrypoint_sha256"][entry] = historical.sha(body.encode())
        (self.repo / historical.MANIFEST).write_text(json.dumps(manifest))
        return name, body

    def test_report_only_entry_never_reads_or_overlays_quantum_inputs(self) -> None:
        name, body = self.historical_report_only_fixture()
        maintained = (self.repo / historical.REPORT_TARGET).read_bytes()
        result, logs = self.run_one(name, body)
        self.assertEqual(result["status"], "PASS", result)
        self.assertFalse(result["tracked_mutation"])
        self.assertFalse(result["historical_input_mutation"])
        self.assertFalse((self.repo / historical.SNAPSHOT).exists())
        self.assertEqual((self.repo / historical.REPORT_TARGET).read_bytes(), maintained)
        evidence = json.loads((logs / "historical-input.json").read_text())
        self.assertEqual(evidence["mode"], "HISTORICAL_REPORT_INPUT_NOT_CURRENT_ROUTE")
        self.assertEqual(evidence["target_path"], historical.REPORT_TARGET)
        self.assertEqual(evidence["historical_sha256"], historical.REPORT_SHA256)
        self.assertNotIn("current_source_compilation", evidence)
        self.assertNotIn("report_input", evidence)

    def test_report_only_mutation_is_not_hidden_by_restoration(self) -> None:
        name, body = self.historical_report_only_fixture(
            f"Path({historical.REPORT_TARGET!r}).write_text('mutated report-only input\\n')\n")
        result, logs = self.run_one(name, body)
        self.assertEqual(result["status"], "MUTATION", result)
        self.assertTrue(result["historical_input_mutation"])
        self.assertIn(b"mutated report-only input", (logs / "tracked.patch").read_bytes())
        self.assertNotIn(historical.TARGET.encode(), (logs / "tracked.patch").read_bytes())

    def test_report_only_entrypoint_change_fails_before_execution(self) -> None:
        name, body = self.historical_report_only_fixture()
        result, logs = self.run_one(name, body + "# unbound change\n")
        self.assertEqual(result["status"], "ERROR", result)
        self.assertIn("report entrypoint binding mismatch", result["error"])
        self.assertFalse((logs / "stdout.log").exists())

    def test_report_only_ledger_change_fails_before_execution(self) -> None:
        name, body = self.historical_report_only_fixture()
        receipt = historical.REPORT_BINDINGS[historical.CERT + name]
        (self.repo / receipt).write_text("{}\n")
        result, logs = self.run_one(name, body)
        self.assertEqual(result["status"], "ERROR", result)
        self.assertIn("report receipt binding mismatch", result["error"])
        self.assertFalse((logs / "stdout.log").exists())

    def test_report_only_execution_failure_is_preserved(self) -> None:
        name, body = self.historical_report_only_fixture("raise SystemExit(7)\n")
        result, _ = self.run_one(name, body)
        self.assertEqual((result["status"], result["returncode"]), ("FAIL", 7), result)
        self.assertFalse(result["tracked_mutation"])

    def test_undeclared_consumer_uses_maintained_source(self) -> None:
        self.historical_fixture(self.historical_body())
        current = historical.sha((self.repo / historical.TARGET).read_bytes())
        body = ("from pathlib import Path\nimport hashlib\n"
                f"assert hashlib.sha256(Path({historical.TARGET!r}).read_bytes()).hexdigest() == {current!r}\n")
        result, _ = self.run_one("undeclared_consumer.py", body)
        self.assertEqual(result["status"], "PASS")
        self.assertNotIn("historical_input", result)

    def test_changed_action_floor_cannot_pass_as_current_compatibility(self) -> None:
        body = self.historical_body()
        name, _ = self.historical_fixture(body)
        target = self.repo / historical.TARGET
        target.write_text(target.read_text().replace("def S_min : ℝ := 1", "def S_min : ℝ := 2"))
        result, _ = self.run_one(name, body)
        self.assertEqual(result["status"], "ERROR")
        self.assertIn("action interface changed", result["error"])

    def test_historical_binding_change_adds_consumers_to_normal_selection(self) -> None:
        import research_input_closure as closure
        self.historical_fixture(self.historical_body())
        base = self.commit()
        snapshot = self.repo / historical.SNAPSHOT
        snapshot.write_bytes(snapshot.read_bytes() + b"\n")
        head = self.commit()
        report = closure.select(self.repo, head, base)
        selected = {row["certificate"]: row for row in report["selected"]}
        for entry in historical.ENTRYPOINTS:
            self.assertIn(entry, selected)
            self.assertIn("historical-input-binding", selected[entry]["reasons"])

    def test_report_binding_selection_reason_is_scoped_to_its_three_consumers(self) -> None:
        import research_input_closure as closure
        self.historical_fixture(self.historical_body())
        base = self.commit()
        snapshot = self.repo / historical.REPORT_SNAPSHOT
        snapshot.write_bytes(snapshot.read_bytes() + b"\n")
        report = closure.select(self.repo, self.commit(), base)
        bound = {row["certificate"] for row in report["selected"]
                 if "historical-report-input-binding" in row["reasons"]}
        self.assertEqual(bound, historical.REPORT_ENTRYPOINTS)

    def test_report_only_consumer_is_selected_when_binding_manifest_changes(self) -> None:
        import research_input_closure as closure
        name, _ = self.historical_report_only_fixture()
        base = self.commit()
        manifest = self.repo / historical.MANIFEST
        manifest.write_bytes(manifest.read_bytes() + b"\n")
        report = closure.select(self.repo, self.commit(), base)
        selected = {row["certificate"]: row for row in report["selected"]}
        entry = historical.CERT + name
        self.assertIn("historical-report-input-binding", selected[entry]["reasons"])
        self.assertNotIn("historical-input-binding", selected[entry]["reasons"])
        self.assertNotIn(entry, historical.ENTRYPOINTS)
        self.assertEqual(len(historical.ENTRYPOINTS), 11)

    def test_cli_failure_is_nonzero_and_logs_the_checked_commit(self) -> None:
        self.certificate("failed.py", "raise SystemExit(9)\n")
        commit = self.commit()
        logs = self.root / "cli-logs"
        result = subprocess.run([sys.executable, str(Path(runner.__file__).resolve()),
                                 "--repo", str(self.repo), "--ref", commit, "--all", "--log-dir", str(logs)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(json.loads((logs / "results.json").read_text())["commit"], commit)

    def test_deleted_certificates_are_excluded_and_renames_use_new_path(self) -> None:
        self.certificate("old.py", "print('old')\n")
        self.certificate("deleted.py", "print('deleted')\n")
        base = self.commit()
        self.git("mv", f"{runner.CERT_DIR}/old.py", f"{runner.CERT_DIR}/renamed.py")
        self.git("rm", f"{runner.CERT_DIR}/deleted.py")
        commit = self.commit()
        self.assertEqual(runner.select_certificates(self.repo, commit, base),
                         [f"{runner.CERT_DIR}/renamed.py"])

    def assert_process_stopped(self, pid: int) -> None:
        # An orphan can briefly remain a zombie until the OS reaps it.
        state = subprocess.run(["ps", "-p", str(pid), "-o", "stat="],
                               capture_output=True, text=True).stdout.strip()
        self.assertTrue(not state or state.startswith("Z"), f"process {pid} still running: {state}")

    def test_successful_certificate_cannot_leave_a_background_child(self) -> None:
        pid_file = self.root / "background-pid"
        body = (
            "import subprocess, sys\nfrom pathlib import Path\n"
            "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\n"
            f"Path({str(pid_file)!r}).write_text(str(child.pid))\n"
        )
        result, _logs = self.run_one("background.py", body)
        self.assertEqual(result["status"], "PASS", result)
        self.assert_process_stopped(int(pid_file.read_text()))

    def test_cli_signals_stop_process_groups_and_do_not_execute_queued_certificates(self) -> None:
        for signum in (signal.SIGINT, signal.SIGTERM):
            with self.subTest(signum=signum):
                pid_file = self.root / f"pids-{signum}"
                queued_file = self.root / f"queued-{signum}"
                # The first certificate has a descendant and occupies the only
                # worker. The second must never start after cancellation.
                body = (
                    "import json, os, subprocess, sys, time\nfrom pathlib import Path\n"
                    "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\n"
                    f"pid_file = Path({str(pid_file)!r})\n"
                    "temporary = pid_file.with_suffix('.tmp')\n"
                    "temporary.write_text(json.dumps([os.getpid(), child.pid]))\n"
                    "temporary.replace(pid_file)\n"
                    "print('running before cancel', flush=True)\ntime.sleep(30)\n"
                )
                self.certificate("a_running.py", body)
                self.certificate("z_queued.py", f"from pathlib import Path\nPath({str(queued_file)!r}).touch()\n")
                commit = self.commit()
                logs = self.root / f"cancel-logs-{signum}"
                process = subprocess.Popen(
                    [sys.executable, str(Path(runner.__file__).resolve()), "--repo", str(self.repo),
                     "--ref", commit, "--all", "--workers", "1", "--log-dir", str(logs)],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True,
                )
                pids = []
                try:
                    deadline = time.monotonic() + 5
                    while not pid_file.exists() and process.poll() is None and time.monotonic() < deadline:
                        time.sleep(0.01)
                    self.assertTrue(pid_file.exists(), "certificate did not start")
                    pids = json.loads(pid_file.read_text())
                    process.send_signal(signum)
                    stdout, stderr = process.communicate(timeout=5)
                    self.assertEqual(process.returncode, 128 + signum, stdout + stderr)
                    self.assertFalse(queued_file.exists(), "queued certificate executed after cancellation")
                    for pid in pids:
                        self.assert_process_stopped(pid)
                    summary = json.loads((logs / "results.json").read_text())
                    self.assertEqual(summary["signal"], signum)
                    self.assertTrue(all(result["status"] == "CANCELLED" for result in summary["results"]), summary)
                    self.assertEqual(self.git("worktree", "list", "--porcelain").count("worktree "), 1)
                    self.assertTrue(any(b"running before cancel" in log.read_bytes() for log in logs.rglob("stdout.log")))
                finally:
                    if process.poll() is None:
                        process.kill()
                        process.communicate()
                    for pid in pids:
                        try:
                            os.kill(pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass


class TimeoutDeclarationTests(unittest.TestCase):
    def test_timeout_contract(self) -> None:
        self.assertEqual(runner.certificate_timeout("print('default')\n"), 180)
        for seconds in (180, 900, 1800):
            self.assertEqual(runner.certificate_timeout(f"# D0_CI_TIMEOUT_SECONDS={seconds}\n"), seconds)
        self.assertEqual(runner.certificate_timeout("\n" * 40 + "# D0_CI_TIMEOUT_SECONDS=900\n"), 180)
        self.assertEqual(runner.certificate_timeout("\n" * 39 + "# D0_CI_TIMEOUT_SECONDS=900\n"), 900)
        for source in ("# D0_CI_TIMEOUT_SECONDS=179\n", "# D0_CI_TIMEOUT_SECONDS=1801\n",
                       "# D0_CI_TIMEOUT_SECONDS=180\n# D0_CI_TIMEOUT_SECONDS=180\n"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                runner.certificate_timeout(source)


if __name__ == "__main__":
    unittest.main()
