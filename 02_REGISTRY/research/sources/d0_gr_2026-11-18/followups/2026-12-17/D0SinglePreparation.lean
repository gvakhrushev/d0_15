import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace D0SinglePreparation

noncomputable def contrast (x y : ℝ) : ℝ := ((x+y)^2 - (x-y)^2) / 4

theorem polarization (x y : ℝ) : contrast x y = x*y := by
  unfold contrast
  ring

theorem scaled_check (x y a b c M : ℝ) (hM : 0 < M) (hc : c^2*M = 1) :
    contrast (c*x) (c*y) - contrast (c*a) (c*b) = (x*y-a*b)/M := by
  rw [polarization, polarization, eq_div_iff hM.ne']
  calc
    _ = c^2*M*(x*y-a*b) := by ring
    _ = _ := by rw [hc, one_mul]

theorem determinant (z a s : ℝ) :
    1-z+z^2*(1/2+a*s)*(1-(1/2+a*s)) =
      (1-z+z^2/4) - z^2*a^2*s^2 := by ring

noncomputable def f (L s : ℝ) : ℝ := s / (1-L*s^2)
noncomputable def row (L τ s B : ℝ) : ℝ := f L s / τ + B

theorem residual (L τ u B K : ℝ) (hτ : 0 < τ)
    (hu : 0 ≤ L*u^2) (hu' : L*u^2 ≤ 1/2) (hB : |B| ≤ K) :
    |u| ≤ τ * (|row L τ u B| + K) := by
  have hd : 0 < 1-L*u^2 := by linarith
  calc
    |u| ≤ |f L u| := by
      rw [f, abs_div, abs_of_pos hd, le_div_iff₀ hd]
      nlinarith [mul_nonneg (abs_nonneg u) hu]
    _ = τ * |f L u / τ| := by
      rw [abs_div, abs_of_pos hτ, mul_div_cancel₀ _ hτ.ne']
    _ ≤ _ := by
      apply mul_le_mul_of_nonneg_left _ hτ.le
      have h := abs_add_le (row L τ u B) (-B)
      rw [abs_neg] at h
      unfold row at *
      rw [add_neg_cancel_right] at h
      exact h.trans (add_le_add_right hB _)

theorem lipschitz (L s t : ℝ) (hL : 0 ≤ L)
    (hs : L*s^2 ≤ 1/2) (ht : L*t^2 ≤ 1/2) :
    |f L s - f L t| ≤ 6 * |s-t| := by
  have ds : 0 < 1-L*s^2 := by linarith
  have dt : 0 < 1-L*t^2 := by linarith
  have a : 0 ≤ 1+L*s*t := by nlinarith [mul_nonneg hL (sq_nonneg (s+t))]
  have b : 1+L*s*t ≤ 3/2 := by nlinarith [mul_nonneg hL (sq_nonneg (s-t))]
  have d : 1/4 ≤ (1-L*s^2)*(1-L*t^2) := by
    nlinarith [mul_nonneg (sub_nonneg.mpr hs) (sub_nonneg.mpr ht)]
  have step : f L s - f L t = (s-t)*(1+L*s*t)/((1-L*s^2)*(1-L*t^2)) := by
    unfold f
    generalize hx : 1-L*s^2 = x at ds ⊢
    generalize hy : 1-L*t^2 = y at dt ⊢
    field_simp
    rw [← hx, ← hy]
    ring
  rw [step, abs_div, abs_mul, abs_of_nonneg a, abs_of_pos (mul_pos ds dt),
      div_le_iff₀ (mul_pos ds dt)]
  calc
    _ ≤ |s-t| * (6 * ((1-L*s^2)*(1-L*t^2))) :=
      mul_le_mul_of_nonneg_left (by linarith) (abs_nonneg _)
    _ = _ := by ring

theorem recovery (L τ B : ℝ) (hL : 0 ≤ L) (hτ : 0 < τ)
    (h : L*(-τ*B)^2 ≤ 1/2) :
    |row L τ (-τ*B) B| ≤ 2*L*τ^2*|B|^3 := by
  have hd : 0 < 1-L*(-τ*B)^2 := by linarith
  have step : row L τ (-τ*B) B = -(L*τ^2*B^3)/(1-L*(-τ*B)^2) := by
    unfold row f
    generalize hx : 1-L*(-τ*B)^2 = x at hd ⊢
    field_simp
    rw [← hx]
    ring
  rw [step, abs_div, abs_neg, abs_mul, abs_of_nonneg (mul_nonneg hL (sq_nonneg τ)),
      abs_pow, abs_of_pos hd, div_le_iff₀ hd]
  have pos : 0 ≤ L*τ^2*|B|^3 := by positivity
  nlinarith [mul_nonneg pos (sub_nonneg.mpr h)]

theorem mesh {ι : Type*} (I : Finset ι) (u B : ι → ℝ)
    (L τ h T C K R : ℝ) (hτ : 0 < τ) (hL : 0 ≤ L)
    (ht : τ ≤ T*h^4) (hT : 0 ≤ T) (hk : 0 ≤ K) (hr : 0 ≤ R)
    (hn : (I.card : ℝ)*h^4 ≤ C)
    (hu : ∀ i ∈ I, L*(u i)^2 ≤ 1/2) (hb : ∀ i ∈ I, |B i| ≤ K)
    (hs : ∑ i ∈ I, |row L τ (u i) (B i)| ≤ R) :
    h^2 * ∑ i ∈ I, |u i| ≤ T*h^2*(h^4*R+C*K) := by
  have bound : ∑ i ∈ I, |u i| ≤ τ * (R + (I.card : ℝ)*K) := by
    calc
      _ ≤ ∑ i ∈ I, τ * (|row L τ (u i) (B i)| + K) :=
        Finset.sum_le_sum fun i hi =>
          residual L τ (u i) (B i) K hτ (mul_nonneg hL (sq_nonneg _)) (hu i hi) (hb i hi)
      _ ≤ _ := by
        rw [← Finset.mul_sum, Finset.sum_add_distrib, Finset.sum_const, nsmul_eq_mul]
        exact mul_le_mul_of_nonneg_left (add_le_add_left hs _) hτ.le
  calc
    _ ≤ h^2 * (T*h^4 * (R + (I.card : ℝ)*K)) :=
      mul_le_mul_of_nonneg_left
        (bound.trans (mul_le_mul_of_nonneg_right ht (by positivity))) (sq_nonneg _)
    _ = T*h^2*(h^4*R+((I.card : ℝ)*h^4)*K) := by ring
    _ ≤ _ := mul_le_mul_of_nonneg_left
      (add_le_add_right (mul_le_mul_of_nonneg_right hn hk) _) (by positivity)

theorem recovery_mesh {ι : Type*} (I : Finset ι) (B : ι → ℝ)
    (L τ h T C K : ℝ) (hτ : 0 < τ) (hL : 0 ≤ L)
    (ht : τ ≤ T*h^4) (hk : 0 ≤ K) (hn : (I.card : ℝ)*h^4 ≤ C)
    (hu : ∀ i ∈ I, L*(-τ*B i)^2 ≤ 1/2) (hb : ∀ i ∈ I, |B i| ≤ K) :
    ∑ i ∈ I, |row L τ (-τ*B i) (B i)| ≤ 2*L*T^2*C*h^4*K^3 := by
  calc
    _ ≤ ∑ _i ∈ I, 2*L*(T*h^4)^2*K^3 := by
      apply Finset.sum_le_sum
      intro i hi
      apply (recovery L τ (B i) hL hτ (hu i hi)).trans
      apply mul_le_mul _ (pow_le_pow_left₀ (abs_nonneg _) (hb i hi) 3)
        (by positivity) (by positivity)
      exact mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hτ.le ht 2) (by positivity)
    _ = 2*L*T^2*((I.card : ℝ)*h^4)*h^4*K^3 := by
      rw [Finset.sum_const, nsmul_eq_mul]
      ring
    _ ≤ _ := by
      apply mul_le_mul_of_nonneg_right _ (by positivity)
      apply mul_le_mul_of_nonneg_right _ (by positivity)
      exact mul_le_mul_of_nonneg_left hn (by positivity)

theorem stopped_bit (p r : ℝ) (hp : 0 < p) (hp' : p < 1)
    (keep : p/(p+(1-p)*r) = p) : r = 1 := by
  have hd : p+(1-p)*r ≠ 0 := by
    intro hz
    rw [hz, div_zero] at keep
    exact hp.ne keep
  have he : 1 = p+(1-p)*r := by
    apply mul_left_cancel₀ hp.ne'
    rw [mul_one]
    exact (div_eq_iff hd).mp keep
  apply mul_left_cancel₀ (sub_pos.mpr hp').ne'
  linarith

theorem gain_unique (g a b : ℝ) (n : ℕ) (hg : 0 < g) (ha : 0 < a) (hb : 0 < b)
    (hn : 0 < n) (keep : g^n*a/(g^(2*n)*b) = a/b) : g = 1 := by
  apply (pow_eq_one_iff_of_nonneg hg.le hn.ne').mp
  have h := (div_eq_div_iff (by positivity) hb.ne').mp keep
  rw [two_mul, pow_add] at h
  apply mul_left_cancel₀ (show g^n*a*b ≠ 0 by positivity)
  rw [mul_one]
  exact (show g^n*a*b*g^n = a*(g^n*g^n*b) by ring).trans h.symm

theorem label_balance {ι : Type*} (I : Finset ι) (s v : ι → ℝ)
    (hi : I.Nonempty)
    (rows : ∀ t : ι → ℝ, ∑ i ∈ I, t i = 0 →
      ∑ i ∈ I, t i * (s i * (v i)^2) = 0) :
    ∃ d : ℝ, ∀ i ∈ I, s i * (v i)^2 = d := by
  classical
  obtain ⟨j, hj⟩ := hi
  refine ⟨s j * (v j)^2, ?_⟩
  intro i h
  have he := rows (fun k => (if k = i then 1 else 0) - (if k = j then 1 else 0))
    (by simp [Finset.sum_sub_distrib, h, hj])
  simpa [sub_mul, Finset.sum_sub_distrib, ite_mul, h, hj, sub_eq_zero] using he

theorem label_weight (s v d : ℝ) (hv : v ≠ 0) (he : s*v^2 = d) :
    s = d/v^2 :=
  (eq_div_iff (pow_ne_zero 2 hv)).mpr he

theorem label_normalization {ι : Type*} (I : Finset ι) (s v : ι → ℝ)
    (m d : ℝ) (hi : I.Nonempty) (hv : ∀ i ∈ I, v i ≠ 0)
    (hm : ∑ i ∈ I, s i = m) (he : ∀ i ∈ I, s i*(v i)^2 = d) :
    d = m / (∑ i ∈ I, ((v i)^2)⁻¹) := by
  have hp : 0 < ∑ i ∈ I, ((v i)^2)⁻¹ :=
    Finset.sum_pos (fun i h => inv_pos.mpr (sq_pos_of_ne_zero (hv i h))) hi
  rw [eq_div_iff hp.ne', Finset.mul_sum, ← hm]
  apply Finset.sum_congr rfl
  intro i h
  rw [← div_eq_mul_inv]
  exact (label_weight _ _ _ (hv i h) (he i h)).symm

/-- Equality of sharp labels on nonorthogonal receiver inputs.
    The two hypotheses on the dot product are obtained by applying the
    same symmetric decoder on its left and on its right argument. -/
theorem connected_label {V : Type*} (dot : V → V → ℝ) (F : V → V)
    (x y : V) (a b : ℝ) (sym : ∀ u v, dot (F u) v = dot u (F v))
    (left : dot (F x) y = a * dot x y) (right : dot x (F y) = b * dot x y)
    (shared : dot x y ≠ 0) : a = b := by
  apply mul_right_cancel₀ shared
  exact left.symm.trans ((sym x y).trans right)

/-- At zero output the two signs cancel on every independent tangent,
    including an arbitrary tangent of the reference. -/
theorem balanced_response (a da dr c : ℝ) :
    c * (da * 0 + a * dr) + c * (-(da * 0 + a * dr)) = 0 := by
  ring

end D0SinglePreparation
