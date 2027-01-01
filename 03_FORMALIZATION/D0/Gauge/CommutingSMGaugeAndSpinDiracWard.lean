import D0.Algebra.AlbertJordan
import D0.Algebra.CliffordThreeFamilies
import D0.Bridge.Assumptions.YangMillsKilling
import D0.Gauge.AlbertSMProjection
import D0.Gauge.SMCharges
import D0.Gauge.YangMillsKillingPositivity
import Mathlib.Analysis.Complex.Basic
import Mathlib.LinearAlgebra.Matrix.Notation
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Topology.Algebra.Order.Field
import Mathlib.Tactic

/-!
# Wave 3B: Condensed Spin-Dirac Matter Ward Conservation and Commuting 12D Standard Model Gauge Algebra

Resolves two structural barriers in the gauge–matter–gravity sector:

## Part A: Condensed Spin-Dirac Covariant Matter Ward Identity & Fixed-`h = 1` Plaquette Resolution
1. **Local Lorentz Invariance `↔` Stress-Energy Symmetry (`local_lorentz_invariance_iff_symmetric_stress`)**:
   - On-shell vanishing of the tetrad variation `∑_{a,b} T_{ab} ω_{ab} = 0` against all skew-symmetric
     infinitesimal Lorentz generators `ω_{ba} = -ω_{ab}` holds **if and only if** `T_{ab} = T_{ba}`.
2. **Infinitesimal Diffeomorphism Ward Conservation (`diffeo_ward_pairing_forces_stress_divergence_zero`)**:
   - For any non-degenerate coframe (`det e ≠ 0`), vanishing of the on-shell diffeomorphism pairing
     `-det(e) ∑_ν (∇_μ T^μ_ν) ξ^ν = 0` across test displacements `ξ` **forces by contradiction**
     exact all-orders covariant conservation `∇_μ T^μ_ν = 0` for every `ν ∈ Fin 4`.
3. **Resolution of the Fixed-`h = 1` Degree-5 Double-Null Ward Artifact
   (`fixed_lattice_ward_defect_and_condensed_resolution`)**:
   - At fixed coarse lattice step `h = 1`, the degree-5 double-null plaquette residual
     `R^{(5)}_0 = c₅ u³ v²` is strictly nonzero whenever `c₅, u, v ≠ 0` (explaining why no fixed-`h = 1`
     finite RREF stencil combination eliminates `double-null-degree5-selected-rref-ward-obstruction`).
   - Under condensed grid refinement `h_N = 1 / (N + 1)` with uniformly bounded `C⁶` jets
     (`|R^{(3)}_ν| ≤ M₃`, `|R^{(5)}_ν| ≤ M₅`), the discrete Ward defect decays as `O(1 / (N + 1)²)`
     to `0`, forcing exact continuum covariant conservation `∇_μ T^μ_ν = 0` by Hausdorff limit uniqueness.

## Part B: Exact Commuting 12D Standard Model Gauge Representation on `ℋ₁₆` & 27D Albert Carrier
1. **Exact Chirality-True 12-Generator Representation (`smGen : Fin 12 → Matrix Chiral16 Chiral16 ℂ`)**:
   - Factorizes `ℋ₁₆ ≃ ℂ⁴_{color⊕lepton} ⊗ ℂ⁴_{chiral/EW}` (`Chiral16 := Fin 4 × Fin 4`), curing
     the non-commuting Witt-mode overlap `[weakT3, colorBivector 1 2] = -8 B ≠ 0` of
     `CliffordThreeFamilies.lean`.
   - Left-handed doublets (`w ∈ {0, 1}`) carry color `3 ⊕ 1` (`su3LeftBlock`); conjugate right-handed
     left-Weyl singlets (`w ∈ {2, 3}`) carry conjugate color `3̄ ⊕ 1` (`-(su3LeftBlock)ᵀ`); weak
     isospin `su(2)_L` acts on `w ∈ {0, 1}`; weak hypercharge `u(1)_Y` matches all 6 Weyl multiplets
     `[QL, uRc, dRc, LL, eRc, nuRc]` of `D0/Gauge/SMCharges.lean`.
   - Every generator is skew-Hermitian (`(smGen I)ᴴ = -smGen I`), traceless (`(smGen I).trace = 0`),
     satisfies non-abelian internal brackets (`[W₀, W₁] = -W₂`, `[C₀, C₁] = -C₂`), and **commutes
     identically across factors**: `[C_a, W_k] = 0`, `[C_a, Y] = 0`, `[W_k, Y] = 0`.
2. **Diagonal Negative-Definite Killing/Trace Form (`smKillingForm_compactLieNegative`)**:
   - `Tr(smGen I * smGen J) = -κ_I δ_{IJ}` with `κ = [2,2,2,2,2,2,2,6, 2,2,2, 10/3] > 0`,
     proving `D0.Bridge.CompactLieKillingNegative smKillingForm`, strict negative-definiteness
     (`smKillingForm α α = 0 ↔ α = 0`), linear independence (`dim_ℝ = 12`), and unconditional
     non-negativity of `D0.Gauge.discreteYangMillsAction`.
3. **Uniform 3-Family Intertwining & Global `ℤ₆` Kernel on All 27 Albert Coordinates**:
   - Transports `smGen` to `Fin 16` and proves exact intertwining with `CliffordThreeFamilies.collect 16`
     across all 3 Brown generations (`dim_ℂ = 48`).
   - Extends the representation to the full 27-dimensional `E₆` / complexified Albert carrier
     `27 = 16 ⊕ 10 ⊕ 1` (`albert27_dim_eq`), proving linear & cubic hypercharge anomaly cancellation
     and exact global `ℤ₆` central kernel `c = t² ∧ w = t³ ∧ t⁶ = 1` on **all 27 coordinates**.
-/

namespace D0.Gauge.CommutingSMGaugeAndSpinDiracWard

open scoped BigOperators Matrix ComplexConjugate

/-! ## Part A: Condensed Spin-Dirac Matter Ward Conservation & Fixed-`h = 1` Plaquette Resolution -/

/-- Elementary skew-symmetric `4 × 4` generator `E_{pq} - E_{qp}` on tangent indices `Fin 4`. -/
def elemSkewLorentz (p q a b : Fin 4) : ℝ :=
  (if a = p ∧ b = q then 1 else 0) - (if a = q ∧ b = p then 1 else 0)

lemma elemSkewLorentz_antisymm (p q a b : Fin 4) :
    elemSkewLorentz p q b a = -elemSkewLorentz p q a b := by
  unfold elemSkewLorentz
  by_cases h1 : a = p ∧ b = q <;> by_cases h2 : a = q ∧ b = p <;> simp [h1, h2, and_comm]

/-- **Local Lorentz Invariance `↔` Stress-Energy Symmetry**:
    A `4 × 4` tetrad stress tensor `T_{ab}` pairs to zero against every skew-symmetric
    infinitesimal Lorentz generator `ω_{ba} = -ω_{ab}` **if and only if** `T_{ab} = T_{ba}`. -/
theorem local_lorentz_invariance_iff_symmetric_stress (T : Fin 4 → Fin 4 → ℝ) :
    (∀ ω : Fin 4 → Fin 4 → ℝ, (∀ a b, ω b a = -ω a b) →
      ∑ a : Fin 4, ∑ b : Fin 4, T a b * ω a b = 0) ↔
    (∀ a b : Fin 4, T a b = T b a) := by
  constructor
  · intro hLor p q
    have htest := hLor (elemSkewLorentz p q) (elemSkewLorentz_antisymm p q)
    unfold elemSkewLorentz at htest
    have hexp : (∑ a : Fin 4, ∑ b : Fin 4,
        T a b * ((if a = p ∧ b = q then (1 : ℝ) else 0) -
                 (if a = q ∧ b = p then (1 : ℝ) else 0))) =
        T p q - T q p := by
      simp_rw [mul_sub, Finset.sum_sub_distrib]
      congr 1
      · rw [Finset.sum_eq_single p]
        · rw [Finset.sum_eq_single q]
          · simp
          · intro b _ hbq; simp [hbq]
          · intro hq; exact absurd (Finset.mem_univ q) hq
        · intro a _ hap
          refine Finset.sum_eq_zero fun b _ => ?_
          simp [hap]
        · intro hp; exact absurd (Finset.mem_univ p) hp
      · rw [Finset.sum_eq_single q]
        · rw [Finset.sum_eq_single p]
          · simp
          · intro b _ hbp; simp [hbp]
          · intro hp; exact absurd (Finset.mem_univ p) hp
        · intro a _ haq
          refine Finset.sum_eq_zero fun b _ => ?_
          simp [haq]
        · intro hq; exact absurd (Finset.mem_univ q) hq
    rw [hexp] at htest
    linarith
  · intro hSym ω hSkew
    have hswap : (∑ a : Fin 4, ∑ b : Fin 4, T a b * ω a b) =
        -(∑ a : Fin 4, ∑ b : Fin 4, T a b * ω a b) := by
      conv_lhs =>
        rw [Finset.sum_comm]
      rw [← Finset.sum_neg_distrib]
      refine Finset.sum_congr rfl fun a _ => ?_
      rw [← Finset.sum_neg_distrib]
      refine Finset.sum_congr rfl fun b _ => ?_
      rw [hSym b a, hSkew a b]
      ring
    linarith

/-- **Infinitesimal Diffeomorphism Ward Conservation by Contradiction**:
    On any non-degenerate 4D coframe (`detE ≠ 0`), if the on-shell diffeomorphism variation
    `-detE * ∑_ν (∇_μ T^μ_ν) ξ^ν` vanishes for every test displacement `ξ : Fin 4 → ℝ`, then
    `∇_μ T^μ_ν = 0` identically for all `ν ∈ Fin 4`. -/
