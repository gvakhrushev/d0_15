import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.LinearAlgebra.BilinearForm.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Module
import Mathlib.Tactic.Ring

namespace D0AffineVacuum

theorem bounded_lowering {p M a : ℝ} (hp : 0 < p) (ho : p < 1)
    (hb : ∀ n : ℕ, |a| ≤ p ^ n * M) : a = 0 := by
  have h := (tendsto_pow_atTop_nhds_zero_of_lt_one hp.le ho).mul_const M
  have ht := ge_of_tendsto h (Filter.Eventually.of_forall hb)
  rw [zero_mul] at ht
  exact abs_nonpos_iff.mp ht

theorem idempotent_diagonal {U : Type*} (D : U → U) (hi : Function.Injective D)
    (hs : ∀ u, D u = D (D u)) (u : U) : D u = u :=
  (hi (hs u)).symm

theorem golden_grade_gap {p : ℝ} (hp : 0 < p) (ho : p < 1)
    (gold : p+p^2 = 1) {d : ℕ} (hd : 2 ≤ d) : p^d + p^(2*d) < 1 := by
  have h₁ := pow_le_pow_of_le_one hp.le ho.le hd
  have h₂ := pow_le_pow_of_le_one hp.le ho.le (show 2 ≤ 2*d by omega)
  nlinarith [mul_lt_mul_of_pos_left ho hp]

theorem no_skip {p a : ℝ} (hp : 0 < p) (ho : p < 1) (gold : p+p^2 = 1)
    {d : ℕ} (hd : 2 ≤ d) (hs : a = p^d*a+p^(2*d)*a) : a = 0 := by
  have h : (1 - (p^d+p^(2*d)))*a = 0 := by linarith
  exact (mul_eq_zero.mp h).resolve_left (sub_pos.mpr (golden_grade_gap hp ho gold hd)).ne'

section
variable {U W V : Type*} [AddCommGroup U] [Module ℝ U]
variable [AddCommGroup W] [Module ℝ W] [AddCommGroup V] [Module ℝ V]

theorem conjugate_first (R : U →ₗ[ℝ] U) (N : U →ₗ[ℝ] U) (x : U)
    (h : ∀ y, R (N y) = N (R y)) (hx : N x = x) : N (R x) = R x := by
  rw [← h, hx]

theorem vacuum_pair (A : U →ₗ[ℝ] U →ₗ[ℝ] V) (b c : U)
    (hbc : A b c = A c b) (hanti : A b c = - A c b) : A b c = 0 := by
  have h : (2 : ℝ) • A b c = 0 := by
    rw [two_smul ℝ (A b c)]
    exact eq_neg_iff_add_eq_zero.mp (hanti.trans (congrArg Neg.neg hbc.symm))
  exact (smul_eq_zero.mp h).resolve_left two_ne_zero

theorem affine_step (B D : U →ₗ[ℝ] U) (b c x : U) (a : ℝ) :
    B (D x + a • c) + a • b = (B.comp D) x + a • (b + B c) := by
  simp only [map_add, map_smul, LinearMap.comp_apply, smul_add]
  abel

theorem word_pair (J : U →ₗ[ℝ] U) (P : U →ₗ[ℝ] W)
    (i : W →ₗ[ℝ] U) (hi : ∀ x, P (i x) = x)
    (hj : ∀ x, P (J (i x)) = 0) (jsq : ∀ x, J (J x) = -x)
    (a b : W) (r : U) (hr : P r = 0) (hrj : P (J r) = 0) :
    P (i a + J (i b) + r) = a ∧ -P (J (i a + J (i b) + r)) = b := by
  simp [map_add, hi, hj, jsq, hr, hrj]

variable (H : V →ₗ[ℝ] V →ₗ[ℝ] ℝ) (G : W →ₗ[ℝ] W →ₗ[ℝ] ℝ)
    (C : W →ₗ[ℝ] V) (T : V →ₗ[ℝ] W)

theorem kinetic (hc : ∀ v X, H (C v) X = -2 * G v (T X))
    (ht : ∀ v, T (C v) = (3 : ℝ) • v) (w u : W) :
    H (C w) (C u) = -6 * G w u := by
  rw [hc, ht, map_smul, smul_eq_mul]
  ring

theorem trace_nondegenerate (hc : ∀ v X, H (C v) X = -2 * G v (T X))
    (ht : ∀ v, T (C v) = (3 : ℝ) • v)
    (nd : ∀ v, (∀ u, G u v = 0) → v = 0) (w : W)
    (h : ∀ u, H (C u) (C w) = 0) : w = 0 := by
  apply nd
  intro u
  have a := h u
  rw [kinetic H G C T hc ht] at a
  linarith

