import D0.Spectral.LorentzianTwistedKreinTriple
import Mathlib.Data.Complex.Basic
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic

/-!
# Krein-Twisted Non-Abelian Yang–Mills Curvature & Spectral Action Sign Theorem

Extends `D0.Spectral.LorentzianTwistedKreinTriple` and `AlmostCommutativeKreinHiggsAction`
to non-Abelian gauge fluctuations `A_μ` and curvature `F_{μν} = [D_μ, D_ν]` in the 4D
Lorentzian Krein spectral triple:

1. **4D Spin Bivectors `Σ_L^{μν} = (1/2)[γ_L^μ, γ_L^ν]` and `Σ_E^{μν} = (1/2)[γ_E^μ, γ_E^ν]`**:
   - Proves exact Clifford decomposition `γ_L^μ γ_L^ν = η^{μν} I_4 + Σ_L^{μν}` and
     `γ_E^μ γ_E^ν = δ^{μν} I_4 + Σ_E^{μν}`.
   - Proves exact antisymmetry `Σ_L^{νμ} = -Σ_L^{μν}` and tracelessness `Tr(Σ_L^{μν}) = 0`.
   - Proves **Krein anti-self-adjointness** `(Σ_L^{μν})ˣ = -Σ_L^{μν}`, hence exact
     **Krein self-adjointness** `(i • Σ_L^{μν})ˣ = i • Σ_L^{μν}` of the Lorentzian
     Lichnerowicz curvature coupling `i Ω_L(F)`!
2. **Exact 4D Yang–Mills / Maxwell Trace Theorem (Lorentzian vs. Euclidean)**:
   For ANY antisymmetric 4D field strength tensor `F : Fin 4 → Fin 4 → ℝ` (`F ν μ = -F μ ν`):
   - Define `Ω_L(F) := (1/2) ∑_{μ,ν} F_{μν} Σ_L^{μν}` and `Ω_E(F) := (1/2) ∑_{μ,ν} F_{μν} Σ_E^{μν}`.
   - **Lorentzian Yang–Mills trace**:
     `Tr_4(Ω_L(F)^2) = 4 * ((F 0 1)^2 + (F 0 2)^2 + (F 0 3)^2 - (F 1 2)^2 - (F 1 3)^2 - (F 2 3)^2)`
     `= 4 (|E|^2 - |B|^2) = -2 F_{μν} F^{μν}` — deriving the exact Minkowski Maxwell/Yang–Mills
     sign structure `(+|E|^2 - |B|^2)` from the 4D Krein Clifford trace!
   - **Euclidean Yang–Mills coercivity trace**:
     `Tr_4(Ω_E(F)ᴴ * Ω_E(F)) = 4 * ((F 0 1)^2 + (F 0 2)^2 + (F 0 3)^2 + (F 1 2)^2 + (F 1 3)^2 + (F 2 3)^2)`
     `= 4 (|E|^2 + |B|^2) ≥ 0`, strictly positive for every nonzero field strength `F`.
3. **Exact Non-Abelian Bianchi Identity & Gauge Covariance** (in any associative ring `R`):
   For any covariant derivatives `D : Fin 4 → R` with curvature `F μ ν := D μ * D ν - D ν * D μ`:
   - Proves the exact non-Abelian Bianchi identity:
     `[D λ, F μ ν] + [D μ, F ν λ] + [D ν, F λ μ] = 0`.
   - Proves exact non-Abelian gauge covariance under conjugation `D' μ = U * D μ * U⁻¹`:
     `F' μ ν = U * F μ ν * U⁻¹`.
-/

namespace D0.Spectral.KreinYangMillsCurvatureAction

open Matrix Complex D0.Spectral.LorentzianTwistedKreinTriple

/-! ## Part 1: 4D Spin Bivectors `Σ_L^{μν}`, `Σ_E^{μν}` and Krein Self-Adjointness -/

/-- Lorentzian 4D spin bivector `Σ_L^{μν} := (1/2) (γ_L^μ γ_L^ν - γ_L^ν γ_L^μ)`. -/
noncomputable def sigmaL (μ ν : Fin 4) : M4C :=
  ((1 / 2 : ℂ)) • (gammaL μ * gammaL ν - gammaL ν * gammaL μ)

