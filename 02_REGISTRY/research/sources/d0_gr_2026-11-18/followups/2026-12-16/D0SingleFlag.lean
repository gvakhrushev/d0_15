import Mathlib

/-!
Three successive determinant ratios on one orthogonal orbit. The charge
hypothesis concerns the same function on all three ratios and all flags
of one fixed spectrum. Physical access to those flags is a separate premise.
-/

namespace D0SingleFlag

noncomputable section
open Matrix

abbrev Vec := Fin 3 → ℝ
abbrev Mat := Matrix (Fin 3) (Fin 3) ℝ

def gram (a : ℝ) (v : Vec) : Mat := 1 - (1 - a) • vecMulVec v v

def spectrum (a : ℝ) : Mat := diagonal ![1, 1, a]

def OnOrbit (a : ℝ) (G : Mat) : Prop :=
  ∃ Q : Mat, Qᵀ * Q = 1 ∧ Qᵀ * G * Q = spectrum a

/-- A reflection with normal v + e₃ sends v
to the negative of that coordinate. Its denominator is safe even at v = e₃. -/
theorem diagonalize (a : ℝ) (v : Vec) (hv : v ⬝ᵥ v = 1) (hz : 0 ≤ v 2) :
    OnOrbit a (gram a v) := by
  let e : Vec := Pi.single 2 1
  let w := v + e
  let b := 1 + v 2
  have hb : b ≠ 0 := by dsimp [b]; positivity
  have hvw : v ⬝ᵥ w = b := by simp [w, e, dotProduct_add, hv, b]
  have hww : w ⬝ᵥ w = 2 * b := by
    rw [show w = v + e from rfl, add_dotProduct, hvw]
    simp [e, single_dotProduct, b]
    ring
  let P := vecMulVec w w
  let Q : Mat := 1 - b⁻¹ • P
  have hs : Qᵀ = Q := by simp [Q, P]
  have ho : Qᵀ * Q = 1 := by
    rw [hs]
    have hp : P * P = (2 * b) • P := by
      rw [show P = vecMulVec w w from rfl, vecMulVec_mul_vecMulVec, hww, vecMulVec_smul]
    dsimp only [Q]
    rw [sub_mul, one_mul, mul_sub, mul_one, Matrix.smul_mul, Matrix.mul_smul, hp,
      smul_smul, smul_smul]
    rw [show b⁻¹ * b⁻¹ * (2 * b) = b⁻¹ + b⁻¹ by field_simp; ring, add_smul]
    abel
  have hq : v ᵥ* Q = -e := by
    dsimp only [Q, P]
    rw [vecMul_sub, vecMul_one, vecMul_smul, vecMul_vecMulVec, hvw,
      smul_smul, inv_mul_cancel₀ hb, one_smul]
    dsimp only [w]
    abel
  refine ⟨Q, ho, ?_⟩
  rw [gram, mul_sub Qᵀ _ _, mul_one, Matrix.mul_smul Qᵀ, sub_mul, ho, Matrix.smul_mul,
    mul_vecMulVec, vecMulVec_mul, mulVec_transpose, hq, neg_vecMulVec, vecMulVec_neg, neg_neg]
  ext i j
  fin_cases i <;> fin_cases j <;>
    norm_num [spectrum, diagonal_apply, Matrix.one_apply, vecMulVec_apply, e, Pi.single_apply,
      show (1 : Fin 3) ≠ 2 by decide, show (0 : Fin 3) ≠ 2 by decide,
      show (2 : Fin 3) ≠ 1 by decide, show (2 : Fin 3) ≠ 0 by decide]
  split_ifs <;> first | contradiction | ring

def minorTwo (G : Mat) : ℝ := (G.submatrix ![0, 1] ![0, 1]).det

def pivots (G : Mat) : ℝ × ℝ × ℝ :=
  (G 0 0, minorTwo G / G 0 0, G.det / minorTwo G)

theorem minors (a : ℝ) (v : Vec) (hv : v ⬝ᵥ v = 1) :
    gram a v 0 0 = 1 - (1 - a) * (v 0)^2 ∧
    minorTwo (gram a v) = 1 - (1 - a) * ((v 0)^2 + (v 1)^2) ∧
    (gram a v).det = a := by
  have hsum : (v 0)^2 + (v 1)^2 + (v 2)^2 = 1 := by
    simpa [dotProduct, Fin.sum_univ_three, sq] using hv
  refine ⟨?_, ?_, ?_⟩
  · simp [gram, vecMulVec_apply, sq]
  · norm_num [minorTwo, det_fin_two, gram, Matrix.one_apply, vecMulVec_apply]
    ring
  · calc
      _ = 1 - (1 - a) * ((v 0)^2 + (v 1)^2 + (v 2)^2) := by
        simp [det_fin_three, gram, vecMulVec_apply,
          show (1 : Fin 3) ≠ 2 by decide, show (0 : Fin 3) ≠ 2 by decide,
          show (2 : Fin 3) ≠ 1 by decide, show (2 : Fin 3) ≠ 0 by decide]
        ring
      _ = a := by rw [hsum]; ring