theorem vacuum_stationary (hc : ∀ v X, H (C v) X = -2 * G v (T X))
    (ht : ∀ v, T (C v) = (3 : ℝ) • v)
    (nh : ∀ x, (∀ y, H x y = 0) → x = 0)
    (ng : ∀ v, (∀ u, G u v = 0) → v = 0)
    (B : V) (v w : W) :
    (∀ X u, H (B+C v) X + H (C u) (B-C w) = 0) ↔
      B = C w ∧ v = -w := by
  constructor
  · intro rows
    have hB : B + C v = 0 := nh _ (fun X => by simpa using rows X 0)
    have hv : v + w = 0 := by
      apply trace_nondegenerate H G C T hc ht ng
      intro u
      have h := rows 0 u
      rw [eq_neg_of_add_eq_zero_left hB, map_sub, map_neg] at h
      rw [map_add, map_add]
      simp only [map_zero, zero_add] at h
      linarith
    have hv' := eq_neg_of_add_eq_zero_left hv
    exact ⟨by simpa [hv'] using eq_neg_of_add_eq_zero_left hB, hv'⟩
  · rintro ⟨rfl, rfl⟩ X u
    simp

theorem recover_trace (ht : ∀ v, T (C v) = (3 : ℝ) • v) (B : V) (v w : W) :
    T (B+C v) - T (B-C w) = (3 : ℝ) • (v+w) := by
  rw [map_add, map_sub, ht, ht, smul_add]
  abel

theorem recover_connection (ht : ∀ v, T (C v) = (3 : ℝ) • v) (B : V) (v w : W) :
    (3 : ℝ) • (B+C v) - C (T (B+C v) - T (B-C w)) = (3 : ℝ) • (B-C w) := by
  rw [recover_trace C T ht, map_smul, map_add, smul_add, smul_add, smul_sub]
  abel

theorem trace_square (hc : ∀ v X, H (C v) X = -2 * G v (T X))
    (ht : ∀ v, T (C v) = (3 : ℝ) • v)
    (hs : ∀ X Y, H X Y = H Y X) (B : V) (v w : W) :
    H B B / 2 + H (C v) (B-C w) =
      H (B+C v) (B+C v) / 2 + 3 * G (v+w) (v+w) - 3 * G w w := by
  have a := kinetic H G C T hc ht (v+w) (v+w)
  simp only [map_add, LinearMap.add_apply] at a ⊢
  rw [map_sub, hs B (C v), hs (C w) (C v)] at *
  linarith [kinetic H G C T hc ht w w]

theorem extra_rows (K : U →ₗ[ℝ] U →ₗ[ℝ] ℝ)
    (dK : U →ₗ[ℝ] U →ₗ[ℝ] ℝ) (a da : U)
    (stationary : ∀ v, K a v = 0) (hs : ∀ x y, K x y = K y x)
    (tangent : ∀ v, dK a v + K da v = 0) : dK a a = 0 := by
  have h := tangent a
  rw [hs, stationary, add_zero] at h
  exact h

end

theorem ordered_trace {ι : Type*} [Fintype ι] [DecidableEq ι]
    (B : ι → ι → ι → ℝ) (w : ι → ℝ) (ν : ι)
    (tz : ∑ μ, B ν μ μ = 0) (dim : Fintype.card ι = 4) :
    (∑ μ, (B μ μ ν - B ν μ μ + (if μ = ν then w μ else 0) - w ν)) =
      (∑ μ, B μ μ ν) - 3*w ν := by
  simp only [Finset.sum_sub_distrib, Finset.sum_add_distrib, tz, Fintype.sum_ite_eq',
    Finset.sum_const, Finset.card_univ, dim]
  norm_num
  ring


theorem null_pair_block (q t : ℝ) :
    -(3/2 : ℝ)*q - (t*(-3*q*t) + (-3*q*t)*t)/4 = (3/2 : ℝ)*(t^2-1)*q := by
  ring

theorem spurious_flat (dq dt : ℝ) :
    (3/2 : ℝ)*((1^2-1)*dq+2*1*dt*0) = 0 := by
  ring

theorem source_component (t x y z : ℝ)
    (h : 2*t^2 - (t^2-x^2-y^2-z^2) = 0) :
    t = 0 ∧ x = 0 ∧ y = 0 ∧ z = 0 := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;>
    nlinarith [sq_nonneg t, sq_nonneg x, sq_nonneg y, sq_nonneg z]

theorem shifted_orbit {A R : Type*} [AddCommGroup A]
    (f : A → R) (T : A → R → R) (h : ∀ a b, T a (f b) = f (a+b))
    (a b c : A) : T a (T b (f c)) = T (a+b) (f c) ∧
      T a (T b (f c)) = T b (T a (f c)) := by
  simp only [h]
  exact ⟨by rw [add_assoc], by rw [add_left_comm]⟩

theorem shift_covariance {A R : Type*} [AddCommGroup A]
    (f : A → R) (T : A → R → R) (h : ∀ a b, T a (f b) = f (a+b))
    (g : A →+ A) (D : R → R) (hg : ∀ a, D (f a) = f (g a)) (a b : A) :
    D (T a (f b)) = T (g a) (D (f b)) := by
  rw [h, hg, map_add, hg, h]

theorem skip_from_vacuum {p : ℝ} (hp : 0 < p) (ho : p < 1) (gold : p+p^2 = 1)
    (X : ℕ → ℝ) (Y : ℕ → ℕ → ℝ)
    (eqn : ∀ d, 2 ≤ d → X d = p^d*X d+p^(2*d)*X d+
      ∑ i ∈ Finset.Ico 1 d, Y d i * X i)
    (zero : X 1 = 0) (d : ℕ) (hd : 1 ≤ d) : X d = 0 := by
  induction d using Nat.strong_induction_on with
  | h d ih =>
    by_cases h : d = 1
    · exact h.symm ▸ zero
    have hg : 2 ≤ d := by omega
    refine no_skip hp ho gold hg ?_
    have hz : ∑ i ∈ Finset.Ico 1 d, Y d i * X i = 0 := by
      apply Finset.sum_eq_zero
      intro i hi
      obtain ⟨lo, lt⟩ := Finset.mem_Ico.mp hi
      rw [ih i lt lo, mul_zero]
    simpa only [hz, add_zero] using eqn d hg

end D0AffineVacuum
