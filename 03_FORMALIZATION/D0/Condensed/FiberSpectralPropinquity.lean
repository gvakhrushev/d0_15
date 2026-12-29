import D0.Condensed.TorusSpectralPropinquity
import Mathlib.Analysis.Matrix.Normed
import Mathlib.Tactic

/-!
# Bounds for matrix observables on a four-dimensional torus

Research draft, Track 18. A record supplies three upper bounds, which may
be loose. The product estimate uses those bounds. The grid estimate controls
one observable in Frobenius norm. Quantum or spectral propinquity would
require additional data. Two constant examples below show why the chosen
maximum alone cannot define a Lip-norm on the underlying functions.
-/
namespace D0.Condensed

open Matrix Real Complex Filter Topology
noncomputable section

/-- 16-state CAR/Clifford fiber matrix algebra `M₁₆(ℂ)`. -/
abbrev Mat16 := Matrix (Fin 16) (Fin 16) ℂ

local instance : NormedRing Mat16 := Matrix.frobeniusNormedRing

/-- Algebraic commutator `[D, A] = D * A - A * D` in `M₁₆(ℂ)`. -/
def matComm (D A : Mat16) : Mat16 :=
  D * A - A * D

/-- Exact noncommutative derivation identity for `matComm`. -/
theorem matComm_mul (D A B : Mat16) :
    matComm D (A * B) = matComm D A * B + A * matComm D B := by
  unfold matComm
  noncomm_ring

/-- Exact commutator Leibniz inequality in the Frobenius normed ring `M₁₆(ℂ)`. -/
theorem norm_matComm_mul_le (D A B : Mat16) :
    ‖matComm D (A * B)‖ ≤ ‖matComm D A‖ * ‖B‖ + ‖A‖ * ‖matComm D B‖ := by
  rw [matComm_mul]
  calc ‖matComm D A * B + A * matComm D B‖
      ≤ ‖matComm D A * B‖ + ‖A * matComm D B‖ := norm_add_le _ _
    _ ≤ ‖matComm D A‖ * ‖B‖ + ‖A‖ * ‖matComm D B‖ :=
        add_le_add (norm_mul_le _ _) (norm_mul_le _ _)

/-- A matrix-valued observable on `𝕋⁴` with horizontal Lipschitz constant,
    fiber Dirac commutator bound, and uniform sup-norm bound. -/
structure FiberLipFn (D_fib : Mat16) where
  toFun : (Fin 4 → ℂ) → Mat16
  horizLip : ℝ
  horiz_nonneg : 0 ≤ horizLip
  horiz_bound : ∀ x y : Fin 4 → ℝ,
    ‖toFun (torus4Point x) - toFun (torus4Point y)‖ ≤
      horizLip * dist (torus4Point x) (torus4Point y)
  commBound : ℝ
  comm_nonneg : 0 ≤ commBound
  comm_le : ∀ x : Fin 4 → ℝ,
    ‖matComm D_fib (toFun (torus4Point x))‖ ≤ commBound
  supBound : ℝ
  sup_nonneg : 0 ≤ supBound
  sup_le : ∀ x : Fin 4 → ℝ,
    ‖toFun (torus4Point x)‖ ≤ supBound

/-- Maximum of the two supplied bounds. -/
def FiberLipFn.ncLipNorm {D_fib : Mat16} (F : FiberLipFn D_fib) : ℝ :=
  max F.horizLip F.commBound

theorem FiberLipFn.ncLipNorm_nonneg {D_fib : Mat16} (F : FiberLipFn D_fib) :
    0 ≤ F.ncLipNorm :=
  le_trans F.horiz_nonneg (le_max_left _ _)

theorem FiberLipFn.horizLip_le_ncLipNorm {D_fib : Mat16} (F : FiberLipFn D_fib) :
    F.horizLip ≤ F.ncLipNorm :=
  le_max_left _ _

theorem FiberLipFn.commBound_le_ncLipNorm {D_fib : Mat16} (F : FiberLipFn D_fib) :
    F.commBound ≤ F.ncLipNorm :=
  le_max_right _ _

