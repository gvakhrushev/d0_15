#!/usr/bin/env python3
"""Replay research certificates from one committed snapshot in isolated worktrees.

Local uncommitted edits are never copied. Each certificate gets a fresh detached
worktree; one explicitly pinned HEAD-blob receipt is replayed at its historical
commit, with that distinction recorded. Generators may create untracked products
but must not change tracked files or the replay commit. Logs are evidence, never
a reusable result cache.

Selection is research_input_closure.certificate_paths. An unresolved dependency
stays selected; the filename diff must not narrow the replay.
"""
from __future__ import annotations

import argparse
from concurrent.futures import CancelledError, ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import uuid

import historical_book_inputs
import native_checkpoint_inputs
import pilot_historical_inputs

ROOT = Path(__file__).resolve().parents[1]
CERT_DIR = "02_REGISTRY/research/certificates"
TIMEOUT_DECL = re.compile(r"# D0_CI_TIMEOUT_SECONDS=([0-9]+)")


class ReplayCancelled(Exception):
    def __init__(self, signum: int):
        self.signum = signum
        super().__init__(f"Research replay cancelled by signal {signum}")


def stop_process_group(process: subprocess.Popen) -> None:
    # The leader may already have exited while descendants still hold its group.
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait(timeout=5)


def git(repo: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.PIPE)


def certificate_timeout(source: str) -> int:
    declarations = [
        int(match[1])
        for line in source.splitlines()[:40]
        if (match := TIMEOUT_DECL.fullmatch(line))
    ]
    if len(declarations) > 1:
        raise ValueError("Multiple D0_CI_TIMEOUT_SECONDS declarations")
    seconds = declarations[0] if declarations else 180
    if not 180 <= seconds <= 1800:
        raise ValueError(f"Invalid research-certificate timeout {seconds}s; allowed range is 180..1800")
    return seconds


def execution_profile(cert: str, source: str) -> tuple[int, dict[str, str]]:
    """Narrow runtime controls for immutable, measured certificates."""
    seconds = certificate_timeout(source)
    fingerprint = hashlib.sha256(source.encode("utf-8")).hexdigest()
    environment: dict[str, str] = {}
    if (cert == CERT_DIR + "/a4d_native_pure_field_check.py" and fingerprint ==
            "9155a3214e4bfd2749a5b106a6711d1769bd881a3790096ed1ddac8a18673a3b"):
        # Its 488 exact interval blocks exceed the default on the CI carrier.
        seconds = max(seconds, 1200)
    if (cert == CERT_DIR + "/a4d_y232_amplitude_exception_root_check.py" and fingerprint ==
            "df386ed8b69362e3e555f41175a70d6385841a6f8b4dad81a3a2991d2b743749"):
        # Its exact 98-by-98 polynomial minor is fraction-free but expensive.
        seconds = max(seconds, 1200)
    if (cert == CERT_DIR + "/a4d_native_golden_channel_endogenous_preparation_check.py" and fingerprint ==
            "d78de07609370a307f30d1daeec9d45dd81de1eb7558654105ef32dc51ba89dd"):
        # Exact symbolic channel and preparation calculations continue beyond
        # the default timeout on the pinned Python 3.11 certificate stack.
        seconds = max(seconds, 1200)
    # The slow-lift check timed out at the default on Linux; the other two
    # exact polynomial checks took 91–125s on the faster local carrier and
    # have the same 180s default. Preserve their bytes and all tolerances.
    long_runtime = {
        CERT_DIR + "/a4d_diagonal_microstructure_connection_stationary_slow_lift_check.py":
            "11479b60d96a8cb26ce963ac3c4c5190d3de179c433f1bb20b8ea1e5d0a1ad02",
        CERT_DIR + "/a4d_y232_designated_warp_amplitude_generic_check.py":
            "8d234c28cc734d4f8dcafd56255ebdbbe550ec878b09a61721ba4e8507aae66c",
        CERT_DIR + "/a4d_y232_firstslow_laurent_scale_check.py":
            "d83ab3baba5c1e8faa320d7de0da9532c11c37abb6ac093cc1818a8232a396de",
    }
    # Independently measured exact E(2) checks run for 66–134 seconds on
    # the local carrier. Match both name and bytes before extending the limit.
    long_runtime.update({
        CERT_DIR + "/a4d_resolved_curved_stationary_e2_support7_main_branch_check.py":
            "97f11713c9d983137adaad5d8e93f85074ef2caf7a22f4ed3a6699bfc82315c0",
        CERT_DIR + "/a4d_resolved_curved_stationary_e2_stationarity_deg_reduce_check.py":
            "97e8a881e0c16e0179433e5eb64cf65153415285160db32b7cdb305a424c379f",
        CERT_DIR + "/a4d_resolved_curved_stationary_e2_role01_e3_ka_affine4_check.py":
            "2c91de17267a27af90d8fec68688c1892eea4894851c79e1c141cf8c2e4fcbb6",
        CERT_DIR + "/a4d_resolved_curved_stationary_e2_kernel_field_rank_affine4_check.py":
            "4104edc632ff6d0fb432862ea455490648d64f2ac437c8d20da8978262e1a657",
        CERT_DIR + "/a4d_resolved_curved_stationary_e2_stationarity_polys_check.py":
            "9db323bd0a8fe746532e2ede84e56b2ac66304f1a16730e912e7c37084243bb8",
        CERT_DIR + "/a4d_resolved_curved_stationary_e2_lean_nf_du1_subqr8_check.py":
            "0603cac3ef85e46482e1bf5ddd149b56ac4fa05720a60af62c6d828e3eb88826",
    })
    if long_runtime.get(cert) == fingerprint:
        seconds = max(seconds, 1200)
    if (cert == CERT_DIR + "/a4d_resolved_curved_stationary_f4_check.py" and fingerprint ==
            "071f252223065327fd827b1f8c279e349a49bef066ac62055edb83e624d7f253"):
        # Its exact finite torus and span controls are minutes-scale.
        seconds = max(seconds, 1800)
    if (cert == CERT_DIR + "/a4d_native_golden_channel_hs_contraction_check.py" and fingerprint ==
            "375249df9a8cd12146dd33ca699fb8bf8d944afcaf7826b8bb95fa4e0d50723e"):
        # The recorded script passes Fraction directly to SymPy QQ; flint's
        # automatic QQ backend rejects that conversion. Its exact Python QQ
        # backend preserves the same arithmetic and original checker bytes.
        environment["SYMPY_GROUND_TYPES"] = "python"
    return seconds, environment