variable {a x y : ℝ}

/-- The three square roots give a unit vector with the prescribed cumulative masses. -/
def axis (a x y : ℝ) : Vec :=
  ![Real.sqrt ((1 - x) / (1 - a)), Real.sqrt ((x - x*y) / (1 - a)),
    Real.sqrt ((x*y - a) / (1 - a))]

theorem realize (ha : 0 < a) (ha1 : a < 1) (hx : x ∈ Set.Icc a 1)
    (hy : y ∈ Set.Icc a 1) (hxy : a ≤ x*y) :
    OnOrbit a (gram a (axis a x y)) ∧
    pivots (gram a (axis a x y)) = (x, y, a / (x*y)) := by
  have hx0 := ha.trans_le hx.1
  have hd : 0 < 1 - a := sub_pos.mpr ha1
  have hmx : x*y ≤ x := mul_le_of_le_one_right hx0.le hy.2
  let v := axis a x y
  have h0 : (v 0)^2 = (1 - x) / (1 - a) :=
    Real.sq_sqrt (div_nonneg (sub_nonneg.mpr hx.2) hd.le)
  have h1 : (v 1)^2 = (x - x*y) / (1 - a) :=
    Real.sq_sqrt (div_nonneg (sub_nonneg.mpr hmx) hd.le)
  have h2 : (v 2)^2 = (x*y - a) / (1 - a) :=
    Real.sq_sqrt (div_nonneg (sub_nonneg.mpr hxy) hd.le)
  have hv : v ⬝ᵥ v = 1 := by
    rw [dotProduct, Fin.sum_univ_three, ← sq, ← sq, ← sq, h0, h1, h2]
    field_simp
    ring
  refine ⟨diagonalize a v hv (Real.sqrt_nonneg _), ?_⟩
  obtain ⟨hd1, hd2, hd3⟩ := minors a v hv
  have hp : gram a v 0 0 = x := by rw [hd1, h0]; field_simp; ring
  have hq : minorTwo (gram a v) = x*y := by rw [hd2, h0, h1]; field_simp; ring
  change pivots (gram a v) = _
  rw [pivots, hp, hq, hd3, mul_div_cancel_left₀ _ hx0.ne']

def charge (f : ℝ → ℝ) (G : Mat) : ℝ :=
  f (pivots G).1 + f (pivots G).2.1 + f (pivots G).2.2

def UniformCharge (f : ℝ → ℝ) (a C ε : ℝ) : Prop :=
  ∀ G, OnOrbit a G → |charge f G - C| ≤ ε

variable {f : ℝ → ℝ} {C ε : ℝ}

theorem charge_defect (ha : 0 < a) (ha1 : a < 1) (h : UniformCharge f a C ε)
    (hx : x ∈ Set.Icc a 1) (hy : y ∈ Set.Icc a 1) (hxy : a ≤ x*y) :
    |f x + f y - (f (x*y) + f 1)| ≤ 2 * ε := by
  have hp : x*y ∈ Set.Icc a 1 :=
    ⟨hxy, (mul_le_of_le_one_right (ha.le.trans hx.1) hy.2).trans hx.2⟩
  obtain ⟨ho, hr⟩ := realize ha ha1 hx hy hxy
  obtain ⟨ho', hr'⟩ := realize ha ha1 hp (show 1 ∈ Set.Icc a 1 from ⟨ha1.le, le_rfl⟩)
    (by simpa using hxy)
  have huu := h _ ho
  have hvv := h _ ho'
  rw [charge, hr] at huu
  rw [charge, hr', mul_one] at hvv
  rw [abs_le] at huu hvv ⊢
  constructor <;> linarith

theorem charge_exact (ha : 0 < a) (ha1 : a < 1)
    (h : ∀ G, OnOrbit a G → charge f G = C)
    (hx : x ∈ Set.Icc a 1) (hy : y ∈ Set.Icc a 1) (hxy : a ≤ x*y) :
    f x + f y = f (x*y) + f 1 := by
  have hu : UniformCharge f a C 0 := by
    intro G hG
    simp [h G hG]
  simpa [sub_eq_zero] using charge_defect ha ha1 hu hx hy hxy

/-- For t > 1/2 use two admissible sums, t + (1-t) and
(2t-1) + (1-t). No charge comparison below the eigenvalue a is needed. -/
theorem doubling {e : ℝ → ℝ} {δ : ℝ} (hδ : 0 ≤ δ) (h1 : e 1 = 0)
    (h : ∀ s t : ℝ, 0 ≤ s → 0 ≤ t → s + t ≤ 1 → |e s + e t - e (s+t)| ≤ δ)
    {t : ℝ} (ht : t ∈ Set.Icc (0 : ℝ) 1) :
    ∃ u ∈ Set.Icc (0 : ℝ) 1, |e t| ≤ (|e u| + 2*δ) / 2 := by
  rcases ht with ⟨ht0, ht1⟩
  by_cases hsmall : t + t ≤ 1
  · refine ⟨t+t, ⟨by positivity, hsmall⟩, ?_⟩
    have hh := abs_le.mp (h t t ht0 ht0 hsmall)
    apply abs_le.mpr
    constructor <;> linarith [le_abs_self (e (t+t)), neg_le_abs (e (t+t))]
  · let u := t+t-1
    have hu : 0 ≤ u := by dsimp [u]; linarith
    refine ⟨u, ⟨hu, by dsimp [u]; linarith⟩, ?_⟩
    have hu' : u + (1-t) = t := by dsimp [u]; ring
    have hi := h t (1-t) ht0 (by linarith) (by linarith)
    have hj := h u (1-t) hu (by linarith) (by linarith)
    rw [show t + (1-t) = 1 by ring, h1, abs_le] at hi
    rw [hu', abs_le] at hj
    apply abs_le.mpr
    constructor <;> linarith [le_abs_self (e u), neg_le_abs (e u)]

/-- A lower bound suffices because the complementary argument bounds e above.
The supremum need not be attained. -/
theorem stable {e : ℝ → ℝ} {δ : ℝ} (hδ : 0 ≤ δ) (h1 : e 1 = 0)
    (h : ∀ s t : ℝ, 0 ≤ s → 0 ≤ t → s + t ≤ 1 → |e s + e t - e (s+t)| ≤ δ)
    (hlo : ∃ L, ∀ t ∈ Set.Icc (0 : ℝ) 1, L ≤ e t)
    {t : ℝ} (ht : t ∈ Set.Icc (0 : ℝ) 1) :
    |e t| ≤ 2*δ := by
  obtain ⟨L, hL⟩ := hlo
  let S := (fun u => |e u|) '' Set.Icc (0 : ℝ) 1
  have hbound : BddAbove S := by
    refine ⟨δ - L, ?_⟩
    rintro _ ⟨u, hu, rfl⟩
    have hv : 1-u ∈ Set.Icc (0 : ℝ) 1 := ⟨sub_nonneg.mpr hu.2, sub_le_self _ hu.1⟩
    have hi := h u (1-u) hu.1 hv.1 (by linarith)
    rw [show u + (1-u) = 1 by ring, h1, abs_le] at hi
    exact abs_le.mpr ⟨by linarith [hL u hu], by linarith [hL (1-u) hv]⟩
  have hsup : sSup S ≤ (sSup S + 2*δ) / 2 := by
    apply csSup_le (show S.Nonempty from ⟨_, t, ht, rfl⟩)
    rintro _ ⟨u, hu, rfl⟩
    obtain ⟨v, hv, he⟩ := doubling hδ h1 h hu
    have hm : |e v| ≤ sSup S := le_csSup hbound ⟨v, hv, rfl⟩
    linarith
  exact (le_csSup hbound (show |e t| ∈ S from ⟨t, ht, rfl⟩)).trans (by linarith)


/-- Logarithmic interpolation from a single orbit. No continuity of f is used. -/
theorem charge_stable (ha : 0 < a) (ha1 : a < 1) (h : UniformCharge f a C ε)
    (hlo : ∃ L, ∀ z ∈ Set.Icc a 1, L ≤ f z) (hx : x ∈ Set.Icc a 1) :
    |f x - f 1 - (Real.log x / Real.log a) * (f a - f 1)| ≤ 4*ε := by
  let e := fun t : ℝ => f (a ^ t) - f 1 - t * (f a - f 1)
  have h1 : e 1 = 0 := by simp [e]
  have hpow : ∀ u ∈ Set.Icc (0 : ℝ) 1, a ^ u ∈ Set.Icc a 1 := by
    intro u hu
    refine ⟨?_, Real.rpow_le_one ha.le ha1.le hu.1⟩
    simpa only [Real.rpow_one] using Real.rpow_le_rpow_of_exponent_ge ha ha1.le hu.2
  have hadd : ∀ s t : ℝ, 0 ≤ s → 0 ≤ t → s + t ≤ 1 →
      |e s + e t - e (s+t)| ≤ 2*ε := by
    intro s t hs ht hst
    have hp := (hpow (s+t) ⟨by positivity, hst⟩).1
    rw [Real.rpow_add ha] at hp
    have hh := charge_defect ha ha1 h (hpow s ⟨hs, by linarith⟩)
      (hpow t ⟨ht, by linarith⟩) hp
    dsimp only [e]
    rw [Real.rpow_add ha]
    rw [abs_le] at hh ⊢
    constructor <;> linarith
  have hδ := (abs_nonneg _).trans (hadd 0 0 le_rfl le_rfl (by norm_num))
  have hl : ∃ L, ∀ t ∈ Set.Icc (0 : ℝ) 1, L ≤ e t := by
    obtain ⟨L, hL⟩ := hlo
    refine ⟨L - f 1 - |f a - f 1|, ?_⟩
    intro t ht
    exact sub_le_sub (sub_le_sub (hL _ (hpow t ht)) le_rfl) (calc
      t * (f a - f 1) ≤ t * |f a - f 1| := mul_le_mul_of_nonneg_left (le_abs_self _) ht.1
      _ ≤ |f a - f 1| := mul_le_of_le_one_left (abs_nonneg _) ht.2)
  have hx0 := ha.trans_le hx.1
  have ht : Real.logb a x ∈ Set.Icc (0 : ℝ) 1 := by
    constructor
    · rw [Real.le_logb_iff_rpow_le_of_base_lt_one ha ha1 hx0, Real.rpow_zero]
      exact hx.2
    · rw [Real.logb_le_iff_le_rpow_of_base_lt_one ha ha1 hx0, Real.rpow_one]
      exact hx.1
  have he := stable hδ h1 hadd hl ht
  dsimp only [e] at he
  rw [Real.rpow_logb ha ha1.ne hx0, Real.logb, show 2*(2*ε) = 4*ε by ring] at he
  exact he

theorem charge_log (ha : 0 < a) (ha1 : a < 1)
    (h : ∀ G, OnOrbit a G → charge f G = C)
    (hlo : ∃ L, ∀ z ∈ Set.Icc a 1, L ≤ f z) (hx : x ∈ Set.Icc a 1) :
    f x = f 1 + (Real.log x / Real.log a) * (f a - f 1) := by
  have hu : UniformCharge f a C 0 := by
    intro G hG
    simp [h G hG]
  have he := charge_stable ha ha1 hu hlo hx
  rw [mul_zero, abs_le] at he
  linarith


/-- The same flag is used on n disjoint copies, with a fixed residual R.
The spectral flag has residual S and m varying entries. The comparison
bounds are aggregate bounds on the same P, with no independence assumption. -/
theorem aggregate_stable {m n : ℕ} {P R S : ℝ} (z : Fin m → ℝ)
    (ha : 0 < a) (ha1 : a < 1) (hε : 0 ≤ ε) (hn : 0 < n) (hmn : m ≤ n)
    (hz : ∀ i, z i ∈ Set.Icc a 1) (hlo : ∃ L, ∀ x ∈ Set.Icc a 1, L ≤ f x)
    (hrep : ∀ G, OnOrbit a G → |P - (R + n * charge f G)| ≤ ε)
    (hspec : |P - (S + ∑ i, f (z i))| ≤ ε) :
    |P - (S + ∑ i, (f 1 + (Real.log (z i) / Real.log a) * (f a - f 1)))| ≤ 5 * ε := by
  have hn' : 0 < (n : ℝ) := by exact_mod_cast hn
  have hu : UniformCharge f a ((P - R) / n) (ε / n) := by
    intro G hG
    have heq : charge f G - (P - R) / n = -(P - (R + n * charge f G)) / n := by
      field_simp
      ring
    rw [heq, abs_div, abs_neg, abs_of_pos hn']
    exact div_le_div_of_nonneg_right (hrep G hG) hn'.le
  let b := fun i => f 1 + (Real.log (z i) / Real.log a) * (f a - f 1)
  have hsum : |(∑ i, f (z i)) - ∑ i, b i| ≤ 4 * ε := by
    rw [← Finset.sum_sub_distrib]
    calc
      _ ≤ ∑ i, |f (z i) - b i| := Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ _i : Fin m, 4 * (ε / n) := by
        apply Finset.sum_le_sum
        intro i _
        dsimp only [b]
        rw [← sub_sub]
        exact charge_stable ha ha1 hu hlo (hz i)
      _ = (m : ℝ) * (4 * (ε / n)) := by simp
      _ ≤ (n : ℝ) * (4 * (ε / n)) :=
        mul_le_mul_of_nonneg_right (by exact_mod_cast hmn) (by positivity)
      _ = 4 * ε := by field_simp
  calc
    _ ≤ |P - (S + ∑ i, f (z i))| + |(S + ∑ i, f (z i)) - (S + ∑ i, b i)| :=
      abs_sub_le _ _ _
    _ ≤ ε + 4 * ε := by rw [add_sub_add_left_eq_sub]; exact add_le_add hspec hsum
    _ = 5 * ε := by ring

#print axioms charge_log
#print axioms aggregate_stable

end
end D0SingleFlag
