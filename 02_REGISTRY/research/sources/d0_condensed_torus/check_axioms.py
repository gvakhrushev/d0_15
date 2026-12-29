#!/usr/bin/env python3
"""Replay the Lean application and audit two independent inputs off the import graph.

Run after the narrow build. Keep the two audit modules in a temporary directory.
Report only the principal results but check every public theorem in the new files.
"""
import fcntl
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[4]
FORMAL = ROOT / "03_FORMALIZATION"
INPUTS = ROOT / "02_REGISTRY/audit_2026_12_29/inputs"
PREFIX = "D0.Condensed.TorusDecoder."
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
MAIN = """
block_iff card_blocks profile_iff leftP_sum cut_bounds p_range q_bounds realize_past
rect_iff near_mk near_zero midpoint_iff lattice_iff inv_error shifts exact_shifts noisy_shifts
group_bounds large_separation clique_pair four_unique exact_iff robust_iff six_needed
exact_descent decode_exact decode_noisy six_uniform sharp_pair sharp_for_tag packing
precision_cap point_only project_comp levels_iff no_fixed_tag coded_step joint_bits
two_prefixes test_iff keep_path fit_unique finite_readout no_upgrade past_ambiguity
fib_lower scale_bound six_scale archive_word compatible_iff programs_iff_reads
exact_archive noisy_archive clipped_application archive_six archive_sharp_for_tag
archive_precision_cap finite_archive archive_scale global_exact global_discontinuous
dense_colour fixed_failure eventual_exact fixed_from chunk_near tree_injective tree_budget
force_block fixed_exact_archive fixed_archive_iff clipped_register memory_separation
archive_tree_budget archive_prefix_register
""".split()

APPLICATION = """import D0.Condensed.TorusDecoder
import TorusCollision
import TwoAnswers

open D0.Condensed D0.Condensed.Records D0.Condensed.TorusDecoder
open Audit.TwoAnswers D0.Foundation

namespace D0.Condensed.TorusDecoder.Replay

#guard (List.finRange 8).map (fun i => (tag (entry i)).val) == [0,1,2,3,4,5,4,5]
#guard (List.finRange 8).map (fun i => idx (entry i)) == List.range 8
#guard play (unpack (block 3 D0Audit.first)) [(),()] == some false
#guard play (unpack (block 3 D0Audit.second)) [(),()] == some true

theorem interior_test :
    torusCode D0Audit.first = torusCode D0Audit.second ∧
    source.profile (3,raw D0Audit.first) ≠ source.profile (3,raw D0Audit.second) ∧
    tag (block 3 D0Audit.first) ≠ tag (block 3 D0Audit.second) := by
  have ne : block 3 D0Audit.first ≠ block 3 D0Audit.second := by
    intro eq
    have bad := congrArg (fun v : V 3 => v.val 2) eq
    change D0Audit.first.val 2 = D0Audit.second.val 2 at bad
    norm_num [D0Audit.first, D0Audit.second] at bad
  refine ⟨D0Audit.equal_code, mt (profile_iff _ _).mp ne, ?_⟩
  intro e
  exact ne ((exact_iff.mp ⟨_,exact_reads 3⟩) _ _
    ⟨D0Audit.first,D0Audit.second,rfl,rfl,D0Audit.equal_code⟩ e)

/-- Compare the threshold on the full eight blocks with that of the audit on
six command inputs with one fixed digital tag. The torus point varies by pair. -/
theorem two_tests {n : ℕ} (f : V 4 ↪ Bits n) (K : ℕ) :
    ((Joint (command f) K ∧ Joint (oldCommand f) K) ↔ 6*2^n ≤ K) ∧
    ((possible (fun _ : Fin 6 => ()) (command (fun i => f (clique i))) K ∧
      possible (fun _ : Fin 6 => ()) (oldCommand (fun i => f (clique i))) K) ↔ 6*2^n ≤ K) := by
  have hi : ∃ s, ∀ a, Function.Injective (fun u => command f s u a) := by
    refine ⟨fun _ => false, ?_⟩
    intro a u v eq
    apply f.injective
    funext i
    have e := congrFun eq i
    cases ha : a i <;> simpa [command, ha] using e
  have ho : ∃ s, ∀ a, Function.Injective (fun u => oldCommand f s u a) := by
    refine ⟨fun _ => false, ?_⟩
    intro a u v eq
    apply f.injective
    funext i
    have e := congrFun eq i
    cases ha : a i <;> simpa [oldCommand, ha] using e
  constructor
  · rw [joint_bits _ hi, joint_bits _ ho, and_self]
  · let g : Fin 6 ↪ Bits n := ⟨fun i => f (clique i),f.injective.comp clique_inj⟩
    simpa [g] using both_cases (fun _ : Fin 6 => ()) g K

noncomputable def threeBits : V 4 ↪ Bits 3 :=
  ((blocks 4).trans (Fintype.equivOfCardEq
    (show Fintype.card (Fin (count 4)) = Fintype.card (Bits 3) by
      rw [Fintype.card_fin, Audit.TwoAnswers.size]; decide))).toEmbedding

theorem concrete_joint (K : ℕ) :
    (Joint (command threeBits) K ∧ Joint (oldCommand threeBits) K) ↔ 48 ≤ K :=
  (two_tests threeBits K).1

theorem six_depths {K : ℕ} {b : D0Continuum → Fin K}
    (ok : ∀ j < 6, AtBudget liftDrop (5+7*j) (tolerance (5+7*j)) b) :
    64 ≤ K ∧ ∀ h, AtBudget liftDrop h (tolerance h) (fun x => tag (archiveBlock h x)) := by
  refine ⟨archive_tree_budget ok,?_⟩
  intro h
  obtain ⟨F,hf⟩ := memory_separation.1 h
  refine ⟨F,?_⟩
  intro x w y hw he q
  have same : block h w = archiveBlock h x := by rw [archiveBlock,← hw,raw,code_parse]; rfl
  exact hf x w y same he q

end D0.Condensed.TorusDecoder.Replay
"""