def certificate_command(sandbox: Path, cert: str, source: str) -> tuple[list[str], str | None]:
    """Use exact memoization only for the immutable F4 owner and present helper."""
    f4 = CERT_DIR + "/a4d_resolved_curved_stationary_f4_check.py"
    helper = sandbox / "tools/replay_f4_cached.py"
    fingerprint = hashlib.sha256(source.encode("utf-8")).hexdigest()
    if (cert == f4 and helper.is_file() and fingerprint ==
            "071f252223065327fd827b1f8c279e349a49bef066ac62055edb83e624d7f253"):
        return [sys.executable, str(helper)], "PINNED_F4_EXACT_MEMOIZATION"
    return [sys.executable, str(sandbox / cert)], None


def prepare_lean_cache(repo: Path, sandbox: Path, cert: str) -> bool:
    """Copy the matching Lean cache only for the capsule that compiles live."""
    if cert != CERT_DIR + "/a4d_native_shift_readout_refinement_check.py":
        return False
    source_formal = repo / "03_FORMALIZATION"
    target_formal = sandbox / "03_FORMALIZATION"
    for name in ("lean-toolchain", "lake-manifest.json", "lakefile.lean"):
        if (source_formal / name).read_bytes() != (target_formal / name).read_bytes():
            raise ValueError("Lean cache does not match isolated snapshot: " + name)
    source_cache = (source_formal / ".lake").resolve()
    target_cache = target_formal / ".lake"
    if not source_cache.is_dir() or target_cache.exists():
        raise ValueError("Matching prepared Lean cache is required for live capsule replay")
    # Reflinks keep the user's cache isolated and avoid duplicating blocks on
    # supporting filesystems. The normal copy fallback preserves isolation.
    if sys.platform == "darwin":
        subprocess.run(["cp", "-cR", str(source_cache), str(target_cache)], check=True)
    elif sys.platform.startswith("linux"):
        subprocess.run(["cp", "-a", "--reflink=auto", str(source_cache), str(target_cache)], check=True)
    else:
        shutil.copytree(source_cache, target_cache, symlinks=True)
    return True


