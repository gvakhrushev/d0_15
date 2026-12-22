import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.Tactic
import D0.Matter.HyperchargeFlowLattice

/-!
# D0-HYPERCHARGE-ANOMALY-VARIETY-2DIM-001

For the six fields `(q, uᶜ, dᶜ, ℓ, eᶜ, νᶜ)` the three linear tests leave
three rational parameters. The cubic factors into three linear forms.
This describes *all* solutions, including the branch with zero doublet
charges. Seeing two separate zeros of a cubic would not establish a plane.

The identification of a branch, the normalization, the particle assignments
and the absence of other fermions remain additional inputs.
-/

open Matrix

namespace D0.Matter.HyperchargeAnomalyVariety

open D0.Matter.HyperchargeFlowLattice (bMinusL mult gravSum cubicSum)

/-! ## (a) The linear anomaly system has rank `3` ⇒ a `3`-dimensional solution space. -/

/-- The `3×6` linear anomaly / gauge constraint matrix over `ℚ`, rows `grav, su2, su3`,
columns in the field order `(q_L, u^c, d^c, ℓ_L, e^c, ν^c)`. -/
def anomalyMat : Matrix (Fin 3) (Fin 6) ℚ :=
  !![6, 3, 3, 2, 1, 1;
     3, 0, 0, 1, 0, 0;
     2, 1, 1, 0, 0, 0]

/-- Pick out columns `{0, 1, 4}` of `anomalyMat` (a `3×3` submatrix). -/
def minorCols : Fin 3 → Fin 6
  | 0 => 0
  | 1 => 1
  | 2 => 4

/-- The `3×3` minor of `anomalyMat` on columns `{0,1,4}` is the explicit pattern
`!![6,3,1; 3,0,0; 2,1,0]`. -/
theorem anomaly_minor :
    anomalyMat.submatrix id minorCols = !![(6 : ℚ), 3, 1; 3, 0, 0; 2, 1, 0] := by
  ext i j; fin_cases i <;> fin_cases j <;> rfl

/-- That `3×3` minor has determinant `3` (a genuine `det_fin_three` computation, not `rfl`). -/
theorem anomaly_minor_det : (!![(6 : ℚ), 3, 1; 3, 0, 0; 2, 1, 0]).det = 3 := by
  simp [Matrix.det_fin_three]

/-- Upper bound: `anomalyMat` has rank `≤ 3` (it has only `3` rows). -/
theorem anomaly_rank_le_three : anomalyMat.rank ≤ 3 :=
  anomalyMat.rank_le_height

/-- Lower bound: the `3×3` minor on `{0,1,4}` is invertible (det `= 3 ≠ 0`), so it has full
rank `3`, giving `3 ≤ rank anomalyMat`. -/
theorem anomaly_rank_ge_three : 3 ≤ anomalyMat.rank := by
  have hunit : IsUnit (anomalyMat.submatrix id minorCols).det := by
    rw [anomaly_minor, anomaly_minor_det]
    exact isUnit_iff_ne_zero.mpr (by norm_num)
  have hrank : (anomalyMat.submatrix id minorCols).rank = 3 := by
    have := Matrix.rank_of_isUnit (anomalyMat.submatrix id minorCols)
      ((Matrix.isUnit_iff_isUnit_det _).mpr hunit)
    simpa using this
  calc 3 = (anomalyMat.submatrix id minorCols).rank := hrank.symm
    _ ≤ anomalyMat.rank := rank_submatrix_le _ _ _

/-- **The linear anomaly matrix has rank exactly `3`.** -/
theorem anomaly_rank_eq_three : anomalyMat.rank = 3 :=
  le_antisymm anomaly_rank_le_three anomaly_rank_ge_three

/-- **Solution-space dimension (rank–nullity corollary).** Over `ℚ⁶`, the linear anomaly system
`A · X = 0` has solution space of dimension `6 − rank A = 6 − 3 = 3`. (Stated as the rank
deficiency `6 − rank A`, which equals `3` once `rank A = 3` is known.) -/
theorem anomaly_solution_dim_eq_three : 6 - anomalyMat.rank = 3 := by
  have h : anomalyMat.rank = 3 := anomaly_rank_eq_three
  omega

/-! ## (b) Two independent anomaly-free rows: hypercharge `Y` and `B−L`.

`B−L`, `mult`, `gravSum`, `cubicSum`, and the independence `Y_and_BminusL_independent`
are reused from `D0.Matter.HyperchargeFlowLattice`. We add hypercharge `Y` and the
SU(2)/SU(3) linear constraint sums explicitly.
-/

/-- Hypercharge `Y` of the one generation in the field order `(q, u^c, d^c, ℓ, e^c, ν^c)`. -/
def Y : Fin 6 → ℚ
  | 0 => 1 / 6    -- q_L
  | 1 => -2 / 3   -- u^c
  | 2 => 1 / 3    -- d^c
  | 3 => -1 / 2   -- ℓ_L
  | 4 => 1        -- e^c
  | 5 => 0        -- ν^c

/-- SU(2)²·U(1) linear constraint sum: only weak-doublets contribute, with their colour
multiplicities — `q_L` (`×3` colour) and `ℓ_L` (`×1`). This is row `[3,0,0,1,0,0]` of `A`. -/
def su2Sum (X : Fin 6 → ℚ) : ℚ := 3 * X 0 + X 3

/-- SU(3)²·U(1) linear constraint sum: only colour triplets contribute, with their weak
multiplicities — `q_L` (`×2` doublet), `u^c`, `d^c`. This is row `[2,1,1,0,0,0]` of `A`. -/
def su3Sum (X : Fin 6 → ℚ) : ℚ := 2 * X 0 + X 1 + X 2

