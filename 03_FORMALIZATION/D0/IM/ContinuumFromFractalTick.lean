import D0.Core.Phi
import D0.Dynamics.PisotContraction
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic

import Mathlib.Analysis.Normed.Algebra.MatrixExponential
import Mathlib.Analysis.SpecialFunctions.Exponential
import Mathlib.Topology.Instances.RealVectorSpace

/-!
# D0-IM-003 — a prescribed discrete transfer and its continuous envelope

The two coordinates record active and archived amounts. For the specified
generator, the conserved quantity and the decaying mode diagonalize the flow.
The physical choice of one clock, one rate and actual transfers, and any
smooth spacetime limit, remain separate (Book 06).
-/

namespace D0.IM

open D0

/-- Active substrate after `n` ticks: `Aₙ = (1/φ)ⁿ` (column-stochastic decay). -/
noncomputable def ladderAmount (n : ℕ) : ℝ := phi⁻¹ ^ n

/-- Accumulated archive after `n` ticks: `Bₙ = 1 − (1/φ)ⁿ` (`A₀ = 1`, `B₀ = 0`). -/
noncomputable def ladderComplement (n : ℕ) : ℝ := 1 - phi⁻¹ ^ n

/-- **Constant per-tick ratio:** `Aₙ₊₁ = Aₙ · (1/φ)` for every `n` (constant log gradient, exponentiated). -/
theorem ladder_constant_ratio (n : ℕ) : ladderAmount (n + 1) = ladderAmount n * phi⁻¹ := by
  unfold ladderAmount; rw [pow_succ]

/-- **Substrate conserved:** `Aₙ + Bₙ = 1` for every `n` (column-stochastic invariant). -/
theorem ladder_substrate_conserved (n : ℕ) : ladderAmount n + ladderComplement n = 1 := by
  unfold ladderAmount ladderComplement; ring

/-- The decay rate is the golden contracting root: `1/φ = primitiveRoot`. -/
theorem ladder_rate_eq_primitiveRoot : phi⁻¹ = primitiveRoot := phi_inv_eq_primitiveRoot

/-- The rate lies strictly in `(0,1)` — a genuine contraction. -/
theorem ladder_rate_mem_unit : 0 < phi⁻¹ ∧ phi⁻¹ < 1 := by
  rw [phi_inv_eq_primitiveRoot]; unfold primitiveRoot
  exact ⟨by linarith [sqrt_five_gt_two], by linarith [sqrt_five_lt_three]⟩

/-- **D0-IM-003.** The fractal-tick ladder: constant per-tick ratio `1/φ`, conserved total `Aₙ+Bₙ=1`
for every `n`, rate `= primitiveRoot ∈ (0,1)`. -/
theorem continuum_from_fractal_tick_cert :
    (∀ n : ℕ, ladderAmount (n + 1) = ladderAmount n * phi⁻¹) ∧
    (∀ n : ℕ, ladderAmount n + ladderComplement n = 1) ∧
    phi⁻¹ = primitiveRoot ∧
    (0 < phi⁻¹ ∧ phi⁻¹ < 1) :=
  ⟨ladder_constant_ratio, ladder_substrate_conserved, ladder_rate_eq_primitiveRoot,
   ladder_rate_mem_unit⟩

/-- Continuous scale envelope `A(t) = A₀·exp(−t·log φ)`, the real-parameter extension of the discrete
ladder `Aₙ = A₀·(1/φ)ⁿ`. -/
noncomputable def envAmount (A0 t : ℝ) : ℝ := A0 * Real.exp (-(t * Real.log phi))

/-- **Semigroup / cocycle law** (BOOK_02 §02.41, lifted to Lean): for `A₀ ≠ 0`,
`A(s+t) = A(s)·A(t)/A₀`. See `env_unique` for the separate uniqueness hypotheses. -/
theorem env_cocycle (A0 s t : ℝ) (hA0 : A0 ≠ 0) :
    envAmount A0 (s + t) = envAmount A0 s * envAmount A0 t / A0 := by
  unfold envAmount
  rw [show -((s + t) * Real.log phi) = (-(s * Real.log phi)) + (-(t * Real.log phi)) by ring,
      Real.exp_add]
  field_simp

