import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Data.Rat.Sqrt
import Mathlib.Tactic

/-!
# Phason Log-Det Spectral Window: Field Disjointness from `ℚ(φ)` and Analytic Free-Energy Flow

Addresses `D0-PHASON-WZ-LOGDET-WINDOW-OWNER-001` (`BOOK_08` §08.12.5):

1. **Exact Active-Plane Quadratic & Bézout Coprimality**:
   - Characteristic polynomial of the active plane `[[3/2, 1/16], [1/10, 3/2]]`:
     `P(t) = 160 t² - 480 t + 359`, with exact roots
     `λ₋ = 3/2 - √10/40`, `λ₊ = 3/2 + √10/40`.
   - Exact Bézout identity over `ℚ[t]` proving `gcd(P(t), t³ - 359 t - 2574) = 1`
     with constant `39590739579959 ≠ 0`.
2. **Exact Algebraic Disjointness from `ℚ(φ) = ℚ(√5)`**:
   - Proves `¬∃ a b : ℚ, (a : ℝ) + (b : ℝ) * √5 = √10` (and hence `λ₋, λ₊ ∉ ℚ(φ)`):
     squaring forces `2ab = 0`, reducing to `a² = 10` or `b² = 2` in `ℚ`, both impossible.
3. **Exact Two-Level Log-Det Spectral Window Flow**:
   - For `Z(u) = exp(-u λ₋) + exp(-u λ₊)` and `F(u) = -log Z(u)`:
     - Exact derivative `HasDerivAt F (effectiveScale u) u` where
       `effectiveScale u = (λ₋ e^{-u λ₋} + λ₊ e^{-u λ₊}) / (e^{-u λ₋} + e^{-u λ₊})`.
     - Strict spectral-window confinement: `λ₋ < effectiveScale u < λ₊` for all `u ∈ ℝ`.
     - Exact UV midpoint `effectiveScale 0 = 3/2`.
     - Strict monotonicity (negative heat capacity / positive variance):
       `effectiveScale u₂ < effectiveScale u₁` whenever `u₁ < u₂`.
     - Exact IR limit: `effectiveScale u → λ₋` as `u → +∞`.
-/

namespace D0.Cosmology.PhasonLogDetWindowBridge

open Filter Topology Real

/-! ## Part 1: Active-plane roots and Bézout coprimality -/

noncomputable def lambdaMinus : ℝ := 3 / 2 - Real.sqrt 10 / 40
noncomputable def lambdaPlus : ℝ := 3 / 2 + Real.sqrt 10 / 40

lemma sqrt10_pos : 0 < Real.sqrt 10 := Real.sqrt_pos.mpr (by norm_num)

lemma lambdaMinus_lt_lambdaPlus : lambdaMinus < lambdaPlus := by
  unfold lambdaMinus lambdaPlus
  linarith [sqrt10_pos]

lemma lambdaMinus_pos : 0 < lambdaMinus := by
  unfold lambdaMinus
  have h : Real.sqrt 10 < 4 := by
    rw [show (4 : ℝ) = Real.sqrt 16 by norm_num]
    exact Real.sqrt_lt_sqrt (by norm_num) (by norm_num)
  linarith

theorem active_plane_roots_exact :
    160 * lambdaMinus ^ 2 - 480 * lambdaMinus + 359 = 0 ∧
    160 * lambdaPlus ^ 2 - 480 * lambdaPlus + 359 = 0 := by
  have hsq : Real.sqrt 10 ^ 2 = 10 := Real.sq_sqrt (by norm_num)
  constructor
  · unfold lambdaMinus; nlinarith
  · unfold lambdaPlus; nlinarith

/-- Exact Bézout coprimality identity between `P(t) = 160 t² - 480 t + 359`
and `Q(t) = t³ - 359 t - 2574`. -/
theorem bezout_active_quotient_coprime (t : ℝ) :
    (-9017440 * t ^ 2 + 66066720 * t + 3455694001) * (160 * t ^ 2 - 480 * t + 359) +
    (1442790400 * t - 14899046400) * (t ^ 3 - 359 * t - 2574) = 39590739579959 := by
  ring

/-! ## Part 2: Exact irrationality and disjointness `λ₋, λ₊ ∉ ℚ(φ) = ℚ(√5)` -/