def execution_snapshot(repo: Path, commit: str, cert: str) -> str:
    """One receipt explicitly records HEAD blobs, so replay its pinned tree."""
    target = CERT_DIR + "/a4d_native_engine_correlated_current_extension_check.py"
    if cert != target:
        return commit
    source_hash = "41799c23b455cf79e5641cc5ce61012c4fb821a9a1b54ed052a979d6d63beac2"
    receipt_hash = "cb0f75f145a7f4b572a3ee59ce3e3cbf97b7d477f1baf810398ec5da5319b078"
    receipt = CERT_DIR + "/a4d_native_engine_correlated_current_extension_results.json"
    baseline = "0be0e3be90b038198ca012874499b51638d44c06"
    if hashlib.sha256(git(repo, "show", f"{commit}:{target}")).hexdigest() != source_hash:
        return commit
    for revision in (commit, baseline):
        for path, expected in ((target, source_hash), (receipt, receipt_hash)):
            if hashlib.sha256(git(repo, "show", f"{revision}:{path}")).hexdigest() != expected:
                raise ValueError("Historical HEAD-blob replay binding changed: " + path)
    return baseline


def select_certificates(repo: Path, commit: str, base: str | None) -> list[str]:
    if base is None:
        names = git(repo, "ls-tree", "-r", "--name-only", "-z", commit, "--", CERT_DIR)
    else:
        names = git(repo, "diff", "--name-only", "-z", "--diff-filter=ACMR", base, commit,
                    "--", f"{CERT_DIR}/*.py")
    return sorted({os.fsdecode(name) for name in names.split(b"\0")
                   if name and os.fsdecode(name).endswith(".py")})


