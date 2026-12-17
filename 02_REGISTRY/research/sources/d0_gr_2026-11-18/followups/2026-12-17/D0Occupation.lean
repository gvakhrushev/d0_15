import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith

/-!
Finite occupation estimates. The scalar bounds assume an independently
established trace interval. Counts include every recorded transition,
including the last one when the path is stopped at the root.
-/

namespace D0Occupation

variable {r s u V tol : ℝ}

theorem hidden_interval (hbase : r * (1 + s) ≤ V)
    (hlo : r * u ≤ V) (hhi : V ≤ r * u + tol) :
    max 0 (r * (u - (1 + s))) ≤ V - r * (1 + s) ∧
    V - r * (1 + s) ≤ r * (u - (1 + s)) + tol := by
  rw [mul_sub]
  exact ⟨max_le (sub_nonneg.mpr hbase) (by linarith), by linarith⟩

theorem tolerance_lower (hr : 0 < r) (hbase : r * (1 + s) ≤ V)
    (hhi : V ≤ r * u + tol) (hu : u ≤ 1) : r * s ≤ tol := by
  linarith [mul_le_mul_of_nonneg_left hu hr.le]

noncomputable def remaining (D r : ℝ) (t : ℕ → ℝ) (N : ℕ) : ℝ :=
  D - r * ∑ j ∈ Finset.range N, t j

theorem duration_bound {D : ℝ} {t : ℕ → ℝ} {N : ℕ} (hr : 0 < r)
    (hbase : r * (1 + s) ≤ V) (hhi : V ≤ r * u + remaining D r t N) (hu : u ≤ 1) :
    r * ((∑ j ∈ Finset.range N, t j) + s) ≤ D := by
  have h := tolerance_lower hr hbase hhi hu
  unfold remaining at h
  rw [mul_add]
  linarith

/-- The transition count on a binary record of N steps, with N + 1 positions. -/
def count (x : ℕ → Bool) (a b : Bool) (N : ℕ) : ℕ :=
  ((Finset.range N).filter (fun j => x j = a ∧ x (j + 1) = b)).card

theorem balance (x : ℕ → Bool) (N : ℕ) :
    (count x true false N : ℝ) - count x false true N =
      (if x 0 then (1 : ℝ) else 0) - (if x N then (1 : ℝ) else 0) := by
  unfold count
  rw [Finset.natCast_card_filter, Finset.natCast_card_filter]
  induction N with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, Finset.sum_range_succ]
    have hstep :
        (if x n = true ∧ x (n + 1) = false then (1 : ℝ) else 0) -
        (if x n = false ∧ x (n + 1) = true then (1 : ℝ) else 0) =
        (if x n then (1 : ℝ) else 0) - (if x (n + 1) then (1 : ℝ) else 0) := by
      cases x n <;> cases x (n + 1) <;> simp
    linarith only [ih, hstep]

theorem count_le (x : ℕ → Bool) (N : ℕ) :
    (count x true false N : ℝ) ≤ 1 + count x false true N := by
  have h := balance x N
  split_ifs at h <;> linarith

variable {I : Type*} [Fintype I]

noncomputable def expected (w : I → ℝ) (x : I → ℕ → Bool) (N : ℕ) (a b : Bool) : ℝ :=
  ∑ i, w i * count (x i) a b N

theorem expected_le (w : I → ℝ) (x : I → ℕ → Bool) (N : ℕ)
    (hw : ∀ i, 0 ≤ w i) (hm : ∑ i, w i ≤ 1) :
    expected w x N true false ≤ 1 + expected w x N false true := by
  calc
    _ ≤ ∑ i, w i * (1 + (count (x i) false true N : ℝ)) :=
      Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (count_le (x i) N) (hw i)
    _ ≤ _ := by
      simp only [mul_add, mul_one, Finset.sum_add_distrib, expected]
      linarith only [hm]

/-- Extra occupation must be paid by reverse transitions or unobserved time. -/
theorem reverse_budget (w : I → ℝ) (x : I → ℕ → Bool) (N : ℕ)
    (hw : ∀ i, 0 ≤ w i) (hm : ∑ i, w i ≤ 1)
    (hr : 0 < r) (hbase : r * (1 + s) ≤ V)
    (hhi : V ≤ r * expected w x N true false + tol) :
    r * s ≤ r * expected w x N false true + tol := by
  linarith [mul_le_mul_of_nonneg_left (expected_le w x N hw hm) hr.le]

end D0Occupation