/-- The envelope restricts on the integers to the certified discrete ladder: `A(n) = A₀·(1/φ)ⁿ`. So the
continuum envelope and the finite tick ladder are the same object seen continuously vs discretely. -/
theorem env_restricts_to_ladder (A0 : ℝ) (n : ℕ) :
    envAmount A0 (n : ℝ) = A0 * ladderAmount n := by
  have hpos : (0 : ℝ) < phi := by unfold phi; positivity
  unfold envAmount ladderAmount
  rw [show -((n : ℝ) * Real.log phi) = (n : ℝ) * (-(Real.log phi)) by ring,
      Real.exp_nat_mul, Real.exp_neg, Real.exp_log hpos]

theorem continuum_envelope_cert :
    (∀ A0 s t : ℝ, A0 ≠ 0 → envAmount A0 (s + t) = envAmount A0 s * envAmount A0 t / A0) ∧
    (∀ A0 : ℝ, ∀ n : ℕ, envAmount A0 (n : ℝ) = A0 * ladderAmount n) :=
  ⟨env_cocycle, env_restricts_to_ladder⟩

/-- The clock here ranges over ℝ. Integer data alone leave the interpolation open. -/
theorem env_unique {A0 : ℝ} (h0 : 0 < A0) {A : ℝ → ℝ}
    (hcont : Continuous A) (hpos : ∀ t, 0 < A t)
    (hone : A 1 = A0 * phi⁻¹) (hstep : ∀ s t, A (s+t) = A s * A t / A0) :
    A = envAmount A0 := by
  let f := fun t => A t / A0
  have hp (t) : 0 < f t := div_pos (hpos t) h0
  have hadd : ∀ s t, Real.log (f (s+t)) = Real.log (f s) + Real.log (f t) := by
    intro s t
    rw [← Real.log_mul (hp s).ne' (hp t).ne']
    congr 1
    unfold f
    rw [hstep]
    ring
  let g : ℝ →+ ℝ := AddMonoidHom.mk' (fun s => Real.log (f s)) hadd
  have hc : Continuous g := (hcont.div_const _).log (fun t => (hp t).ne')
  funext t
  have h : Real.log (f t) = t * Real.log (f 1) := by
    change g t = t * g 1
    simpa using map_real_smul g hc t (1 : ℝ)
  have h1 : f 1 = phi⁻¹ := by
    unfold f
    rw [hone, mul_comm, mul_div_cancel_right₀ _ h0.ne']
  rw [h1, Real.log_inv, mul_neg] at h
  rw [envAmount, ← h, Real.exp_log (hp t)]
  exact (mul_div_cancel₀ _ h0.ne').symm

/-- Forward transfer on column vectors. The column sums of the generator vanish. -/
noncomputable def transferGenerator : Matrix (Fin 2) (Fin 2) ℝ :=
  !![-Real.log phi, 0; Real.log phi, 0]

/-- The same envelope determines both entries of the first column, at all real times. -/
theorem transfer_exp (t : ℝ) :
    NormedSpace.exp (t • transferGenerator) =
      !![envAmount 1 t, 0; 1 - envAmount 1 t, 1] := by
  let P : Matrix (Fin 2) (Fin 2) ℝ := !![1, 0; -1, 1]
  let Q : Matrix (Fin 2) (Fin 2) ℝ := !![1, 0; 1, 1]
  have hp : P * Q = 1 := by
    ext i j
    fin_cases i <;> fin_cases j <;>
      norm_num [P, Q, Matrix.mul_apply, Matrix.one_apply, Fin.sum_univ_two]
  have hu := P.isUnit_iff_isUnit_det.mpr (Matrix.isUnit_det_of_right_inverse hp)
  have hi := Matrix.inv_eq_right_inv hp
  have h : t • transferGenerator =
      P * Matrix.diagonal ![-(t * Real.log phi), 0] * P⁻¹ := by
    rw [hi]
    ext i j
    rw [Matrix.smul_apply, Matrix.mul_apply]
    simp only [Matrix.mul_diagonal]
    fin_cases i <;> fin_cases j <;>
      norm_num [P, Q, transferGenerator, Fin.sum_univ_two]
  rw [h, Matrix.exp_conj _ _ hu, Matrix.exp_diagonal, hi]
  ext i j
  rw [Matrix.mul_apply]
  simp only [Matrix.mul_diagonal]
  fin_cases i <;> fin_cases j <;>
    norm_num [P, Q, Fin.sum_univ_two,
      Pi.coe_exp, envAmount, ← Real.exp_eq_exp_ℝ]
  ring

theorem transfer_tick :
    NormedSpace.exp transferGenerator = !![phi⁻¹, 0; 1 - phi⁻¹, 1] := by
  simpa [envAmount, Real.exp_neg, Real.exp_log (show 0 < phi by linarith [phi_gt_one])]
    using transfer_exp 1

end D0.IM