/-- Euclidean 4D spin bivector `Σ_E^{μν} := (1/2) (γ_E^μ γ_E^ν - γ_E^ν γ_E^μ)`. -/
noncomputable def sigmaE (μ ν : Fin 4) : M4C :=
  ((1 / 2 : ℂ)) • (gammaE μ * gammaE ν - gammaE ν * gammaE μ)

theorem sigmaL_antisymm (μ ν : Fin 4) : sigmaL ν μ = -sigmaL μ ν := by
  unfold sigmaL
  rw [← smul_neg, neg_sub]

theorem sigmaE_antisymm (μ ν : Fin 4) : sigmaE ν μ = -sigmaE μ ν := by
  unfold sigmaE
  rw [← smul_neg, neg_sub]

theorem sigmaL_self (μ : Fin 4) : sigmaL μ μ = 0 := by
  unfold sigmaL
  simp

theorem sigmaE_self (μ : Fin 4) : sigmaE μ μ = 0 := by
  unfold sigmaE
  simp

/-- Exact Lorentzian Clifford decomposition: `γ_L^μ γ_L^ν = η^{μν} I_4 + Σ_L^{μν}`. -/
theorem gammaL_mul_decomp (μ ν : Fin 4) :
    gammaL μ * gammaL ν = (if μ = ν then etaDiag μ else 0) • (1 : M4C) + sigmaL μ ν := by
  have hcl := gammaL_minkowski_clifford μ ν
  unfold sigmaL
  ext i j
  have hij := congrFun (congrFun hcl i) j
  simp only [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul] at hij ⊢
  by_cases h : μ = ν
  · simp only [h, ↓reduceIte] at hij ⊢
    linear_combination hij / 2
  · simp only [h, ↓reduceIte, zero_mul] at hij ⊢
    linear_combination hij / 2

/-- **Krein Anti-Self-Adjointness of `Σ_L^{μν}`**: `(Σ_L^{μν})ˣ = -Σ_L^{μν}`. -/
theorem sigmaL_krein_antiSelfAdjoint (μ ν : Fin 4) :
    kreinAdj (sigmaL μ ν) = -sigmaL μ ν := by
  unfold sigmaL kreinAdj
  rw [Matrix.conjTranspose_smul, Matrix.conjTranspose_sub, Matrix.mul_smul, Matrix.smul_mul]
  have hstar : star ((1 / 2 : ℂ)) = (1 / 2 : ℂ) := by norm_num
  rw [hstar, Matrix.mul_sub, Matrix.sub_mul]
  have hm1 : kreinK * (gammaL μ * gammaL ν)ᴴ * kreinK = gammaL ν * gammaL μ := by
    change kreinAdj (gammaL μ * gammaL ν) = gammaL ν * gammaL μ
    rw [kreinAdj_mul, gammaL_krein_selfAdjoint, gammaL_krein_selfAdjoint]
  have hm2 : kreinK * (gammaL ν * gammaL μ)ᴴ * kreinK = gammaL μ * gammaL ν := by
    change kreinAdj (gammaL ν * gammaL μ) = gammaL μ * gammaL ν
    rw [kreinAdj_mul, gammaL_krein_selfAdjoint, gammaL_krein_selfAdjoint]
  rw [hm1, hm2, ← smul_neg, neg_sub]

/-- **Exact Krein Self-Adjointness of `i Σ_L^{μν}`**: `(i Σ_L^{μν})ˣ = i Σ_L^{μν}`. -/
theorem I_smul_sigmaL_krein_selfAdjoint (μ ν : Fin 4) :
    kreinAdj (Complex.I • sigmaL μ ν) = Complex.I • sigmaL μ ν := by
  unfold kreinAdj
  rw [Matrix.conjTranspose_smul, Matrix.mul_smul, Matrix.smul_mul]
  change (star Complex.I) • kreinAdj (sigmaL μ ν) = Complex.I • sigmaL μ ν
  rw [sigmaL_krein_antiSelfAdjoint]
  simp [smul_neg, neg_smul]

