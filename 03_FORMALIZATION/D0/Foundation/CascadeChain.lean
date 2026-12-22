import D0.Foundation.CascadeFloorComparison
import D0.Foundation.CascadeFloorOneLoop
import D0.Foundation.CascadeFloorOrderMemory
import D0.Foundation.CascadeFloorScaleRatio

/-!
# D0-CASCADE-CHAIN-SCAFFOLD-001 — four tests in Book 01 §01.6.1c

Each step stores a failed proposition and a successful control. Their
inequivalence follows from these two fields. The examples separate a
constant test from comparison, one read from two, commuting from
noncommuting updates, and rational from irrational ratios.

Use `CascadeCarriedAssembly` and `CascadeFullForcingSynthesis` for the
subsequent constructions. `SceneCountReduction` states the additional
embeddings required to count the zones of an arbitrary scene.
-/

namespace D0.Foundation

structure CascadeStep where
  name : String
  ObligationBelow : Prop
  ObligationAbove : Prop
  insufficient : ¬ ObligationBelow
  control : ObligationAbove

theorem step_discriminates (s : CascadeStep) : ¬ (s.ObligationBelow ↔ s.ObligationAbove) := by
  intro h
  exact s.insufficient (h.mpr s.control)

theorem step_not_vacuous (s : CascadeStep) : ∃ p : Prop, p ∧ p = s.ObligationAbove :=
  ⟨s.ObligationAbove, s.control, rfl⟩

def stepOneLoop : CascadeStep where
  name := "read count is invisible to the value counter (4→5)"
  ObligationBelow := ∀ k : ℤ, runOne h₁ k ≠ runOne h₂ k
  ObligationAbove := runTwo h₁ (0, 0) ≠ runTwo h₂ (0, 0)
  insufficient := fun h => h 0 (one_loop_insufficient 0)
  control := two_loops_control

def stepOrderMemory : CascadeStep where
  name := "the torus is abelian, so order is not encoded (5→6)"
  ObligationBelow := OrderEncoded (Multiplicative (ℤ × ℤ))
  ObligationAbove := OrderEncoded (Equiv.Perm (Fin 3))
  insufficient := torus_insufficient
  control := control_orderEncoded

def stepComparison : CascadeStep where
  name := "a trace without comparison is not a trace (2→3)"
  ObligationBelow := Verifies (fun _ : Reading ℕ => True)
  ObligationAbove := Verifies (dyadAcceptor (α := ℕ))
  insufficient := accept_all_not_verifying
  control := dyad_verifies

def stepScaleRatio : CascadeStep where
  name := "a rational scale is captured (6→7)"
  ObligationBelow := ∃ q : ℚ, NonCaptured (q : ℝ)
  ObligationAbove := NonCaptured ((1 + Real.sqrt 5) / 2)
  insufficient := rational_floor_insufficient
  control := phi_non_captured

def carriedFloors : List CascadeStep :=
  [stepComparison, stepOneLoop, stepOrderMemory, stepScaleRatio]

theorem carried_floors_are_genuine :
    ∀ s ∈ carriedFloors, ¬ (s.ObligationBelow ↔ s.ObligationAbove) :=
  fun s _ => step_discriminates s

theorem chain_linked_four_five_to_five_six :
    (runTwo h₁ (0, 0) ≠ runTwo h₂ (0, 0)) ∧ ¬ OrderEncoded (Multiplicative (ℤ × ℤ)) :=
  ⟨two_loops_control, torus_insufficient⟩

/-- A separation in one direction for the specified pair of tests. -/
theorem obligations_independent :
    stepOneLoop.ObligationAbove ∧ ¬ stepOrderMemory.ObligationBelow :=
  ⟨two_loops_control, torus_insufficient⟩

theorem repairs_do_not_merge {A B : Prop} (hA : A) (hB : ¬ B) : ¬ (A ↔ B) :=
  fun h => hB (h.mp hA)

/-- Historical name. The exhibited repair fails the order test. This
statement gives no lower bound on the number of changes a different
implementation would need to meet both requirements. -/
theorem chain_length_lower_bound :
    ¬ (stepOneLoop.ObligationAbove ↔ stepOrderMemory.ObligationBelow) :=
  repairs_do_not_merge two_loops_control torus_insufficient

theorem cascade_chain_scaffold :
    (∀ s : CascadeStep, ¬ (s.ObligationBelow ↔ s.ObligationAbove)) ∧
    (∀ s ∈ carriedFloors, ¬ (s.ObligationBelow ↔ s.ObligationAbove)) ∧
    (h₁ ≠ h₂ ∧ (∀ k : ℤ, runOne h₁ k = runOne h₂ k) ∧ runTwo h₁ (0, 0) ≠ runTwo h₂ (0, 0)) ∧
    (¬ OrderEncoded (Multiplicative (ℤ × ℤ)) ∧ OrderEncoded (Equiv.Perm (Fin 3))) ∧
    ((runTwo h₁ (0, 0) ≠ runTwo h₂ (0, 0)) ∧ ¬ OrderEncoded (Multiplicative (ℤ × ℤ))) ∧
    (¬ (stepOneLoop.ObligationAbove ↔ stepOrderMemory.ObligationBelow)) :=
  ⟨step_discriminates, carried_floors_are_genuine,
   ⟨histories_differ, one_loop_insufficient, two_loops_control⟩,
   ⟨torus_insufficient, control_orderEncoded⟩,
   chain_linked_four_five_to_five_six, chain_length_lower_bound⟩

end D0.Foundation
