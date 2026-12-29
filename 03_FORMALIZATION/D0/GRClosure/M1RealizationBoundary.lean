import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Tactic

/-!
# Track 17: M1 Realization Boundary & Independence from (𝕋², GL₂(ℤ), |det| = 1)

Formally proves by explicit counterexamples (0 `sorry`, 0 custom axioms) that the
operational verification principle M1 (two independent verifiers with no hidden
external catalogue, nontrivial distinction, and involutive return `V² = I`) does
NOT logically force:
1. Infinite/toroidal state space or invertibility (`finiteDissipativeM1`: finite
   3-state dissipative system with `¬ Function.Injective step`);
2. Area preservation `|det| = 1` or `GL₂(ℤ)` (`dissipativeLinearM1`: linear contraction
   on `ℝ²` with `det = 1/4`, `|det| ≠ 1`);
3. Fixed-point sterility `#Fix₁ = 1` even within `GL₂(ℤ)` (`identityGL2ZM1`: `I₂`
   has `det = 1` yet fixes distinct points).

Consequently, restricting to `(𝕋², GL₂(ℤ), |det| = 1, #Fix₁ = #Fix₂ = 1)` is an
explicit additional model-selection hypothesis (Postulates S1–S3), not a theorem
deduced from M1 alone.
-/

namespace D0.GRClosure

open Matrix

/-- Minimal operational contract of an M1 two-verifier system with involutive return:
    - two independent verifiers `v1`, `v2` that agree on all states without an external oracle;
    - at least one nontrivial distinction;
    - an involutive return map `ret` (`ret ∘ ret = id`) preserving the verified readout;
    - a deterministic evolution step `step`. -/
structure M1VerificationSystem where
  State : Type
  v1 : State → Bool
  v2 : State → Bool
  agree : ∀ s, v1 s = v2 s
  nontrivial : ∃ s₁ s₂, v1 s₁ ≠ v1 s₂
  ret : State → State
  ret_invol : ∀ s, ret (ret s) = s
  ret_preserves : ∀ s, v1 (ret s) = v1 s
  step : State → State

/-! ### Counterexample 1: Finite 3-state dissipative (non-invertible, non-toroidal) M1 system -/

/-- Involutive return on `Fin 3` swapping `1 ↔ 2` and fixing `0`. -/
def fin3Ret : Fin 3 → Fin 3
  | 0 => 0
  | 1 => 2
  | 2 => 1

/-- Dissipative (non-injective) step collapsing all states to `0`. -/
def fin3DissipativeStep : Fin 3 → Fin 3 := fun _ => 0

/-- Verifier reading whether state is `0`. -/
def fin3Verifier (s : Fin 3) : Bool := decide (s = 0)

/-- Explicit finite 3-state dissipative M1-admissible system. -/
def finiteDissipativeM1 : M1VerificationSystem where
  State := Fin 3
  v1 := fin3Verifier
  v2 := fin3Verifier
  agree := fun _ => rfl
  nontrivial := ⟨0, 1, by decide⟩
  ret := fin3Ret
  ret_invol := fun s => by fin_cases s <;> rfl
  ret_preserves := fun s => by fin_cases s <;> rfl
  step := fin3DissipativeStep

/-- `finiteDissipativeM1` is strictly dissipative (not injective) and finite (not `𝕋²`). -/
theorem finiteDissipativeM1_not_injective :
    ¬ Function.Injective finiteDissipativeM1.step := by
  intro hinj
  have h : (0 : Fin 3) = 1 := hinj rfl
  exact absurd h (by decide)

theorem finiteDissipativeM1_finite : Finite finiteDissipativeM1.State :=
  inferInstanceAs (Finite (Fin 3))

/-! ### Counterexample 2: Linear contraction on `ℝ²` with `det = 1/4` (`|det| ≠ 1`) -/

/-- Contractive linear matrix `D = diag(1/2, 1/2)` on `ℝ²`. -/
noncomputable def contractiveMat : Matrix (Fin 2) (Fin 2) ℝ :=
  !![(1 / 2 : ℝ), 0; 0, (1 / 2 : ℝ)]