/-- The forward implication. The converse fails for loose bounds, as shown below. -/
theorem ncLipNorm_zero_iff_const_and_commutes {D_fib : Mat16} (F : FiberLipFn D_fib)
    (h0 : F.ncLipNorm = 0) :
    (∀ x y : Fin 4 → ℝ, F.toFun (torus4Point x) = F.toFun (torus4Point y)) ∧
    (∀ x : Fin 4 → ℝ, matComm D_fib (F.toFun (torus4Point x)) = 0) := by
  have hHoriz0 : F.horizLip = 0 := by
    have hle : F.horizLip ≤ 0 := le_trans F.horizLip_le_ncLipNorm (le_of_eq h0)
    linarith [F.horiz_nonneg]
  have hComm0 : F.commBound = 0 := by
    have hle : F.commBound ≤ 0 := le_trans F.commBound_le_ncLipNorm (le_of_eq h0)
    linarith [F.comm_nonneg]
  constructor
  · intro x y
    have h := F.horiz_bound x y
    rw [hHoriz0, zero_mul] at h
    have hnorm0 : ‖F.toFun (torus4Point x) - F.toFun (torus4Point y)‖ = 0 :=
      le_antisymm h (norm_nonneg _)
    exact sub_eq_zero.mp (norm_eq_zero.mp hnorm0)
  · intro x
    have h := F.comm_le x
    rw [hComm0] at h
    have hnorm0 : ‖matComm D_fib (F.toFun (torus4Point x))‖ = 0 :=
      le_antisymm h (norm_nonneg _)
    exact norm_eq_zero.mp hnorm0

/-- Horizontal Leibniz bound for the pointwise matrix product of two `FiberLipFn` observables. -/
theorem fiber_horiz_leibniz {D_fib : Mat16} (F G : FiberLipFn D_fib) (x y : Fin 4 → ℝ) :
    ‖F.toFun (torus4Point x) * G.toFun (torus4Point x) -
     F.toFun (torus4Point y) * G.toFun (torus4Point y)‖ ≤
      (F.supBound * G.horizLip + F.horizLip * G.supBound) *
        dist (torus4Point x) (torus4Point y) := by
  have hsplit : F.toFun (torus4Point x) * G.toFun (torus4Point x) -
      F.toFun (torus4Point y) * G.toFun (torus4Point y) =
      F.toFun (torus4Point x) * (G.toFun (torus4Point x) - G.toFun (torus4Point y)) +
      (F.toFun (torus4Point x) - F.toFun (torus4Point y)) * G.toFun (torus4Point y) := by
    noncomm_ring
  rw [hsplit]
  have h1 : ‖F.toFun (torus4Point x) * (G.toFun (torus4Point x) - G.toFun (torus4Point y))‖ ≤
      F.supBound * (G.horizLip * dist (torus4Point x) (torus4Point y)) := by
    calc ‖F.toFun (torus4Point x) * (G.toFun (torus4Point x) - G.toFun (torus4Point y))‖
        ≤ ‖F.toFun (torus4Point x)‖ * ‖G.toFun (torus4Point x) - G.toFun (torus4Point y)‖ :=
          norm_mul_le _ _
      _ ≤ F.supBound * (G.horizLip * dist (torus4Point x) (torus4Point y)) :=
          mul_le_mul (F.sup_le x) (G.horiz_bound x y) (norm_nonneg _) F.sup_nonneg
  have h2 : ‖(F.toFun (torus4Point x) - F.toFun (torus4Point y)) * G.toFun (torus4Point y)‖ ≤
      (F.horizLip * dist (torus4Point x) (torus4Point y)) * G.supBound := by
    calc ‖(F.toFun (torus4Point x) - F.toFun (torus4Point y)) * G.toFun (torus4Point y)‖
        ≤ ‖F.toFun (torus4Point x) - F.toFun (torus4Point y)‖ * ‖G.toFun (torus4Point y)‖ :=
          norm_mul_le _ _
      _ ≤ (F.horizLip * dist (torus4Point x) (torus4Point y)) * G.supBound :=
          mul_le_mul (F.horiz_bound x y) (G.sup_le y) (norm_nonneg _)
            (mul_nonneg F.horiz_nonneg dist_nonneg)
  calc ‖F.toFun (torus4Point x) * (G.toFun (torus4Point x) - G.toFun (torus4Point y)) +
        (F.toFun (torus4Point x) - F.toFun (torus4Point y)) * G.toFun (torus4Point y)‖
      ≤ ‖F.toFun (torus4Point x) * (G.toFun (torus4Point x) - G.toFun (torus4Point y))‖ +
        ‖(F.toFun (torus4Point x) - F.toFun (torus4Point y)) * G.toFun (torus4Point y)‖ :=
          norm_add_le _ _
    _ ≤ F.supBound * (G.horizLip * dist (torus4Point x) (torus4Point y)) +
        (F.horizLip * dist (torus4Point x) (torus4Point y)) * G.supBound := add_le_add h1 h2
    _ = (F.supBound * G.horizLip + F.horizLip * G.supBound) *
          dist (torus4Point x) (torus4Point y) := by ring