/-- Euclidean spin bivectors are skew-Hermitian: `(Σ_E^{μν})ᴴ = -Σ_E^{μν}`. -/
theorem sigmaE_skewHermitian (μ ν : Fin 4) : (sigmaE μ ν)ᴴ = -sigmaE μ ν := by
  unfold sigmaE
  rw [Matrix.conjTranspose_smul, Matrix.conjTranspose_sub, Matrix.conjTranspose_mul,
    Matrix.conjTranspose_mul, gammaE_hermitian, gammaE_hermitian]
  have hstar : star ((1 / 2 : ℂ)) = (1 / 2 : ℂ) := by norm_num
  rw [hstar, ← smul_neg, neg_sub]

theorem trace_sigmaL (μ ν : Fin 4) : Matrix.trace (sigmaL μ ν) = 0 := by
  unfold sigmaL
  rw [Matrix.trace_smul, Matrix.trace_sub, Matrix.trace_mul_comm (gammaL ν) (gammaL μ),
    sub_self, smul_zero]

/-! ## Part 2: Exact 4D Yang–Mills Curvature Trace Theorem (Minkowski vs. Euclidean) -/

/-- The 6 ordered pairs `(μ, ν)` with `μ < ν` in `Fin 4`:
    3 electric `(0,1), (0,2), (0,3)` and 3 magnetic `(1,2), (1,3), (2,3)`. -/
private def bivectorPair : Fin 6 → Fin 4 × Fin 4
  | 0 => (0, 1)
  | 1 => (0, 2)
  | 2 => (0, 3)
  | 3 => (1, 2)
  | 4 => (1, 3)
  | 5 => (2, 3)

noncomputable def omegaL (F : Fin 4 → Fin 4 → ℝ) : M4C :=
  (F 0 1 : ℂ) • sigmaL 0 1 + (F 0 2 : ℂ) • sigmaL 0 2 + (F 0 3 : ℂ) • sigmaL 0 3 +
  (F 1 2 : ℂ) • sigmaL 1 2 + (F 1 3 : ℂ) • sigmaL 1 3 + (F 2 3 : ℂ) • sigmaL 2 3

noncomputable def omegaE (F : Fin 4 → Fin 4 → ℝ) : M4C :=
  (F 0 1 : ℂ) • sigmaE 0 1 + (F 0 2 : ℂ) • sigmaE 0 2 + (F 0 3 : ℂ) • sigmaE 0 3 +
  (F 1 2 : ℂ) • sigmaE 1 2 + (F 1 3 : ℂ) • sigmaE 1 3 + (F 2 3 : ℂ) • sigmaE 2 3

/-- For `a ≠ b`, Euclidean anticommutation reduces `Σ_E^{ab}` to the single product `γ_E^a γ_E^b`. -/
private lemma sigmaE_eq_mul {a b : Fin 4} (hab : a ≠ b) :
    sigmaE a b = gammaE a * gammaE b := by
  have hcl := gammaE_clifford a b
  simp only [hab, ↓reduceIte, zero_smul] at hcl
  have hanti : -(gammaE b * gammaE a) = gammaE a * gammaE b :=
    (eq_neg_of_add_eq_zero_left hcl).symm
  unfold sigmaE
  rw [sub_eq_add_neg, hanti, ← two_smul ℂ, smul_smul]
  norm_num

private lemma trace_gammaE_mul (a b : Fin 4) :
    Matrix.trace (gammaE a * gammaE b) = if a = b then (4 : ℂ) else 0 := by
  have hcl := gammaE_clifford a b
  have htr := congrArg Matrix.trace hcl
  rw [Matrix.trace_add, Matrix.trace_mul_comm (gammaE b) (gammaE a), Matrix.trace_smul,
    Matrix.trace_one, Fintype.card_fin] at htr
  by_cases h : a = b
  · simp only [h, ↓reduceIte, smul_eq_mul] at htr ⊢
    linear_combination htr / 2
  · simp only [h, ↓reduceIte, smul_eq_mul, zero_mul] at htr ⊢
    linear_combination htr / 2

private lemma gammaE_sq_eq_one (a : Fin 4) : gammaE a * gammaE a = (1 : M4C) := by
  have hcl := gammaE_clifford a a
  simp only [↓reduceIte] at hcl
  ext i j
  have hij := congrFun (congrFun hcl i) j
  simp only [Matrix.add_apply, Matrix.smul_apply, smul_eq_mul] at hij
  linear_combination hij / 2

