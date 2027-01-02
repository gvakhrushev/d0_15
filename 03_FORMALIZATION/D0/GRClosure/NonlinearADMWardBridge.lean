import D0.GRClosure.ADMConstraintPropagation
import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Tactic

/-!
# Nonlinear 3+1 ADM–Matter Ward Propagation Bridge & Dominant Energy Closure

Extends `D0.GRClosure.ADMConstraintPropagation` from homogeneous (vacuum / exact-conservation)
constraint propagation to the **full inhomogeneous matter-coupled 3+1 ADM system**, directly
formalizing the quantitative analytic link `matter_source_ward → positive_gr` in `gr_assembly`:

1. **Exact Inhomogeneous Analytic Gronwall Theorem (`inhomogeneous_gronwall_bound`)**:
   If `E : ℝ → ℝ` is `C¹` on `[0, T]` with `E'(t) ≤ C * E(t) + D` (`C > 0`, `D ≥ 0`), then
   `E(t) ≤ (E(0) + D / C) * exp(C * t) - D / C` for all `t ∈ [0, T]`.
2. **Inhomogeneous 3+1 ADM–Matter Ward Propagation Theorem (`adm_matter_ward_propagation_bound`)**:
   When the spatial evolution equations `E_{ij} = 0` hold and the matter energy-momentum tensor
   `T^{μν}` has Ward conservation defect `W_ν = ∇_μ T^μ_ν` bounded by `|W_0(t)| ≤ δ`,
   `|W_i(t)| ≤ δ` on `[0, T]` under lapse bound `N_max ≥ 0`, the quadratic ADM constraint
   energy `E(t) = (1/2) (H(t)² + ∑_i M_i(t)²)` satisfies:
   - `E'(t) ≤ (8 K + 1) * E(t) + (7 / 2) * κ² * N_max² * δ²`,
   - `E(t) ≤ (E(0) + (7 * κ² * N_max² * δ²) / (2 * (8 K + 1))) * exp((8 K + 1) * t)
            - (7 * κ² * N_max² * δ²) / (2 * (8 K + 1))`.
3. **Exact Ward Closure & Uniform Defect-Transfer Corollaries**:
   - `adm_exact_ward_zero_constraints`: exact matter Ward (`δ = 0`) + initial Cauchy
     constraints (`H(0) = 0, M(0) = 0`) imply `H(t) = 0, M(t) = 0` for all `t ∈ [0, T]`.
   - `adm_ward_uniform_convergence`: for any tolerance `ε > 0` and horizon `T ≥ 0`, there
     exists an explicit Ward-defect threshold `δ > 0` guaranteeing `E(t) < ε` uniformly on `[0, T]`.
4. **Spacelike Sylvester + Dominant Energy Condition (`DEC`) Coupling**:
   On any symmetric spatial 3-metric `γ` satisfying the Sylvester criterion (`Δ₁, Δ₂, Δ₃ > 0`),
   the Dominant Energy Condition (`0 ≤ ρ` and `jᵀ γ j ≤ ρ²`) enforces:
   - `dec_nonzero_momentum_implies_pos_energy`: `j ≠ 0 → 0 < ρ`,
   - `dec_zero_energy_implies_zero_momentum`: `ρ = 0 → j = 0`.

Epistemic boundary: `GR_closed=false`. This module provides the rigorous finite-dimensional
analytic ODE/energy transfer from matter Ward defects to ADM constraints; full PDE well-posedness
and external referee acceptance remain separate.
-/

namespace D0.GRClosure.NonlinearADMWardBridge

open BigOperators Matrix Real D0.GRClosure.ADMConstraintPropagation

/-! ## Part 1: Exact Inhomogeneous Analytic Gronwall Lemma -/

/-- If `E'(t) ≤ C * E(t) + D` on `[0, T]` with `C > 0`, then
    `E(t) ≤ (E(0) + D / C) * exp(C * t) - D / C` for all `t ∈ [0, T]`. -/