theorem diffeo_ward_pairing_forces_stress_divergence_zero
    (detE : ℝ) (hdet : detE ≠ 0) (divT : Fin 4 → ℝ)
    (hWard : ∀ ξ : Fin 4 → ℝ, -detE * (∑ ν : Fin 4, divT ν * ξ ν) = 0) :
    ∀ ν : Fin 4, divT ν = 0 := by
  intro ν₀
  by_contra hne
  have htest := hWard (fun ν => if ν = ν₀ then 1 else 0)
  have hsum : (∑ ν : Fin 4, divT ν * (if ν = ν₀ then (1 : ℝ) else 0)) = divT ν₀ := by
    rw [Finset.sum_eq_single ν₀]
    · simp
    · intro ν _ hν; simp [hν]
    · intro h; exact absurd (Finset.mem_univ ν₀) h
  rw [hsum] at htest
  have hmul : detE * divT ν₀ = 0 := by linarith
  rcases mul_eq_zero.mp hmul with h1 | h2
  · exact hdet h1
  · exact hne h2

/-- Discrete symmetric-stencil Ward residual `W_h(ν) = ∇_μ T^μ_ν + h² R^{(3)}_ν + h⁴ R^{(5)}_ν`
    retaining both 3rd-order and 5th-order plaquette truncation jets. -/
def discreteWardResidual (divT R3 R5 : Fin 4 → ℝ) (h : ℝ) (ν : Fin 4) : ℝ :=
  divT ν + h ^ 2 * R3 ν + h ^ 4 * R5 ν

/-- Explicit double-null degree-5 jet witness `R^{(5)}_0 = c₅ u³ v²` (from the fixed-`h = 1`
    plaquette Ward analysis). -/
def doubleNullDegree5Jet (c5 u v : ℝ) (ν : Fin 4) : ℝ :=
  if ν = 0 then c5 * u ^ 3 * v ^ 2 else 0

/-- **Resolution of the Fixed-`h = 1` Degree-5 Ward Obstruction via Condensed Refinement**:
    1. At fixed coarse lattice step `h = 1`, `doubleNullDegree5Jet c5 u v` produces a strictly
       nonzero Ward residual whenever `c5 ≠ 0`, `u ≠ 0`, `v ≠ 0`, even when `divT = 0` and `R3 = 0`.
    2. Along the condensed refinement tower `h_N = 1 / (N + 1)` with uniform `C⁶` jet bounds
       `|R3 ν| ≤ M3` and `|R5 ν| ≤ M5`, the discrete Ward defect satisfies the explicit `O(1/N²)`
       bound `|W_{h_N}(ν) - divT(ν)| ≤ (M3 + M5) / (N + 1)²` and converges to `divT(ν)`.
    3. Consequently, vanishing of the discrete Ward residual in the condensed limit forces exact
       continuum covariant stress-energy conservation `divT(ν) = 0`. -/
theorem fixed_lattice_ward_defect_and_condensed_resolution
    (c5 u v : ℝ) (hc5 : c5 ≠ 0) (hu : u ≠ 0) (hv : v ≠ 0)
    (divT R3 R5 : Fin 4 → ℝ) (M3 M5 : ℝ)
    (hR3 : ∀ ν, |R3 ν| ≤ M3) (hR5 : ∀ ν, |R5 ν| ≤ M5) :
    discreteWardResidual (fun _ => 0) (fun _ => 0) (doubleNullDegree5Jet c5 u v) 1 0 ≠ 0 ∧
    (∀ N : ℕ, ∀ ν : Fin 4,
      |discreteWardResidual divT R3 R5 (1 / ((N : ℝ) + 1)) ν - divT ν| ≤
        (M3 + M5) / ((N : ℝ) + 1) ^ 2) ∧
    (∀ ν : Fin 4,
      Filter.Tendsto
        (fun N : ℕ => discreteWardResidual divT R3 R5 (1 / ((N : ℝ) + 1)) ν)
        Filter.atTop (nhds (divT ν))) ∧
    (∀ ν : Fin 4,
      Filter.Tendsto
        (fun N : ℕ => discreteWardResidual divT R3 R5 (1 / ((N : ℝ) + 1)) ν)
        Filter.atTop (nhds 0) →
      divT ν = 0) := by
  have hM3_nonneg : 0 ≤ M3 := (abs_nonneg (R3 0)).trans (hR3 0)
  have hM5_nonneg : 0 ≤ M5 := (abs_nonneg (R5 0)).trans (hR5 0)
  refine ⟨?_, ?_, ?_, ?_⟩
  · unfold discreteWardResidual doubleNullDegree5Jet
    simp only [if_true, one_pow, one_mul, zero_add]
    exact mul_ne_zero (mul_ne_zero hc5 (pow_ne_zero 3 hu)) (pow_ne_zero 2 hv)
  · intro N ν
    have hN1 : (1 : ℝ) ≤ (N : ℝ) + 1 := by linarith [Nat.cast_nonneg (α := ℝ) N]
    have hNpos : (0 : ℝ) < (N : ℝ) + 1 := by linarith
    have hsq_pos : (0 : ℝ) < ((N : ℝ) + 1) ^ 2 := sq_pos_of_pos hNpos
    have h4_ge_2 : ((N : ℝ) + 1) ^ 2 ≤ ((N : ℝ) + 1) ^ 4 := by
      have hsq_ge : (1 : ℝ) ≤ ((N : ℝ) + 1) ^ 2 := by nlinarith
      calc ((N : ℝ) + 1) ^ 2 = ((N : ℝ) + 1) ^ 2 * 1 := by ring
        _ ≤ ((N : ℝ) + 1) ^ 2 * ((N : ℝ) + 1) ^ 2 := by nlinarith
        _ = ((N : ℝ) + 1) ^ 4 := by ring
    have h14_le_12 : (1 / ((N : ℝ) + 1)) ^ 4 ≤ (1 / ((N : ℝ) + 1)) ^ 2 := by
      rw [one_div_pow, one_div_pow]
      exact one_div_le_one_div_of_le hsq_pos h4_ge_2
    have hdiff : discreteWardResidual divT R3 R5 (1 / ((N : ℝ) + 1)) ν - divT ν =
        (1 / ((N : ℝ) + 1)) ^ 2 * R3 ν + (1 / ((N : ℝ) + 1)) ^ 4 * R5 ν := by
      unfold discreteWardResidual
      ring
    rw [hdiff]
    calc |(1 / ((N : ℝ) + 1)) ^ 2 * R3 ν + (1 / ((N : ℝ) + 1)) ^ 4 * R5 ν|
        ≤ |(1 / ((N : ℝ) + 1)) ^ 2 * R3 ν| + |(1 / ((N : ℝ) + 1)) ^ 4 * R5 ν| :=
          abs_add_le _ _
      _ = (1 / ((N : ℝ) + 1)) ^ 2 * |R3 ν| + (1 / ((N : ℝ) + 1)) ^ 4 * |R5 ν| := by
          rw [abs_mul, abs_mul, abs_of_nonneg (by positivity : (0 : ℝ) ≤ (1 / ((N : ℝ) + 1)) ^ 2), abs_of_nonneg (by positivity : (0 : ℝ) ≤ (1 / ((N : ℝ) + 1)) ^ 4)]
      _ ≤ (1 / ((N : ℝ) + 1)) ^ 2 * M3 + (1 / ((N : ℝ) + 1)) ^ 2 * M5 := by
          have t1 : (1 / ((N : ℝ) + 1)) ^ 2 * |R3 ν| ≤ (1 / ((N : ℝ) + 1)) ^ 2 * M3 :=
            mul_le_mul_of_nonneg_left (hR3 ν) (by positivity)
          have t2 : (1 / ((N : ℝ) + 1)) ^ 4 * |R5 ν| ≤ (1 / ((N : ℝ) + 1)) ^ 2 * M5 :=
            mul_le_mul h14_le_12 (hR5 ν) (abs_nonneg _) (by positivity)
          linarith
      _ = (M3 + M5) / ((N : ℝ) + 1) ^ 2 := by
          rw [one_div_pow]
          ring
  · intro ν
    have hinv : Filter.Tendsto (fun N : ℕ => 1 / ((N : ℝ) + 1)) Filter.atTop (nhds 0) :=
      tendsto_one_div_add_atTop_nhds_zero_nat
    have hconv : Filter.Tendsto
        (fun N : ℕ => divT ν + (1 / ((N : ℝ) + 1)) ^ 2 * R3 ν + (1 / ((N : ℝ) + 1)) ^ 4 * R5 ν)
        Filter.atTop (nhds (divT ν + 0 ^ 2 * R3 ν + 0 ^ 4 * R5 ν)) := by
      refine Filter.Tendsto.add (Filter.Tendsto.add tendsto_const_nhds ?_) ?_
      · exact (hinv.pow 2).mul tendsto_const_nhds
      · exact (hinv.pow 4).mul tendsto_const_nhds
    have hzero : divT ν + (0 : ℝ) ^ 2 * R3 ν + (0 : ℝ) ^ 4 * R5 ν = divT ν := by ring
    rw [hzero] at hconv
    exact hconv
  · intro ν hlim0
    have hinv : Filter.Tendsto (fun N : ℕ => 1 / ((N : ℝ) + 1)) Filter.atTop (nhds 0) :=
      tendsto_one_div_add_atTop_nhds_zero_nat
    have hconv : Filter.Tendsto
        (fun N : ℕ => discreteWardResidual divT R3 R5 (1 / ((N : ℝ) + 1)) ν)
        Filter.atTop (nhds (divT ν)) := by
      have hc : Filter.Tendsto
          (fun N : ℕ => divT ν + (1 / ((N : ℝ) + 1)) ^ 2 * R3 ν + (1 / ((N : ℝ) + 1)) ^ 4 * R5 ν)
          Filter.atTop (nhds (divT ν + 0 ^ 2 * R3 ν + 0 ^ 4 * R5 ν)) := by
        refine Filter.Tendsto.add (Filter.Tendsto.add tendsto_const_nhds ?_) ?_
        · exact (hinv.pow 2).mul tendsto_const_nhds
        · exact (hinv.pow 4).mul tendsto_const_nhds
      simpa [discreteWardResidual] using hc
    exact tendsto_nhds_unique hconv hlim0