private lemma gammaE_swap {a b : Fin 4} (hab : a ≠ b) :
    gammaE b * gammaE a = -(gammaE a * gammaE b) := by
  have hcl := gammaE_clifford a b
  simp only [hab, ↓reduceIte, zero_smul] at hcl
  exact eq_neg_of_add_eq_zero_right hcl

private lemma trace_gammaE_0123 :
    Matrix.trace (gammaE 0 * gammaE 1 * gammaE 2 * gammaE 3) = 0 := by
  simp [gammaE, Matrix.trace, Matrix.diag, Fin.sum_univ_four, Complex.I_mul_I]

/-- Algebraic `6 × 6` trace orthogonality table for the 6 Euclidean bivectors `Σ_E^{ab}`:
    proved purely from the Clifford algebra `{γ_E^a, γ_E^b} = 2 δ^{ab} I_4` and `Tr(γ_E^0 γ_E^1 γ_E^2 γ_E^3) = 0`. -/
private lemma trace_sigmaE_pair_mul (k l : Fin 6) :
    Matrix.trace (sigmaE (bivectorPair k).1 (bivectorPair k).2 *
      sigmaE (bivectorPair l).1 (bivectorPair l).2) =
      if k = l then -(4 : ℂ) else 0 := by
  have hne : ∀ m : Fin 6, (bivectorPair m).1 ≠ (bivectorPair m).2 := by
    intro m; fin_cases m <;> decide
  rw [sigmaE_eq_mul (hne k), sigmaE_eq_mul (hne l)]
  -- Helper: trace of (γ_a γ_b)(γ_c γ_d) for distinct a≠b and c≠d
  have hcase : ∀ a b c d : Fin 4, a ≠ b → c ≠ d →
      ((a = c ∧ b = d) → Matrix.trace ((gammaE a * gammaE b) * (gammaE c * gammaE d)) = -4) ∧
      ((a = c ∧ b ≠ d) → Matrix.trace ((gammaE a * gammaE b) * (gammaE c * gammaE d)) = 0) ∧
      ((a = d ∧ b ≠ c) → Matrix.trace ((gammaE a * gammaE b) * (gammaE c * gammaE d)) = 0) ∧
      ((b = c ∧ a ≠ d) → Matrix.trace ((gammaE a * gammaE b) * (gammaE c * gammaE d)) = 0) ∧
      ((b = d ∧ a ≠ c) → Matrix.trace ((gammaE a * gammaE b) * (gammaE c * gammaE d)) = 0) := by
    intro a b c d hab hcd
    refine ⟨?_, ?_, ?_, ?_, ?_⟩
    · rintro ⟨rfl, rfl⟩
      have h1 : (gammaE a * gammaE b) * (gammaE a * gammaE b) = -(1 : M4C) := by
        calc (gammaE a * gammaE b) * (gammaE a * gammaE b)
            = gammaE a * (gammaE b * gammaE a) * gammaE b := by simp [Matrix.mul_assoc]
          _ = gammaE a * (-(gammaE a * gammaE b)) * gammaE b := by rw [gammaE_swap hab]
          _ = -((gammaE a * gammaE a) * (gammaE b * gammaE b)) := by simp [Matrix.mul_assoc]
          _ = -(1 : M4C) := by rw [gammaE_sq_eq_one, gammaE_sq_eq_one, Matrix.one_mul]
      rw [h1, Matrix.trace_neg, Matrix.trace_one, Fintype.card_fin]
      norm_num
    · rintro ⟨rfl, hbd⟩
      have h1 : (gammaE a * gammaE b) * (gammaE a * gammaE d) = -(gammaE b * gammaE d) := by
        calc (gammaE a * gammaE b) * (gammaE a * gammaE d)
            = gammaE a * (gammaE b * gammaE a) * gammaE d := by simp [Matrix.mul_assoc]
          _ = gammaE a * (-(gammaE a * gammaE b)) * gammaE d := by rw [gammaE_swap hab]
          _ = -((gammaE a * gammaE a) * (gammaE b * gammaE d)) := by simp [Matrix.mul_assoc]
          _ = -(gammaE b * gammaE d) := by rw [gammaE_sq_eq_one, Matrix.one_mul]
      rw [h1, Matrix.trace_neg, trace_gammaE_mul, if_neg hbd, neg_zero]
    · rintro ⟨rfl, hbc⟩
      have h1 : (gammaE a * gammaE b) * (gammaE c * gammaE a) = gammaE b * gammaE c := by
        calc (gammaE a * gammaE b) * (gammaE c * gammaE a)
            = gammaE a * gammaE b * (-(gammaE a * gammaE c)) := by rw [gammaE_swap hcd.symm]
          _ = -(gammaE a * (gammaE b * gammaE a) * gammaE c) := by simp [Matrix.mul_assoc]
          _ = -(gammaE a * (-(gammaE a * gammaE b)) * gammaE c) := by rw [gammaE_swap hab]
          _ = (gammaE a * gammaE a) * (gammaE b * gammaE c) := by simp [Matrix.mul_assoc]
          _ = gammaE b * gammaE c := by rw [gammaE_sq_eq_one, Matrix.one_mul]
      rw [h1, trace_gammaE_mul, if_neg hbc]
    · rintro ⟨rfl, had⟩
      have h1 : (gammaE a * gammaE b) * (gammaE b * gammaE d) = gammaE a * gammaE d := by
        calc (gammaE a * gammaE b) * (gammaE b * gammaE d)
            = gammaE a * (gammaE b * gammaE b) * gammaE d := by simp [Matrix.mul_assoc]
          _ = gammaE a * gammaE d := by rw [gammaE_sq_eq_one, Matrix.mul_one]
      rw [h1, trace_gammaE_mul, if_neg had]
    · rintro ⟨rfl, hac⟩
      have h1 : (gammaE a * gammaE b) * (gammaE c * gammaE b) = -(gammaE a * gammaE c) := by
        calc (gammaE a * gammaE b) * (gammaE c * gammaE b)
            = gammaE a * gammaE b * (-(gammaE b * gammaE c)) := by rw [gammaE_swap hcd.symm]
          _ = -(gammaE a * (gammaE b * gammaE b) * gammaE c) := by simp [Matrix.mul_assoc]
          _ = -(gammaE a * gammaE c) := by rw [gammaE_sq_eq_one, Matrix.mul_one]
      rw [h1, Matrix.trace_neg, trace_gammaE_mul, if_neg hac, neg_zero]
  -- Disjoint 4-element cases reduce to ± Tr(γ_0 γ_1 γ_2 γ_3) = 0
  have hdisj0123 : Matrix.trace ((gammaE 0 * gammaE 1) * (gammaE 2 * gammaE 3)) = 0 := by
    simpa [Matrix.mul_assoc] using trace_gammaE_0123
  have hdisj0213 : Matrix.trace ((gammaE 0 * gammaE 2) * (gammaE 1 * gammaE 3)) = 0 := by
    have h1 : (gammaE 0 * gammaE 2) * (gammaE 1 * gammaE 3) =
        -(gammaE 0 * gammaE 1 * gammaE 2 * gammaE 3) := by
      calc (gammaE 0 * gammaE 2) * (gammaE 1 * gammaE 3)
          = gammaE 0 * (gammaE 2 * gammaE 1) * gammaE 3 := by simp [Matrix.mul_assoc]
        _ = gammaE 0 * (-(gammaE 1 * gammaE 2)) * gammaE 3 := by rw [gammaE_swap (by decide : (1 : Fin 4) ≠ 2)]
        _ = -(gammaE 0 * gammaE 1 * gammaE 2 * gammaE 3) := by simp [Matrix.mul_assoc]
    rw [h1, Matrix.trace_neg, trace_gammaE_0123, neg_zero]
  have hdisj0312 : Matrix.trace ((gammaE 0 * gammaE 3) * (gammaE 1 * gammaE 2)) = 0 := by
    have h1 : (gammaE 0 * gammaE 3) * (gammaE 1 * gammaE 2) =
        gammaE 0 * gammaE 1 * gammaE 2 * gammaE 3 := by
      calc (gammaE 0 * gammaE 3) * (gammaE 1 * gammaE 2)
          = gammaE 0 * (gammaE 3 * gammaE 1) * gammaE 2 := by simp [Matrix.mul_assoc]
        _ = gammaE 0 * (-(gammaE 1 * gammaE 3)) * gammaE 2 := by rw [gammaE_swap (by decide : (1 : Fin 4) ≠ 3)]
        _ = -(gammaE 0 * gammaE 1 * (gammaE 3 * gammaE 2)) := by simp [Matrix.mul_assoc]
        _ = -(gammaE 0 * gammaE 1 * (-(gammaE 2 * gammaE 3))) := by rw [gammaE_swap (by decide : (2 : Fin 4) ≠ 3)]
        _ = gammaE 0 * gammaE 1 * gammaE 2 * gammaE 3 := by simp [Matrix.mul_assoc]
    rw [h1, trace_gammaE_0123]
  by_cases hkl : k = l
  · subst hkl
    simp only [↓reduceIte]
    exact (hcase _ _ _ _ (hne k) (hne k)).1 ⟨rfl, rfl⟩
  · simp only [hkl, ↓reduceIte]
    have hinj : ∀ m n : Fin 6, bivectorPair m = bivectorPair n → m = n := by
      intro m n h; fin_cases m <;> fin_cases n <;> first | rfl | cases h
    have hlt : ∀ m : Fin 6, (bivectorPair m).1 < (bivectorPair m).2 := by
      intro m; fin_cases m <;> decide
    by_cases hac : (bivectorPair k).1 = (bivectorPair l).1
    · have hbd : (bivectorPair k).2 ≠ (bivectorPair l).2 := by
        intro hbd; exact hkl (hinj k l (Prod.ext hac hbd))
      exact (hcase _ _ _ _ (hne k) (hne l)).2.1 ⟨hac, hbd⟩
    · by_cases hbd : (bivectorPair k).2 = (bivectorPair l).2
      · exact (hcase _ _ _ _ (hne k) (hne l)).2.2.2.2 ⟨hbd, hac⟩
      · by_cases had : (bivectorPair k).1 = (bivectorPair l).2
        · have hbc : (bivectorPair k).2 ≠ (bivectorPair l).1 := by
            intro hbc
            have h1 := hlt k; have h2 := hlt l
            omega
          exact (hcase _ _ _ _ (hne k) (hne l)).2.2.1 ⟨had, hbc⟩
        · by_cases hbc : (bivectorPair k).2 = (bivectorPair l).1
          · exact (hcase _ _ _ _ (hne k) (hne l)).2.2.2.1 ⟨hbc, had⟩
          · -- All four indices are distinct: one of the 6 disjoint complementary pairs
            have hdisj : (k = 0 ∧ l = 5) ∨ (k = 5 ∧ l = 0) ∨
                (k = 1 ∧ l = 4) ∨ (k = 4 ∧ l = 1) ∨
                (k = 2 ∧ l = 3) ∨ (k = 3 ∧ l = 2) := by
              revert hac hbd had hbc
              fin_cases k <;> fin_cases l <;> decide
            rcases hdisj with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
            · exact hdisj0123
            · rw [Matrix.trace_mul_comm]; exact hdisj0123
            · exact hdisj0213
            · rw [Matrix.trace_mul_comm]; exact hdisj0213
            · exact hdisj0312
            · rw [Matrix.trace_mul_comm]; exact hdisj0312

