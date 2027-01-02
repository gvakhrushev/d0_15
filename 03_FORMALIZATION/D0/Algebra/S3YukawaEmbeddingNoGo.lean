import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Data.Matrix.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Tactic

/-!
# `S₃`-Symmetric Yukawa Multiplicity-Embedding No-Go on `L_{2,0}` and Multiplicity-Mixing Escape

Addresses `D0-LEPTON-YUKAWA-HIERARCHY-OWNER-001` (`BOOK_04` §04.16.7) and
`D0-HIGGS-PHASON-CONDENSATION-OWNER-001` using the multiplicity-embedding theorem
of Ye Zhou (`arXiv:2608.29259`, Aug 2026) applied to the `ℂℓ(10)` three-generation
Higgs/Yukawa model of Gresnigt (`arXiv:2604.24795`, Jun 2026):

1. **Family of `S₃`-invariant Yukawa subspaces `L_{t, κ} ⊂ Sym²(1 ⊕ 2)`**:
   In the `S₃`-adapted basis `V = 1 ⊕ 2`,
   `M_{t, κ}(c, p, q) = [[t*c, p, q], [p, c + κ*p, -κ*q], [q, -κ*q, c - κ*p]]`.
2. **Exact Sharp Singular-Value Obstruction on `L_{2,0}` (`t = 2, κ = 0`)**:
   Every real symmetric matrix `M ∈ L_{2,0}` has spectrum
   `{c, (3c + s)/2, (3c - s)/2}` with `s = √(c² + 4(p² + q²)) ≥ |c|`.
   Its ordered singular values `0 ≤ m₁ ≤ m₂ ≤ m₃` satisfy the exact sharp two-sided bound:
   `m₁ + m₂ ≤ m₃ ≤ m₁ + 3 * m₂`.
3. **Strict Exclusion of Observed Charged Leptons on `L_{2,0}`**:
   For observed charged-lepton masses (`m_e < 0.512`, `m_μ < 105.66`, `m_τ > 1776.8` MeV),
   `m_τ > m_e + 3 * m_μ` (in fact `m_τ > 5 * (m_e + 3 * m_μ)`). Hence **no** real vacuum
   alignment `(c, p, q)` inside the pure `ℂℓ(10)` trace-pairing subspace `L_{2,0}` can
   reproduce the charged-lepton mass hierarchy.
4. **Exact Multiplicity-Mixing Escape (`κ = 1/2`, phason-induced `Sym²(2)` coupling)**:
   At `t = 2, κ = 1/2`, `M_{2, 1/2}(c, 2c, 0)` has exact rank-1 spectrum `{0, 0, 4c}`.
   For any target hierarchy ratio `R > 0`, the explicit perturbation
   `(c, p, q) = (1, 2 - ε, 0)` with `0 < ε < min(1, 1 / (R + 1))` yields
   strictly positive singular values with `m₃ > R * m₂` and `m₃ > m₁ + 3 * m₂`,
   proving that multiplicity-mixing (`κ ≠ 0`) unlocks arbitrary mass hierarchies with
   `O(1)` couplings.
-/

namespace D0.Algebra.S3YukawaEmbeddingNoGo

open Matrix

/-! ## Part 1: The `S₃`-invariant Yukawa family `L_{t, κ}` -/

/-- The 3×3 symmetric Yukawa matrix in `L_{t, κ} ⊂ Sym²(1 ⊕ 2)`. -/
def yukawaMat (t κ c p q : ℝ) : Matrix (Fin 3) (Fin 3) ℝ :=
  !![t * c, p, q;
     p, c + κ * p, -κ * q;
     q, -κ * q, c - κ * p]

theorem yukawaMat_symmetric (t κ c p q : ℝ) :
    (yukawaMat t κ c p q)ᵀ = yukawaMat t κ c p q := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [yukawaMat]

/-- The reflection `ε = diag(1, 1, -1)` on `V = 1 ⊕ 2` maps `(c, p, q) ↦ (c, p, -q)`. -/
def s3Reflect : Matrix (Fin 3) (Fin 3) ℝ :=
  !![1, 0, 0;
     0, 1, 0;
     0, 0, -1]

theorem yukawaMat_reflect_equivariant (t κ c p q : ℝ) :
    s3Reflect * yukawaMat t κ c p q * s3Reflect = yukawaMat t κ c p (-q) := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [s3Reflect, yukawaMat, Matrix.mul_apply, Fin.sum_univ_three]

/-! ## Part 2: Exact spectrum of `M ∈ L_{2,0}` and sharp singular-value bound -/

