import Mathlib.Data.Real.Archimedean
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.Order.Archimedean.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity

/-!
Local balances for ordered prefixes. These lemmas separate a property of a
preparation from admissibility of comparing two independent draws or replacing
the terminal addresses of a packet. See LOCAL_BALANCE_RU.md.
-/

namespace D0.LocalBalance

variable {U X : Type*}

/-- An ordered pair of independent preparations with the same finite masses. -/
theorem paired_score (nodes : Finset U) (samples : Finset X)
    (μ : X → ℝ) (z : U → X → ℝ) :
    ∑ x ∈ samples, ∑ y ∈ samples, μ x * μ y * (∑ u ∈ nodes, z u x * z u y) =
    ∑ u ∈ nodes, (∑ x ∈ samples, μ x * z u x) ^ 2 := by
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm]
  conv_lhs =>
    arg 2
    ext y
    rw [Finset.sum_comm]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro u _
  rw [pow_two, Finset.sum_mul]
  simp only [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro y _
  apply Finset.sum_congr rfl
  intro x _
  ring

theorem zero_defect (nodes : Finset U) (e : U → ℝ)
    (h : ∑ u ∈ nodes, e u ^ 2 = 0) {u : U} (hu : u ∈ nodes) : e u = 0 := by
  have hle := Finset.single_le_sum (f := fun v => (e v)^2)
    (fun v _ => sq_nonneg (e v)) hu
  rw [h] at hle
  nlinarith

/-- The proof only needs the A-ray of each prefix under test. -/
theorem ray (p : ℝ) (hp : 0 < p) (hlt : p < 1) (root : p + p^2 = 1)
    (A : U → U) (a : U → ℝ) (h0 : ∀ u, 0 ≤ a u) (h1 : ∀ u, a u ≤ 1)
    (balance : ∀ u, a u = a (A u) + a (A (A u))) (u : U) :
    a (A u) = p * a u := by
  have step (v : U) : a (A v) - p * a v =
      -p * (a (A (A v)) - p * a (A v)) := by
    rw [balance v]
    nlinarith [congrArg (fun t : ℝ => t * a (A v)) root]
  have bound (n : ℕ) (v : U) : |a (A v) - p * a v| ≤ p^n := by
    induction n generalizing v with
    | zero =>
      rw [pow_zero, abs_le]
      constructor <;> nlinarith [h0 (A v), h1 (A v), h0 v, h1 v]
    | succ n ih =>
      rw [step v, abs_mul, abs_neg, abs_of_pos hp, pow_succ']
      exact mul_le_mul_of_nonneg_left (ih (A v)) hp.le
  by_contra h
  obtain ⟨n, hn⟩ := exists_pow_lt_of_lt_one (abs_pos.mpr (sub_ne_zero.mpr h)) hlt
  exact (not_lt_of_ge (bound n u)) hn

/-- Repetition is of the whole preparation. No iid hypothesis inside a word. -/
theorem amplify {x y z s : ℝ} (hy : 0 ≤ y) (hxy : y < x)
    (hz : 0 < z) (hs : 0 ≤ s) :
    ∃ m : ℕ, 0 < m ∧ y^m * s < x^m * z := by
  have hx : 0 < x := hy.trans_lt hxy
  obtain ⟨n, hn⟩ := exists_pow_lt_of_lt_one
    (show 0 < z / (s+1) by positivity) (show y / x < 1 by rwa [div_lt_one hx])
  have hstep : (y / x) ^ (n+1) ≤ (y / x) ^ n := by
    rw [pow_succ]
    exact mul_le_of_le_one_right (pow_nonneg (div_nonneg hy hx.le) _)
      ((div_le_one hx).mpr hxy.le)
  have h := hstep.trans_lt hn
  rw [div_pow, div_lt_div_iff₀ (by positivity) (by positivity)] at h
  exact ⟨n+1, Nat.succ_pos _, by nlinarith [pow_nonneg hy (n+1)]⟩

/-- A single occupied long marker and both orientations determine all odds. -/
theorem no_swap {z s : ℝ} (hz : 0 < z) (hs : 0 ≤ s)
    (a : U → ℝ) (A B : U → U) (ha : ∀ u, 0 ≤ a u)
    (passive : ∀ u (m : ℕ), 0 < m →
      a (B u)^m * z ≤ a (A (A u))^m * s ∧
      a (A (A u))^m * z ≤ a (B u)^m * s) (u : U) :
    a (B u) = a (A (A u)) := by
  rcases lt_trichotomy (a (B u)) (a (A (A u))) with h|h|h
  · obtain ⟨m, hm, h'⟩ := amplify (ha _) h hz hs
    exact False.elim ((not_lt_of_ge (passive u m hm).2) h')
  · exact h
  · obtain ⟨m, hm, h'⟩ := amplify (ha _) h hz hs
    exact False.elim ((not_lt_of_ge (passive u m hm).1) h')

theorem continuation (p : ℝ) (hp : 0 < p) (hlt : p < 1) (root : p + p^2 = 1)
    (A B : U → U) (a : U → ℝ) (h0 : ∀ u, 0 ≤ a u) (h1 : ∀ u, a u ≤ 1)
    (split : ∀ u, a u = a (A u) + a (B u))
    (balance : ∀ u, a (B u) = a (A (A u))) (u : U) :
    a (A u) = p * a u ∧ a (B u) = p^2 * a u := by
  have h := ray p hp hlt root A a h0 h1
    (fun v => (split v).trans (congrArg (a (A v) + ·) (balance v))) u
  refine ⟨h, ?_⟩
  nlinarith [split u, congrArg (fun t : ℝ => t * a u) root]

end D0.LocalBalance