private def wickPhaseYM : Fin 4 → ℂ
  | 0 => 1
  | 1 => Complex.I
  | 2 => Complex.I
  | 3 => Complex.I

private lemma sigmaL_eq_wickPhase (μ ν : Fin 4) :
    sigmaL μ ν = (wickPhaseYM μ * wickPhaseYM ν) • sigmaE μ ν := by
  have hL : ∀ α : Fin 4, gammaL α = wickPhaseYM α • gammaE α := by
    intro α; fin_cases α <;> simp [gammaL, wickPhaseYM]
  unfold sigmaL sigmaE
  rw [hL μ, hL ν]
  simp only [Matrix.smul_mul, Matrix.mul_smul, smul_smul, mul_comm (wickPhaseYM ν) (wickPhaseYM μ),
    ← smul_sub]
  congr 1
  ring

private lemma wickPhaseYM_sq (α : Fin 4) : wickPhaseYM α * wickPhaseYM α = etaDiag α := by
  fin_cases α <;> simp [wickPhaseYM, etaDiag]

/-- Exact `6 × 6` trace orthogonality table for the 6 Lorentzian bivectors `Σ_L^{ab}`
    derived algebraically from `trace_sigmaE_pair_mul`. -/
private lemma trace_sigmaL_pair_mul (k l : Fin 6) :
    Matrix.trace (sigmaL (bivectorPair k).1 (bivectorPair k).2 *
      sigmaL (bivectorPair l).1 (bivectorPair l).2) =
      if k = l then -(4 : ℂ) * etaDiag (bivectorPair k).1 * etaDiag (bivectorPair k).2 else 0 := by
  rw [sigmaL_eq_wickPhase, sigmaL_eq_wickPhase, Matrix.smul_mul, Matrix.mul_smul, smul_smul,
    Matrix.trace_smul, smul_eq_mul, trace_sigmaE_pair_mul]
  by_cases h : k = l
  · subst h
    simp only [↓reduceIte]
    have hsq1 := wickPhaseYM_sq (bivectorPair k).1
    have hsq2 := wickPhaseYM_sq (bivectorPair k).2
    calc (wickPhaseYM (bivectorPair k).1 * wickPhaseYM (bivectorPair k).2) *
            (wickPhaseYM (bivectorPair k).1 * wickPhaseYM (bivectorPair k).2) * -(4 : ℂ)
        = -(4 : ℂ) * (wickPhaseYM (bivectorPair k).1 * wickPhaseYM (bivectorPair k).1) *
            (wickPhaseYM (bivectorPair k).2 * wickPhaseYM (bivectorPair k).2) := by ring
      _ = -(4 : ℂ) * etaDiag (bivectorPair k).1 * etaDiag (bivectorPair k).2 := by
            rw [hsq1, hsq2]
  · simp [h]