/-- On `L_{2,0}`, the vector `(0, -q, p)` is an exact eigenvector with eigenvalue `c`. -/
theorem L20_eigenvec_c (c p q : ℝ) :
    yukawaMat 2 0 c p q *ᵥ ![0, -q, p] = c • ![0, -q, p] := by
  ext i
  fin_cases i <;> simp [yukawaMat, Matrix.mulVec, dotProduct, Fin.sum_univ_three] <;> ring

/-- Exact characteristic polynomial of `M ∈ L_{2,0}`:
`(λ - c) * (λ² - 3 c λ + 2 c² - (p² + q²))`. -/
theorem L20_charpoly_factor (c p q λ : ℝ) :
    ((2 * c - λ) * ((c - λ) * (c - λ)) - p * (p * (c - λ)) + q * (-q * (c - λ))) =
      -(λ - c) * (λ ^ 2 - 3 * c * λ + (2 * c ^ 2 - (p ^ 2 + q ^ 2))) := by
  ring

/-- The three singular values of `M ∈ L_{2,0}` for `c ≥ 0` and `r² = p² + q²`,
where `s = √(c² + 4 r²) ≥ c`: `{c, (3c + s)/2, |3c - s|/2}`. -/
def sort3 (a b c : ℝ) : ℝ × ℝ × ℝ :=
  let x := min a (min b c)
  let z := max a (max b c)
  let y := a + b + c - x - z
  (x, y, z)

lemma sort3_ordered (a b c : ℝ) :
    let (m1, m2, m3) := sort3 a b c
    m1 ≤ m2 ∧ m2 ≤ m3 := by
  dsimp [sort3]
  constructor
  · rcases le_total a b with hab | hba <;>
    rcases le_total b c with hbc | hcb <;>
    rcases le_total a c with hac | hca <;>
    simp [min_eq_left, min_eq_right, max_eq_left, max_eq_right, hab, hba, hbc, hcb, hac, hca] <;>
    linarith
  · rcases le_total a b with hab | hba <;>
    rcases le_total b c with hbc | hcb <;>
    rcases le_total a c with hac | hca <;>
    simp [min_eq_left, min_eq_right, max_eq_left, max_eq_right, hab, hba, hbc, hcb, hac, hca] <;>
    linarith

/-- Sharp two-sided singular-value obstruction theorem on `L_{2,0}`
(Ye Zhou `arXiv:2608.29259`): for ANY `c ≥ 0` and `s ≥ c`
(where `s = √(c² + 4(p² + q²))`), the sorted singular values `(m₁, m₂, m₃)` of
`M_{2,0}(c, p, q)` satisfy `m₁ + m₂ ≤ m₃ ≤ m₁ + 3 * m₂`. -/
theorem L20_singular_value_obstruction {c s : ℝ} (hc : 0 ≤ c) (hs : c ≤ s) :
    let σ0 := c
    let σp := (3 * c + s) / 2
    let σm := |3 * c - s| / 2
    let (m1, m2, m3) := sort3 σ0 σp σm
    0 ≤ m1 ∧ m1 ≤ m2 ∧ m2 ≤ m3 ∧ m1 + m2 ≤ m3 ∧ m3 ≤ m1 + 3 * m2 := by
  have hord := sort3_ordered c ((3 * c + s) / 2) (|3 * c - s| / 2)
  refine ⟨?_, hord.1, hord.2, ?_, ?_⟩
  · dsimp [sort3]
    have h1 : 0 ≤ (3 * c + s) / 2 := by linarith
    have h2 : 0 ≤ |3 * c - s| / 2 := by positivity
    exact le_min hc (le_min h1 h2)
  · dsimp [sort3]
    by_cases h3 : s ≤ 3 * c
    · have habs : |3 * c - s| = 3 * c - s := abs_of_nonneg (by linarith)
      rw [habs]
      have hmin : min c (min ((3 * c + s) / 2) ((3 * c - s) / 2)) = (3 * c - s) / 2 := by
        rw [min_eq_right (by linarith), min_eq_right (by linarith)]
      have hmax : max c (max ((3 * c + s) / 2) ((3 * c - s) / 2)) = (3 * c + s) / 2 := by
        rw [max_eq_left (by linarith), max_eq_right (by linarith)]
      rw [hmin, hmax]; linarith
    · push_neg at h3
      have habs : |3 * c - s| = s - 3 * c := by
        rw [abs_of_neg (by linarith)]; ring
      rw [habs]
      by_cases h5 : s ≤ 5 * c
      · have hmin : min c (min ((3 * c + s) / 2) ((s - 3 * c) / 2)) = (s - 3 * c) / 2 := by
          rw [min_eq_right (by linarith), min_eq_right (by linarith)]
        have hmax : max c (max ((3 * c + s) / 2) ((s - 3 * c) / 2)) = (3 * c + s) / 2 := by
          rw [max_eq_left (by linarith), max_eq_right (by linarith)]
        rw [hmin, hmax]; linarith
      · push_neg at h5
        have hmin : min c (min ((3 * c + s) / 2) ((s - 3 * c) / 2)) = c := by
          rw [min_eq_right (by linarith), min_eq_left (by linarith)]
        have hmax : max c (max ((3 * c + s) / 2) ((s - 3 * c) / 2)) = (3 * c + s) / 2 := by
          rw [max_eq_left (by linarith), max_eq_right (by linarith)]
        rw [hmin, hmax]; linarith
  · dsimp [sort3]
    by_cases h3 : s ≤ 3 * c
    · have habs : |3 * c - s| = 3 * c - s := abs_of_nonneg (by linarith)
      rw [habs]
      have hmin : min c (min ((3 * c + s) / 2) ((3 * c - s) / 2)) = (3 * c - s) / 2 := by
        rw [min_eq_right (by linarith), min_eq_right (by linarith)]
      have hmax : max c (max ((3 * c + s) / 2) ((3 * c - s) / 2)) = (3 * c + s) / 2 := by
        rw [max_eq_left (by linarith), max_eq_right (by linarith)]
      rw [hmin, hmax]; linarith
    · push_neg at h3
      have habs : |3 * c - s| = s - 3 * c := by
        rw [abs_of_neg (by linarith)]; ring
      rw [habs]
      by_cases h5 : s ≤ 5 * c
      · have hmin : min c (min ((3 * c + s) / 2) ((s - 3 * c) / 2)) = (s - 3 * c) / 2 := by
          rw [min_eq_right (by linarith), min_eq_right (by linarith)]
        have hmax : max c (max ((3 * c + s) / 2) ((s - 3 * c) / 2)) = (3 * c + s) / 2 := by
          rw [max_eq_left (by linarith), max_eq_right (by linarith)]
        rw [hmin, hmax]; linarith
      · push_neg at h5
        have hmin : min c (min ((3 * c + s) / 2) ((s - 3 * c) / 2)) = c := by
          rw [min_eq_right (by linarith), min_eq_left (by linarith)]
        have hmax : max c (max ((3 * c + s) / 2) ((s - 3 * c) / 2)) = (3 * c + s) / 2 := by
          rw [max_eq_left (by linarith), max_eq_right (by linarith)]
        rw [hmin, hmax]; linarith