private lemma rat_sq_ne_nat (k : ℕ) (hk : ∀ n : ℕ, n * n ≠ k) (q : ℚ) :
    q ^ 2 ≠ (k : ℚ) := by
  intro h
  have hnum : (q.num.natAbs : ℤ) ^ 2 = (k : ℤ) * (q.den : ℤ) ^ 2 := by
    have hq : q = (q.num : ℚ) / (q.den : ℚ) := (Rat.num_div_den q).symm
    have hden0 : (q.den : ℚ) ≠ 0 := Nat.cast_ne_zero.mpr q.den_ne_zero
    rw [hq, div_pow, div_eq_iff (pow_ne_zero 2 hden0)] at h
    have hint : (q.num : ℤ) ^ 2 = (k : ℤ) * (q.den : ℤ) ^ 2 := by exact_mod_cast h
    have habs : (q.num.natAbs : ℤ) ^ 2 = (q.num : ℤ) ^ 2 := by
      rw [Int.natCast_natAbs, sq_abs]
    linarith
  have hnat : q.num.natAbs * q.num.natAbs = k * (q.den * q.den) := by
    zify
    rw [Int.natCast_natAbs] at hnum
    nlinarith [hnum]
  have hcop : Nat.Coprime q.num.natAbs q.den := q.reduced
  have hdvd : q.den ∣ q.num.natAbs * q.num.natAbs := by
    rw [hnat]; exact ⟨k * q.den, by ring⟩
  have hd1 : q.den = 1 := by
    have h1 : Nat.Coprime q.den (q.num.natAbs * q.num.natAbs) :=
      hcop.symm.mul_right hcop.symm
    exact Nat.eq_one_of_dvd_one (h1.dvd_of_dvd_mul_left (by simpa using hdvd))
  rw [hd1] at hnat
  simp only [mul_one] at hnat
  exact hk q.num.natAbs hnat

lemma rat_sq_ne_2 (q : ℚ) : q ^ 2 ≠ 2 :=
  rat_sq_ne_nat 2 (fun n hn => by
    have : n ≤ 1 ∨ 2 ≤ n := by omega
    rcases this with h | h <;> nlinarith) q

lemma rat_sq_ne_5 (q : ℚ) : q ^ 2 ≠ 5 :=
  rat_sq_ne_nat 5 (fun n hn => by
    have : n ≤ 2 ∨ 3 ≤ n := by omega
    rcases this with h | h <;> nlinarith) q

lemma rat_sq_ne_10 (q : ℚ) : q ^ 2 ≠ 10 :=
  rat_sq_ne_nat 10 (fun n hn => by
    have : n ≤ 3 ∨ 4 ≤ n := by omega
    rcases this with h | h <;> nlinarith) q

/-- `√10 ∉ ℚ(√5) = ℚ(φ)`. -/
theorem sqrt10_not_in_Q_sqrt5 :
    ¬∃ a b : ℚ, (a : ℝ) + (b : ℝ) * Real.sqrt 5 = Real.sqrt 10 := by
  rintro ⟨a, b, h⟩
  have hsq5 : Real.sqrt 5 ^ 2 = 5 := Real.sq_sqrt (by norm_num)
  have hsq10 : Real.sqrt 10 ^ 2 = 10 := Real.sq_sqrt (by norm_num)
  have hsq : ((a : ℝ) + (b : ℝ) * Real.sqrt 5) ^ 2 = 10 := by
    rw [h, hsq10]
  have hlin : (2 * (a * b : ℚ) : ℝ) * Real.sqrt 5 = ((10 - a ^ 2 - 5 * b ^ 2 : ℚ) : ℝ) := by
    push_cast
    nlinarith [hsq, hsq5]
  by_cases hab : a * b = 0
  · rcases mul_eq_zero.mp hab with rfl | rfl
    · simp only [Rat.cast_zero, zero_add] at h
      have hb2 : (b : ℝ) ^ 2 * 5 = 10 := by
        have := congrArg (fun x : ℝ => x ^ 2) h
        nlinarith [hsq5, hsq10]
      have hb2q : b ^ 2 = 2 := by
        have : ((b ^ 2 : ℚ) : ℝ) = ((2 : ℚ) : ℝ) := by push_cast; linarith
        exact_mod_cast this
      exact rat_sq_ne_2 b hb2q
    · simp only [Rat.cast_zero, zero_mul, add_zero] at h
      have ha2 : (a : ℝ) ^ 2 = 10 := by
        have := congrArg (fun x : ℝ => x ^ 2) h
        nlinarith [hsq10]
      have ha2q : a ^ 2 = 10 := by
        have : ((a ^ 2 : ℚ) : ℝ) = ((10 : ℚ) : ℝ) := by push_cast; linarith
        exact_mod_cast this
      exact rat_sq_ne_10 a ha2q
  · have h2abq : (2 : ℚ) * (a * b) ≠ 0 := mul_ne_zero (by norm_num) hab
    have h2ab : (2 * (a * b : ℚ) : ℝ) ≠ 0 := by exact_mod_cast h2abq
    let q : ℚ := (10 - a ^ 2 - 5 * b ^ 2) / (2 * (a * b))
    have hq : Real.sqrt 5 = (q : ℝ) := by
      have hqdef : q * (2 * (a * b)) = 10 - a ^ 2 - 5 * b ^ 2 := div_mul_cancel₀ _ h2abq
      have hqR : (q : ℝ) * (2 * (a * b : ℚ) : ℝ) = ((10 - a ^ 2 - 5 * b ^ 2 : ℚ) : ℝ) := by
        exact_mod_cast hqdef
      apply mul_right_cancel₀ h2ab
      linarith
    have hq2 : q ^ 2 = 5 := by
      have : ((q ^ 2 : ℚ) : ℝ) = ((5 : ℚ) : ℝ) := by
        push_cast; rw [← hq, hsq5]
      exact_mod_cast this
    exact rat_sq_ne_5 q hq2