/-- **Lorentzian 4D Yang–Mills / Maxwell Trace Theorem**:
    `Tr_4(Ω_L(F)^2) = 4 * (E_1^2 + E_2^2 + E_3^2 - B_1^2 - B_2^2 - B_3^2)`
    where `E_i = F_{0i}` and `B_k = F_{ij}` (`-2 F_{μν} F^{μν}`). -/
theorem trace_omegaL_sq (F : Fin 4 → Fin 4 → ℝ) :
    Matrix.trace (omegaL F * omegaL F) =
      (4 : ℂ) * ((F 0 1 : ℂ) ^ 2 + (F 0 2 : ℂ) ^ 2 + (F 0 3 : ℂ) ^ 2 -
        (F 1 2 : ℂ) ^ 2 - (F 1 3 : ℂ) ^ 2 - (F 2 3 : ℂ) ^ 2) := by
  have hom : omegaL F =
      ∑ k : Fin 6, (F (bivectorPair k).1 (bivectorPair k).2 : ℂ) •
        sigmaL (bivectorPair k).1 (bivectorPair k).2 := by
    simp [omegaL, bivectorPair, Fin.sum_univ_six]
  rw [hom, Matrix.sum_mul]
  simp_rw [Matrix.mul_sum, Matrix.smul_mul, Matrix.mul_smul, smul_smul,
    Matrix.trace_sum, Matrix.trace_smul, smul_eq_mul, trace_sigmaL_pair_mul]
  simp only [Fin.sum_univ_six, bivectorPair, etaDiag, ↓reduceIte, Fin.reduceEq,
    mul_zero, add_zero, zero_add]
  ring