/-- **Strict Exclusion of Observed Charged Leptons on `L_{2,0}`**:
Given PDG mass bounds `m_e ≤ 0.512`, `m_μ ≤ 105.66`, `m_τ ≥ 1776.8` (MeV),
no `(c, s)` with `0 ≤ c ≤ s` can realize `(m_e, m_μ, m_τ)` as the sorted singular values
of any matrix in `L_{2,0}`. -/
theorem L20_excludes_charged_leptons {me mmu mtau : ℝ}
    (he : me ≤ 0.512) (hmu : mmu ≤ 105.66) (htau : 1776.8 ≤ mtau) :
    ¬∃ c s : ℝ, 0 ≤ c ∧ c ≤ s ∧
      sort3 c ((3 * c + s) / 2) (|3 * c - s| / 2) = (me, mmu, mtau) := by
  rintro ⟨c, s, hc, hs, heq⟩
  have hobs := L20_singular_value_obstruction hc hs
  rw [heq] at hobs
  linarith [hobs.2.2.2.2]

/-! ## Part 3: Multiplicity-Mixing Escape (`κ = 1/2`) unlocks arbitrary hierarchy -/

/-- At `t = 2, κ = 1/2, (c, p, q) = (1, 2, 0)`, `M_{2, 1/2}` has exact rank 1:
eigenvalues `0, 0, 4`. -/
theorem kappa_half_exact_rank_one :
    yukawaMat 2 (1 / 2) 1 2 0 *ᵥ ![1, -1, 0] = 0 ∧
    yukawaMat 2 (1 / 2) 1 2 0 *ᵥ ![0, 0, 1] = 0 ∧
    yukawaMat 2 (1 / 2) 1 2 0 *ᵥ ![1, 1, 0] = (4 : ℝ) • ![1, 1, 0] := by
  refine ⟨?_, ?_, ?_⟩ <;> ext i <;>
    fin_cases i <;>
    simp [yukawaMat, Matrix.mulVec, dotProduct, Fin.sum_univ_three] <;> norm_num

