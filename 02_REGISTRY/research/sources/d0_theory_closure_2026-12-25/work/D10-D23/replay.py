"""Д10–23. Сверка с опубликованными выводами.

python3 -B replay.py                    # own scripts
python3 -B replay.py --sources          # checks at fixed Git revisions
python3 -B replay.py --sources C8 B54   # selected checks only
"""
import argparse
from difflib import unified_diff
from io import BytesIO
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
SRC = Path("02_REGISTRY/research/sources")
WORK = SRC / "d0_theory_closure_2026-12-25/work"
ORIGINAL = SRC / "d0_gr_2026-11-18"
C2 = "e9cc504e104f3378d4c4b54fc6c1c9fc94476bc1"
B = "1b5b5dfc0032d43ff7114f2a28aa66ac1c7fe65d"
PINS = {
    "B44-front": "eba6bf8058b7420b26455c297833d60ae1569126",
    "D3": "9c9522a9cc16dbf322d78dab67cb7f1266a05bc3",
    "D4": "8be9f7d07ec6700273a0aaa819cad403ab246eb1",
    "D8": "5df99210a99a84b515dd10e314bf8f294a46d7f2",
    "D9": "16242e2511d03907cfdd5e35ccb18ba51f697a29",
    "C8": "b009996418bd942fb4d9a719fb8e53e2a0d94033",
    "C12": "3fde3b4fa5fdbe8c818b40dfd8cf8c94d0e0146b",
    "B54": B,
    "B46": B,
}
LOCAL = {
    "one_start": "one_start/check.py",
    "contact": "role_contact/check.py",
    "path_contact": "path_contact/check.py",
    "phases": "role_phases/check.py",
    "roles": "roles/check_roles.py",
    "order": "role_audit/check_order.py",
    "two": "roles/check_two.py",
    "independence": "roles/check_independence.py",
    "visible": "role_check/check_roles.py",
    "dimension": "dimension/check.py",
    "price": "price/check_price.py",
    "price_corners": "price_corners/check.py",
    "loop": "loop/check_loop.py",
    "edges": "loop/check_edges.py",
    "covariance": "bianchi/check_covariance.py",
    "issued": "bianchi/check_covariance.py",
    "jumps": "review_loop/check_review.py",
    "probes": "probes/check_probes.py",
    "equal": "probes_check/check_equal.py",
    "frame_rows": "frame_rows/check_rows.py",
    "relative": "relative/check.py",
    "mixed": "mixed_identity/check.py",
    "passive_transfer": "mixed_identity/check_transfer.py",
    "passive_axes": "passive_axes/check.py",
    "stationary": "stationary/check_passive.py",
    "mass": "mass/check.py",
    "refinement": "refinement/check_refinement.py",
    "referee": "referee/check_referee.py",
    "paths": "path_test/check_paths.py",
    "transfer": "stationary_transfer/check.py",
    "law": "stationary_law/check.py",
    "scale": "stationary_law/check_scale.py",
    "odd": "odd/check_odd.py",
    "twenty_four": "odd/check_twenty_four.py",
    "edge": "probes_edge/check_edge.py",
    "scales": "stationary_scales/check.py",
    "shell": "role_shell/check_shell.py",
    "bridge": "role_bridge/check_bridge.py",
    "axes": "axes/check.py",
    "axes_symbol": "long_audit/check.py",
}
# Targeted replays only. D3/integration.py inspects another set of Git refs.
CHOICES = {
    "B44-front": "dimension d3 d3b anti gain balance null_front s_bridge window mass readers dial corners readout",
    "D3": "audit calibration mark neutral nine pulses saturation single_pair slab zero line shell",
    "D4": "one_order mass_data mass_rows same_mass motion dust curl two_curls winding packets axial div transverse positive",
    "D8": "calibration static static_law words blind bianchi impulse_shear one_name "
          "charge signal rosen burnett stored_temporal stored_transfer stored_wave regular resonance critical "
          "addresses diagonal_counter longitudinal subcritical three golden",
    "D9": "metric tail_free tail_counter compact_threshold two_sides one_side one_four six",
    "C8": "plane_repair dual_plane stored_curl mixed_curl period_three gauge_peaks ring cubic_faces raw_scale",
    "C12": "check",
    "B54": "odd",
    "B46": "exact step",
}