/-- Internal commutator Leibniz bound for the pointwise matrix product. -/
theorem fiber_comm_leibniz {D_fib : Mat16} (F G : FiberLipFn D_fib) (x : Fin 4 → ℝ) :
    ‖matComm D_fib (F.toFun (torus4Point x) * G.toFun (torus4Point x))‖ ≤
      F.commBound * G.supBound + F.supBound * G.commBound := by
  calc ‖matComm D_fib (F.toFun (torus4Point x) * G.toFun (torus4Point x))‖
      ≤ ‖matComm D_fib (F.toFun (torus4Point x))‖ * ‖G.toFun (torus4Point x)‖ +
        ‖F.toFun (torus4Point x)‖ * ‖matComm D_fib (G.toFun (torus4Point x))‖ :=
          norm_matComm_mul_le D_fib _ _
    _ ≤ F.commBound * G.supBound + F.supBound * G.commBound :=
        add_le_add
          (mul_le_mul (F.comm_le x) (G.sup_le x) (norm_nonneg _) F.comm_nonneg)
          (mul_le_mul (F.sup_le x) (G.comm_le x) (norm_nonneg _) F.sup_nonneg)

/-- Pointwise noncommutative algebra product on `FiberLipFn D_fib`. -/
def FiberLipFn.mul {D_fib : Mat16} (F G : FiberLipFn D_fib) : FiberLipFn D_fib where
  toFun p := F.toFun p * G.toFun p
  horizLip := F.supBound * G.horizLip + F.horizLip * G.supBound
  horiz_nonneg := add_nonneg (mul_nonneg F.sup_nonneg G.horiz_nonneg)
    (mul_nonneg F.horiz_nonneg G.sup_nonneg)
  horiz_bound := fiber_horiz_leibniz F G
  commBound := F.commBound * G.supBound + F.supBound * G.commBound
  comm_nonneg := add_nonneg (mul_nonneg F.comm_nonneg G.sup_nonneg)
    (mul_nonneg F.sup_nonneg G.comm_nonneg)
  comm_le := fiber_comm_leibniz F G
  supBound := F.supBound * G.supBound
  sup_nonneg := mul_nonneg F.sup_nonneg G.sup_nonneg
  sup_le x := le_trans (norm_mul_le _ _)
    (mul_le_mul (F.sup_le x) (G.sup_le x) (norm_nonneg _) F.sup_nonneg)

/-- Leibniz inequality for the recorded bounds on the product. -/
theorem fiber_mul_ncLipNorm_le {D_fib : Mat16} (F G : FiberLipFn D_fib) :
    (F.mul G).ncLipNorm ≤ F.supBound * G.ncLipNorm + F.ncLipNorm * G.supBound := by
  unfold FiberLipFn.ncLipNorm FiberLipFn.mul
  dsimp only
  apply max_le
  · exact add_le_add
      (mul_le_mul_of_nonneg_left G.horizLip_le_ncLipNorm F.sup_nonneg)
      (mul_le_mul_of_nonneg_right F.horizLip_le_ncLipNorm G.sup_nonneg)
  · have hcomm : F.commBound * G.supBound + F.supBound * G.commBound =
        F.supBound * G.commBound + F.commBound * G.supBound := by ring
    rw [hcomm]
    exact add_le_add
      (mul_le_mul_of_nonneg_left G.commBound_le_ncLipNorm F.sup_nonneg)
      (mul_le_mul_of_nonneg_right F.commBound_le_ncLipNorm G.sup_nonneg)

/-- Quantitative 4D torus grid approximation in the 16-state noncommutative fiber algebra:
    every observable `F : FiberLipFn D_fib` at `x ∈ ℝ⁴` is approximated by an `L`-stage
    grid value within `L_NC(F) · π / L`. -/
theorem fiber_torus4_grid_approx {D_fib : Mat16} (F : FiberLipFn D_fib)
    (x : Fin 4 → ℝ) {L : ℕ} (hL : 0 < L) :
    ∃ k : Fin 4 → Fin L,
      ‖F.toFun (torus4Point x) - F.toFun (grid4 L k)‖ ≤
        F.ncLipNorm * (Real.pi / (L : ℝ)) := by
  obtain ⟨k, hk⟩ := torus4_grid_hausdorff_reach x hL
  refine ⟨k, ?_⟩
  have hgrid : grid4 L k = torus4Point (fun r => (k r : ℝ) / (L : ℝ)) := rfl
  rw [hgrid]
  calc ‖F.toFun (torus4Point x) - F.toFun (torus4Point (fun r => (k r : ℝ) / (L : ℝ)))‖
      ≤ F.horizLip * dist (torus4Point x) (torus4Point (fun r => (k r : ℝ) / (L : ℝ))) :=
        F.horiz_bound x (fun r => (k r : ℝ) / (L : ℝ))
    _ ≤ F.horizLip * (Real.pi / (L : ℝ)) :=
        mul_le_mul_of_nonneg_left hk F.horiz_nonneg
    _ ≤ F.ncLipNorm * (Real.pi / (L : ℝ)) :=
        mul_le_mul_of_nonneg_right F.horizLip_le_ncLipNorm (by positivity)