/-! ## Part B: Exact Commuting 12D Standard Model Gauge Representation on `ℋ₁₆` & 27D Albert Carrier -/

/-- Factorized 16-state chiral Weyl generation index:
    `c ∈ Fin 4` (`0,1,2` quark colors, `3` lepton) × `w ∈ Fin 4` (`0,1` left doublet, `2` `u_R^c/ν_R^c`, `3` `d_R^c/e_R^c`). -/
abbrev Chiral16 := Fin 4 × Fin 4

/-- Explicit bijection `Fin 16 ≃ Chiral16` linking `CliffordThreeFamilies` (`Fin 16`) to `Fin 4 × Fin 4`. -/
def fin16EquivChiral16 : Fin 16 ≃ Chiral16 :=
  (finProdFinEquiv (m := 4) (n := 4)).symm

/-- Eight skew-Hermitian `su(3)_C` color blocks `(i/2) λ_a` acting on `c ∈ {0, 1, 2}` (zero on lepton `c = 3`),
    with `λ₈` normalized over `ℚ` as `diag(1, 1, -2)` so all 12 SM generators lie in `M₁₆(ℚ(i))`. -/
noncomputable def su3LeftBlock : Fin 8 → Matrix (Fin 4) (Fin 4) ℂ
  | ⟨0, _⟩ => (Complex.I / 2) • !![0, 1, 0, 0; 1, 0, 0, 0; 0, 0, 0, 0; 0, 0, 0, 0]
  | ⟨1, _⟩ => (1 / 2 : ℂ) • !![0, 1, 0, 0; -1, 0, 0, 0; 0, 0, 0, 0; 0, 0, 0, 0]
  | ⟨2, _⟩ => (Complex.I / 2) • !![1, 0, 0, 0; 0, -1, 0, 0; 0, 0, 0, 0; 0, 0, 0, 0]
  | ⟨3, _⟩ => (Complex.I / 2) • !![0, 0, 1, 0; 0, 0, 0, 0; 1, 0, 0, 0; 0, 0, 0, 0]
  | ⟨4, _⟩ => (1 / 2 : ℂ) • !![0, 0, 1, 0; 0, 0, 0, 0; -1, 0, 0, 0; 0, 0, 0, 0]
  | ⟨5, _⟩ => (Complex.I / 2) • !![0, 0, 0, 0; 0, 0, 1, 0; 0, 1, 0, 0; 0, 0, 0, 0]
  | ⟨6, _⟩ => (1 / 2 : ℂ) • !![0, 0, 0, 0; 0, 0, 1, 0; 0, -1, 0, 0; 0, 0, 0, 0]
  | ⟨7, _⟩ => (Complex.I / 2) • !![1, 0, 0, 0; 0, 1, 0, 0; 0, 0, -2, 0; 0, 0, 0, 0]

/-- Conjugate `3̄ ⊕ 1` color blocks `-(su3LeftBlock a)ᵀ` for conjugate right-handed Weyl fields. -/
noncomputable def su3RightBlock (a : Fin 8) : Matrix (Fin 4) (Fin 4) ℂ :=
  -(su3LeftBlock a)ᵀ

/-- Three skew-Hermitian `su(2)_L` weak-isospin blocks `(i/2) σ_k` acting on left doublets `w ∈ {0, 1}`
    (identically zero on right-handed singlets `w ∈ {2, 3}`). -/
noncomputable def su2WeakBlock : Fin 3 → Matrix (Fin 4) (Fin 4) ℂ
  | ⟨0, _⟩ => (Complex.I / 2) • !![0, 1, 0, 0; 1, 0, 0, 0; 0, 0, 0, 0; 0, 0, 0, 0]
  | ⟨1, _⟩ => (1 / 2 : ℂ) • !![0, 1, 0, 0; -1, 0, 0, 0; 0, 0, 0, 0; 0, 0, 0, 0]
  | ⟨2, _⟩ => (Complex.I / 2) • !![1, 0, 0, 0; 0, -1, 0, 0; 0, 0, 0, 0; 0, 0, 0, 0]

/-- Exact rational weak hypercharge `Y(c, w)` across all 16 states of one chiral generation. -/
def smStateHypercharge (c w : Fin 4) : ℚ :=
  if w = 0 ∨ w = 1 then
    if c = 3 then -1 / 2 else 1 / 6
  else if w = 2 then
    if c = 3 then 0 else -2 / 3
  else
    if c = 3 then 1 else 1 / 3

/-- Exact match between `smStateHypercharge` on the 6 chiral multiplets and `D0/Gauge/SMCharges.lean`:
    `Q_L` (`6` states, `1/6`), `u_R^c` (`3` states, `-2/3`), `d_R^c` (`3` states, `1/3`),
    `L_L` (`2` states, `-1/2`), `e_R^c` (`1` state, `1`), `ν_R^c` (`1` state, `0`). -/
theorem smStateHypercharge_matches_D0_generation :
    (∀ c : Fin 3, ∀ w : Fin 2,
      smStateHypercharge ⟨c.val, by omega⟩ ⟨w.val, by omega⟩ = D0.QL.hypercharge) ∧
    (∀ c : Fin 3, smStateHypercharge ⟨c.val, by omega⟩ 2 = D0.uRc.hypercharge) ∧
    (∀ c : Fin 3, smStateHypercharge ⟨c.val, by omega⟩ 3 = D0.dRc.hypercharge) ∧
    (∀ w : Fin 2, smStateHypercharge 3 ⟨w.val, by omega⟩ = D0.LL.hypercharge) ∧
    smStateHypercharge 3 3 = D0.eRc.hypercharge ∧
    smStateHypercharge 3 2 = D0.nuRc.hypercharge := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro c w; fin_cases c <;> fin_cases w <;> rfl
  · intro c; fin_cases c <;> rfl
  · intro c; fin_cases c <;> rfl
  · intro w; fin_cases w <;> rfl
  · rfl
  · rfl

/-- Chirality indicator: `true` on left-handed doublets `w ∈ {0, 1}`, `false` on `w ∈ {2, 3}`. -/
def isLeftChiral (w : Fin 4) : Bool :=
  w == 0 || w == 1

/-- Full `16 × 16` chirality-true `su(3)_C` color generators (`3` on `Q_L`, `3̄` on `u_R^c, d_R^c`, `0` on leptons). -/
noncomputable def su3ColorGen (a : Fin 8) : Matrix Chiral16 Chiral16 ℂ :=
  Matrix.of fun p q =>
    if p.2 = q.2 then
      if isLeftChiral p.2 then su3LeftBlock a p.1 q.1 else su3RightBlock a p.1 q.1
    else 0

/-- Full `16 × 16` `su(2)_L` weak-isospin generators (`I₄ ⊗ su2WeakBlock k`). -/
noncomputable def su2WeakGen (k : Fin 3) : Matrix Chiral16 Chiral16 ℂ :=
  Matrix.of fun p q =>
    if p.1 = q.1 then su2WeakBlock k p.2 q.2 else 0

/-- Full `16 × 16` `u(1)_Y` weak-hypercharge generator `i · diag(Y(c, w))`. -/
noncomputable def u1HyperchargeGen : Matrix Chiral16 Chiral16 ℂ :=
  Matrix.of fun p q =>
    if p = q then Complex.I * (smStateHypercharge p.1 p.2 : ℂ) else 0

/-- Unified 12-generator basis of `𝔰𝔲(3)_C ⊕ 𝔰𝔲(2)_L ⊕ 𝔲(1)_Y` on `ℋ₁₆`. -/
noncomputable def smGen (I : Fin 12) : Matrix Chiral16 Chiral16 ℂ :=
  if h8 : I.val < 8 then
    su3ColorGen ⟨I.val, h8⟩
  else if h11 : I.val < 11 then
    su2WeakGen ⟨I.val - 8, by omega⟩
  else
    u1HyperchargeGen

lemma su2WeakBlock_support (k : Fin 3) (w₁ w₂ : Fin 4)
    (h : su2WeakBlock k w₁ w₂ ≠ 0) :
    isLeftChiral w₁ = true ∧ isLeftChiral w₂ = true := by
  by_contra hnot
  apply h
  fin_cases k <;> fin_cases w₁ <;> fin_cases w₂ <;>
    first
    | (exfalso; apply hnot; decide)
    | simp [su2WeakBlock]

lemma su3Blocks_lepton_zero (a : Fin 8) (c : Fin 4) :
    su3LeftBlock a 3 c = 0 ∧ su3LeftBlock a c 3 = 0 ∧
    su3RightBlock a 3 c = 0 ∧ su3RightBlock a c 3 = 0 := by
  fin_cases a <;> fin_cases c <;>
    simp [su3LeftBlock, su3RightBlock, Matrix.transpose_apply]

lemma smStateHypercharge_color_const (c₁ c₂ w : Fin 4)
    (hc₁ : c₁ ≠ 3) (hc₂ : c₂ ≠ 3) :
    smStateHypercharge c₁ w = smStateHypercharge c₂ w := by
  unfold smStateHypercharge
  simp [hc₁, hc₂]

lemma smStateHypercharge_weak_const (c w₁ w₂ : Fin 4)
    (hw₁ : isLeftChiral w₁ = true) (hw₂ : isLeftChiral w₂ = true) :
    smStateHypercharge c w₁ = smStateHypercharge c w₂ := by
  fin_cases w₁ <;> fin_cases w₂ <;>
    first
    | contradiction
    | simp [smStateHypercharge]

/-- **Exact Commutativity `[su(3)_C, su(2)_L] = 0`** on `ℋ₁₆` (resolving the `CliffordThreeFamilies`
    non-commuting Witt overlap `[weakT3, colorBivector 1 2] = -8 B ≠ 0`). -/