def run_certificate(repo: Path, commit: str, cert: str, log_dir: Path,
                    cancelled: threading.Event | None = None) -> dict:
    cancelled = cancelled or threading.Event()
    started = time.monotonic()
    result = {"certificate": cert, "commit": commit, "status": "ERROR", "returncode": None}
    relative = PurePosixPath(cert).relative_to(CERT_DIR)
    if ".." in relative.parts or relative.suffix != ".py":
        raise ValueError("Invalid research-certificate path")
    logs = log_dir / f"{relative.stem}-{hashlib.sha256(cert.encode()).hexdigest()[:10]}"
    logs.mkdir(parents=True)
    result["logs"] = str(logs)
    try:
        if cancelled.is_set():
            raise CancelledError()
        replay_commit = execution_snapshot(repo, commit, cert)
        if replay_commit != commit:
            result["historical_execution_commit"] = replay_commit
            result["historical_execution_scope"] = "HEAD_BLOB_RECEIPT_REPLAY_NOT_CURRENT_SOURCE_PROOF"
        # One checkout per certificate also isolates generators with common outputs.
        with tempfile.TemporaryDirectory(prefix="d0-research-cert-") as temp:
            sandbox = Path(temp).resolve() / "tree"
            try:
                git(repo, "worktree", "add", "--detach", str(sandbox), replay_commit)
                source = sandbox / cert
                if not source.resolve().is_relative_to(sandbox):
                    raise ValueError("Certificate must resolve inside its isolated worktree")
                seconds, runtime_env = execution_profile(cert, source.read_text(encoding="utf-8"))
                if prepare_lean_cache(repo, sandbox, cert):
                    result["isolated_lean_cache"] = True
                result["timeout_seconds"] = seconds
                if cancelled.is_set():
                    raise CancelledError()
                historical = native_checkpoint_inputs.apply(sandbox, cert)
                if historical is not None:
                    result["historical_input"] = historical.provenance
                    (logs / "historical-input.json").write_text(
                        json.dumps(historical.provenance, indent=2) + "\n", encoding="utf-8")
                historical_books = historical_book_inputs.apply(sandbox, cert)
                if historical_books is not None:
                    result["historical_book_inputs"] = historical_books.provenance
                    (logs / "historical-book-inputs.json").write_text(
                        json.dumps(historical_books.provenance, indent=2) + "\n", encoding="utf-8")
                pilot_inputs = pilot_historical_inputs.apply(sandbox, cert)
                if pilot_inputs is not None:
                    result["historical_pilot_inputs"] = pilot_inputs.provenance
                    (logs / "historical-pilot-inputs.json").write_text(
                        json.dumps(pilot_inputs.provenance, indent=2) + "\n", encoding="utf-8")
                with (logs / "stdout.log").open("wb") as stdout, (logs / "stderr.log").open("wb") as stderr:
                    command, execution_mode = certificate_command(
                        sandbox, cert, source.read_text(encoding="utf-8"))
                    if execution_mode:
                        result["execution_mode"] = execution_mode
                        result["execution_helper_sha256"] = hashlib.sha256(
                            (sandbox / "tools/replay_f4_cached.py").read_bytes()).hexdigest()
                    process = subprocess.Popen(
                        command, cwd=sandbox,
                        env={**os.environ, "PYTHONHASHSEED": "0", **runtime_env},
                        stdout=stdout, stderr=stderr, start_new_session=True,
                    )
                    try:
                        deadline = time.monotonic() + seconds
                        while True:
                            if cancelled.is_set():
                                result["status"] = "CANCELLED"
                                break
                            remaining = deadline - time.monotonic()
                            if remaining <= 0:
                                result.update(status="TIMEOUT", returncode=124)
                                break
                            try:
                                result["returncode"] = process.wait(timeout=min(0.1, remaining))
                                result["status"] = "PASS" if process.returncode == 0 else "FAIL"
                                break
                            except subprocess.TimeoutExpired:
                                continue
                    finally:
                        stop_process_group(process)

                pilot_mutation = pilot_inputs.restore() if pilot_inputs is not None else False
                book_mutation = historical_books.restore() if historical_books is not None else False
                overlay_mutation = historical.restore() if historical is not None else False
                overlay_mutation = overlay_mutation or book_mutation or pilot_mutation
                status = git(sandbox, "status", "--porcelain=v1", "--untracked-files=no")
                head = git(sandbox, "rev-parse", "HEAD").decode().strip()
                (logs / "tracked-status.txt").write_bytes(status)
                (logs / "tracked.patch").write_bytes(
                    git(sandbox, "diff", "--no-ext-diff", "--binary", replay_commit, "--"))
                (logs / "index.patch").write_bytes(
                    git(sandbox, "diff", "--no-ext-diff", "--binary", "--cached", replay_commit, "--"))
                result["head_after"] = head
                result["tracked_mutation"] = bool(status or head != replay_commit or overlay_mutation)
                if historical is not None:
                    result["historical_input_mutation"] = overlay_mutation
                if historical_books is not None:
                    result["historical_book_input_mutation"] = book_mutation
                if pilot_inputs is not None:
                    result["historical_pilot_input_mutation"] = pilot_mutation
                if result["tracked_mutation"]:
                    result["execution_status"] = result["status"]
                    result["status"] = "MUTATION"
            finally:
                if sandbox.exists():
                    git(repo, "worktree", "remove", "--force", str(sandbox))
    except CancelledError:
        result["status"] = "CANCELLED"
    except Exception as error:
        result.update(status="ERROR", error=str(error))
        if isinstance(error, subprocess.CalledProcessError):
            (logs / "git-error.log").write_bytes(error.stderr or b"")
    result["duration_seconds"] = round(time.monotonic() - started, 3)
    return result