/-- Neither active-plane eigenvalue `λ₋` nor `λ₊` lies in `ℚ(φ) = ℚ(√5)`. -/
theorem active_plane_scales_not_in_Q_phi :
    (¬∃ a b : ℚ, (a : ℝ) + (b : ℝ) * Real.sqrt 5 = lambdaMinus) ∧
    (¬∃ a b : ℚ, (a : ℝ) + (b : ℝ) * Real.sqrt 5 = lambdaPlus) := by
  constructor
  · rintro ⟨a, b, h⟩
    apply sqrt10_not_in_Q_sqrt5
    refine ⟨40 * (3 / 2 - a), -40 * b, ?_⟩
    unfold lambdaMinus at h
    push_cast; linarith
  · rintro ⟨a, b, h⟩
    apply sqrt10_not_in_Q_sqrt5
    refine ⟨40 * (a - 3 / 2), 40 * b, ?_⟩
    unfold lambdaPlus at h
    push_cast; linarith

/-! ## Part 3: Analytic two-level log-det / heat-sum spectral window flow -/

noncomputable def twoLevelZ (u : ℝ) : ℝ :=
  Real.exp (-u * lambdaMinus) + Real.exp (-u * lambdaPlus)

noncomputable def twoLevelFreeEnergy (u : ℝ) : ℝ :=
  -Real.log (twoLevelZ u)

noncomputable def effectiveScale (u : ℝ) : ℝ :=
  (lambdaMinus * Real.exp (-u * lambdaMinus) + lambdaPlus * Real.exp (-u * lambdaPlus)) /
    twoLevelZ u

lemma twoLevelZ_pos (u : ℝ) : 0 < twoLevelZ u := by
  unfold twoLevelZ
  positivity

theorem hasDerivAt_twoLevelFreeEnergy (u : ℝ) :
    HasDerivAt twoLevelFreeEnergy (effectiveScale u) u := by
  have h1 : HasDerivAt (fun x => Real.exp (-x * lambdaMinus))
      (-lambdaMinus * Real.exp (-u * lambdaMinus)) u := by
    have hl : HasDerivAt (fun x => -x * lambdaMinus) (-lambdaMinus) u := by
      simpa using (hasDerivAt_id u).neg.mul_const lambdaMinus
    simpa [mul_comm] using hl.exp
  have h2 : HasDerivAt (fun x => Real.exp (-x * lambdaPlus))
      (-lambdaPlus * Real.exp (-u * lambdaPlus)) u := by
    have hl : HasDerivAt (fun x => -x * lambdaPlus) (-lambdaPlus) u := by
      simpa using (hasDerivAt_id u).neg.mul_const lambdaPlus
    simpa [mul_comm] using hl.exp
  have hZ : HasDerivAt twoLevelZ
      (-lambdaMinus * Real.exp (-u * lambdaMinus) +
        -lambdaPlus * Real.exp (-u * lambdaPlus)) u := h1.add h2
  have hlog := hZ.log (ne_of_gt (twoLevelZ_pos u))
  have hneg := hlog.neg
  convert hneg using 1
  unfold effectiveScale
  ring

