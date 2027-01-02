import D0.Foundation.ProspectiveExecution
import Mathlib.InformationTheory.Hamming
import Mathlib.Data.Fintype.Option
import Mathlib.Data.Fintype.Prod

/-!
# Operational Cost Uniqueness: Closing the `AnyCalibration` Divergence

In `02_REGISTRY/audit_2026_12_29/inputs/AnyCalibration.lean`, two symmetric,
strictly monotone, subadditive cost scales on `2k + 1` binary sites agree on
every mask of cardinality `≤ k` yet select disjoint optimal trajectories on the
same task (`start → goal` in two ticks).

This module identifies the exact minimal operational axiom that closes that gap:
**disjoint-support additivity** (independent subsystem additivity) together with
single-site isotropy and positive unit cost.

Main results (zero `sorry`, zero custom axioms):
1. `AdditiveIsotropicMaskCost.cost_eq_unit_mul_card`: every disjoint-additive,
   isotropic, positive mask cost is a positive scalar multiple of Hamming weight.
2. `trajectory_order_invariant`: any two such cost scales induce the exact same
   preorder on all finite trajectories (of any length, for any task).
3. `prospectiveExecution_transport`: any `ProspectiveExecution` optimum under one
   such cost scale is automatically an exact `ProspectiveExecution` optimum under
   every other such cost scale.
4. `anyCalibration_low_violates_disjoint_add`: sharpness — the `AnyCalibration.low`
   metric fails disjoint-support additivity for every `k ≥ 1`, proving that
   subadditivity + monotonicity + `≤ k`-agreement is strictly weaker than
   independent subsystem additivity.

Scope note: this closes the *scale-selection* gap (`AnyCalibration`) once
prospective minimization is assumed; deriving the prospective minimization
premise itself from M1 record sufficiency remains an explicit separate layer
(see `ProspectiveExecution.lean`).
-/

namespace D0.Foundation.CostUniqueness

open D0.Foundation.EndogenousActionQuantum

abbrev Index (k : ℕ) := Option (Bool × Fin k)
abbrev State (k : ℕ) := Index k → Bool
abbrev Mask (k : ℕ) := Finset (Index k)

/-- Flip every bit in `s`. -/
def flip {k : ℕ} (x : State k) (s : Mask k) : State k :=
  fun i => if i ∈ s then !(x i) else x i

/-- Minimal operational cost law on finite bit-flip masks:
empty move costs zero, disjoint simultaneous flips add independently,
all single-site flips have equal positive unit cost. -/
structure AdditiveIsotropicMaskCost (k : ℕ) where
  cost : Mask k → ℕ
  empty_zero : cost ∅ = 0
  disjoint_add : ∀ s t : Mask k, Disjoint s t → cost (s ∪ t) = cost s + cost t
  isotropic : ∀ i j : Index k, cost {i} = cost {j}
  pos_unit : 0 < cost {none}

/-- Uniqueness up to positive scale: any disjoint-additive isotropic mask cost
is `unit * s.card`. -/
theorem AdditiveIsotropicMaskCost.cost_eq_unit_mul_card {k : ℕ}
    (C : AdditiveIsotropicMaskCost k) (s : Mask k) :
    C.cost s = C.cost {none} * s.card := by
  induction s using Finset.induction_on with
  | empty =>
    simp [C.empty_zero]
  | @insert a s ha ih =>
    rw [Finset.card_insert_of_notMem ha, ← Finset.singleton_union,
        C.disjoint_add {a} s (Finset.disjoint_singleton_left.mpr ha),
        C.isotropic a none, ih]
    ring

/-- Cumulative discrete cost along a trajectory of masks. -/
def totalCost {k : ℕ} (cost : Mask k → ℕ) (w : List (Mask k)) : ℕ :=
  (w.map cost).sum

/-- Cumulative Hamming weight along a trajectory of masks. -/
def hammingTotal {k : ℕ} (w : List (Mask k)) : ℕ :=
  (w.map Finset.card).sum