theorem su3_commutes_with_su2 (a : Fin 8) (k : Fin 3) :
    su3ColorGen a * su2WeakGen k = su2WeakGen k * su3ColorGen a := by
  ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
  simp only [Matrix.mul_apply, su3ColorGen, su2WeakGen, Matrix.of_apply, Fintype.sum_prod_type]
  -- Collapse inner sums to the single non-vanishing term `(c₂, w₁)` on LHS and `(c₁, w₂)` on RHS
  have hlhs : (∑ x : Fin 4, ∑ y : Fin 4,
      (if w₁ = y then if isLeftChiral w₁ = true then su3LeftBlock a c₁ x else su3RightBlock a c₁ x else 0) *
      (if x = c₂ then su2WeakBlock k y w₂ else 0)) =
      (if isLeftChiral w₁ = true then su3LeftBlock a c₁ c₂ else su3RightBlock a c₁ c₂) *
        su2WeakBlock k w₁ w₂ := by
    rw [Finset.sum_eq_single c₂]
    · rw [Finset.sum_eq_single w₁]
      · simp
      · intro y _ hy; simp [Ne.symm hy]
      · intro h; exact absurd (Finset.mem_univ w₁) h
    · intro x _ hx
      refine Finset.sum_eq_zero fun y _ => ?_
      simp [hx]
    · intro h; exact absurd (Finset.mem_univ c₂) h
  have hrhs : (∑ x : Fin 4, ∑ y : Fin 4,
      (if c₁ = x then su2WeakBlock k w₁ y else 0) *
      (if y = w₂ then if isLeftChiral y = true then su3LeftBlock a x c₂ else su3RightBlock a x c₂ else 0)) =
      su2WeakBlock k w₁ w₂ *
        (if isLeftChiral w₂ = true then su3LeftBlock a c₁ c₂ else su3RightBlock a c₁ c₂) := by
    rw [Finset.sum_eq_single c₁]
    · rw [Finset.sum_eq_single w₂]
      · simp
      · intro y _ hy; simp [hy]
      · intro h; exact absurd (Finset.mem_univ w₂) h
    · intro x _ hx
      refine Finset.sum_eq_zero fun y _ => ?_
      simp [Ne.symm hx]
    · intro h; exact absurd (Finset.mem_univ c₁) h
  rw [hlhs, hrhs]
  by_cases hw : su2WeakBlock k w₁ w₂ = 0
  · simp [hw]
  · obtain ⟨hL1, hL2⟩ := su2WeakBlock_support k w₁ w₂ hw
    rw [if_pos hL1, if_pos hL2, mul_comm]

/-- **Exact Commutativity `[su(3)_C, u(1)_Y] = 0`** on `ℋ₁₆`. -/
theorem su3_commutes_with_u1 (a : Fin 8) :
    su3ColorGen a * u1HyperchargeGen = u1HyperchargeGen * su3ColorGen a := by
  ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
  simp only [Matrix.mul_apply, su3ColorGen, u1HyperchargeGen, Matrix.of_apply]
  rw [Finset.sum_eq_single (c₂, w₂)]
  · rw [Finset.sum_eq_single (c₁, w₁)]
    · simp only [ ↓reduceIte]
      by_cases hw : w₁ = w₂
      · subst hw
        simp only [↓reduceIte]
        by_cases hc₁ : c₁ = 3
        · subst hc₁
          rcases su3Blocks_lepton_zero a c₂ with ⟨h1, _, h3, _⟩
          by_cases hL : isLeftChiral w₁ = true <;> simp [hL, h1, h3]
        · by_cases hc₂ : c₂ = 3
          · subst hc₂
            rcases su3Blocks_lepton_zero a c₁ with ⟨_, h2, _, h4⟩
            by_cases hL : isLeftChiral w₁ = true <;> simp [hL, h2, h4]
          · rw [smStateHypercharge_color_const c₁ c₂ w₁ hc₁ hc₂]
            ring
      · simp [hw]
    · intro q _ hq
      have hne : ¬ ((c₁, w₁) = q) := fun h => hq h.symm
      simp [hne]
    · intro h; exact absurd (Finset.mem_univ (c₁, w₁)) h
  · intro q _ hq; simp [hq]
  · intro h; exact absurd (Finset.mem_univ (c₂, w₂)) h

/-- **Exact Commutativity `[su(2)_L, u(1)_Y] = 0`** on `ℋ₁₆`. -/
theorem su2_commutes_with_u1 (k : Fin 3) :
    su2WeakGen k * u1HyperchargeGen = u1HyperchargeGen * su2WeakGen k := by
  ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
  simp only [Matrix.mul_apply, su2WeakGen, u1HyperchargeGen, Matrix.of_apply]
  rw [Finset.sum_eq_single (c₂, w₂)]
  · rw [Finset.sum_eq_single (c₁, w₁)]
    · simp only [↓reduceIte]
      by_cases hc : c₁ = c₂
      · subst hc
        simp only [↓reduceIte]
        by_cases hw : su2WeakBlock k w₁ w₂ = 0
        · simp [hw]
        · obtain ⟨hL1, hL2⟩ := su2WeakBlock_support k w₁ w₂ hw
          rw [smStateHypercharge_weak_const c₁ w₁ w₂ hL1 hL2]
          ring
      · simp [hc]
    · intro q _ hq
      have hne : ¬ ((c₁, w₁) = q) := fun h => hq h.symm
      simp [hne]
    · intro h; exact absurd (Finset.mem_univ (c₁, w₁)) h
  · intro q _ hq; simp [hq]
  · intro h; exact absurd (Finset.mem_univ (c₂, w₂)) h

/-- Non-abelian Lie bracket witness `[W₀, W₁] = -W₂` inside `su(2)_L` and `[C₀, C₁] = -C₂` inside `su(3)_C`,
    confirming genuine non-abelian subalgebras rather than abelian surrogates. -/
theorem nonabelian_su2_and_su3_brackets :
    su2WeakGen 0 * su2WeakGen 1 - su2WeakGen 1 * su2WeakGen 0 = -su2WeakGen 2 ∧
    su3ColorGen 0 * su3ColorGen 1 - su3ColorGen 1 * su3ColorGen 0 = -su3ColorGen 2 := by
  have hw_mul : su2WeakBlock 0 * su2WeakBlock 1 - su2WeakBlock 1 * su2WeakBlock 0 =
      -su2WeakBlock 2 := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [su2WeakBlock] <;>
      ring_nf
  have hcL_mul : su3LeftBlock 0 * su3LeftBlock 1 - su3LeftBlock 1 * su3LeftBlock 0 =
      -su3LeftBlock 2 := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [su3LeftBlock] <;>
      ring_nf
  have hcR_mul : su3RightBlock 0 * su3RightBlock 1 - su3RightBlock 1 * su3RightBlock 0 =
      -su3RightBlock 2 := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [su3RightBlock, su3LeftBlock, Matrix.mul_apply, Matrix.transpose_apply,
        Fin.sum_univ_four] <;>
      ring_nf
  constructor
  · ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
    simp only [Matrix.sub_apply, Matrix.neg_apply, Matrix.mul_apply, su2WeakGen, Matrix.of_apply,
      Fintype.sum_prod_type]
    have hprod : ∀ i j : Fin 3,
        (∑ x : Fin 4, ∑ y : Fin 4,
          (if c₁ = x then su2WeakBlock i w₁ y else 0) *
          (if x = c₂ then su2WeakBlock j y w₂ else 0)) =
        if c₁ = c₂ then (su2WeakBlock i * su2WeakBlock j) w₁ w₂ else 0 := by
      intro i j
      by_cases hc : c₁ = c₂
      · subst hc
        simp only [↓reduceIte]
        rw [Finset.sum_eq_single c₁]
        · simp only [↓reduceIte, Matrix.mul_apply]
        · intro x _ hx; simp [Ne.symm hx]
        · intro h; exact absurd (Finset.mem_univ c₁) h
      · simp only [if_neg hc]
        refine Finset.sum_eq_zero fun x _ => Finset.sum_eq_zero fun y _ => ?_
        by_cases hcx : c₁ = x
        · subst hcx; simp [hc]
        · simp [hcx]
    rw [hprod 0 1, hprod 1 0]
    by_cases hc : c₁ = c₂
    · simp only [hc, ↓reduceIte]
      have he := congrFun (congrFun hw_mul w₁) w₂
      simpa [Matrix.sub_apply, Matrix.neg_apply] using he
    · simp [hc]
  · ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
    simp only [Matrix.sub_apply, Matrix.neg_apply, Matrix.mul_apply, su3ColorGen, Matrix.of_apply,
      Fintype.sum_prod_type]
    have hprod : ∀ i j : Fin 8,
        (∑ x : Fin 4, ∑ y : Fin 4,
          (if w₁ = y then if isLeftChiral w₁ = true then su3LeftBlock i c₁ x else su3RightBlock i c₁ x else 0) *
          (if y = w₂ then if isLeftChiral y = true then su3LeftBlock j x c₂ else su3RightBlock j x c₂ else 0)) =
        if w₁ = w₂ then
          if isLeftChiral w₁ = true then (su3LeftBlock i * su3LeftBlock j) c₁ c₂
          else (su3RightBlock i * su3RightBlock j) c₁ c₂
        else 0 := by
      intro i j
      by_cases hw : w₁ = w₂
      · subst hw
        rw [Finset.sum_comm, Finset.sum_eq_single w₁]
        · by_cases hL : isLeftChiral w₁ = true <;> simp [hL, Matrix.mul_apply]
        · intro y _ hy; refine Finset.sum_eq_zero fun x _ => ?_; simp [Ne.symm hy]
        · intro h; exact absurd (Finset.mem_univ w₁) h
      · rw [Finset.sum_comm]
        simp only [if_neg hw]
        refine Finset.sum_eq_zero fun y _ => Finset.sum_eq_zero fun x _ => ?_
        by_cases hwy : w₁ = y
        · subst hwy; simp [hw]
        · simp [hwy]
    rw [hprod 0 1, hprod 1 0]
    by_cases hw : w₁ = w₂
    · simp only [hw, ↓reduceIte]
      by_cases hL : isLeftChiral w₂ = true
      · simp only [hL, ↓reduceIte]
        have he := congrFun (congrFun hcL_mul c₁) c₂
        simpa [Matrix.sub_apply, Matrix.neg_apply] using he
      · simp only [hL, Bool.false_eq_true, ↓reduceIte]
        have he := congrFun (congrFun hcR_mul c₁) c₂
        simpa [Matrix.sub_apply, Matrix.neg_apply] using he
    · simp [hw]

