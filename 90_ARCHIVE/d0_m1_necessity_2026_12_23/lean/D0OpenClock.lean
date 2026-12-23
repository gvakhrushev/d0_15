import D0M1Controls
import Mathlib.Analysis.Normed.Algebra.MatrixExponential
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.LinearAlgebra.Matrix.Kronecker
import Mathlib.LinearAlgebra.Matrix.Reindex

open Matrix
open scoped Matrix Kronecker

/-!
Full G12-G14 heat and feedback determinant on an arbitrary finite clock.
An enlargement of the set of accessible outputs may REMOVE the whole
field response. Prefix permutation conjugacy suffices on every release.
-/
namespace D0.OpenClock
open D0.GRFinish Filter Topology

noncomputable section
variable {I : Type} [Fintype I] [DecidableEq I]

abbrev Op (J : Type) := Matrix J J ℂ

def move (e : Equiv.Perm I) := reindexAlgEquiv ℂ ℂ e

theorem adjoint (e : Equiv.Perm I) (A : Op I) :
    (move e A)ᴴ = move e (Aᴴ) := by
  exact conjTranspose_reindex e e A

theorem heat_trace (e : Equiv.Perm I) (A : Op I) :
    trace (NormedSpace.exp (move e A)) = trace (NormedSpace.exp A) := by
  have co : Continuous (move e) := (move e).toLinearMap.continuous_of_finiteDimensional
  have eq : move e (NormedSpace.exp A) = NormedSpace.exp (move e A) := by
    open scoped Matrix.Norms.Operator in
      exact NormedSpace.map_exp (move e) co A
  rw [← eq]
  exact Equiv.sum_comp e.symm (fun i => NormedSpace.exp A i i)

def laplace (B C : Op (Fin 33)) (U : Op I) : Op (Fin 33 × I) :=
  1 - B ⊗ₖ (1 : Op I) - C ⊗ₖ (U + Uᴴ)

theorem on_scene (e : Equiv.Perm I) (B : Op (Fin 33)) (U : Op I) :
    B ⊗ₖ (move e U) = move ((Equiv.refl _).prodCongr e) (B ⊗ₖ U) :=
  kroneckerMap_reindex_right (· * ·) e e B U

theorem conjugate (e : Equiv.Perm I) (B C : Op (Fin 33)) (U : Op I) :
    laplace B C (move e U) = move ((Equiv.refl _).prodCongr e) (laplace B C U) := by
  have unity := on_scene e B (1 : Op I)
  rw [map_one] at unity
  rw [laplace,laplace,adjoint,← map_add,on_scene,map_sub,map_sub,map_one,← unity]

def partition (B C : Op (Fin 33)) (β : ℂ) (U : Op I) : ℂ :=
  359 * (Fintype.card I : ℂ) + 2 * trace (NormedSpace.exp ((-β) • laplace B C U))

theorem heat (e : Equiv.Perm I) (B C : Op (Fin 33)) (β : ℂ) (U : Op I) :
    partition B C β (move e U) = partition B C β U := by
  rw [partition,conjugate,← map_smul,heat_trace,partition]

def feedback (z : ℂ) (P U : Op I) :=
  (1 - z • (P * Uᴴ * (1 - P) * U * P)).det

theorem loss (e : Equiv.Perm I) (z : ℂ) (P U : Op I) (stable : move e P = P) :
    feedback z P (move e U) = feedback z P U := by
  unfold feedback
  conv_rhs => rw [← det_reindexAlgEquiv ℂ ℂ e]
  change _ = (move e _).det
  simp only [adjoint,map_sub,map_one,map_smul,map_mul,stable]

/-- In particular the real logs in the full experiment have equal inputs.
The complex identities do not require a branch of log or a determinant cutoff. -/
def price (B C : Op (Fin 33)) (β z : ℝ) (copies : ℕ) (P U : Op I) : ℝ :=
  β⁻¹ * Real.log (partition B C β U).re -
    (copies : ℝ) * Real.log (feedback z P U).re