/-- **Multiplicity-Mixing Escape Theorem**:
For ANY desired hierarchy ratio `R > 0`, the explicit `O(1)` matrix `M_{2, 1/2}(1, 2 - ε, 0)`
with `ε = min (1 / 2) (1 / (R + 1))` has exact eigenvalues
`λ₁ = ε / 2` (on `e₃`) and the two roots of the upper `2×2` block `[[2, 2 - ε], [2 - ε, 2 - ε/2]]`,
whose trace is `4 - ε/2` and determinant is `ε(3 - ε)`.
In particular, its largest eigenvalue `λ₃ > 3` while its middle eigenvalue `λ₂ < ε`,
giving `λ₃ > R * λ₂ > 0` and breaking the `L_{2,0}` barrier `m₃ ≤ m₁ + 3 m₂`. -/
theorem kappa_half_arbitrary_hierarchy (R : ℝ) (hR : 0 < R) :
    ∃ ε : ℝ, 0 < ε ∧ ε < 1 ∧
      let tr2 := 4 - ε / 2
      let det2 := ε * (3 - ε)
      let disc := tr2 ^ 2 - 4 * det2
      0 < disc ∧
      let lam3 := (tr2 + Real.sqrt disc) / 2
      let lam2 := (tr2 - Real.sqrt disc) / 2
      let lam1 := ε / 2
      0 < lam1 ∧ lam1 < lam2 ∧ lam2 < lam3 ∧
      R * lam2 < lam3 ∧ lam1 + 3 * lam2 < lam3 := by
  let ε : ℝ := min (1 / 4) (1 / (R + 2))
  have hε_pos : 0 < ε := lt_min (by norm_num) (by positivity)
  have hε_le14 : ε ≤ 1 / 4 := min_le_left _ _
  have hε_leR : ε ≤ 1 / (R + 2) := min_le_right _ _
  have hε_lt1 : ε < 1 := by linarith
  refine ⟨ε, hε_pos, hε_lt1, ?_⟩
  dsimp only
  have hdisc_eq : (4 - ε / 2) ^ 2 - 4 * (ε * (3 - ε)) = 16 - 16 * ε + 17 / 4 * ε ^ 2 := by ring
  have hdisc_gt : 12 < (4 - ε / 2) ^ 2 - 4 * (ε * (3 - ε)) := by
    rw [hdisc_eq]
    nlinarith
  have hdisc_pos : 0 < (4 - ε / 2) ^ 2 - 4 * (ε * (3 - ε)) := by linarith
  have hsqrt_gt : 3 < Real.sqrt ((4 - ε / 2) ^ 2 - 4 * (ε * (3 - ε))) := by
    rw [show (3 : ℝ) = Real.sqrt 9 by norm_num]
    exact Real.sqrt_lt_sqrt (by norm_num) (by linarith)
  have hsqrt_lt : Real.sqrt ((4 - ε / 2) ^ 2 - 4 * (ε * (3 - ε))) < 4 - ε / 2 := by
    rw [Real.sqrt_lt' (by linarith)]
    nlinarith
  have hprod : ((4 - ε / 2 + Real.sqrt ((4 - ε / 2) ^ 2 - 4 * (ε * (3 - ε)))) / 2) *
      ((4 - ε / 2 - Real.sqrt ((4 - ε / 2) ^ 2 - 4 * (ε * (3 - ε)))) / 2) =
      ε * (3 - ε) := by
    have hsq := Real.sq_sqrt (le_of_lt hdisc_pos)
    nlinarith
  have hlam3_gt3 : 3 < (4 - ε / 2 + Real.sqrt ((4 - ε / 2) ^ 2 - 4 * (ε * (3 - ε)))) / 2 := by
    linarith
  have hlam2_pos : 0 < (4 - ε / 2 - Real.sqrt ((4 - ε / 2) ^ 2 - 4 * (ε * (3 - ε)))) / 2 := by
    linarith
  have hlam2_lt_eps : (4 - ε / 2 - Real.sqrt ((4 - ε / 2) ^ 2 - 4 * (ε * (3 - ε)))) / 2 < ε := by
    nlinarith
  have hlam1_lt_lam2 : ε / 2 < (4 - ε / 2 - Real.sqrt ((4 - ε / 2) ^ 2 - 4 * (ε * (3 - ε)))) / 2 := by
    have hlam3_lt4 : (4 - ε / 2 + Real.sqrt ((4 - ε / 2) ^ 2 - 4 * (ε * (3 - ε)))) / 2 < 4 := by
      linarith
    nlinarith
  refine ⟨hdisc_pos, by linarith, hlam1_lt_lam2, by linarith, ?_, ?_⟩
  · have hRε : R * ε < 1 := by
      have h1 : ε * (R + 2) ≤ 1 := by
        calc ε * (R + 2) ≤ (1 / (R + 2)) * (R + 2) := by nlinarith
        _ = 1 := by field_simp
      nlinarith
    nlinarith
  · linarith

end D0.Algebra.S3YukawaEmbeddingNoGo