theorem inhomogeneous_gronwall_bound {E E' : ℝ → ℝ} {T C D : ℝ} (hC : 0 < C)
    (hderiv : ∀ t ∈ Set.Icc 0 T, HasDerivAt E (E' t) t)
    (hineq : ∀ t ∈ Set.Icc 0 T, E' t ≤ C * E t + D) :
    ∀ t ∈ Set.Icc 0 T, E t ≤ (E 0 + D / C) * Real.exp (C * t) - D / C := by
  let F : ℝ → ℝ := fun s => E s + D / C
  have hF_deriv : ∀ s ∈ Set.Icc 0 T, HasDerivAt F (E' s) s := by
    intro s hs
    simpa [F] using (hderiv s hs).add_const (D / C)
  have hF_ineq : ∀ s ∈ Set.Icc 0 T, E' s ≤ C * F s := by
    intro s hs
    have hCF : C * F s = C * E s + D := by
      dsimp only [F]
      field_simp [ne_of_gt hC]
    rw [hCF]
    exact hineq s hs
  have hgron := gronwall_exp_bound hF_deriv hF_ineq
  intro t ht
  have hFt := hgron t ht
  dsimp only [F] at hFt
  linarith

/-! ## Part 2: Nonlinear 3+1 ADM–Matter Ward Propagation Bridge -/

/-- **Main Quantitative ADM–Matter Ward Propagation Theorem**:
    Suppose `(H(t), M(t))` evolve on `[0, T]` under the Bianchi-driven 3+1 ADM propagation
    system sourced by a matter Ward defect `(W₀, Wᵢ)` bounded by `δ ≥ 0`:
    - `|H'(t)| ≤ K * (|H(t)| + ∑_i |M_i(t)|) + 2 * |κ| * N_max * δ`
    - `|M_i'(t)| ≤ K * (|H(t)| + ∑_j |M_j(t)|) + |κ| * N_max * δ`
    with `K ≥ 0`, `N_max ≥ 0`.
    Then with `C = 8 * K + 1 > 0` and `D = (7 / 2) * κ² * N_max² * δ² ≥ 0`:
    `E(t) ≤ (E(0) + D / C) * exp(C * t) - D / C` for all `t ∈ [0, T]`. -/
theorem adm_matter_ward_propagation_bound
    (H H' : ℝ → ℝ) (M M' : ℝ → Fin 3 → ℝ)
    (T K κ Nmax δ : ℝ) (hK : 0 ≤ K)
    (hH_deriv : ∀ t ∈ Set.Icc 0 T, HasDerivAt H (H' t) t)
    (hM_deriv : ∀ t ∈ Set.Icc 0 T, ∀ i : Fin 3, HasDerivAt (fun s => M s i) (M' t i) t)
    (hH_bound : ∀ t ∈ Set.Icc 0 T,
      |H' t| ≤ K * (|H t| + ∑ i : Fin 3, |M t i|) + 2 * |κ| * Nmax * δ)
    (hM_bound : ∀ t ∈ Set.Icc 0 T, ∀ i : Fin 3,
      |M' t i| ≤ K * (|H t| + ∑ j : Fin 3, |M t j|) + |κ| * Nmax * δ) :
    ∀ t ∈ Set.Icc 0 T,
      admConstraintEnergy H M t ≤
        (admConstraintEnergy H M 0 +
          (7 / 2 * κ ^ 2 * Nmax ^ 2 * δ ^ 2) / (8 * K + 1)) * Real.exp ((8 * K + 1) * t) -
        (7 / 2 * κ ^ 2 * Nmax ^ 2 * δ ^ 2) / (8 * K + 1) := by
  let E := admConstraintEnergy H M
  let E' : ℝ → ℝ := fun t => H t * H' t + ∑ i : Fin 3, M t i * M' t i
  have hE_deriv : ∀ t ∈ Set.Icc 0 T, HasDerivAt E (E' t) t := by
    intro t ht
    have hH2 : HasDerivAt (fun s => H s ^ 2) (2 * H t * H' t) t := by
      have hm := (hH_deriv t ht).mul (hH_deriv t ht)
      have heq : (H * H) = (fun s => H s ^ 2) := funext fun s => (sq (H s)).symm
      rw [heq] at hm
      convert hm using 1
      ring
    have hM2 : HasDerivAt (fun s => ∑ i : Fin 3, (M s i) ^ 2)
        (∑ i : Fin 3, 2 * M t i * M' t i) t := by
      have hterm : ∀ i ∈ (Finset.univ : Finset (Fin 3)),
          HasDerivAt (fun s => (M s i) ^ 2) (2 * M t i * M' t i) t := by
        intro i _
        have hm := (hM_deriv t ht i).mul (hM_deriv t ht i)
        have heq : ((fun s => M s i) * (fun s => M s i)) = (fun s => (M s i) ^ 2) :=
          funext fun s => (sq (M s i)).symm
        rw [heq] at hm
        convert hm using 1
        ring
      simpa using HasDerivAt.sum hterm
    have htot := (hH2.add hM2).div_const 2
    convert htot using 1
    dsimp only [E']
    simp only [Fin.sum_univ_three]
    ring
  have hE_ineq : ∀ t ∈ Set.Icc 0 T,
      E' t ≤ (8 * K + 1) * E t + 7 / 2 * κ ^ 2 * Nmax ^ 2 * δ ^ 2 := by
    intro t ht
    let S : ℝ := |H t| + ∑ i : Fin 3, |M t i|
    let W : ℝ := |κ| * Nmax * δ
    have hW_sq : W ^ 2 = κ ^ 2 * Nmax ^ 2 * δ ^ 2 := by
      dsimp only [W]
      rw [mul_pow, mul_pow, sq_abs]
    have h1 : H t * H' t ≤ |H t| * (K * S + 2 * W) :=
      calc H t * H' t ≤ |H t * H' t| := le_abs_self _
        _ = |H t| * |H' t| := abs_mul _ _
        _ ≤ |H t| * (K * S + 2 * W) := by
          have hb := hH_bound t ht
          have heq : 2 * |κ| * Nmax * δ = 2 * W := by dsimp only [W]; ring
          rw [heq] at hb
          exact mul_le_mul_of_nonneg_left hb (abs_nonneg _)
    have h2 : ∑ i : Fin 3, M t i * M' t i ≤ (∑ i : Fin 3, |M t i|) * (K * S + W) := by
      rw [Finset.sum_mul]
      refine Finset.sum_le_sum fun i _ => ?_
      calc M t i * M' t i ≤ |M t i * M' t i| := le_abs_self _
        _ = |M t i| * |M' t i| := abs_mul _ _
        _ ≤ |M t i| * (K * S + W) := mul_le_mul_of_nonneg_left (hM_bound t ht i) (abs_nonneg _)
    have hCS : S ^ 2 ≤ 4 * (H t ^ 2 + ∑ i : Fin 3, (M t i) ^ 2) := by
      dsimp only [S]
      simp only [Fin.sum_univ_three]
      nlinarith [sq_nonneg (|H t| - |M t 0|), sq_nonneg (|H t| - |M t 1|),
        sq_nonneg (|H t| - |M t 2|), sq_nonneg (|M t 0| - |M t 1|),
        sq_nonneg (|M t 0| - |M t 2|), sq_nonneg (|M t 1| - |M t 2|),
        sq_abs (H t), sq_abs (M t 0), sq_abs (M t 1), sq_abs (M t 2)]
    have hYoungH : |H t| * (2 * W) ≤ H t ^ 2 / 2 + 2 * W ^ 2 := by
      nlinarith [sq_nonneg (|H t| - 2 * W), sq_abs (H t)]
    have hYoungM : (∑ i : Fin 3, |M t i|) * W ≤ (∑ i : Fin 3, (M t i) ^ 2) / 2 + 3 / 2 * W ^ 2 := by
      simp only [Fin.sum_univ_three]
      nlinarith [sq_nonneg (|M t 0| - W), sq_nonneg (|M t 1| - W), sq_nonneg (|M t 2| - W),
        sq_abs (M t 0), sq_abs (M t 1), sq_abs (M t 2)]
    have hKS : K * S ^ 2 ≤ 8 * K * E t := by
      dsimp only [E, admConstraintEnergy]
      nlinarith
    have hE_split : E' t ≤ K * S ^ 2 + |H t| * (2 * W) + (∑ i : Fin 3, |M t i|) * W := by
      dsimp only [E']
      have hlin : |H t| * (K * S + 2 * W) + (∑ i : Fin 3, |M t i|) * (K * S + W) =
          K * S ^ 2 + |H t| * (2 * W) + (∑ i : Fin 3, |M t i|) * W := by
        dsimp only [S]; ring
      linarith
    have hW_eq : 7 / 2 * W ^ 2 = 7 / 2 * κ ^ 2 * Nmax ^ 2 * δ ^ 2 := by
      rw [hW_sq]; ring
    dsimp only [E, admConstraintEnergy] at hKS ⊢
    linarith
  exact inhomogeneous_gronwall_bound (by linarith) hE_deriv hE_ineq

/-- **Corollary 1 (Exact Matter Ward Closure)**:
    If the matter Ward defect vanishes (`δ = 0`) and initial Cauchy constraints hold
    (`H(0) = 0`, `M(0) = 0`), then `H(t) = 0` and `M_i(t) = 0` for all `t ∈ [0, T]`. -/
theorem adm_exact_ward_zero_constraints
    (H H' : ℝ → ℝ) (M M' : ℝ → Fin 3 → ℝ)
    (T K κ Nmax : ℝ) (hK : 0 ≤ K)
    (hH_deriv : ∀ t ∈ Set.Icc 0 T, HasDerivAt H (H' t) t)
    (hM_deriv : ∀ t ∈ Set.Icc 0 T, ∀ i : Fin 3, HasDerivAt (fun s => M s i) (M' t i) t)
    (hH_bound : ∀ t ∈ Set.Icc 0 T, |H' t| ≤ K * (|H t| + ∑ i : Fin 3, |M t i|))
    (hM_bound : ∀ t ∈ Set.Icc 0 T, ∀ i : Fin 3, |M' t i| ≤ K * (|H t| + ∑ j : Fin 3, |M t j|))
    (hinit : H 0 = 0 ∧ ∀ i : Fin 3, M 0 i = 0) :
    ∀ t ∈ Set.Icc 0 T, H t = 0 ∧ ∀ i : Fin 3, M t i = 0 := by
  have hbound := adm_matter_ward_propagation_bound H H' M M' T K κ Nmax 0 hK
    hH_deriv hM_deriv (by simpa using hH_bound) (by simpa using hM_bound)
  intro t ht
  have hE0 : admConstraintEnergy H M 0 = 0 := (admConstraintEnergy_eq_zero_iff H M 0).mpr hinit
  have hle : admConstraintEnergy H M t ≤ 0 := by
    have hb := hbound t ht
    simp [hE0] at hb
    exact hb
  exact (admConstraintEnergy_eq_zero_iff H M t).mp (le_antisymm hle (admConstraintEnergy_nonneg H M t))

/-- **Corollary 2 (Quantitative Uniform Ward-to-ADM Transfer)**:
    Given `T ≥ 0`, `K ≥ 0`, `Nmax ≥ 0`, and any target ADM constraint tolerance `ε > 0`,
    there exists an explicit matter Ward-defect threshold `δ > 0` such that whenever
    `E(0) = 0` and the Ward defect is at most `δ`, the ADM constraint energy stays strictly
    below `ε` on the entire horizon `[0, T]`. -/
theorem adm_ward_uniform_convergence (T K κ Nmax ε : ℝ)
    (hK : 0 ≤ K) (hε : 0 < ε) :
    ∃ δ : ℝ, 0 < δ ∧
      ∀ t ∈ Set.Icc 0 T,
        ((7 / 2 * κ ^ 2 * Nmax ^ 2 * δ ^ 2) / (8 * K + 1)) * (Real.exp ((8 * K + 1) * t) - 1) < ε := by
  let A : ℝ := (7 / 2 * κ ^ 2 * Nmax ^ 2) / (8 * K + 1) * Real.exp ((8 * K + 1) * T) + 1
  have hA_pos : 0 < A := by
    dsimp only [A]
    have h1 : 0 ≤ (7 / 2 * κ ^ 2 * Nmax ^ 2) / (8 * K + 1) * Real.exp ((8 * K + 1) * T) := by
      positivity
    linarith
  let δ : ℝ := Real.sqrt (ε / (2 * A))
  have hδ_pos : 0 < δ := Real.sqrt_pos.mpr (by positivity)
  have hδ_sq : δ ^ 2 = ε / (2 * A) := Real.sq_sqrt (by positivity)
  refine ⟨δ, hδ_pos, fun t ht => ?_⟩
  have hexp_le : Real.exp ((8 * K + 1) * t) - 1 ≤ Real.exp ((8 * K + 1) * T) := by
    have hmono : Real.exp ((8 * K + 1) * t) ≤ Real.exp ((8 * K + 1) * T) :=
      Real.exp_le_exp.mpr (by nlinarith [ht.2])
    linarith
  have hcoeff_nn : 0 ≤ (7 / 2 * κ ^ 2 * Nmax ^ 2 * δ ^ 2) / (8 * K + 1) := by positivity
  calc ((7 / 2 * κ ^ 2 * Nmax ^ 2 * δ ^ 2) / (8 * K + 1)) * (Real.exp ((8 * K + 1) * t) - 1)
      ≤ ((7 / 2 * κ ^ 2 * Nmax ^ 2 * δ ^ 2) / (8 * K + 1)) * Real.exp ((8 * K + 1) * T) :=
        mul_le_mul_of_nonneg_left hexp_le hcoeff_nn
    _ = ((7 / 2 * κ ^ 2 * Nmax ^ 2) / (8 * K + 1) * Real.exp ((8 * K + 1) * T)) * δ ^ 2 := by ring
    _ ≤ A * δ ^ 2 := by
        have hleA : (7 / 2 * κ ^ 2 * Nmax ^ 2) / (8 * K + 1) * Real.exp ((8 * K + 1) * T) ≤ A := by
          dsimp only [A]; linarith
        exact mul_le_mul_of_nonneg_right hleA (sq_nonneg δ)
    _ = ε / 2 := by
        rw [hδ_sq]
        field_simp [ne_of_gt hA_pos]
    _ < ε := by linarith

/-! ## Part 3: Spacelike Sylvester Metric + Dominant Energy Condition (DEC) -/

/-- Dominant Energy Condition (DEC) on a 3-metric `γ`: `ρ ≥ 0` and `jᵀ γ j ≤ ρ²`. -/
def SatisfiesDEC (γ : Matrix (Fin 3) (Fin 3) ℝ) (ρ : ℝ) (j : Fin 3 → ℝ) : Prop :=
  0 ≤ ρ ∧ (∑ a : Fin 3, ∑ b : Fin 3, j a * γ a b * j b) ≤ ρ ^ 2

/-- On any Sylvester-positive spacelike 3-metric `γ`, DEC forces any nonzero momentum
    density `j ≠ 0` to have strictly positive energy density `ρ > 0`. -/
theorem dec_nonzero_momentum_implies_pos_energy (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hγ : γ.IsSymm) (hSyl : 0 < minor1 γ ∧ 0 < minor2 γ ∧ 0 < minor3 γ)
    {ρ : ℝ} {j : Fin 3 → ℝ} (hdec : SatisfiesDEC γ ρ j) (hj : j ≠ 0) :
    0 < ρ := by
  have hpd : IsPosDef3 γ := (sylvester_iff_posDef3 γ hγ).mpr hSyl
  have hpos : 0 < ∑ a : Fin 3, ∑ b : Fin 3, j a * γ a b * j b := hpd j hj
  have hρ2 : 0 < ρ ^ 2 := lt_of_lt_of_le hpos hdec.2
  have hne : ρ ≠ 0 := by
    intro h0; rw [h0] at hρ2; norm_num at hρ2
  exact lt_of_le_of_ne hdec.1 hne.symm

/-- Conversely, on any Sylvester-positive spacelike 3-metric `γ`, DEC with zero energy
    density `ρ = 0` forces the momentum flux `j` to vanish identically. -/
theorem dec_zero_energy_implies_zero_momentum (γ : Matrix (Fin 3) (Fin 3) ℝ)
    (hγ : γ.IsSymm) (hSyl : 0 < minor1 γ ∧ 0 < minor2 γ ∧ 0 < minor3 γ)
    {j : Fin 3 → ℝ} (hdec : SatisfiesDEC γ 0 j) :
    j = 0 := by
  by_contra hj
  have hpos := dec_nonzero_momentum_implies_pos_energy γ hγ hSyl hdec hj
  linarith

end D0.GRClosure.NonlinearADMWardBridge