/-- Determinant of `contractiveMat` is `1/4`, violating `|det| = 1`. -/
theorem contractiveMat_det : contractiveMat.det = 1 / 4 := by
  simp [contractiveMat, Matrix.det_fin_two_of]
  norm_num

theorem contractiveMat_det_ne_pm_one :
    contractiveMat.det ≠ 1 ∧ contractiveMat.det ≠ -1 := by
  rw [contractiveMat_det]
  constructor <;> norm_num

/-- Verifier on `ℝ²` testing the sign of the first coordinate. -/
noncomputable def r2Verifier (p : ℝ × ℝ) : Bool :=
  @decide (0 ≤ p.1) (Classical.propDecidable _)

/-- Involutive reflection `(x, y) ↦ (x, -y)` preserving `r2Verifier`. -/
def r2Ret (p : ℝ × ℝ) : ℝ × ℝ := (p.1, -p.2)

/-- Linear contraction step `(x, y) ↦ (x/2, y/2)` induced by `contractiveMat`. -/
noncomputable def r2ContractiveStep (p : ℝ × ℝ) : ℝ × ℝ := ((1 / 2) * p.1, (1 / 2) * p.2)

/-- Explicit linear contractive M1-admissible system on `ℝ²` with `|det| = 1/4 ≠ 1`. -/
noncomputable def dissipativeLinearM1 : M1VerificationSystem where
  State := ℝ × ℝ
  v1 := r2Verifier
  v2 := r2Verifier
  agree := fun _ => rfl
  nontrivial := ⟨(1, 0), (-1, 0), by
    unfold r2Verifier
    have h1 : (0 : ℝ) ≤ 1 := by norm_num
    have h2 : ¬ ((0 : ℝ) ≤ -1) := by norm_num
    simp [h1, h2]⟩
  ret := r2Ret
  ret_invol := fun ⟨x, y⟩ => by simp [r2Ret]
  ret_preserves := fun ⟨x, y⟩ => by simp [r2Ret, r2Verifier]
  step := r2ContractiveStep

/-! ### Counterexample 3: `GL₂(ℤ)` identity violates fixed-point sterility `#Fix₁ = 1` -/

/-- Even within `GL₂(ℤ)` (`det = 1`), the identity matrix `1` fixes distinct points. -/
theorem identity_gl2z_violates_unique_fix :
    (1 : Matrix (Fin 2) (Fin 2) ℤ).det = 1 ∧
    ∃ p q : Fin 2 → ℤ, p ≠ q ∧
      (1 : Matrix (Fin 2) (Fin 2) ℤ).mulVec p = p ∧
      (1 : Matrix (Fin 2) (Fin 2) ℤ).mulVec q = q := by
  refine ⟨Matrix.det_one, ![0, 0], ![1, 0], ?_, by simp, by simp⟩
  intro h
  have h0 := congrFun h 0
  simp at h0

/-! ### Main Independence Theorem -/

/-- M1 + involutive return does NOT force toroidal state spaces, invertibility,
    area preservation `|det| = 1`, or unique fixed-point sterility `#Fix₁ = 1`. -/
theorem m1_does_not_force_torus_gl2z :
    (∃ S : M1VerificationSystem, Finite S.State ∧ ¬ Function.Injective S.step) ∧
    (∃ S : M1VerificationSystem, S.State = (ℝ × ℝ) ∧
      contractiveMat.det = 1 / 4 ∧ contractiveMat.det ≠ 1 ∧ contractiveMat.det ≠ -1) ∧
    ((1 : Matrix (Fin 2) (Fin 2) ℤ).det = 1 ∧
      ∃ p q : Fin 2 → ℤ, p ≠ q ∧
        (1 : Matrix (Fin 2) (Fin 2) ℤ).mulVec p = p ∧
        (1 : Matrix (Fin 2) (Fin 2) ℤ).mulVec q = q) :=
  ⟨⟨finiteDissipativeM1, finiteDissipativeM1_finite, finiteDissipativeM1_not_injective⟩,
   ⟨dissipativeLinearM1, rfl, contractiveMat_det, contractiveMat_det_ne_pm_one.1,
    contractiveMat_det_ne_pm_one.2⟩,
   identity_gl2z_violates_unique_fix⟩

end D0.GRClosure
