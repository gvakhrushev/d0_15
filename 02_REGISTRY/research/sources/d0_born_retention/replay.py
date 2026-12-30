"""Rebuild the parent and the retention proof in a fresh Lean path.

Use the Lean project in the checkout. No remote reads, edits to the library,
or previously built research objects are needed by this script.
"""
from hashlib import sha256
import os
from pathlib import Path
import runpy
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
PARENT = HERE.with_name("d0_born_splitter")
# Parent 4cd75a78d7a9c80436a8db3d9fd2996838a51089, accepted in 70c9e25eb.
CHECKER = "9664baaeac5c074b8f0d2609ac5dcd40e4999ec76f87cb3e697489bada0ce374"
MANIFEST = "b484f4adfbb7fa8dab307acf20a2e570ca9ed09b8b75adddf1dd9a2fcc81937f"
MODULES = "Route Answers Target Descent Three Interval Lottery Reader Criterion Example Relabel Agreement Joint Coupling Bound One Shuffle Common Diagonal Upper Approx Plan Tree Finite Early".split()
TARGETS = "steer forced smaller vanishes three_zero no_three law_pick in_pool continues finishes two square_iff_pairs square_iff_single third_excluded zero_threshold inhabited common_table alternative agreement support recovered change_pairing any_iff_keep any_zero pairs_and_pairing hide_marginals hidden_cost half_or_overlap robust_event robust_depth impossible_at_zero best_guess one_trial detect single_bit_iff pairs_and_bit exchange_bit flat_retains flat_pairs common_success common_failure diagonal_join diagonal_cost on_image honest_event overlap_event paired_union robust_implement twice_overlap paid end_probe fork_probe begin_probe build_list two_lists finite_three early_pair early_stop".split()

CONTROL = """
open D0Audit.Splitter D0Audit.Splitter.Board D0Audit.Splitter.Board.Retention
open MeasureTheory
set_option autoImplicit false
variable {H Ω : Type} {D : Device Addr H} {t p : ℝ} (A : Bench D t p)
  (law : ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) {s : H}
  [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] (R : D.Protocol μ)

example (init : D.amp s = start)
    (a : Recover R A 1) (b : Recover R A 2) (c : Recover R A 3) :
    μ (⋃ n, R.stopped s n) = 0 := by
  fail_if_success exact three_zero A law R init a b b (by decide) (by decide) (by decide)
  fail_if_success exact three_zero A law R init a b c (by decide) (by decide)
  exact three_zero A law R init a b c (by decide) (by decide) (by decide)

open D0.Foundation.VerifiabilityNecessity
example {P : VerificationProtocol} {code : Bool → P.State}
    (V : VerificationContract P) (diff : code false ≠ code true)
    (init : D.amp s = start) (q : Pairs A s) (check : CanKeep D P code) :
    ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2 := by
  fail_if_success exact (square_iff_pairs A V diff init).mpr q
  fail_if_success exact (square_iff_pairs A V diff init).mpr check
  exact (square_iff_pairs A V diff init).mpr ⟨q,check⟩

example (h : Recover R A 0) : Recover R A 0 := by
  fail_if_success exact same_recovers R h
  exact h

example {P : VerificationProtocol} {code : Bool → P.State}
    (V : VerificationContract P) (diff : code false ≠ code true)
    (init : D.amp s = start) (q : Singles A s) {ε : ℝ} (pass : Robust D P code ε)
    (small : ε < 1/2) (h : H) (E : Finset Addr) :
    |(∑ i ∈ E, D.out h i) - ∑ i ∈ E, ‖D.amp h i‖ ^ 2| ≤ ε := by
  fail_if_success exact robust_event A V diff init q (ordinary pass) small h E
  fail_if_success exact robust_event A V diff init q pass small.le h E
  exact robust_event A V diff init q pass small h E

example {P : VerificationProtocol} {code : Bool → P.State}
    (V : VerificationContract P) (diff : code false ≠ code true)
    (init : D.amp s = start) : ¬ CanKeep (flat D) P code := by
  exact (common_failure A V diff init).2.2.1

example (init : D.amp s = start) : Falsifier A {1,2,3} s 1 5 (1/512) (3/8) := by
  fail_if_success have bad : (1:ℝ)/2 ≤ 2^4 * halfCell 1 ^ 2 := by norm_num [halfCell]
  fail_if_success have bad : (6*(2:ℝ)^5-3)*(1/360) < 3/8 := by norm_num
  exact finite_three A law init (i := 1) (j := 2) (k := 3)
    (by decide) (by decide) (by decide)
    (by norm_num [halfCell]) (by norm_num) (by norm_num) (by norm_num)

example (init : D.amp s = start) :
    ∃ R : D.Protocol uniform, (∀ h, R.Finishes h) ∧ Same R A 1 ∧ Same R A 2 ∧
      (7:ℝ)/18 ≤ uniform.real (R.stopped s 1) := by
  exact early_pair law A init (by decide : (1:Addr) ≠ 2)
"""


def pinned(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Source mismatch: {path}")


def inputs():
    pinned(PARENT / "replay.py", CHECKER)
    pinned(HERE / "splitter.sha256", MANIFEST)
    owner = runpy.run_path(str(PARENT / "replay.py"))
    ordered = []
    for row in (HERE / "splitter.sha256").read_text(encoding="ascii").splitlines():
        digest, name = row.split()
        pinned(PARENT / name, digest)
        ordered.append(Path(name).stem)
    if ordered != owner["MODULES"]:
        raise ValueError("Incomplete parent")
    for rel, digest in owner["PINS"].items():
        pinned(owner["PROJECT"] / rel, digest)
    if {p.stem for p in HERE.glob("*.lean")} != set(MODULES):
        raise ValueError("Unexpected retention modules")
    return owner


def inspect_source(owner):
    names = [n for m in MODULES for n in owner["theorems"](HERE / (m + ".lean"))]
    targets = {"D0Audit.Splitter.Board.Retention." + n for n in TARGETS}
    if not targets <= set(names) or len(set(names)) != len(names):
        raise ValueError("Missing target or repeated theorem")
    src = "".join("import " + m + "\n" for m in MODULES) + CONTROL
    return names, src + "".join(f"#print axioms {n}\n" for n in names)


def main():
    owner = inputs()
    names, src = inspect_source(owner)
    project = owner["PROJECT"]
    env = os.environ.copy()
    env.pop("LEAN_PATH", None)
    env["LEAN_NUM_THREADS"] = "2"
    libs = subprocess.check_output(["lake", "env", "printenv", "LEAN_PATH"],
                                   cwd=project, text=True, env=env).strip()
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder).resolve()
        env["LEAN_PATH"] = os.pathsep.join([str(tmp), libs])
        compile_one = owner["compile_one"]
        for name in owner["PINS"]:
            if name.endswith(".lean"):
                compile_one(project, name, tmp, env)
        for root, modules in ((PARENT, owner["MODULES"]), (HERE, MODULES)):
            for module in modules:
                compile_one(root, module + ".lean", tmp, env)
        (tmp / "Inspect.lean").write_text(src, encoding="utf-8")
        owner["check_axioms"](compile_one(tmp, "Inspect.lean", tmp, env), names)
    print("Checked", len(names), "retention theorems. Allowed axioms:",
          ", ".join(sorted(owner["ALLOWED"])))


if __name__ == "__main__":
    main()
