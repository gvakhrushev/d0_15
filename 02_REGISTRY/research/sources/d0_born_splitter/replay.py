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
    "D0/Claims/Q8DedekindMinimality.lean":
        "12904a3bdd35e25730a3988f6682667e8702b632cd152eb3185bd553c8e56a87",
    "D0/UnifiedFiniteCore/Q8Terminal.lean":
        "21d12f38c3f34e158bdae228b0fcc01edbafc6d616126c73df66fb144c703af6",
    "D0/Representation/OrderMemoryReadout.lean":
        "c350ead450996bfb7da20a987454b57da94dc098d17efeafc85a56b751664aa4",
    "D0/Core/Phi.lean":
        "661871661e23ea971e5d50de5c63772db22ecbb5e461640b1f597bb3b6c5e38a",
    "D0/Representation/GoldenOrderInterferometer.lean":
        "76c7082b4f600f7b178579b8a2a859d6f692c96ce5a769920fb3ff427532292c",
    "D0/Representation/GoldenRelativeChannel.lean":
        "5f18b847f156d890aefa45f35ab385dc60c930a23781500b2e38926c05c4c782",
    "D0/Representation/GoldenCoherentMemory.lean":
        "6ea993e22c8b7d0b8a93b9537d51893cb4aff45af858d82ec7f9005ead96e2d7",
    "D0/Matter/FiniteSelector.lean":
        "36376218a1c49a176b7427a2584b421109ffcaacea1707f44be92bcfa0c3d1a2",
    "D0/Foundation/M1Predicate.lean":
        "c9def19a8eff4db17acdfa0a89465b72809759698d81ef522f7aaa6ac2cd33c2",
    "D0/Foundation/M1ClassAdmissibility.lean":
        "abb9ed9de2de239299b8fc64fdadff86945597b71fcc4c107af4d894648ce6a5",
    "D0/Foundation/GeneralComparisonGrammar.lean":
        "9ac672c6e7d431747cfbd1b80bf09904cc1510c1fa60a67cd41c47dda6656593",
    "D0/Foundation/DetectionCapabilityBoundary.lean":
        "ccd3dbd4a0ce079ad5cc1887942ed57ab963eb97411e06ab9e6bcd997422d329",
    "D0/Foundation/CurrentDataFactorization.lean":
        "347e4697788d07b218bc9dbbc8256e56fd912f9e784caa4ae6c8da81a7e8a4f5",
    "D0/Tower/NoExtension.lean":
        "8a5278c1d56e493e51f0c76a981ba2f11d844be62bc61d24b701fef3e29ae631",
    "D0/Tower/DetectionQuadratic.lean":
        "b635a47a4116d1032eeca657efe0aebce22057255d35dcf0bc476ae6aadbb9d2",
    "D0/Tower/PortPowerExhaustion.lean":
        "99122fc0bfce868a9031c897ee79166db21af0c0e09e919b97099b058979a59c",
    "D0/Synthesis/DetectionSceneBoundEquivalence.lean":
        "123c0b0b95bdd6f11b011f17cc99fe71cb076d08346e349758fb4d4a0a92894a",
    "D0/Synthesis/DetectorCatalogueFreedom.lean":
        "0d4655a8f2a8ef04b2c2f0cf69da4936ec3f8910d181353d073522aa59619956",
    "D0/Synthesis/DetectorLayerEquivalence.lean":
        "c310fd6c4ed1a9b69715aa1c88ba10d815c65471d10781f2c63bf3b86420ba57",
    "D0/Foundation/EmpiricalTheoryFactorization.lean":
        "2097ab79c64fa719fe066a5545ca0f8b0f8944f9a4900268d0630643bb2618fd",
    "D0/Foundation/InformationConnectivity.lean":
        "1203c5d50a6c085324708efd06f24ced4439466eb8fb732a4831a5a1e7fff427",
    "D0/Foundation/VerifiabilityNecessity.lean":
        "e851960cf5ed7c3abdb488dc70a2ed098d9a6bfb2ca0a60d2cbecda9f93da48d",
}
MODULES = ("Fixed Local Transfer Instrument Angle Rotations Orbit Steering Application BookRead "
           "Digits Tickets Irrational Wire TwoStops Sampler Model Protocol Precision "
           "Cells Optimum Sharp StartCost Continuation Pulses Board Address Spin Register Blind "
           "Parity Overlap RecordCheck Conjugates Depth Risk").split()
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
    "D0Audit.Splitter.Device.Wire.exchange",
    "D0Audit.Splitter.Device.Hold.shift",
    "D0Audit.Splitter.Rotor.backwards",
    "D0Audit.Splitter.Board.obstruction",
    "D0Audit.Splitter.Board.compile",
    "D0Audit.Splitter.Board.full_recording",
    "D0Audit.Splitter.Board.restriction",
    "D0Audit.Splitter.Board.length_bound",
    "D0Audit.Splitter.Board.BoardControl.hold",
    "D0Audit.Splitter.Board.BoardControl.square_from_board",
    "D0Audit.Splitter.Blind.risk_bound",
    "D0Audit.Splitter.Blind.reliable_iff",
    "D0Audit.Splitter.Board.Bench.wrong_iff_channel",
    "D0Audit.Splitter.Board.short_bound",
    "D0Audit.Splitter.Board.recover_axis",
    "D0Audit.Splitter.Board.four_errors",
    "D0Audit.Splitter.Board.Cost.risk_floor",
    "D0Audit.Splitter.Board.Bench.stability",
    "D0Audit.Splitter.Board.Cost.intensity",
    "D0Audit.Splitter.Board.Cost.error_floor",
    "D0Audit.Splitter.Board.BoardControl.overlap_identity",
    "D0Audit.Splitter.Board.BoardControl.no_better",
    "D0Audit.Splitter.Board.Parity.trace_live",
    "D0Audit.Splitter.Board.Parity.never_dark",
    "D0Audit.Splitter.Board.BoardControl.single_difference",
    "D0Audit.Splitter.Board.BoardControl.by_comparison",
    "D0Audit.Splitter.Board.exact_iff_disjoint",
    "D0Audit.Splitter.Board.Bench.square_iff_check",
    "D0Audit.Splitter.Board.Bench.exact_boundary",
    "D0Audit.Splitter.Board.Bench.no_exact_check",
    "D0Audit.Splitter.Board.Bench.second_input",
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