/-- **`Y` is gravitational-anomaly-free.** -/
theorem Y_grav_free : gravSum Y = 0 := by
  norm_num [gravSum, Y, mult]

/-- **`Y` satisfies the SU(2) linear constraint.** -/
theorem Y_su2_free : su2Sum Y = 0 := by
  norm_num [su2Sum, Y]

/-- **`Y` satisfies the SU(3) linear constraint.** -/
theorem Y_su3_free : su3Sum Y = 0 := by
  norm_num [su3Sum, Y]

/-- **`Y` is cubic-anomaly-free.** -/
theorem Y_cubic_free : cubicSum Y = 0 := by
  norm_num [cubicSum, Y, mult]

/-- **`B−L` satisfies the SU(2) linear constraint.** -/
theorem bMinusL_su2_free : su2Sum bMinusL = 0 := by
  norm_num [su2Sum, bMinusL]

/-- **`B−L` satisfies the SU(3) linear constraint.** -/
theorem bMinusL_su3_free : su3Sum bMinusL = 0 := by
  norm_num [su3Sum, bMinusL]

/-- `Y` and `B−L` are `ℚ`-linearly independent: no scalar `c` makes `Y = c·(B−L)` on the
quark and lepton-singlet entries (`c = 1/2` from the quark forces `Y_{e^c} = 1/2 ≠ 1`).
This is exactly `D0.Matter.HyperchargeFlowLattice.Y_and_BminusL_independent` with the
local `Y` substituted (`Y 0 = 1/6`, `Y 4 = 1`). -/
theorem Y_BminusL_independent :
    ¬ ∃ c : ℚ, Y 0 = c * bMinusL 0 ∧ Y 4 = c * bMinusL 4 := by
  have h := D0.Matter.HyperchargeFlowLattice.Y_and_BminusL_independent
  intro hc
  apply h
  obtain ⟨c, hq, he⟩ := hc
  exact ⟨c, by simpa [Y] using hq, by simpa [Y] using he⟩

/-- Independent solutions. The full locus is calculated below. -/
theorem anomaly_free_contains_two_independent :
    -- the linear system has a 3-dim solution space
    anomalyMat.rank = 3
      ∧ 6 - anomalyMat.rank = 3
      -- Y is fully anomaly-free
      ∧ gravSum Y = 0 ∧ su2Sum Y = 0 ∧ su3Sum Y = 0 ∧ cubicSum Y = 0
      -- B−L is fully anomaly-free
      ∧ gravSum bMinusL = 0 ∧ su2Sum bMinusL = 0 ∧ su3Sum bMinusL = 0 ∧ cubicSum bMinusL = 0
      -- Y and B−L are independent ⇒ the anomaly-free set is at least 2-dimensional, not a ray
      ∧ (¬ ∃ c : ℚ, Y 0 = c * bMinusL 0 ∧ Y 4 = c * bMinusL 4) :=
  ⟨anomaly_rank_eq_three, anomaly_solution_dim_eq_three,
   Y_grav_free, Y_su2_free, Y_su3_free, Y_cubic_free,
   D0.Matter.HyperchargeFlowLattice.bMinusL_grav_free, bMinusL_su2_free, bMinusL_su3_free,
   D0.Matter.HyperchargeFlowLattice.bMinusL_cubic_free,
   Y_BminusL_independent⟩

/-- Parameters are the first charge and the two singlet splittings. -/
def sixCharges (a t s : ℚ) : Fin 6 → ℚ
  | 0 => a
  | 1 => -a + t
  | 2 => -a - t
  | 3 => -3*a
  | 4 => 3*a + s
  | 5 => 3*a - s

def AnomalyFree (X : Fin 6 → ℚ) : Prop :=
  gravSum X = 0 ∧ su2Sum X = 0 ∧ su3Sum X = 0 ∧ cubicSum X = 0

theorem cubic_sixCharges (a t s : ℚ) :
    cubicSum (sixCharges a t s) = 18 * a * (s-t) * (s+t) := by
  norm_num [cubicSum, mult, sixCharges]
  ring

theorem sixCharges_free_iff (a t s : ℚ) :
    AnomalyFree (sixCharges a t s) ↔ a = 0 ∨ s = t ∨ s = -t := by
  unfold AnomalyFree
  rw [cubic_sixCharges]
  have h0 : gravSum (sixCharges a t s) = 0 := by
    norm_num [gravSum, mult, sixCharges]
    ring
  have h2 : su2Sum (sixCharges a t s) = 0 := by simp [su2Sum, sixCharges]
  have h3 : su3Sum (sixCharges a t s) = 0 := by simp [su3Sum, sixCharges]; ring
  simp [h0, h2, h3, mul_eq_zero, sub_eq_zero, add_eq_zero_iff_eq_neg, or_assoc]

theorem six_field_classification (X : Fin 6 → ℚ) :
    AnomalyFree X ↔ ∃ a t s : ℚ, X = sixCharges a t s ∧ (a = 0 ∨ s = t ∨ s = -t) := by
  constructor
  · intro h
    obtain ⟨hg, h2, h3, _⟩ := id h
    let a := X 0
    let t := X 1 + a
    let s := X 4 - 3*a
    have he : X = sixCharges a t s := by
      norm_num [gravSum, mult, su2Sum, su3Sum] at hg h2 h3
      funext i
      fin_cases i <;> norm_num [sixCharges, a, t, s] <;> linarith!
    exact ⟨a, t, s, he, (sixCharges_free_iff a t s).mp (he ▸ h)⟩
  · rintro ⟨a,t,s,rfl,h⟩
    exact (sixCharges_free_iff a t s).mpr h

end D0.Matter.HyperchargeAnomalyVariety