/-- Sum of the two scalar error bounds. -/
theorem fiber_stage_cauchy_bound {D_fib : Mat16} (F : FiberLipFn D_fib) (L M : ℕ) :
    F.ncLipNorm * D0.Geometry.propinquityPolynomialBound Real.pi L +
      F.ncLipNorm * D0.Geometry.propinquityPolynomialBound Real.pi M =
      F.ncLipNorm * (Real.pi * (1 / (L : ℝ) + 1 / (M : ℝ))) := by
  rw [← mul_add, torus4_stage_propinquity_bound]

/-- The grid majorant for each fixed record tends to zero. -/
theorem fiber_propinquity_tendsto_zero {D_fib : Mat16} (F : FiberLipFn D_fib) :
    Tendsto (fun L : ℕ => F.ncLipNorm * D0.Geometry.propinquityPolynomialBound Real.pi L)
      atTop (nhds 0) := by
  simpa [mul_zero] using torus4_propinquity_tendsto_zero.const_mul F.ncLipNorm

/-! ### Sharp Non-Abelian Negative Control on `M₁₆(ℂ)` -/

/-- A diagonal matrix on the 16-state fiber, with eigenvalues 0 through 15. -/
def carFiberDirac : Mat16 :=
  Matrix.diagonal (fun i : Fin 16 => (i.val : ℂ))

/-- Off-diagonal elementary transition matrix `E₀₁` on the 16-state CAR fiber. -/
def carShift01 : Mat16 :=
  Matrix.of (fun i j : Fin 16 => if i = 0 ∧ j = 1 then (1 : ℂ) else 0)

/-- The `(0, 1)` entry of `[carFiberDirac, carShift01]` is `-1`, proving noncommutativity. -/
theorem carFiberDirac_comm_shift01_entry :
    matComm carFiberDirac carShift01 0 1 = -1 := by
  unfold matComm carFiberDirac carShift01
  simp [Matrix.sub_apply, Matrix.diagonal_mul, Matrix.mul_diagonal]

/-- Explicit non-abelian commutator witness: `[carFiberDirac, carShift01] ≠ 0`. -/
theorem carFiberDirac_comm_shift01_ne_zero :
    matComm carFiberDirac carShift01 ≠ 0 := by
  intro h
  have h01 := congr_fun (congr_fun h 0) 1
  rw [carFiberDirac_comm_shift01_entry] at h01
  simp at h01

/-- Every record with constant value `carShift01` has positive commutator bound. -/
theorem spatially_const_noncommuting_witness (F : FiberLipFn carFiberDirac)
    (hconst : ∀ p, F.toFun p = carShift01) :
    0 < F.ncLipNorm := by
  by_contra hle
  push Not at hle
  have h0 : F.ncLipNorm = 0 := le_antisymm hle F.ncLipNorm_nonneg
  have hcomm := (ncLipNorm_zero_iff_const_and_commutes F h0).2 (fun _ => 0)
  rw [hconst] at hcomm
  exact carFiberDirac_comm_shift01_ne_zero hcomm

/-- Store any nonnegative horizontal bound for the same constant function. -/
def constantDiracRecord (b : ℝ) (hb : 0 ≤ b) : FiberLipFn carFiberDirac where
  toFun _ := carFiberDirac
  horizLip := b
  horiz_nonneg := hb
  horiz_bound x y := by
    rw [sub_self, norm_zero]
    exact mul_nonneg hb dist_nonneg
  commBound := 0
  comm_nonneg := le_rfl
  comm_le _ := by simp [matComm]
  supBound := ‖carFiberDirac‖
  sup_nonneg := norm_nonneg _
  sup_le _ := le_rfl

/-- Equal functions can have different recorded maxima. -/
theorem same_observable_different_bounds :
    ∃ F G : FiberLipFn carFiberDirac, F.toFun = G.toFun ∧
      F.ncLipNorm = 0 ∧ G.ncLipNorm = 1 := by
  refine ⟨constantDiracRecord 0 le_rfl, constantDiracRecord 1 zero_le_one, rfl, ?_, ?_⟩ <;>
    simp [FiberLipFn.ncLipNorm, constantDiracRecord]

/-- Even the exact zero bounds allow a nonscalar constant observable. -/
theorem nonscalar_zero_record :
    ∃ F : FiberLipFn carFiberDirac, F.ncLipNorm = 0 ∧
      ∀ c : ℂ, F.toFun (torus4Point 0) ≠ c • (1 : Mat16) := by
  refine ⟨constantDiracRecord 0 le_rfl, ?_, ?_⟩
  · simp [FiberLipFn.ncLipNorm, constantDiracRecord]
  intro c h
  have h0 := congr_fun (congr_fun h 0) 0
  have h1 := congr_fun (congr_fun h 1) 1
  simp [constantDiracRecord, carFiberDirac] at h0 h1
  exact zero_ne_one (h0.trans h1.symm)

end

end D0.Condensed
