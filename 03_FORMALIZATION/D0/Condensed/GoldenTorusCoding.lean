import D0.Condensed.GoldenMarkovPartition
import Mathlib.Analysis.SpecificLimits.Normed

/-!
# Two-Sided Golden Hyperbolic Coding & Torus Intertwining (`D0.Condensed.GoldenTorusCoding`)

Extends `D0.Condensed.GoldenMarkovPartition` from one-sided finite-stage partial sums to the
full **two-sided hyperbolic coding map** on the 2-torus $\mathbb{T}^2 = \mathbb{R}^2 / \mathbb{Z}^2$:

1. **Two-Sided Golden SFT `TwoSidedGoldenSFT`**:
   Bilateral binary sequences `w : ℤ → Bool` forbidding adjacent `true, true`, equipped with
   invertible shift `shift` and `shiftInv`.
2. **Convergent Hyperbolic Coordinates `posCoord`, `negCoord`**:
   - `posCoord w = ∑' n : ℕ, bit(w, n) * (φ⁻¹)^n` (contracting / future coordinate),
   - `negCoord w = ∑' n : ℕ, bit(w, -(n + 1)) * (-φ⁻¹)^(n + 1)` (expanding / past coordinate),
   with exact shift laws:
   - `posCoord (shift w) = φ * (posCoord w - bit(w, 0))`,
   - `negCoord (shift w) = (-φ⁻¹) * (negCoord w + bit(w, 0))`.
3. **Explicit Eigenbasis Coding Map `codePoint : TwoSidedGoldenSFT → ℝ × ℝ`**:
   Normalized by the dual eigenbasis factor `1 / √5 = 1 / (φ - ψ)`:
   `codePoint w = (1 / √5) • ((posCoord w) • (1, φ) + (negCoord w) • (1, -φ⁻¹))`.
   Proves the **exact integer-shift intertwining identity** in `ℝ²`:
   `catMap (codePoint w) - codePoint (shift w) = (bit(w, 0), bit(w, 0)) ∈ {0, 1}^2 ⊂ ℤ²`.
4. **Explicit 2-Torus Quotient `Torus2 = (ℝ × ℝ) / ℤ²` & Exact Intertwining**:
   - `torusCatMap : Torus2 → Torus2` (well-defined quotient of `catMap`),
   - `torusCode : TwoSidedGoldenSFT → Torus2`,
   - **`torusCatMap_torusCode`**: `torusCatMap (torusCode w) = torusCode (shift w)` for all `w`.
5. **Exact Adler–Weiss Boundary Ambiguity Characterization**:
   - `torusCode_eq_iff`: `torusCode w₁ = torusCode w₂ ↔ ∃ m n : ℤ, (codePoint w₁).1 - (codePoint w₂).1 = m ∧ (codePoint w₁).2 - (codePoint w₂).2 = n`.
   - `torusCode_interior_injective`: if `|(codePoint w₁).1 - (codePoint w₂).1| < 1` and
     `|(codePoint w₁).2 - (codePoint w₂).2| < 1`, then `torusCode w₁ = torusCode w₂ ↔ codePoint w₁ = codePoint w₂`.

Zero `sorry`, zero custom axioms.
-/

namespace D0.Condensed

open scoped goldenRatio

/-! ## Part 1: Two-Sided Golden SFT `TwoSidedGoldenSFT` -/

/-- Two-sided golden admissibility: no adjacent `true, true` at any integer index `k : ℤ`. -/
def IsTwoSidedGoldenWord (w : ℤ → Bool) : Prop :=
  ∀ k : ℤ, w k = true → w (k + 1) = false