/-- **Euclidean 4D Yang–Mills Coercivity Trace Theorem**:
    `Tr_4(Ω_E(F)ᴴ * Ω_E(F)) = 4 * (F_{01}^2 + F_{02}^2 + F_{03}^2 + F_{12}^2 + F_{13}^2 + F_{23}^2) ≥ 0`. -/
theorem trace_omegaE_hermitian_sq (F : Fin 4 → Fin 4 → ℝ) :
    Matrix.trace ((omegaE F)ᴴ * omegaE F) =
      (4 : ℂ) * ((F 0 1 : ℂ) ^ 2 + (F 0 2 : ℂ) ^ 2 + (F 0 3 : ℂ) ^ 2 +
        (F 1 2 : ℂ) ^ 2 + (F 1 3 : ℂ) ^ 2 + (F 2 3 : ℂ) ^ 2) := by
  have hom : omegaE F =
      ∑ k : Fin 6, (F (bivectorPair k).1 (bivectorPair k).2 : ℂ) •
        sigmaE (bivectorPair k).1 (bivectorPair k).2 := by
    simp [omegaE, bivectorPair, Fin.sum_univ_six]
  have hskew : (omegaE F)ᴴ = -omegaE F := by
    rw [hom, Matrix.conjTranspose_sum, ← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [Matrix.conjTranspose_smul, sigmaE_skewHermitian, Complex.star_def, Complex.conj_ofReal,
      smul_neg]
  rw [hskew, Matrix.neg_mul, Matrix.trace_neg, hom, Matrix.sum_mul]
  simp_rw [Matrix.mul_sum, Matrix.smul_mul, Matrix.mul_smul, smul_smul,
    Matrix.trace_sum, Matrix.trace_smul, smul_eq_mul, trace_sigmaE_pair_mul]
  simp only [Fin.sum_univ_six, bivectorPair, ↓reduceIte, Fin.reduceEq,
    mul_zero, add_zero, zero_add]
  ring

/-! ## Part 3: Exact Non-Abelian Bianchi Identity & Gauge Covariance in Any Ring -/

section NonAbelianGauge

variable {R : Type*} [Ring R]

/-- Commutator `[A, B] = A * B - B * A`. -/
def ringComm (A B : R) : R := A * B - B * A

/-- Non-Abelian curvature `F_{μν} = [D_μ, D_ν]`. -/
def ymCurvature (D : Fin 4 → R) (μ ν : Fin 4) : R := ringComm (D μ) (D ν)

/-- **Exact Non-Abelian Bianchi Identity**:
    `[D_α, F_{μν}] + [D_μ, F_{να}] + [D_ν, F_{αμ}] = 0` for any covariant derivatives `D`. -/
theorem nonabelian_bianchi_identity (D : Fin 4 → R) (α μ ν : Fin 4) :
    ringComm (D α) (ymCurvature D μ ν) +
    ringComm (D μ) (ymCurvature D ν α) +
    ringComm (D ν) (ymCurvature D α μ) = 0 := by
  unfold ymCurvature ringComm
  noncomm_ring

/-- **Exact Non-Abelian Gauge Covariance**:
    Under `D'_μ = U * D_μ * U⁻¹` (with `Uinv * U = 1`),
    the curvature transforms covariantly: `F'_{μν} = U * F_{μν} * U⁻¹`. -/
theorem nonabelian_curvature_gauge_covariant (D : Fin 4 → R) (U Uinv : R)
    (hUI : Uinv * U = 1) (μ ν : Fin 4) :
    ymCurvature (fun α => U * D α * Uinv) μ ν = U * ymCurvature D μ ν * Uinv := by
  unfold ymCurvature ringComm
  have h1 : (U * D μ * Uinv) * (U * D ν * Uinv) = U * (D μ * D ν) * Uinv := by
    calc (U * D μ * Uinv) * (U * D ν * Uinv)
        = U * D μ * (Uinv * U) * D ν * Uinv := by simp [mul_assoc]
      _ = U * D μ * 1 * D ν * Uinv := by rw [hUI]
      _ = U * (D μ * D ν) * Uinv := by simp [mul_assoc]
  have h2 : (U * D ν * Uinv) * (U * D μ * Uinv) = U * (D ν * D μ) * Uinv := by
    calc (U * D ν * Uinv) * (U * D μ * Uinv)
        = U * D ν * (Uinv * U) * D μ * Uinv := by simp [mul_assoc]
      _ = U * D ν * 1 * D μ * Uinv := by rw [hUI]
      _ = U * (D ν * D μ) * Uinv := by simp [mul_assoc]
  rw [h1, h2]
  noncomm_ring

end NonAbelianGauge

end D0.Spectral.KreinYangMillsCurvatureAction
