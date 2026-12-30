"""Check the fixed-width argument against its original normalization owners.

Run in a checkout with the pinned Lean/Mathlib project available. No prebuilt
research or D0 module is trusted. All new objects go in a temporary directory.
"""
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3] / "03_FORMALIZATION"

# Source revision 87917175fbd61dd132f8c3897316be63ed5391a0, in import order.
PINS = {
    "lean-toolchain": "54727eec5cba149c18842e6deb5c41b369d66455c93ce135d7d5347c782b2325",
    "lake-manifest.json": "4ed211000f753c64c6b1fc155970f6b28c9500763f1ad520d8762ae165ac24fa",
    "D0/Core/MatrixResponse.lean":
        "27036ab4020580f200932eb302d2cd63a8c07b9deee0dbf2a172fd6f62a54af4",
    "D0/Core/BornFinite.lean":
        "1b9af687401f9919b9d5c17b7151fcbf508d7119f2d4909690c5f604502145ee",
    "D0/Core/BornFiniteEffects.lean":
        "57a0de459612b232cca8c676ff6976853dd60e24f995c4b3fb6a033e5ed0154b",
    "D0/Core/BornQuadraticResponse.lean":
        "d5e9785c6dad2fa928d27ad1791ed7ee63148a1890a99af8b5a38b40b2ca8d83",
    "D0/Core/BornQuadraticOrigin.lean":
        "8f32214f018417c6e8f3e701a381256093dd612f770277cfcb7babe1a2ac95c0",
}
MODULES = ("Fixed Local Transfer Instrument Angle Rotations Orbit Steering Application BookRead "
           "Digits Tickets Irrational Wire TwoStops Sampler Model Protocol Precision "
           "Cells Optimum Sharp StartCost Continuation").split()
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
TARGETS = {
    "D0Audit.Splitter.Rig.forced",
    "D0Audit.Splitter.Device.Golden.localControl",
    "D0Audit.Splitter.Device.Golden.route",
    "D0Audit.Splitter.Device.Routing.affine",
    "D0Audit.Splitter.Device.Routing.square_from_one_comparison",
    "D0Audit.Splitter.Device.raw_iff",
    "D0Audit.Splitter.Device.rational_readout",
    "D0Audit.Splitter.Device.fine_labels",
    "D0Audit.Splitter.Shift.forced",
    "D0Audit.Splitter.Device.Routing.two_stops_affine",
    "D0Audit.Splitter.Device.Routing.universal",
    "D0Audit.Splitter.Device.Routing.two_records_iff",
    "D0Audit.Splitter.realized",
    "D0Audit.Splitter.Device.Protocol.square",
    "D0Audit.Splitter.Device.Protocol.tail",
    "D0Audit.Splitter.optimal_nested",
    "D0Audit.Splitter.optimal_capacity",
    "D0Audit.Splitter.optimal_full",
    "D0Audit.Splitter.Device.Protocol.optimal_bound",
    "D0Audit.Splitter.Device.Protocol.start_lower_bound",
    "D0Audit.Splitter.Device.Protocol.finite_test",
}
NEGATIVE = """
open D0Audit.Splitter
example {I H : Type} [Fintype I] [DecidableEq I] {D : Device I H} {t p : ℝ}
    (r : D.Routing t p) (G : D.Golden t p)
    (s : D.Reads r.start) (f : D.Reads r.finish) (m : D.Reads r.tie)
    (y : D.out r.start r.a = 1) (o : D.out r.tie r.a ≤ D.out r.tie r.b)
    (u : H) (d : D.Reads u) (j : I) : D.out u j = ‖D.amp u j‖ ^ 2 := by
  fail_if_success exact r.square_from_one_comparison G s f m y o j
  fail_if_success exact r.square_from_one_comparison G s f m y le_rfl d j
  exact r.square_from_one_comparison G s f m y o d j

example {I H : Type} [Fintype I] [DecidableEq I] {D : Device I H} {t p : ℝ}
    (r : D.Routing t p) (G : D.Golden t p)
    (s : D.Reads r.start) (m : D.Reads r.tie)
    (y : D.out r.start r.a = 1) (o : D.out r.tie r.a ≤ D.out r.tie r.b)
    (u : H) (j : I) : D.out u j = ‖D.amp u j‖ ^ 2 := by
  fail_if_success exact r.universal G s s y o u j
  fail_if_success exact r.universal G m m y o u j
  fail_if_success exact r.universal G s m y le_rfl u j
  exact r.universal G s m y o u j
"""


def theorems(source):
    stack = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if line.startswith("namespace "):
            stack.append(line.split()[1])
        elif line.startswith("end "):
            if not stack or stack.pop() != line.split()[1]:
                raise ValueError(f"Namespace mismatch at {source.name} {line}")
        match = re.match(r"^(?:@\[simp\] )?theorem (\S+)", line)
        if match:
            yield ".".join(stack + [match[1]])
    if stack:
        raise ValueError(f"Unclosed namespace in {source.name}")


def check_axioms(output, names):
    for name in names:
        if f"'{name}' does not depend on any axioms" in output:
            continue
        match = re.search(re.escape(f"'{name}' depends on axioms:") +
                          r"\s*\[([^\]]+)\]", output)
        if not match or not {a.strip() for a in match[1].split(",")} <= ALLOWED:
            raise ValueError(f"Unverified axioms for {name}\n{output}")


def compile_one(root, relative, tmp, env):
    out = tmp / Path(relative).with_suffix(".olean")
    out.parent.mkdir(exist_ok=True, parents=True)
    command = ["lean", "-DwarningAsError=true", "-R", str(root),
               "-o", str(out), str(root / relative)]
    proc = subprocess.run(command, cwd=PROJECT, env=env, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if proc.returncode:
        raise SystemExit(proc.stdout or f"Lean failed on {relative}")
    print("Compiled", relative, flush=True)
    return proc.stdout


def main():
    for path, digest in PINS.items():
        if sha256((PROJECT / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"SHA-256 mismatch for {path}")
    if {src.stem for src in HERE.glob("*.lean")} != set(MODULES):
        raise ValueError("Unexpected module set")
    names = [n for m in MODULES for n in theorems(HERE / (m + ".lean"))]
    if not TARGETS <= set(names) or len(set(names)) != len(names):
        raise ValueError("Missing target or repeated theorem")
    env = os.environ.copy()
    env.pop("LEAN_PATH", None)
    env["LEAN_NUM_THREADS"] = "2"
    libs = subprocess.check_output(["lake", "env", "printenv", "LEAN_PATH"],
                                   cwd=PROJECT, text=True, env=env).strip()
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder).resolve()
        env["LEAN_PATH"] = os.pathsep.join([str(tmp), libs])
        for rel in PINS:
            if rel.endswith(".lean"):
                compile_one(PROJECT, rel, tmp, env)
        for module in MODULES:
            compile_one(HERE, module + ".lean", tmp, env)
        inspect = tmp / "Inspect.lean"
        inspect.write_text("".join(f"import {m}\n" for m in MODULES) + NEGATIVE +
                           "".join(f"#print axioms {n}\n" for n in names), encoding="utf-8")
        check_axioms(compile_one(tmp, inspect.name, tmp, env), names)
        print("Checked", len(names), "theorems. Allowed axioms:", ", ".join(sorted(ALLOWED)))


if __name__ == "__main__":
    main()