def replay(work):
    for stem in ("TorusCollision", "TwoAnswers"):
        path = work / (stem + ".lean")
        shutil.copyfile(INPUTS / path.name, path)
        run = subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", "-R", work,
                              "-o", path.with_suffix(".olean"), path], cwd=FORMAL,
                             stdout=subprocess.PIPE, text=True)
        if run.returncode:
            print(run.stdout)
            run.check_returncode()
    files = sorted((FORMAL / "D0/Condensed").glob("TorusDecoder*.lean"))
    names = [n for p in files for n in re.findall(r"^(?:@\[simp\] )?theorem ([\w.]+)",
                                                   p.read_text(), re.MULTILINE)]
    extra = ["Replay.interior_test", "Replay.two_tests", "Replay.concrete_joint", "Replay.six_depths"]
    if not set(MAIN) <= set(names):
        raise SystemExit("Missing theorems: " + str(set(MAIN) - set(names)))
    expected = [PREFIX + name for name in names + extra]
    source = APPLICATION + "".join(f"#print axioms {n}\n" for n in expected)
    env = os.environ.copy()
    paths = subprocess.check_output(["lake", "env", "printenv", "LEAN_PATH"],
                                    cwd=FORMAL, text=True).strip()
    env["LEAN_PATH"] = str(work) + os.pathsep + paths
    run = subprocess.run(["lean", "-DwarningAsError=true", "--stdin"], cwd=FORMAL, env=env,
                         input=source, text=True, stdout=subprocess.PIPE)
    if run.returncode:
        print(run.stdout)
        run.check_returncode()
    rows = re.findall(r"'([\w.]+)' (?:does not depend on any axioms|"
                      r"depends on axioms:\s*\[([^\]]*)\])", run.stdout)
    if [name for name, _ in rows] != expected:
        raise SystemExit("Missing or unexpected #print axioms output")
    for n, body in rows:
        bad = {a.strip() for a in body.split(",") if a.strip()} - ALLOWED
        if bad:
            raise SystemExit(f"{n}: {sorted(bad)}")
    result = dict(rows)
    for name in MAIN + extra:
        print(f"{PREFIX}{name}: [{result[PREFIX + name]}]")
    print(f"Checked {len(names)} theorems, {len(extra)} applications and 4 executable controls")


if __name__ == "__main__":
    with (FORMAL / ".lake/d0-task-build.lock").open("a") as lock, TemporaryDirectory() as tmp:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        replay(Path(tmp))