/-- Every generator in `smGen` is skew-Hermitian (`T_Iᴴ = -T_I`) and traceless (`Tr(T_I) = 0`,
    including gravitational hypercharge anomaly cancellation `Tr(Y) = 0`). -/
theorem smGen_skewHermitian_and_traceless (I : Fin 12) :
    (smGen I)ᴴ = -smGen I ∧ (smGen I).trace = 0 := by
  have hL_skew : ∀ a : Fin 8, (su3LeftBlock a)ᴴ = -su3LeftBlock a := by
    intro a; ext i j
    fin_cases a <;> fin_cases i <;> fin_cases j <;>
      simp [su3LeftBlock, Matrix.conjTranspose_apply] <;> ring
  have hR_skew : ∀ a : Fin 8, (su3RightBlock a)ᴴ = -su3RightBlock a := by
    intro a
    unfold su3RightBlock
    ext i j
    have hL := congrFun (congrFun (hL_skew a) j) i
    simp only [Matrix.conjTranspose_apply, Matrix.neg_apply, Matrix.transpose_apply] at hL ⊢
    rw [star_neg, hL]
  have hW_skew : ∀ k : Fin 3, (su2WeakBlock k)ᴴ = -su2WeakBlock k := by
    intro k; ext i j
    fin_cases k <;> fin_cases i <;> fin_cases j <;>
      simp [su2WeakBlock, Matrix.conjTranspose_apply] <;> ring
  have hL_tr : ∀ a : Fin 8, (su3LeftBlock a).trace = 0 := by
    intro a; fin_cases a <;> simp [su3LeftBlock, Matrix.trace, Matrix.diag, Fin.sum_univ_four]
  have hR_tr : ∀ a : Fin 8, (su3RightBlock a).trace = 0 := by
    intro a; unfold su3RightBlock; rw [Matrix.trace_neg, Matrix.trace_transpose, hL_tr, neg_zero]
  have hW_tr : ∀ k : Fin 3, (su2WeakBlock k).trace = 0 := by
    intro k; fin_cases k <;> simp [su2WeakBlock, Matrix.trace, Matrix.diag, Fin.sum_univ_four]
  fin_cases I
  all_goals
    dsimp [smGen]
  -- First 8 cases: su(3)_C
  · constructor
    · ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
      by_cases hw : w₂ = w₁
      · subst hw
        by_cases hL : isLeftChiral w₂ = true
        · have he := congrFun (congrFun (hL_skew 0) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
        · have he := congrFun (congrFun (hR_skew 0) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
      · have hne : w₁ ≠ w₂ := fun h => hw h.symm
        simp [su3ColorGen, Matrix.conjTranspose_apply, hw, hne]
    · simp only [Matrix.trace, Matrix.diag, su3ColorGen, Matrix.of_apply, ↓reduceIte,
        Fintype.sum_prod_type]
      rw [Finset.sum_comm]
      refine Finset.sum_eq_zero fun w _ => ?_
      by_cases hL : isLeftChiral w = true
      · simpa [hL, Matrix.trace, Matrix.diag] using hL_tr 0
      · simpa [hL, Matrix.trace, Matrix.diag] using hR_tr 0
  · constructor
    · ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
      by_cases hw : w₂ = w₁
      · subst hw
        by_cases hL : isLeftChiral w₂ = true
        · have he := congrFun (congrFun (hL_skew 1) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
        · have he := congrFun (congrFun (hR_skew 1) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
      · have hne : w₁ ≠ w₂ := fun h => hw h.symm
        simp [su3ColorGen, Matrix.conjTranspose_apply, hw, hne]
    · simp only [Matrix.trace, Matrix.diag, su3ColorGen, Matrix.of_apply, ↓reduceIte,
        Fintype.sum_prod_type]
      rw [Finset.sum_comm]
      refine Finset.sum_eq_zero fun w _ => ?_
      by_cases hL : isLeftChiral w = true
      · simpa [hL, Matrix.trace, Matrix.diag] using hL_tr 1
      · simpa [hL, Matrix.trace, Matrix.diag] using hR_tr 1
  · constructor
    · ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
      by_cases hw : w₂ = w₁
      · subst hw
        by_cases hL : isLeftChiral w₂ = true
        · have he := congrFun (congrFun (hL_skew 2) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
        · have he := congrFun (congrFun (hR_skew 2) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
      · have hne : w₁ ≠ w₂ := fun h => hw h.symm
        simp [su3ColorGen, Matrix.conjTranspose_apply, hw, hne]
    · simp only [Matrix.trace, Matrix.diag, su3ColorGen, Matrix.of_apply, ↓reduceIte,
        Fintype.sum_prod_type]
      rw [Finset.sum_comm]
      refine Finset.sum_eq_zero fun w _ => ?_
      by_cases hL : isLeftChiral w = true
      · simpa [hL, Matrix.trace, Matrix.diag] using hL_tr 2
      · simpa [hL, Matrix.trace, Matrix.diag] using hR_tr 2
  · constructor
    · ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
      by_cases hw : w₂ = w₁
      · subst hw
        by_cases hL : isLeftChiral w₂ = true
        · have he := congrFun (congrFun (hL_skew 3) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
        · have he := congrFun (congrFun (hR_skew 3) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
      · have hne : w₁ ≠ w₂ := fun h => hw h.symm
        simp [su3ColorGen, Matrix.conjTranspose_apply, hw, hne]
    · simp only [Matrix.trace, Matrix.diag, su3ColorGen, Matrix.of_apply, ↓reduceIte,
        Fintype.sum_prod_type]
      rw [Finset.sum_comm]
      refine Finset.sum_eq_zero fun w _ => ?_
      by_cases hL : isLeftChiral w = true
      · simpa [hL, Matrix.trace, Matrix.diag] using hL_tr 3
      · simpa [hL, Matrix.trace, Matrix.diag] using hR_tr 3
  · constructor
    · ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
      by_cases hw : w₂ = w₁
      · subst hw
        by_cases hL : isLeftChiral w₂ = true
        · have he := congrFun (congrFun (hL_skew 4) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
        · have he := congrFun (congrFun (hR_skew 4) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
      · have hne : w₁ ≠ w₂ := fun h => hw h.symm
        simp [su3ColorGen, Matrix.conjTranspose_apply, hw, hne]
    · simp only [Matrix.trace, Matrix.diag, su3ColorGen, Matrix.of_apply, ↓reduceIte,
        Fintype.sum_prod_type]
      rw [Finset.sum_comm]
      refine Finset.sum_eq_zero fun w _ => ?_
      by_cases hL : isLeftChiral w = true
      · simpa [hL, Matrix.trace, Matrix.diag] using hL_tr 4
      · simpa [hL, Matrix.trace, Matrix.diag] using hR_tr 4
  · constructor
    · ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
      by_cases hw : w₂ = w₁
      · subst hw
        by_cases hL : isLeftChiral w₂ = true
        · have he := congrFun (congrFun (hL_skew 5) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
        · have he := congrFun (congrFun (hR_skew 5) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
      · have hne : w₁ ≠ w₂ := fun h => hw h.symm
        simp [su3ColorGen, Matrix.conjTranspose_apply, hw, hne]
    · simp only [Matrix.trace, Matrix.diag, su3ColorGen, Matrix.of_apply, ↓reduceIte,
        Fintype.sum_prod_type]
      rw [Finset.sum_comm]
      refine Finset.sum_eq_zero fun w _ => ?_
      by_cases hL : isLeftChiral w = true
      · simpa [hL, Matrix.trace, Matrix.diag] using hL_tr 5
      · simpa [hL, Matrix.trace, Matrix.diag] using hR_tr 5
  · constructor
    · ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
      by_cases hw : w₂ = w₁
      · subst hw
        by_cases hL : isLeftChiral w₂ = true
        · have he := congrFun (congrFun (hL_skew 6) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
        · have he := congrFun (congrFun (hR_skew 6) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
      · have hne : w₁ ≠ w₂ := fun h => hw h.symm
        simp [su3ColorGen, Matrix.conjTranspose_apply, hw, hne]
    · simp only [Matrix.trace, Matrix.diag, su3ColorGen, Matrix.of_apply, ↓reduceIte,
        Fintype.sum_prod_type]
      rw [Finset.sum_comm]
      refine Finset.sum_eq_zero fun w _ => ?_
      by_cases hL : isLeftChiral w = true
      · simpa [hL, Matrix.trace, Matrix.diag] using hL_tr 6
      · simpa [hL, Matrix.trace, Matrix.diag] using hR_tr 6
  · constructor
    · ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
      by_cases hw : w₂ = w₁
      · subst hw
        by_cases hL : isLeftChiral w₂ = true
        · have he := congrFun (congrFun (hL_skew 7) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
        · have he := congrFun (congrFun (hR_skew 7) c₁) c₂
          simpa [su3ColorGen, Matrix.conjTranspose_apply, hL] using he
      · have hne : w₁ ≠ w₂ := fun h => hw h.symm
        simp [su3ColorGen, Matrix.conjTranspose_apply, hw, hne]
    · simp only [Matrix.trace, Matrix.diag, su3ColorGen, Matrix.of_apply, ↓reduceIte,
        Fintype.sum_prod_type]
      rw [Finset.sum_comm]
      refine Finset.sum_eq_zero fun w _ => ?_
      by_cases hL : isLeftChiral w = true
      · simpa [hL, Matrix.trace, Matrix.diag] using hL_tr 7
      · simpa [hL, Matrix.trace, Matrix.diag] using hR_tr 7
  -- Next 3 cases: su(2)_L
  · constructor
    · ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
      by_cases hc : c₂ = c₁
      · subst hc
        have he := congrFun (congrFun (hW_skew 0) w₁) w₂
        simpa [su2WeakGen, Matrix.conjTranspose_apply] using he
      · have hne : c₁ ≠ c₂ := fun h => hc h.symm
        simp [su2WeakGen, Matrix.conjTranspose_apply, hc, hne]
    · simp only [Matrix.trace, Matrix.diag, su2WeakGen, Matrix.of_apply, ↓reduceIte,
        Fintype.sum_prod_type]
      refine Finset.sum_eq_zero fun c _ => ?_
      simpa [Matrix.trace, Matrix.diag] using hW_tr 0
  · constructor
    · ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
      by_cases hc : c₂ = c₁
      · subst hc
        have he := congrFun (congrFun (hW_skew 1) w₁) w₂
        simpa [su2WeakGen, Matrix.conjTranspose_apply] using he
      · have hne : c₁ ≠ c₂ := fun h => hc h.symm
        simp [su2WeakGen, Matrix.conjTranspose_apply, hc, hne]
    · simp only [Matrix.trace, Matrix.diag, su2WeakGen, Matrix.of_apply, ↓reduceIte,
        Fintype.sum_prod_type]
      refine Finset.sum_eq_zero fun c _ => ?_
      simpa [Matrix.trace, Matrix.diag] using hW_tr 1
  · constructor
    · ext ⟨c₁, w₁⟩ ⟨c₂, w₂⟩
      by_cases hc : c₂ = c₁
      · subst hc
        have he := congrFun (congrFun (hW_skew 2) w₁) w₂
        simpa [su2WeakGen, Matrix.conjTranspose_apply] using he
      · have hne : c₁ ≠ c₂ := fun h => hc h.symm
        simp [su2WeakGen, Matrix.conjTranspose_apply, hc, hne]
    · simp only [Matrix.trace, Matrix.diag, su2WeakGen, Matrix.of_apply, ↓reduceIte,
        Fintype.sum_prod_type]
      refine Finset.sum_eq_zero fun c _ => ?_
      simpa [Matrix.trace, Matrix.diag] using hW_tr 2
  -- Last case: u(1)_Y
  · constructor
    · ext p q
      by_cases hpq : q = p
      · subst hpq
        simp [u1HyperchargeGen, Matrix.conjTranspose_apply]
      · have hne : p ≠ q := fun h => hpq h.symm
        simp [u1HyperchargeGen, Matrix.conjTranspose_apply, hpq, hne]
    · simp only [Matrix.trace, Matrix.diag, u1HyperchargeGen, Matrix.of_apply, ↓reduceIte,
        Fintype.sum_prod_type]
      have hq : (∑ c : Fin 4, ∑ w : Fin 4, smStateHypercharge c w) = 0 := by
        simp [Fin.sum_univ_four, smStateHypercharge]; norm_num
      have hc : (∑ c : Fin 4, ∑ w : Fin 4, Complex.I * (smStateHypercharge c w : ℂ)) =
          Complex.I * ((∑ c : Fin 4, ∑ w : Fin 4, smStateHypercharge c w : ℚ) : ℂ) := by
        simp_rw [← Finset.mul_sum]; push_cast; rfl
      rw [hc, hq]
      simp

/-! ### Exact Orthogonal Gram / Killing Form and `CompactLieKillingNegative` -/

/-- Exact positive diagonal Gram weights `-Tr(T_I²)` of the 12 Standard Model generators on `ℋ₁₆`:
    `[2, 2, 2, 2, 2, 2, 2, 6, 2, 2, 2, 10/3]`. -/
noncomputable def smGramWeight : Fin 12 → ℝ :=
  ![2, 2, 2, 2, 2, 2, 2, 6, 2, 2, 2, 10 / 3]

lemma smGramWeight_pos (I : Fin 12) : 0 < smGramWeight I := by
  fin_cases I <;> norm_num [smGramWeight]

private lemma trace_su3ColorGen_mul (a b : Fin 8) :
    (su3ColorGen a * su3ColorGen b).trace =
      if a = b then -(if a = 7 then (6 : ℂ) else 2) else 0 := by
  have hL : ∀ x y : Fin 8,
      (su3LeftBlock x * su3LeftBlock y).trace =
        if x = y then -(if x = 7 then (3 : ℂ) / 2 else 1 / 2) else 0 := by
    intro x y
    fin_cases x <;> fin_cases y <;>
      simp [su3LeftBlock, Matrix.trace, Matrix.diag, Matrix.mul_apply, Fin.sum_univ_four] <;>
      ring_nf <;> simp [Complex.I_sq] <;> ring
  have hR : ∀ x y : Fin 8,
      (su3RightBlock x * su3RightBlock y).trace =
        (su3LeftBlock y * su3LeftBlock x).trace := by
    intro x y
    unfold su3RightBlock
    rw [neg_mul_neg, ← Matrix.transpose_mul, Matrix.trace_transpose]
  have hexp : (su3ColorGen a * su3ColorGen b).trace =
      2 * (su3LeftBlock a * su3LeftBlock b).trace +
      2 * (su3RightBlock a * su3RightBlock b).trace := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, su3ColorGen, Matrix.of_apply,
      Fintype.sum_prod_type]
    have hrow : ∀ c w : Fin 4,
        (∑ x : Fin 4, ∑ y : Fin 4,
          (if w = y then if isLeftChiral w = true then su3LeftBlock a c x else su3RightBlock a c x else 0) *
          (if y = w then if isLeftChiral y = true then su3LeftBlock b x c else su3RightBlock b x c else 0)) =
        if isLeftChiral w = true then (su3LeftBlock a * su3LeftBlock b) c c
        else (su3RightBlock a * su3RightBlock b) c c := by
      intro c w
      rw [Finset.sum_comm, Finset.sum_eq_single w]
      · by_cases hLw : isLeftChiral w = true <;> simp [hLw, Matrix.mul_apply]
      · intro y _ hy; refine Finset.sum_eq_zero fun x _ => ?_; simp [Ne.symm hy]
      · intro h; exact absurd (Finset.mem_univ w) h
    simp_rw [hrow]
    rw [Finset.sum_comm]
    simp only [Fin.sum_univ_four, isLeftChiral]
    simp (config := { decide := true }) only [↓reduceIte]
    simp only [Matrix.mul_apply, Fin.sum_univ_four]
    ring
  rw [hexp, hR, hL a b, hL b a]
  by_cases hab : a = b
  · subst hab
    by_cases h7 : a = 7 <;> simp [h7] <;> ring
  · have hba : b ≠ a := fun h => hab h.symm
    simp [hab, hba]

private lemma trace_su2WeakGen_mul (j k : Fin 3) :
    (su2WeakGen j * su2WeakGen k).trace = if j = k then (-2 : ℂ) else 0 := by
  have hW : ∀ x y : Fin 3,
      (su2WeakBlock x * su2WeakBlock y).trace = if x = y then (-1 / 2 : ℂ) else 0 := by
    intro x y
    fin_cases x <;> fin_cases y <;>
      simp [su2WeakBlock, Matrix.trace, Matrix.diag, Matrix.mul_apply, Fin.sum_univ_four] <;>
      ring_nf <;> simp [Complex.I_sq] <;> ring
  have hexp : (su2WeakGen j * su2WeakGen k).trace =
      4 * (su2WeakBlock j * su2WeakBlock k).trace := by
    simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, su2WeakGen, Matrix.of_apply,
      Fintype.sum_prod_type]
    have hrow : ∀ c w : Fin 4,
        (∑ x : Fin 4, ∑ y : Fin 4,
          (if c = x then su2WeakBlock j w y else 0) *
          (if x = c then su2WeakBlock k y w else 0)) =
        (su2WeakBlock j * su2WeakBlock k) w w := by
      intro c w
      rw [Finset.sum_eq_single c]
      · simp [Matrix.mul_apply]
      · intro x _ hx; refine Finset.sum_eq_zero fun y _ => ?_; simp [Ne.symm hx]
      · intro h; exact absurd (Finset.mem_univ c) h
    simp_rw [hrow]
    simp only [Matrix.mul_apply, Fin.sum_univ_four]
    ring
  rw [hexp, hW j k]
  by_cases hjk : j = k
  · simp [hjk]; ring
  · simp [hjk]

private lemma trace_su3_su2_zero (a : Fin 8) (k : Fin 3) :
    (su3ColorGen a * su2WeakGen k).trace = 0 := by
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, su3ColorGen, su2WeakGen, Matrix.of_apply,
    Fintype.sum_prod_type]
  have hrow : ∀ c w : Fin 4,
      (∑ x : Fin 4, ∑ y : Fin 4,
        (if w = y then if isLeftChiral w = true then su3LeftBlock a c x else su3RightBlock a c x else 0) *
        (if x = c then su2WeakBlock k y w else 0)) =
      (if isLeftChiral w = true then su3LeftBlock a c c else su3RightBlock a c c) *
        su2WeakBlock k w w := by
    intro c w
    rw [Finset.sum_eq_single c]
    · rw [Finset.sum_eq_single w]
      · simp
      · intro y _ hy; simp [Ne.symm hy]
      · intro h; exact absurd (Finset.mem_univ w) h
    · intro x _ hx; refine Finset.sum_eq_zero fun y _ => ?_; simp [hx]
    · intro h; exact absurd (Finset.mem_univ c) h
  simp_rw [hrow]
  rw [Finset.sum_comm]
  refine Finset.sum_eq_zero fun w _ => ?_
  rw [← Finset.sum_mul]
  have hL_tr : (∑ c : Fin 4, su3LeftBlock a c c) = 0 := by
    fin_cases a <;> simp [su3LeftBlock, Fin.sum_univ_four]
  have hR_tr : (∑ c : Fin 4, su3RightBlock a c c) = 0 := by
    fin_cases a <;> simp [su3RightBlock, su3LeftBlock, Matrix.transpose_apply, Fin.sum_univ_four]
  by_cases hLw : isLeftChiral w = true <;> simp [hLw, hL_tr, hR_tr]

private lemma trace_su3_u1_zero (a : Fin 8) :
    (su3ColorGen a * u1HyperchargeGen).trace = 0 := by
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, su3ColorGen, u1HyperchargeGen,
    Matrix.of_apply]
  have hrow : ∀ p : Chiral16,
      (∑ q : Chiral16,
        (if p.2 = q.2 then
          if isLeftChiral p.2 = true then su3LeftBlock a p.1 q.1 else su3RightBlock a p.1 q.1
        else 0) *
        (if q = p then Complex.I * (smStateHypercharge q.1 q.2 : ℂ) else 0)) =
      (if isLeftChiral p.2 = true then su3LeftBlock a p.1 p.1 else su3RightBlock a p.1 p.1) *
        (Complex.I * (smStateHypercharge p.1 p.2 : ℂ)) := by
    intro p
    rw [Finset.sum_eq_single p]
    · simp
    · intro q _ hq; simp [hq]
    · intro h; exact absurd (Finset.mem_univ p) h
  simp_rw [hrow, Fintype.sum_prod_type]
  rw [Finset.sum_comm]
  refine Finset.sum_eq_zero fun w _ => ?_
  fin_cases a <;> fin_cases w <;>
    simp [isLeftChiral, su3LeftBlock, su3RightBlock, Matrix.transpose_apply,
      smStateHypercharge, Fin.sum_univ_four] <;>
    ring

private lemma trace_su2_u1_zero (k : Fin 3) :
    (su2WeakGen k * u1HyperchargeGen).trace = 0 := by
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, su2WeakGen, u1HyperchargeGen,
    Matrix.of_apply]
  have hrow : ∀ p : Chiral16,
      (∑ q : Chiral16,
        (if p.1 = q.1 then su2WeakBlock k p.2 q.2 else 0) *
        (if q = p then Complex.I * (smStateHypercharge q.1 q.2 : ℂ) else 0)) =
      su2WeakBlock k p.2 p.2 * (Complex.I * (smStateHypercharge p.1 p.2 : ℂ)) := by
    intro p
    rw [Finset.sum_eq_single p]
    · simp
    · intro q _ hq; simp [hq]
    · intro h; exact absurd (Finset.mem_univ p) h
  simp_rw [hrow, Fintype.sum_prod_type]
  refine Finset.sum_eq_zero fun c _ => ?_
  fin_cases k <;> fin_cases c <;>
    simp [su2WeakBlock, smStateHypercharge, Fin.sum_univ_four]

private lemma trace_u1_mul :
    (u1HyperchargeGen * u1HyperchargeGen).trace = (-10 / 3 : ℂ) := by
  simp only [Matrix.trace, Matrix.diag, Matrix.mul_apply, u1HyperchargeGen, Matrix.of_apply]
  have hrow : ∀ p : Chiral16,
      (∑ q : Chiral16,
        (if p = q then Complex.I * (smStateHypercharge p.1 p.2 : ℂ) else 0) *
        (if q = p then Complex.I * (smStateHypercharge q.1 q.2 : ℂ) else 0)) =
      -(smStateHypercharge p.1 p.2 : ℂ) ^ 2 := by
    intro p
    rw [Finset.sum_eq_single p]
    · simp only [↓reduceIte]
      ring_nf
      simp [Complex.I_sq]
    · intro q _ hq; simp [hq]
    · intro h; exact absurd (Finset.mem_univ p) h
  simp_rw [hrow, Fintype.sum_prod_type]
  have hq : (∑ c : Fin 4, ∑ w : Fin 4, -(smStateHypercharge c w) ^ 2) = (-10 / 3 : ℚ) := by
    simp [Fin.sum_univ_four, smStateHypercharge]
    norm_num
  have hc : (∑ c : Fin 4, ∑ w : Fin 4, -(smStateHypercharge c w : ℂ) ^ 2) =
      ((∑ c : Fin 4, ∑ w : Fin 4, -(smStateHypercharge c w) ^ 2 : ℚ) : ℂ) := by
    push_cast; rfl
  rw [hc, hq]
  push_cast
  norm_num

/-- **Exact Orthogonal Gram Identity (`Tr(T_I T_J) = -κ_I δ_{IJ}`)**:
    All 12 Standard Model generators on `ℋ₁₆` are mutually trace-orthogonal with strictly
    negative diagonal self-traces `-(smGramWeight I)`. -/
theorem trace_smGen_mul (I J : Fin 12) :
    (smGen I * smGen J).trace = if I = J then -(smGramWeight I : ℂ) else 0 := by
  by_cases hI8 : I.val < 8
  · by_cases hJ8 : J.val < 8
    · simp only [smGen, dif_pos hI8, dif_pos hJ8, trace_su3ColorGen_mul]
      by_cases hIJ : I = J
      · subst hIJ
        fin_cases I <;>
          (dsimp at hI8 ⊢;
           first
           | (exfalso; omega)
           | (simp [smGramWeight]; try norm_num))
      · have hne : (⟨I.val, hI8⟩ : Fin 8) ≠ ⟨J.val, hJ8⟩ := by
          intro h; apply hIJ; ext; exact congrArg (Fin.val (n := 8)) h
        simp [hIJ, hne]
    · by_cases hJ11 : J.val < 11
      · have hIJ : I ≠ J := by intro h; subst h; exact hJ8 hI8
        simp [smGen, hI8, hJ8, hJ11, hIJ, trace_su3_su2_zero]
      · have hIJ : I ≠ J := by intro h; subst h; exact hJ8 hI8
        simp [smGen, hI8, hJ8, hJ11, hIJ, trace_su3_u1_zero]
  · by_cases hI11 : I.val < 11
    · by_cases hJ8 : J.val < 8
      · have hIJ : I ≠ J := by intro h; subst h; exact hI8 hJ8
        simp only [smGen, dif_neg hI8, dif_pos hI11, dif_pos hJ8, if_neg hIJ]
        rw [Matrix.trace_mul_comm, trace_su3_su2_zero]
      · by_cases hJ11 : J.val < 11
        · simp only [smGen, dif_neg hI8, dif_pos hI11, dif_neg hJ8, dif_pos hJ11, trace_su2WeakGen_mul]
          by_cases hIJ : I = J
          · subst hIJ
            fin_cases I <;>
              (dsimp at hI8 hI11 ⊢;
               first
               | (exfalso; omega)
               | (simp [smGramWeight]))
          · have hne : (⟨I.val - 8, by omega⟩ : Fin 3) ≠ ⟨J.val - 8, by omega⟩ := by
              intro h
              have hv : I.val - 8 = J.val - 8 := congrArg Fin.val h
              apply hIJ; ext; omega
            simp [hIJ, hne]
        · have hIJ : I ≠ J := by intro h; subst h; exact hJ11 hI11
          simp [smGen, hI8, hI11, hJ8, hJ11, hIJ, trace_su2_u1_zero]
    · have hIeq : I = 11 := by ext; omega
      subst hIeq
      by_cases hJ8 : J.val < 8
      · have hIJ : (11 : Fin 12) ≠ J := by intro h; rw [← h] at hJ8; omega
        simp only [smGen, dif_neg hI8, dif_neg hI11, dif_pos hJ8, if_neg hIJ]
        rw [Matrix.trace_mul_comm, trace_su3_u1_zero]
      · by_cases hJ11 : J.val < 11
        · have hIJ : (11 : Fin 12) ≠ J := by intro h; rw [← h] at hJ11; omega
          simp only [smGen, dif_neg hI8, dif_neg hI11, dif_neg hJ8, dif_pos hJ11, if_neg hIJ]
          rw [Matrix.trace_mul_comm, trace_su2_u1_zero]
        · have hJeq : J = 11 := by ext; omega
          subst hJeq
          simp only [smGen, dif_neg hI8, dif_neg hI11, ↓reduceIte, trace_u1_mul, smGramWeight]
          push_cast
          norm_num

/-- Parameter space `ℝ¹²` of the real Standard Model Lie algebra `𝔰𝔲(3)_C ⊕ 𝔰𝔲(2)_L ⊕ 𝔲(1)_Y`. -/
abbrev SMAlgebra := Fin 12 → ℝ

/-- Matrix realization `X(α) = ∑_{I=0}^{11} α_I T_I ∈ M₁₆(ℂ)` of an element `α ∈ ℝ¹²`. -/
noncomputable def smLieElem (α : SMAlgebra) : Matrix Chiral16 Chiral16 ℂ :=
  ∑ I : Fin 12, (α I : ℂ) • smGen I

/-- Real Killing/trace bilinear form `B(α, β) = Re Tr(X(α) X(β))` on `𝔰𝔲(3)_C ⊕ 𝔰𝔲(2)_L ⊕ 𝔲(1)_Y`. -/
noncomputable def smKillingForm (α β : SMAlgebra) : ℝ :=
  ((smLieElem α * smLieElem β).trace).re

/-- Exact diagonal quadratic evaluation `B(α, α) = -∑_{I=0}^{11} κ_I α_I²`. -/
theorem smKillingForm_eval (α : SMAlgebra) :
    smKillingForm α α = -∑ I : Fin 12, smGramWeight I * (α I) ^ 2 := by
  unfold smKillingForm smLieElem
  have hmul : (∑ I : Fin 12, (α I : ℂ) • smGen I) * (∑ J : Fin 12, (α J : ℂ) • smGen J) =
      ∑ I : Fin 12, ∑ J : Fin 12, ((α I : ℂ) * (α J : ℂ)) • (smGen I * smGen J) := by
    rw [Matrix.sum_mul]
    refine Finset.sum_congr rfl fun I _ => ?_
    rw [Matrix.mul_sum]
    refine Finset.sum_congr rfl fun J _ => ?_
    rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul]
  have htr_sum : ∀ (f : Fin 12 → Matrix Chiral16 Chiral16 ℂ),
      (∑ k : Fin 12, f k).trace = ∑ k : Fin 12, (f k).trace := by
    intro f
    simp only [Matrix.trace, Matrix.diag, Matrix.sum_apply]
    rw [Finset.sum_comm]
  rw [hmul, htr_sum]
  have hinner : ∀ I : Fin 12,
      (∑ J : Fin 12, ((α I : ℂ) * (α J : ℂ)) • (smGen I * smGen J)).trace =
      -((smGramWeight I * (α I) ^ 2 : ℝ) : ℂ) := by
    intro I
    rw [htr_sum, Finset.sum_eq_single I]
    · rw [Matrix.trace_smul, trace_smGen_mul, if_pos rfl, smul_eq_mul]
      push_cast
      ring
    · intro J _ hJI
      rw [Matrix.trace_smul, trace_smGen_mul, if_neg (Ne.symm hJI), smul_zero]
    · intro h; exact absurd (Finset.mem_univ I) h
  simp_rw [hinner]
  rw [Finset.sum_neg_distrib, ← Complex.ofReal_sum, Complex.neg_re, Complex.ofReal_re]

/-- **Concrete Discharge of `D0.Bridge.CompactLieKillingNegative`** on the 12D Standard Model Lie algebra! -/
theorem smKillingForm_compactLieNegative :
    D0.Bridge.CompactLieKillingNegative smKillingForm := by
  intro α
  rw [smKillingForm_eval]
  have hnonneg : 0 ≤ ∑ I : Fin 12, smGramWeight I * (α I) ^ 2 := by
    refine Finset.sum_nonneg fun I _ => ?_
    exact mul_nonneg (smGramWeight_pos I).le (sq_nonneg _)
  linarith

/-- Strict negative-definiteness: `smKillingForm α α = 0 ↔ α = 0`. -/
theorem smKillingForm_eq_zero_iff (α : SMAlgebra) :
    smKillingForm α α = 0 ↔ α = 0 := by
  rw [smKillingForm_eval]
  constructor
  · intro h
    have hsum : ∑ I : Fin 12, smGramWeight I * (α I) ^ 2 = 0 := by linarith
    have hall := (Finset.sum_eq_zero_iff_of_nonneg (fun I _ =>
      mul_nonneg (smGramWeight_pos I).le (sq_nonneg (α I)))).mp hsum
    funext I
    have hI := hall I (Finset.mem_univ I)
    rcases mul_eq_zero.mp hI with hw | hsq
    · linarith [smGramWeight_pos I]
    · exact sq_eq_zero_iff.mp hsq
  · rintro rfl
    simp

/-- Exact faithfulness (`dim_ℝ = 12`): the 12 generators `smGen 0 .. smGen 11` are `ℝ`-linearly independent. -/
theorem smLieElem_injective : Function.Injective smLieElem := by
  intro α β hEq
  have hsub : smLieElem (α - β) = 0 := by
    unfold smLieElem at hEq ⊢
    simp only [Pi.sub_apply, Complex.ofReal_sub, sub_smul, Finset.sum_sub_distrib, hEq, sub_self]
  have hK : smKillingForm (α - β) (α - β) = 0 := by
    unfold smKillingForm
    rw [hsub, Matrix.zero_mul, Matrix.trace_zero, Complex.zero_re]
  have hz := (smKillingForm_eq_zero_iff (α - β)).mp hK
  funext I
  have hI := congrFun hz I
  simp only [Pi.sub_apply, Pi.zero_apply] at hI
  linarith

/-- **Unconditional Yang–Mills Action Non-Negativity for the 12D Standard Model Algebra**:
    Applies `D0.Gauge.discreteYangMillsAction_nonnegative_of_killing_nonpos` directly to `smKillingForm`. -/
theorem sm_discrete_yang_mills_action_nonneg {ι κidx : Type} [Fintype ι] [Fintype κidx]
    (F : Matrix ι κidx SMAlgebra) :
    D0.Gauge.discreteYangMillsAction smKillingForm F ≥ 0 :=
  D0.Gauge.discreteYangMillsAction_nonnegative_of_killing_nonpos
    smKillingForm F smKillingForm_compactLieNegative

/-! ### Uniform 3-Family Intertwining & Global `ℤ₆` Kernel on All 27 Albert Coordinates -/

/-- Transport of `smGen` along `fin16EquivChiral16` to `Matrix (Fin 16) (Fin 16) ℂ`. -/
noncomputable def smGen16 (I : Fin 12) : Matrix (Fin 16) (Fin 16) ℂ :=
  Matrix.reindex fin16EquivChiral16.symm fin16EquivChiral16.symm (smGen I)

/-- **Uniform 3-Generation Intertwining (`sm_gauge_intertwines_three_families`)**:
    Left action of every Standard Model generator `smGen16 I` (`I ∈ Fin 12`) commutes with
    `CliffordThreeFamilies.collect 16`, acting identically and generation-universally across
    all 3 Brown minimal ideals (`dim_ℂ = 48`). -/
theorem sm_gauge_intertwines_three_families (I : Fin 12)
    (x : D0.Algebra.CliffordThreeFamilies.Generation → Fin 16 → ℂ) :
    smGen16 I * D0.Algebra.CliffordThreeFamilies.collect 16 x =
      D0.Algebra.CliffordThreeFamilies.collect 16 (fun g => smGen16 I *ᵥ x g) := by
  dsimp [D0.Algebra.CliffordThreeFamilies.collect]
  rw [Matrix.mul_sum]
  refine Finset.sum_congr rfl fun g _ => ?_
  rw [Matrix.mul_vecMulVec]

/-- Explicit 11-multiplet decomposition of the 27-dimensional `E₆` / complexified Albert carrier
    `27 = 16 ⊕ 10 ⊕ 1`:
    - `0..5`: the 6 chiral SM fermion multiplets `[Q_L(6), u_R^c(3), d_R^c(3), L_L(2), e_R^c(1), ν_R^c(1)]`;
    - `6..9`: the 10-plet `[H_u(2), H_d(2), D(3), D^c(3)]`;
    - `10`: the `SO(10)` singlet `[S(1)]`. -/
def albert27Mult : Fin 11 → ℕ := ![6, 3, 3, 2, 1, 1, 2, 2, 3, 3, 1]

/-- Integer `6 Y` hypercharge weights across all 11 multiplets of `27 = 16 ⊕ 10 ⊕ 1`. -/
def albert27SixY : Fin 11 → ℤ := ![1, -4, 2, -3, 6, 0, 3, -3, -2, 2, 0]

/-- Exact dimension `∑_{m=0}^{10} mult(m) = 27 = albertAlgebraDim`, plus linear and cubic hypercharge
    anomaly cancellation over all 27 coordinates of the Albert `E₆` carrier. -/
theorem albert27_dim_and_anomaly_cancellation :
    (∑ m : Fin 11, albert27Mult m) = D0.Algebra.AlbertJordan.albertAlgebraDim ∧
    (∑ m : Fin 11, (albert27Mult m : ℤ) * albert27SixY m) = 0 ∧
    (∑ m : Fin 11, (albert27Mult m : ℤ) * (albert27SixY m) ^ 3) = 0 := by
  decide

/-- Global central phase triviality predicate across **all 11 multiplets (all 27 coordinates)**
    of the complexified Albert carrier `27 = 16 ⊕ 10 ⊕ 1` under `(c, w, t) ∈ Z(SU(3)) × Z(SU(2)) × U(1)`. -/
def albert27CentralKernel {G : Type} [CommGroup G] (c w t : G) : Prop :=
  D0.Gauge.AlbertSMProjection.centralKernel c w t ∧
  w * t ^ (3 : ℤ) = 1 ∧
  w * t ^ (-3 : ℤ) = 1 ∧
  c * t ^ (-2 : ℤ) = 1 ∧
  c⁻¹ * t ^ (2 : ℤ) = 1 ∧
  t ^ (0 : ℤ) = 1

/-- **Global `ℤ₆` Central Kernel on All 27 Albert Coordinates (`albert27_global_central_kernel_iff_z6`)**:
    Extending the 16-dimensional chiral fermion generation by the complementary `10 ⊕ 1` sector
    inside the 27-dimensional Albert carrier introduces **zero additional central obstruction**:
    a central triple `(c, w, t)` acts trivially on all 27 coordinates **if and only if**
    `c = t² ∧ w = t³ ∧ t⁶ = 1` (`G_SM = (SU(3)_C × SU(2)_L × U(1)_Y) / ℤ₆`). -/
theorem albert27_global_central_kernel_iff_z6 {G : Type} [CommGroup G] (c w t : G) :
    albert27CentralKernel c w t ↔ c = t ^ 2 ∧ w = t ^ 3 ∧ t ^ 6 = 1 := by
  unfold albert27CentralKernel
  rw [D0.Gauge.AlbertSMProjection.central_kernel_iff]
  constructor
  · exact fun h => h.1
  · rintro ⟨rfl, rfl, ht6⟩
    refine ⟨⟨rfl, rfl, ht6⟩, ?_, ?_, ?_, ?_, ?_⟩
    · simp only [zpow_ofNat]; rw [← pow_add]; exact ht6
    · simp only [zpow_neg, zpow_ofNat]; exact mul_inv_cancel (t ^ 3)
    · simp only [zpow_neg, zpow_ofNat]; exact mul_inv_cancel (t ^ 2)
    · simp only [zpow_ofNat]; exact inv_mul_cancel (t ^ 2)
    · simp only [zpow_zero]

end D0.Gauge.CommutingSMGaugeAndSpinDiracWard