theorem full_price (e : Equiv.Perm I) (B C : Op (Fin 33)) (β z : ℝ) (m : ℕ)
    (P U : Op I) (stable : move e P = P) :
    price B C β z m P (move e U) = price B C β z m P U := by
  rw [price,heat,loss e _ _ _ stable,price]

theorem stable_mask (e : Equiv.Perm I) (p : I → ℂ) (same : ∀ i, p (e i) = p i) :
    move e (diagonal p) = diagonal p := by
  ext i j
  change diagonal p (e.symm i) (e.symm j) = _
  have h := same (e.symm i)
  rw [Equiv.apply_symm_apply] at h
  by_cases eq : i = j
  · subst j
    simpa using h.symm
  · simp [diagonal,eq]

/-- Every signed address is tested against the same fully charged controls.
The clock dimension can change between levels. Old bills are included in U. -/
theorem zero_at_stage (s : Stage) {J : Type} [Fintype J]
    (B C : Op (Fin 33)) (β z : ℝ) (m : ℕ) (p : I → ℂ) (U : Op I)
    (orders : J → Equiv.Perm I)
    (stable : ∀ j i, p (orders j i) = p i)
    (row : J → s.V →L[ℝ] ℝ)
    (bill : s.paid = ∑ j, (price B C β z m (diagonal p) (move (orders j) U) -
      price B C β z m (diagonal p) U) • row j) : s.paid = 0 := by
  rw [bill]
  exact Finset.sum_eq_zero fun j _ => by
    rw [full_price _ _ _ _ _ _ _ _ (stable_mask _ _ (stable j)),sub_self,zero_smul]

theorem no_calibration (F : Family) (t : F.Tape) (x : F.Field)
    (h : F.Limits) (tx : F.tends t x) (bad : ¬ F.solves x)
    (empty : ∀ k, (F.stage t k).paid = 0) : ¬ F.Work :=
  D0.M1Test.any_calibration_fails F t empty (fun small => bad (h.forward _ _ tx small))

theorem change_needed (e : Equiv.Perm I) (B C : Op (Fin 33)) (β z : ℝ)
    (m : ℕ) (p : I → ℂ) (U : Op I)
    (different : price B C β z m (diagonal p) (move e U) ≠ price B C β z m (diagonal p) U) :
    ∃ i, p (e i) ≠ p i := by
  by_contra! all
  exact different (full_price e B C β z m _ _ (stable_mask _ p all))

/-- The physical gain may vanish. The impossibility of a new calibration
also holds for every positive number a reader might propose instead. -/
def opened (F : Family) (factor : F.Tape → ℕ → ℝ) : Family :=
  { F with stage := fun t k =>
    {F.stage t k with paid := 0, gain := factor t k} }

theorem opened_result (F : Family) (factor : F.Tape → ℕ → ℝ)
    (a : F.Admission) (l : F.Limits) :
    let H := opened F factor
    H.Admission ∧ H.Limits ∧ ¬ H.Work ∧ ¬ H.Conclusion := by
  let H := opened F factor
  have ll : H.Limits := ⟨l.inhabited,l.offShell,l.count,l.forward,l.backward⟩
  obtain ⟨t,x,tx,off⟩ := ll.offShell
  refine ⟨⟨a.required,a.allowed⟩,ll,no_calibration H t x ll tx off (fun _ => rfl),?_⟩
  intro c
  obtain ⟨t',_,_,_,bad⟩ := c.2.2.1
  apply bad
  have empty (k) : (H.stage t' k).normalized = 0 := by
    have e : (H.stage t' k).paid = 0 := rfl
    rw [Stage.normalized,e,smul_zero]
  change H.stationary t'
  unfold Family.stationary Family.small
  simp only [empty,norm_zero,mul_zero]
  exact tendsto_const_nhds

end
end D0.OpenClock