theorem totalCost_eq_unit_mul_dist {k : ℕ}
    (C : AdditiveIsotropicMaskCost k) (w : List (Mask k)) :
    totalCost C.cost w = C.cost {none} * hammingTotal w := by
  induction w with
  | nil =>
    simp [totalCost, hammingTotal]
  | cons s t ih =>
    simp only [totalCost, hammingTotal, List.map_cons, List.sum_cons] at ih ⊢
    rw [C.cost_eq_unit_mul_card s, ih]
    ring

/-- Any two disjoint-additive isotropic mask costs induce the exact same
trajectory preorder across all tasks and all path lengths. -/
theorem trajectory_order_invariant {k : ℕ}
    (C₁ C₂ : AdditiveIsotropicMaskCost k) (u v : List (Mask k)) :
    totalCost C₁.cost u ≤ totalCost C₁.cost v ↔
    totalCost C₂.cost u ≤ totalCost C₂.cost v := by
  rw [totalCost_eq_unit_mul_dist C₁ u, totalCost_eq_unit_mul_dist C₁ v,
      totalCost_eq_unit_mul_dist C₂ u, totalCost_eq_unit_mul_dist C₂ v]
  constructor
  · intro h
    exact Nat.mul_le_mul_left (C₂.cost {none}) (Nat.le_of_mul_le_mul_left h C₁.pos_unit)
  · intro h
    exact Nat.mul_le_mul_left (C₁.cost {none}) (Nat.le_of_mul_le_mul_left h C₂.pos_unit)

/-! ## Bridge to `ProspectiveDynamics` and `ProspectiveExecution` -/

/-- Real-valued `ProspectiveDynamics` induced by a mask cost `C` and admissibility rule. -/
def maskDynamics (k : ℕ) (allowedMask : State k → Mask k → Prop)
    (C : AdditiveIsotropicMaskCost k) : ProspectiveDynamics where
  State := State k
  Action := Mask k
  step := flip
  allowed := allowedMask
  price := fun _ s => (C.cost s : ℝ)

theorem maskDynamics_run_eq {k : ℕ} (allowedMask : State k → Mask k → Prop)
    (C₁ C₂ : AdditiveIsotropicMaskCost k) (x : State k) (w : List (Mask k)) :
    (maskDynamics k allowedMask C₁).run x w =
    (maskDynamics k allowedMask C₂).run x w := by
  induction w generalizing x with
  | nil => rfl
  | cons s t ih => exact ih (flip x s)

theorem maskDynamics_executable_eq {k : ℕ} (allowedMask : State k → Mask k → Prop)
    (C₁ C₂ : AdditiveIsotropicMaskCost k) (x : State k) (w : List (Mask k)) :
    (maskDynamics k allowedMask C₁).executable x w ↔
    (maskDynamics k allowedMask C₂).executable x w := by
  induction w generalizing x with
  | nil => exact Iff.rfl
  | cons s t ih =>
    simp only [ProspectiveDynamics.executable, maskDynamics]
    exact and_congr_right fun _ => ih (flip x s)

theorem maskDynamics_totalPrice_eq {k : ℕ} (allowedMask : State k → Mask k → Prop)
    (C : AdditiveIsotropicMaskCost k) (x : State k) (w : List (Mask k)) :
    (maskDynamics k allowedMask C).totalPrice x w = (totalCost C.cost w : ℝ) := by
  induction w generalizing x with
  | nil =>
    simp [ProspectiveDynamics.totalPrice, totalCost]
  | cons s t ih =>
    simp only [ProspectiveDynamics.totalPrice, totalCost,
      List.map_cons, List.sum_cons, Nat.cast_add]
    rw [ih]
    rfl