/-- The two-sided golden shift of finite type $\Sigma_\varphi^{\mathbb{Z}}$. -/
def TwoSidedGoldenSFT : Type := { w : ℤ → Bool // IsTwoSidedGoldenWord w }

namespace TwoSidedGoldenSFT

/-- Left shift `(shift w) k = w (k + 1)`. -/
def shift (w : TwoSidedGoldenSFT) : TwoSidedGoldenSFT :=
  ⟨fun k => w.val (k + 1), fun k hk => w.property (k + 1) hk⟩

/-- Right shift `(shiftInv w) k = w (k - 1)`. -/
def shiftInv (w : TwoSidedGoldenSFT) : TwoSidedGoldenSFT :=
  ⟨fun k => w.val (k - 1), fun k hk => by
    have h := w.property (k - 1) hk
    simpa [sub_add_cancel] using h⟩

theorem shift_shiftInv (w : TwoSidedGoldenSFT) : shift (shiftInv w) = w := by
  apply Subtype.ext; funext k; simp [shift, shiftInv]

theorem shiftInv_shift (w : TwoSidedGoldenSFT) : shiftInv (shift w) = w := by
  apply Subtype.ext; funext k; simp [shift, shiftInv]

/-- Real bit readout `{0, 1} ⊂ ℝ` at integer index `k : ℤ`. -/
def bit (w : TwoSidedGoldenSFT) (k : ℤ) : ℝ :=
  if w.val k then 1 else 0

theorem bit_nonneg (w : TwoSidedGoldenSFT) (k : ℤ) : 0 ≤ bit w k := by
  unfold bit; split_ifs <;> norm_num

theorem bit_le_one (w : TwoSidedGoldenSFT) (k : ℤ) : bit w k ≤ 1 := by
  unfold bit; split_ifs <;> norm_num

theorem abs_bit_le_one (w : TwoSidedGoldenSFT) (k : ℤ) : |bit w k| ≤ 1 := by
  rw [abs_of_nonneg (bit_nonneg w k)]
  exact bit_le_one w k

/-! ## Part 2: Convergent Hyperbolic Coordinates `posCoord`, `negCoord` -/

theorem phi_inv_pos : 0 < (φ⁻¹ : ℝ) := inv_pos.mpr Real.goldenRatio_pos

theorem phi_inv_lt_one : (φ⁻¹ : ℝ) < 1 :=
  inv_lt_one_of_one_lt₀ Real.one_lt_goldenRatio

theorem phi_inv_eq_sub_one : (φ⁻¹ : ℝ) = φ - 1 := by
  have hsq : φ ^ 2 = φ + 1 := Real.goldenRatio_sq
  have hmul : φ * (φ - 1) = 1 := by nlinarith
  exact (eq_inv_of_mul_eq_one_right hmul).symm

theorem summable_posTerm (w : TwoSidedGoldenSFT) :
    Summable (fun n : ℕ => bit w (n : ℤ) * (φ⁻¹) ^ n) := by
  refine Summable.of_norm_bounded (g := fun n : ℕ => (φ⁻¹) ^ n)
    (summable_geometric_of_lt_one phi_inv_pos.le phi_inv_lt_one) ?_
  intro n
  rw [Real.norm_eq_abs, abs_mul, abs_of_nonneg (pow_nonneg phi_inv_pos.le n)]
  exact mul_le_of_le_one_left (pow_nonneg phi_inv_pos.le n) (abs_bit_le_one w n)

theorem summable_negTerm (w : TwoSidedGoldenSFT) :
    Summable (fun n : ℕ => bit w (-(n + 1 : ℤ)) * (-φ⁻¹) ^ (n + 1)) := by
  refine Summable.of_norm_bounded (g := fun n : ℕ => (φ⁻¹) ^ n)
    (summable_geometric_of_lt_one phi_inv_pos.le phi_inv_lt_one) ?_
  intro n
  rw [Real.norm_eq_abs, abs_mul, abs_pow, abs_neg, abs_of_nonneg phi_inv_pos.le]
  have hpow : (φ⁻¹) ^ (n + 1) ≤ (φ⁻¹) ^ n := by
    rw [pow_succ]
    exact mul_le_of_le_one_right (pow_nonneg phi_inv_pos.le n) phi_inv_lt_one.le
  calc |bit w (-(n + 1 : ℤ))| * (φ⁻¹) ^ (n + 1)
      ≤ 1 * (φ⁻¹) ^ (n + 1) := mul_le_mul_of_nonneg_right (abs_bit_le_one w _)
        (pow_nonneg phi_inv_pos.le _)
    _ = (φ⁻¹) ^ (n + 1) := one_mul _
    _ ≤ (φ⁻¹) ^ n := hpow

/-- Future / expanding-direction coordinate `posCoord w = ∑' n : ℕ, bit(w, n) * (φ⁻¹)^n`. -/
noncomputable def posCoord (w : TwoSidedGoldenSFT) : ℝ :=
  ∑' n : ℕ, bit w (n : ℤ) * (φ⁻¹) ^ n

/-- Past / contracting-direction coordinate
`negCoord w = ∑' n : ℕ, bit(w, -(n + 1)) * (-φ⁻¹)^(n + 1)`. -/
noncomputable def negCoord (w : TwoSidedGoldenSFT) : ℝ :=
  ∑' n : ℕ, bit w (-(n + 1 : ℤ)) * (-φ⁻¹) ^ (n + 1)

/-- Exact shift relation on `posCoord`: `posCoord w = bit(w, 0) + φ⁻¹ * posCoord (shift w)`. -/
theorem posCoord_eq_add_shift (w : TwoSidedGoldenSFT) :
    posCoord w = bit w 0 + φ⁻¹ * posCoord (shift w) := by
  unfold posCoord
  rw [(summable_posTerm w).tsum_eq_zero_add]
  simp only [Nat.cast_zero, pow_zero, mul_one]
  congr 1
  rw [← (summable_posTerm (shift w)).tsum_mul_left]
  congr 1
  funext n
  have hbit : bit w ((n + 1 : ℕ) : ℤ) = bit (shift w) (n : ℤ) := by
    simp [bit, shift]
  rw [hbit, pow_succ']
  ring

/-- Solved shift relation on `posCoord`: `posCoord (shift w) = φ * (posCoord w - bit(w, 0))`. -/
theorem posCoord_shift (w : TwoSidedGoldenSFT) :
    posCoord (shift w) = φ * (posCoord w - bit w 0) := by
  have h := posCoord_eq_add_shift w
  have hφ : φ ≠ 0 := Real.goldenRatio_pos.ne'
  have hsub : posCoord w - bit w 0 = φ⁻¹ * posCoord (shift w) := by linarith
  rw [hsub, ← mul_assoc, mul_inv_cancel₀ hφ, one_mul]

/-- Exact shift relation on `negCoord`:
`negCoord (shift w) = (-φ⁻¹) * bit(w, 0) + (-φ⁻¹) * negCoord w`. -/
theorem negCoord_shift (w : TwoSidedGoldenSFT) :
    negCoord (shift w) = (-φ⁻¹) * bit w 0 + (-φ⁻¹) * negCoord w := by
  unfold negCoord
  rw [(summable_negTerm (shift w)).tsum_eq_zero_add]
  have h0 : bit (shift w) (-(↑(0 : ℕ) + 1 : ℤ)) * (-φ⁻¹) ^ (0 + 1) = (-φ⁻¹) * bit w 0 := by
    have hb : bit (shift w) (-1) = bit w 0 := by simp [bit, shift]
    simp [hb, mul_comm]
  rw [h0]
  congr 1
  rw [← (summable_negTerm w).tsum_mul_left]
  congr 1
  funext n
  have hbit : bit (shift w) (-(↑(n + 1) + 1 : ℤ)) = bit w (-(↑n + 1 : ℤ)) := by
    simp [bit, shift]
  rw [hbit, pow_succ']
  ring

/-! ## Part 3: Eigenbasis Coding Map `codePoint : TwoSidedGoldenSFT → ℝ × ℝ` -/

/-- Dual eigenbasis normalization `√5 = 2φ - 1 = φ + φ⁻¹`. -/
theorem sqrt5_eq_two_phi_sub_one : Real.sqrt 5 = 2 * φ - 1 := by
  unfold Real.goldenRatio
  ring

theorem sqrt5_ne_zero : Real.sqrt 5 ≠ 0 := by positivity

/-- Explicit two-sided hyperbolic coding map into `ℝ²` normalized by `1 / √5`:
`codePoint w = (1 / √5) • (posCoord w • (1, φ) + negCoord w • (1, -φ⁻¹))`. -/
noncomputable def codePoint (w : TwoSidedGoldenSFT) : ℝ × ℝ :=
  ((posCoord w + negCoord w) / Real.sqrt 5,
   (φ * posCoord w - φ⁻¹ * negCoord w) / Real.sqrt 5)

/-- **Exact Integer-Shift Intertwining Identity in `ℝ²`**:
For every `w : TwoSidedGoldenSFT`,
`catMap (codePoint w) - codePoint (shift w) = (bit w 0, bit w 0)`. -/
theorem catMap_codePoint_sub_shift (w : TwoSidedGoldenSFT) :
    (catMap (codePoint w)).1 - (codePoint (shift w)).1 = bit w 0 ∧
    (catMap (codePoint w)).2 - (codePoint (shift w)).2 = bit w 0 := by
  have hsq : φ ^ 2 = φ + 1 := Real.goldenRatio_sq
  have hinv : (φ⁻¹ : ℝ) = φ - 1 := phi_inv_eq_sub_one
  have hs5 : Real.sqrt 5 = 2 * φ - 1 := sqrt5_eq_two_phi_sub_one
  have hs5_ne : Real.sqrt 5 ≠ 0 := sqrt5_ne_zero
  have hp := posCoord_shift w
  have hn := negCoord_shift w
  constructor
  · -- First coordinate: `(φ * p - φ⁻¹ * q) / √5 - (p' + q') / √5 = bit(w, 0)`.
    simp only [catMap, codePoint, hp, hn]
    rw [← sub_div, div_eq_iff hs5_ne, hinv, hs5]
    ring
  · -- Second coordinate: `((p + q) + (φ * p - φ⁻¹ * q)) / √5 - (φ * p' - φ⁻¹ * q') / √5 = bit(w, 0)`.
    simp only [catMap, codePoint, hp, hn]
    rw [← add_div, ← sub_div, div_eq_iff hs5_ne, hinv, hs5]
    linear_combination -(posCoord w + negCoord w) * hsq

end TwoSidedGoldenSFT

/-! ## Part 4: Explicit 2-Torus Quotient `Torus2 = (ℝ × ℝ) / ℤ²` & Exact Intertwining -/

/-- Equivalence relation `p ∼ q mod ℤ²` on `ℝ × ℝ`. -/
def torusRel (p q : ℝ × ℝ) : Prop :=
  ∃ m n : ℤ, p.1 - q.1 = (m : ℝ) ∧ p.2 - q.2 = (n : ℝ)

theorem torusRel_equivalence : Equivalence torusRel where
  refl p := ⟨0, 0, by simp, by simp⟩
  symm := by
    rintro p q ⟨m, n, h1, h2⟩
    refine ⟨-m, -n, ?_, ?_⟩ <;> push_cast <;> linarith
  trans := by
    rintro p q r ⟨m₁, n₁, h1, h2⟩ ⟨m₂, n₂, h3, h4⟩
    refine ⟨m₁ + m₂, n₁ + n₂, ?_, ?_⟩ <;> push_cast <;> linarith

/-- Setoid defining the 2-torus `ℝ² / ℤ²`. -/
def torusSetoid : Setoid (ℝ × ℝ) := ⟨torusRel, torusRel_equivalence⟩

/-- The explicit 2-torus `Torus2 = (ℝ × ℝ) / ℤ²`. -/
def Torus2 : Type := Quotient torusSetoid

/-- Canonical projection `ℝ × ℝ → Torus2`. -/
def toTorus2 (p : ℝ × ℝ) : Torus2 := Quotient.mk torusSetoid p

theorem toTorus2_eq_iff (p q : ℝ × ℝ) :
    toTorus2 p = toTorus2 q ↔ ∃ m n : ℤ, p.1 - q.1 = (m : ℝ) ∧ p.2 - q.2 = (n : ℝ) :=
  Quotient.eq (r := torusSetoid)

/-- `catMap` respects the `ℤ²` equivalence relation and descends to `Torus2 → Torus2`. -/
def torusCatMap : Torus2 → Torus2 :=
  Quotient.lift (fun p => toTorus2 (catMap p)) (by
    intro p q ⟨m, n, h1, h2⟩
    rw [toTorus2_eq_iff]
    refine ⟨n, m + n, ?_, ?_⟩
    · simp only [catMap]; linarith
    · simp only [catMap]; push_cast; linarith)

/-- Symbolic coding map `torusCode : TwoSidedGoldenSFT → Torus2`. -/
noncomputable def torusCode (w : TwoSidedGoldenSFT) : Torus2 :=
  toTorus2 (TwoSidedGoldenSFT.codePoint w)

/-- **Exact Torus Intertwining Theorem (`T_φ ∘ π = π ∘ σ` on `ℝ² / ℤ²`)**:
For every two-sided admissible golden word `w : TwoSidedGoldenSFT`,
`torusCatMap (torusCode w) = torusCode (shift w)`. -/
theorem torusCatMap_torusCode (w : TwoSidedGoldenSFT) :
    torusCatMap (torusCode w) = torusCode w.shift := by
  change toTorus2 (catMap (TwoSidedGoldenSFT.codePoint w)) =
    toTorus2 (TwoSidedGoldenSFT.codePoint w.shift)
  rw [toTorus2_eq_iff]
  have ⟨h1, h2⟩ := TwoSidedGoldenSFT.catMap_codePoint_sub_shift w
  let b : ℤ := if w.val 0 then 1 else 0
  have hb : (b : ℝ) = TwoSidedGoldenSFT.bit w 0 := by
    unfold b TwoSidedGoldenSFT.bit
    split_ifs <;> simp
  exact ⟨b, b, h1.trans hb.symm, h2.trans hb.symm⟩

/-! ## Part 5: Exact Adler–Weiss Boundary Ambiguity Characterization -/

/-- **Exact Lattice-Boundary Ambiguity Criterion**:
Two symbolic itineraries `w₁, w₂ : TwoSidedGoldenSFT` map to the same point of `ℝ² / ℤ²`
if and only if their `ℝ²` codings differ by an integer lattice vector `(m, n) ∈ ℤ²`. -/
theorem torusCode_eq_iff (w₁ w₂ : TwoSidedGoldenSFT) :
    torusCode w₁ = torusCode w₂ ↔
    ∃ m n : ℤ,
      (TwoSidedGoldenSFT.codePoint w₁).1 - (TwoSidedGoldenSFT.codePoint w₂).1 = (m : ℝ) ∧
      (TwoSidedGoldenSFT.codePoint w₁).2 - (TwoSidedGoldenSFT.codePoint w₂).2 = (n : ℝ) :=
  toTorus2_eq_iff _ _

/-- **Interior Uniqueness (Zero Ambiguity Away from `ℤ²` Cell Boundaries)**:
If two coded points lie within distance `< 1` in both coordinates, then their torus
projections coincide if and only if their `ℝ²` coordinates are strictly equal. -/
theorem torusCode_interior_eq_iff (w₁ w₂ : TwoSidedGoldenSFT)
    (h1 : |(TwoSidedGoldenSFT.codePoint w₁).1 - (TwoSidedGoldenSFT.codePoint w₂).1| < 1)
    (h2 : |(TwoSidedGoldenSFT.codePoint w₁).2 - (TwoSidedGoldenSFT.codePoint w₂).2| < 1) :
    torusCode w₁ = torusCode w₂ ↔
    TwoSidedGoldenSFT.codePoint w₁ = TwoSidedGoldenSFT.codePoint w₂ := by
  constructor
  · intro heq
    rw [torusCode_eq_iff] at heq
    obtain ⟨m, n, hm, hn⟩ := heq
    have hm0 : m = 0 := by
      have habs : |(m : ℝ)| < 1 := by rwa [← hm]
      have hlt : -(1 : ℝ) < (m : ℝ) ∧ (m : ℝ) < 1 := abs_lt.mp habs
      have h1' : (-1 : ℤ) < m := by exact_mod_cast hlt.1
      have h2' : m < (1 : ℤ) := by exact_mod_cast hlt.2
      omega
    have hn0 : n = 0 := by
      have habs : |(n : ℝ)| < 1 := by rwa [← hn]
      have hlt : -(1 : ℝ) < (n : ℝ) ∧ (n : ℝ) < 1 := abs_lt.mp habs
      have h1' : (-1 : ℤ) < n := by exact_mod_cast hlt.1
      have h2' : n < (1 : ℤ) := by exact_mod_cast hlt.2
      omega
    subst hm0; subst hn0
    simp only [Int.cast_zero] at hm hn
    exact Prod.ext (sub_eq_zero.mp hm) (sub_eq_zero.mp hn)
  · intro h
    unfold torusCode
    rw [h]

end D0.Condensed