def archive(root, revision, paths):
    # No checkout, network access, or extraction of links.
    data = subprocess.check_output(
        ["git", "archive", "--format=tar", revision, "--", *map(str, paths)],
        cwd=next(p for p in HERE.parents if (p / '.git').exists())
    )
    with tarfile.open(fileobj=BytesIO(data), mode="r:") as bundle:
        for member in bundle:
            path = Path(member.name)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(path)
            if member.isfile():
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(bundle.extractfile(member).read())


def obtain(root, name):
    paths = [WORK / name]
    if name in ("C12", "C8"):
        paths.append(WORK / "B4-09")
    if name in ("B44-front", "D8", "D9"):
        paths.append(ORIGINAL)
    if name == "B46":
        paths.extend(WORK / f"B{i}" for i in (14, 31, 41, 42))
    if name == "D4":
        archive(root, C2, [WORK / "C2/c2_symbol.py"])
    archive(root, PINS[name], paths)
    return root / WORK / name


def reference(where, name, label):
    if name in ("D8", "D9"):
        script = f"check_{label}.py"
        full = (where / "OUTPUT.txt").read_text()
        block = full.split(f"--- {script} ---\n", 1)
        if len(block) != 2:
            raise ValueError(f"Missing {script} in OUTPUT.txt")
        return script, re.split(r"^--- .*?\.py ---\n", block[1], maxsplit=1, flags=re.M)[0]
    if name == "B44-front":
        script = f"check_{label}.py"
    elif name in ("B54", "B46"):
        script = f"{label}_check.py"
    else:
        script = f"{label}.py"
    outputs = [p for p in (where / f"{label}_{suffix}.txt"
                           for suffix in ("expected", "output")) if p.is_file()]
    if len(outputs) != 1:
        raise ValueError((name, label, outputs))
    return script, outputs[0].read_text()


def check(where, script, extra, expected, label, trim=False):
    env = dict(os.environ, PYTHONHASHSEED="0", OPENBLAS_NUM_THREADS="1",
               PYTHONIOENCODING="utf-8", OMP_NUM_THREADS="1")
    env.pop("PYTHONOPTIMIZE", None)
    process = subprocess.run([sys.executable, "-B", script, *extra], cwd=where,
                             env=env, stdout=subprocess.PIPE, encoding="utf-8")
    result = process.stdout
    if trim:  # Same formatting as the upstream D8 runner.
        result = result.rstrip() + "\n"
    if process.returncode == 0 and result == expected:
        print(f"{label} — совпало", flush=True)
        return True
    print(f"{label} — расхождение, код {process.returncode}", file=sys.stderr)
    sys.stderr.writelines(unified_diff(expected.splitlines(True), result.splitlines(True),
                                        fromfile="expected", tofile=label, n=1))
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", action="store_true", help=" ".join(PINS))
    parser.add_argument("names", nargs="*", help=" ".join(LOCAL))
    args = parser.parse_args()
    menu = PINS if args.sources else LOCAL
    names = list(dict.fromkeys(args.names or menu))
    if any(name not in menu for name in names):
        parser.error("Choose from " + ", ".join(menu))
    failed = []
    for name in names:
        if not args.sources:
            script = HERE / LOCAL[name]
            extra = ["--issued"] if name == "issued" else []
            report = {"issued": "issued_expected.txt", "two": "two_expected.txt",
                      "independence": "independence_expected.txt",
                      "scale": "scale_expected.txt",
                      "edges": "edges_expected.txt",
                      "passive_transfer": "transfer_expected.txt",
                      "twenty_four": "twenty_four_expected.txt"}
            expected = script.with_name(report.get(name, "expected.txt"))
            if not check(script.parent, script.name, extra, expected.read_text(), name):
                failed.append(name)
            continue
        print(name, PINS[name], flush=True)
        try:
            with TemporaryDirectory(prefix="d0-read-") as temp:
                where = obtain(Path(temp), name)
                for label in CHOICES[name].split():
                    script, expected = reference(where, name, label)
                    if not check(where, script, [], expected, name+"/"+label, name == "D8"):
                        failed.append(name+"/"+label)
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            print(exc, file=sys.stderr)
            failed.append(name)
    if failed:
        raise SystemExit("Не воспроизведены " + ", ".join(failed))
    print("Конечные расчёты сверены. Необходимость предпосылок из этого не следует.")


if __name__ == "__main__":
    main()