/-- Exact transport of prospective optima: any optimal trajectory under `C₁` is
automatically optimal under every other disjoint-additive isotropic cost `C₂`. -/
def prospectiveExecution_transport {k : ℕ}
    (allowedMask : State k → Mask k → Prop)
    (C₁ C₂ : AdditiveIsotropicMaskCost k)
    (E : ProspectiveExecution (maskDynamics k allowedMask C₁)) :
    ProspectiveExecution (maskDynamics k allowedMask C₂) where
  initial := E.initial
  goal := E.goal
  chosen := E.chosen
  chosen_executable := (maskDynamics_executable_eq allowedMask C₁ C₂ E.initial E.chosen).mp
    E.chosen_executable
  chosen_goal := by
    rw [← maskDynamics_run_eq allowedMask C₁ C₂ E.initial E.chosen]
    exact E.chosen_goal
  optimal := by
    intro alt halt hgoal
    have halt₁ : (maskDynamics k allowedMask C₁).executable E.initial alt :=
      (maskDynamics_executable_eq allowedMask C₁ C₂ E.initial alt).mpr halt
    have hgoal₁ : E.goal ((maskDynamics k allowedMask C₁).run E.initial alt) := by
      rw [maskDynamics_run_eq allowedMask C₁ C₂ E.initial alt]
      exact hgoal
    have hopt₁ := E.optimal alt halt₁ hgoal₁
    rw [maskDynamics_totalPrice_eq, maskDynamics_totalPrice_eq] at hopt₁ ⊢
    exact_mod_cast (trajectory_order_invariant C₁ C₂ E.chosen alt).mp (by exact_mod_cast hopt₁)

/-! ## Sharpness: `AnyCalibration.low` fails disjoint-support additivity -/

def anyCalibrationLow (k : ℕ) (s : Mask k) : ℕ :=
  min (4 * s.card) (3 * k + s.card)

def halfMask (k : ℕ) (b : Bool) : Mask k :=
  Finset.univ.image (fun i : Fin k => some (b, i))

/-- For every `k ≥ 1`, the `AnyCalibration` subadditive metric `low` strictly
violates disjoint-support additivity (`5k + 1 < 8k + 1`). -/
theorem anyCalibration_low_violates_disjoint_add {k : ℕ} (hk : 1 ≤ k) :
    ∃ s t : Mask k, Disjoint s t ∧
      anyCalibrationLow k (s ∪ t) ≠ anyCalibrationLow k s + anyCalibrationLow k t := by
  let s : Mask k := halfMask k false
  let t : Mask k := insert none (halfMask k true)
  have hdisj : Disjoint s t := by
    rw [Finset.disjoint_left]
    intro x hx ht
    simp only [s, halfMask, Finset.mem_image, Finset.mem_univ, true_and] at hx
    rcases hx with ⟨i, rfl⟩
    simp only [t, halfMask, Finset.mem_insert, Finset.mem_image, Finset.mem_univ, true_and] at ht
    rcases ht with h | ⟨j, h⟩ <;> simp at h
  have hunion : s ∪ t = Finset.univ := by
    ext x
    simp only [Finset.mem_union, Finset.mem_univ, iff_true, s, t, halfMask,
      Finset.mem_insert, Finset.mem_image, true_and]
    cases x with
    | none => right; left; rfl
    | some p =>
      cases p with
      | mk b i =>
        cases b
        · left; exact ⟨i, rfl⟩
        · right; right; exact ⟨i, rfl⟩
  have hcard_half (b : Bool) : (halfMask k b).card = k := by
    unfold halfMask
    rw [Finset.card_image_of_injective]
    · simp
    · intro i j e; simpa using e
  have hnone_notMem : none ∉ halfMask k true := by
    simp [halfMask]
  have hs_card : s.card = k := hcard_half false
  have ht_card : t.card = k + 1 := by
    show (insert none (halfMask k true)).card = k + 1
    rw [Finset.card_insert_of_notMem hnone_notMem, hcard_half true]
  have hunion_card : (s ∪ t).card = 2 * k + 1 := by
    rw [hunion]
    simp [Index]
  refine ⟨s, t, hdisj, ?_⟩
  unfold anyCalibrationLow
  rw [hunion_card, hs_card, ht_card]
  omega

end D0.Foundation.CostUniqueness