def replay(repo: Path, commit: str, certs: list[str], workers: int, log_dir: Path) -> list[dict]:
    log_dir.mkdir(parents=True, exist_ok=False)
    print(f"Research snapshot {commit}: {len(certs)} certificate(s), workers={workers}", flush=True)
    results = {}
    cancelled = threading.Event()
    received_signal = 0
    old_handlers = {}

    def request_cancel(signum, _frame):
        nonlocal received_signal
        received_signal = received_signal or signum
        cancelled.set()

    if threading.current_thread() is threading.main_thread():
        for signum in (signal.SIGINT, signal.SIGTERM):
            old_handlers[signum] = signal.signal(signum, request_cancel)
    pool = ThreadPoolExecutor(max_workers=workers)
    pending = {}
    try:
        for cert in certs:
            if cancelled.is_set():
                break
            pending[pool.submit(run_certificate, repo, commit, cert, log_dir, cancelled)] = cert
        for future in as_completed(pending):
            result = future.result()
            results[result["certificate"]] = result
            print(f"::group::{result['status']}: {result['certificate']}", flush=True)
            if result.get("execution_mode"):
                print(result["execution_mode"] + " helper_sha256=" +
                      result["execution_helper_sha256"], flush=True)
            if result.get("historical_execution_commit"):
                print(result["historical_execution_scope"] + " " +
                      result["historical_execution_commit"], flush=True)
            if result.get("historical_input"):
                pin = result["historical_input"]
                if pin["mode"] == "HISTORICAL_REPORT_INPUT_NOT_CURRENT_ROUTE":
                    print(pin["mode"] + " " + pin["target_path"] + " sha256=" +
                          pin["historical_sha256"] + " source=" + pin["source_head"], flush=True)
                else:
                    print("HISTORICAL_INPUT_REPLAY " + pin["target_path"] + " sha256=" +
                          pin["historical_sha256"] + " source=" + pin["source_head"] +
                          "; maintained-source compatibility is a separate Lean check", flush=True)
                if pin.get("report_input"):
                    report = pin["report_input"]
                    print("HISTORICAL_REPORT_INPUT_NOT_CURRENT_ROUTE " + report["target_path"] +
                          " sha256=" + report["historical_sha256"] + " source=" + report["source_head"], flush=True)
            for name, stream in (("stdout.log", sys.stdout), ("stderr.log", sys.stderr)):
                path = Path(result["logs"]) / name
                if path.exists():
                    stream.write(path.read_bytes().decode("utf-8", errors="replace"))
                    stream.write("\n")
                    stream.flush()
            if result.get("error"):
                print(result["error"], file=sys.stderr, flush=True)
            print(f"{result['status']} rc={result['returncode']} logs={result['logs']}\n::endgroup::", flush=True)
            if cancelled.is_set():
                break
    finally:
        try:
            if sys.exc_info()[0] is not None:
                cancelled.set()
            # Running workers observe the event within 0.1s; queued work is cancelled.
            pool.shutdown(wait=True, cancel_futures=True)
            for future, cert in pending.items():
                if not future.cancelled() and cert not in results:
                    results[cert] = future.result()
            for cert in certs:
                if cert not in results:
                    results[cert] = {"certificate": cert, "commit": commit, "status": "CANCELLED", "returncode": None}
            ordered = sorted(results.values(), key=lambda item: item["certificate"])
            (log_dir / "results.json").write_text(
                json.dumps({"commit": commit, "workers": workers, "signal": received_signal,
                            "results": ordered}, indent=2) + "\n", encoding="utf-8")
        finally:
            for signum, handler in old_handlers.items():
                signal.signal(signum, handler)
    if received_signal:
        raise ReplayCancelled(received_signal)
    return ordered


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--ref", default="HEAD", help="committed snapshot; working edits are omitted")
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--base", help="replay cumulative changed certificates against this commit/ref")
    scope.add_argument("--all", action="store_true", help="replay every tracked research certificate")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--log-dir", type=Path, help="new directory for complete logs and mutation diagnostics")
    args = parser.parse_args()
    if not 1 <= args.workers <= 8:
        parser.error("--workers must be in 1..8")
    try:
        commit = git(args.repo, "rev-parse", "--verify", f"{args.ref}^{{commit}}").decode().strip()
        base = (git(args.repo, "rev-parse", "--verify", f"{args.base}^{{commit}}").decode().strip()
                if args.base else None)
        if git(args.repo, "status", "--porcelain=v1", "--untracked-files=no"):
            print("Tracked working edits are omitted; replay uses committed snapshot " + commit, flush=True)
        # Filename diff remains select_certificates, used by the closure only to
        # reject a narrower set. Unresolved dependencies stay in this replay.
        certs = __import__("research_input_closure").certificate_paths(args.repo, commit, base)
        log_dir = args.log_dir or args.repo / ".build/research-certificates" / f"{commit[:12]}-{uuid.uuid4().hex[:8]}"
        results = replay(args.repo.resolve(), commit, certs, args.workers, log_dir.resolve())
    except ReplayCancelled as error:
        print(error, file=sys.stderr)
        return 128 + error.signum
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"Research replay error: {error}", file=sys.stderr)
        return 1
    return int(any(result["status"] != "PASS" for result in results))


if __name__ == "__main__":
    sys.exit(main())