/-- Exact UV midpoint: `effectiveScale 0 = 3/2`. -/
theorem effectiveScale_zero : effectiveScale 0 = 3 / 2 := by
  unfold effectiveScale twoLevelZ lambdaMinus lambdaPlus
  simp
  ring

/-- Strict spectral-window confinement: `λ₋ < effectiveScale u < λ₊` for all `u ∈ ℝ`. -/
theorem effectiveScale_in_window (u : ℝ) :
    lambdaMinus < effectiveScale u ∧ effectiveScale u < lambdaPlus := by
  have hZ := twoLevelZ_pos u
  have he1 : 0 < Real.exp (-u * lambdaMinus) := Real.exp_pos _
  have he2 : 0 < Real.exp (-u * lambdaPlus) := Real.exp_pos _
  have hlt := lambdaMinus_lt_lambdaPlus
  unfold effectiveScale twoLevelZ at *
  constructor
  · rw [lt_div_iff₀ hZ]; nlinarith
  · rw [div_lt_iff₀ hZ]; nlinarith

/-- Strict monotonicity of the effective log-det scale along the RG flow `u`:
`u₁ < u₂ → effectiveScale u₂ < effectiveScale u₁`. -/
theorem effectiveScale_strictAnti {u₁ u₂ : ℝ} (hu : u₁ < u₂) :
    effectiveScale u₂ < effectiveScale u₁ := by
  have hZ1 := twoLevelZ_pos u₁
  have hZ2 := twoLevelZ_pos u₂
  have hlt := lambdaMinus_lt_lambdaPlus
  unfold effectiveScale twoLevelZ at *
  rw [div_lt_div_iff₀ hZ2 hZ1]
  have hexp :
      Real.exp (-u₂ * lambdaPlus) * Real.exp (-u₁ * lambdaMinus) <
      Real.exp (-u₂ * lambdaMinus) * Real.exp (-u₁ * lambdaPlus) := by
    rw [← Real.exp_add, ← Real.exp_add]
    exact Real.exp_lt_exp.mpr (by nlinarith)
  nlinarith

/-- Exact IR limit: as `u → +∞`, `effectiveScale u → λ₋ = 3/2 - √10/40`. -/
theorem effectiveScale_tendsto_lambdaMinus :
    Tendsto effectiveScale atTop (nhds lambdaMinus) := by
  have hgap : 0 < lambdaPlus - lambdaMinus := sub_pos.mpr lambdaMinus_lt_lambdaPlus
  have hrew : effectiveScale = fun u : ℝ =>
      (lambdaMinus + lambdaPlus * Real.exp (-u * (lambdaPlus - lambdaMinus))) /
        (1 + Real.exp (-u * (lambdaPlus - lambdaMinus))) := by
    funext u
    unfold effectiveScale twoLevelZ
    have hfac : Real.exp (-u * lambdaPlus) =
        Real.exp (-u * lambdaMinus) * Real.exp (-u * (lambdaPlus - lambdaMinus)) := by
      rw [← Real.exp_add]; congr 1; ring
    rw [hfac]
    have hne : Real.exp (-u * lambdaMinus) ≠ 0 := ne_of_gt (Real.exp_pos _)
    field_simp [hne]
  rw [hrew]
  have hexp0 : Tendsto (fun u : ℝ => Real.exp (-u * (lambdaPlus - lambdaMinus))) atTop (nhds 0) := by
    have hneg : Tendsto (fun u : ℝ => -u * (lambdaPlus - lambdaMinus)) atTop atBot := by
      have h1 : Tendsto (fun u : ℝ => u * (lambdaPlus - lambdaMinus)) atTop atTop :=
        Tendsto.atTop_mul_const hgap tendsto_id
      have h2 := tendsto_neg_atTop_atBot.comp h1
      refine h2.congr (fun u => ?_)
      dsimp; ring
    exact Real.tendsto_exp_atBot.comp hneg
  have hnum : Tendsto (fun u : ℝ => lambdaMinus + lambdaPlus * Real.exp (-u * (lambdaPlus - lambdaMinus)))
      atTop (nhds (lambdaMinus + lambdaPlus * 0)) :=
    tendsto_const_nhds.add (tendsto_const_nhds.mul hexp0)
  have hden : Tendsto (fun u : ℝ => 1 + Real.exp (-u * (lambdaPlus - lambdaMinus)))
      atTop (nhds (1 + 0)) :=
    tendsto_const_nhds.add hexp0
  simpa using hnum.div hden (by norm_num)

end D0.Cosmology.PhasonLogDetWindowBridge
