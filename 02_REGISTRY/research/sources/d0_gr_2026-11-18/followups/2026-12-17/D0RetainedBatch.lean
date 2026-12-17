import Mathlib

/-! Composition for a retained batch.  The inputs are *physical* row errors
and right lifts.  No gate identity, choice of task or stationarity is assumed
proved by this file. -/
namespace D0RetainedBatch

open Finset

variable {ι : Type*} [Fintype ι]

/-- Pulling a diagonal test through all forward decoders at once. -/
theorem lift {E X : Type*} [AddCommGroup E] [Module ℝ E]
    (A : ι → X → E) (R : E → X) (x : E)
    (h : ∀ i, A i (R x) = x) (hn : (Fintype.card ι : ℝ) ≠ 0) :
    (Fintype.card ι : ℝ)⁻¹ • (∑ i, A i (R x)) = x := by
  simp_rw [h]
  rw [sum_const, card_univ, ← Nat.cast_smul_eq_nsmul ℝ, inv_smul_smul₀ hn]

/-- The factor on the log determinant uses the number of addresses per slot.
The path gain instead uses one logarithm per slot. -/
theorem two_gains (d M L r z q g ell : ℝ)
    (hm : 0 < M) (hl : 0 < L) (hr : 0 < r) (hz : 0 < z)
    (hq : 0 < q) (ha : z*q < 1) (hg : 0 < g) (he : 0 < ell) :
    (r*(L/M)*(z/(1-z*q))*d)/(r*L*(z/(1-z*q))*g) = d/(M*g) ∧
    (d/(2*ell*q))/(M*g/(2*ell*q)) = d/(M*g) := by
  have ht : 0 < 1-z*q := by linarith
  constructor <;> field_simp

/-- All independent blocks, without cancellation between them. The estimate
also applies to finite endpoint covectors with unrelated controller rows. -/
theorem full_error {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (u a : ι → E) (w : E) (G eps B : ℝ) (hg : 0 < G)
    (hn : 0 < (Fintype.card ι : ℝ))
    (h : ∀ i, ‖u i - (G / (Fintype.card ι : ℝ)) • a i‖ ≤
      G / (Fintype.card ι : ℝ) * eps) (hw : ‖w‖ ≤ B) :
    ‖G⁻¹ • ((∑ i, u i) + w) -
      (Fintype.card ι : ℝ)⁻¹ • (∑ i, a i)‖ ≤ eps + B / G := by
  let m := (Fintype.card ι : ℝ)
  have he : G⁻¹ * (G / m) = m⁻¹ := by
    change 0 < m at hn
    field_simp
  have hsum : ‖∑ i, (u i - (G / m) • a i)‖ ≤ G * eps := by
    refine le_trans (norm_sum_le _ _) ?_
    refine le_trans (sum_le_sum (fun i _ => h i)) ?_
    rw [sum_const, card_univ, nsmul_eq_mul]
    change m * (G / m * eps) ≤ _
    change 0 < m at hn
    apply le_of_eq
    field_simp
  have haux : ‖G⁻¹ • ((∑ i, (u i - (G / m) • a i)) + w)‖ ≤ eps + B / G := by
    rw [norm_smul, Real.norm_eq_abs, abs_of_pos (inv_pos.mpr hg)]
    refine le_trans (mul_le_mul_of_nonneg_left
      (le_trans (norm_add_le _ _) (add_le_add hsum hw)) (by positivity)) ?_
    apply le_of_eq
    field_simp
  rw [sum_sub_distrib, ← smul_sum, smul_add, smul_sub, smul_smul, he,
      sub_add_eq_add_sub] at haux
  rw [smul_add]
  exact haux

/-- A nonzero field test survives both full-source and right-lift error. -/
theorem separator (s observed error liftCost : ℝ)
    (bound : |observed - s| ≤ liftCost * error)
    (small : liftCost * error < |s|) : observed ≠ 0 := by
  intro h
  rw [h, zero_sub, abs_neg] at bound
  exact (not_lt_of_ge bound) small

/-- Sum disjoint heat ranks before dividing by the physical gain.
There is no factor equal to the number of addresses. -/
theorem address_budget (d e : ι → ℝ) (D c : ℝ)
    (hc : 0 ≤ c) (hD : 0 < D) (budget : ∑ i, d i ≤ D)
    (rows : ∀ i, e i ≤ c * d i / D) : ∑ i, e i ≤ c := by
  refine le_trans (sum_le_sum (fun i _ => rows i)) ?_
  rw [← sum_div, ← mul_sum, div_le_iff₀ hD]
  exact mul_le_mul_of_nonneg_left budget hc

/-- Two projections onto a common response, with both old and new
remainders measured on the full product. -/
theorem same_source {E : Type*} [NormedAddCommGroup E]
    (a b s : E) (x y : ℝ) (ha : ‖a - s‖ ≤ x) (hb : ‖b - s‖ ≤ y) :
    ‖a - b‖ ≤ x + y := by
  rw [← sub_sub_sub_cancel_right a b s]
  exact le_trans (norm_sub_le _ _) (add_le_add ha hb)

/-- An anonymous binary decision on 2*n+1 reports depends only on the count.
Monotonicity and symmetry under exchange of outcomes force strict majority. -/
theorem anonymous_rule (n : ℕ) (f : ℕ → Prop)
    (mono : ∀ a b, a ≤ b → b ≤ 2*n+1 → f a → f b)
    (dual : ∀ a, a ≤ 2*n+1 → (f (2*n+1-a) ↔ ¬f a))
    (i : ℕ) (hi : i ≤ 2*n+1) : f i ↔ n < i := by
  constructor
  · intro h
    by_contra hn
    have h' := mono i (2*n+1-i) (by omega) (by omega) h
    exact (dual i hi).mp h' h
  · intro hn
    by_contra h
    have h' := (dual i hi).mpr h
    exact h (mono (2*n+1-i) i (by omega) hi h')

/-- Earlier sharp steps have zero leakage.  The last report determines
a mixed stop exactly on a tied prefix. -/
theorem pivotal (n i : ℕ) (q : ℝ) :
    (if n < i then 1-q else 0) + (if n < i+1 then q else 0) =
      if i < n then 0 else if i = n then q else 1 := by
  split_ifs <;> first | ring1 | omega

end D0RetainedBatch