example {H : Type} {D : Device Board.Addr H} {t p : ℝ} (A : Board.Bench D t p)
    (s : H) (init : D.amp s = Board.start) (read : D.Reads s) (mix : D.Reads (A.mixed s))
    (yes : D.out s 0 = 1) (order : D.out (A.mixed s) 0 ≤ D.out (A.mixed s) 1 + D.out (A.mixed s) 3)
    (safe : A.Quiet) (u : H) (j : Board.Addr) : D.out u j = ‖D.amp u j‖ ^ 2 := by
  let B : Board.BoardControl D t p := ⟨A,safe⟩
  fail_if_success exact B.calibrated init read read yes order u j
  fail_if_success exact B.calibrated init read mix yes le_rfl u j
  exact B.calibrated init read mix yes order u j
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


# The immutable book and foundation owners carry these exact diagnostics.
# Print and check every line. All other modules use warningAsError.
NOTICES = {
    "D0/Representation/GoldenCoherentMemory.lean": [
        ":31:66: warning: Used `tac1 <;> tac2` where `(tac1; tac2)` would suffice",
        "Note: This linter can be disabled with `set_option linter.unnecessarySeqFocus false`",
    ],
    "D0/Matter/FiniteSelector.lean": [
        ":16:0: warning: Definition `D0.Matter.finiteSelectorSupportFintype` of class type "
        "must be marked with `@[reducible]` or `@[implicit_reducible]`",
    ],
    "D0/Foundation/M1Predicate.lean": [
        ":77:16: warning: unused variable `b`",
        "Note: This linter can be disabled with `set_option linter.unusedVariables false`",
    ],
}


def compile_one(root, relative, tmp, env):
    out = tmp / Path(relative).with_suffix(".olean")
    out.parent.mkdir(exist_ok=True, parents=True)
    notices = NOTICES.get(relative) if root == PROJECT else None
    flags = [] if notices else ["-DwarningAsError=true"]
    command = ["lean", *flags, "-R", str(root),
               "-o", str(out), str(root / relative)]
    proc = subprocess.run(command, cwd=PROJECT, env=env, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if proc.returncode:
        raise SystemExit(proc.stdout or f"Lean failed on {relative}")
    if notices:
        print(proc.stdout, end="", flush=True)
        expected = [str(root / relative) + notices[0], *notices[1:]]
        actual = [line for line in proc.stdout.splitlines() if line.strip()]
        if actual != expected:
            raise ValueError(f"Unexpected diagnostics in pinned {relative}")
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
