import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic

/-!
# Symplectic Capacity, Gromov Nonsqueezing & Robertson–Schrödinger Uncertainty Floor

Directly attacks `D0-HBAR-SYMPLECTIC-CAPACITY-MECH-LIMIT-001` (`BOOK_02 §02.9A`, `OPEN`, `PROOF-TARGET`):
connecting canonical symplectic geometry, Gromov's nonsqueezing capacity obstruction, and the
exact Robertson–Schrödinger / Heisenberg uncertainty ellipsoid bound to the action quantum `ħ`:

1. **Canonical Symplectic Form `ω₀` & `Sp(2, ℝ) = SL(2, ℝ)`**:
   Defines the canonical symplectic bilinear form `ω₀(u, v) = ∑_i (u_q(i) v_p(i) - u_p(i) v_q(i))`
   on `ℝⁿ × ℝⁿ`, proves skew-symmetry (`omega0_skew`) and non-degeneracy (`omega0_nondegenerate`),
   and proves that a `2 × 2` real matrix preserves `ω₀` iff `det M = 1` (`symplectic2_iff_det_eq_one`).

2. **Axiomatic Symplectic Capacity & Gromov Nonsqueezing (`gromov_nonsqueezing_from_capacity`)**:
   Formalizes a normalized symplectic capacity (`SymplecticCapacity`) satisfying monotonicity,
   quadratic conformality `c(λ U) = λ² c(U)`, and ball/cylinder normalization `c(B^{2n}(r)) = π r² = c(Z^{2n}(r))`,
   proving that a symplectic ball `B^{2n}(r)` embeds symplectically into `Z^{2n}(R)` only if `r ≤ R`.

3. **Exact Quantum Symplectic Uncertainty & Dimensional Identification of `ħ`**:
   From the Hermitian positivity condition `Σ + (i ħ / 2) J ⪰ 0` on any phase-space covariance
   matrix `Σ = [[σ_q², c_qp], [c_qp, σ_p²]]`, proves from first principles
   `det Σ = σ_q² σ_p² - c_qp² ≥ ħ² / 4` (`robertson_schrodinger_det_bound`), establishing the exact
   symplectic capacity floor `c_symp(E_Σ) = π √(det Σ) ≥ π ħ / 2 = h / 4`
   (`symplectic_capacity_uncertainty_floor`) and exact saturation on coherent/squeezed Gaussian states
   (`symplectic_uncertainty_gaussian_saturation`).

Epistemic boundary: `GR_closed=false`. This module establishes the exact mathematical bridge between
symplectic capacity and `ħ`; deriving the numerical SI conversion from D0's discrete port clock
remains a separate operational identification.
-/

namespace D0.Geometry.SymplecticCapacityUncertainty

open BigOperators Matrix Real

/-!
## Part 1: Canonical Symplectic Form `ω₀` and `Sp(2, ℝ) = SL(2, ℝ)`
-/

/-- Phase space `ℝⁿ × ℝⁿ` with position `q : Fin n → ℝ` and momentum `p : Fin n → ℝ`. -/
abbrev PhaseSpace (n : ℕ) := (Fin n → ℝ) × (Fin n → ℝ)

/-- Canonical Darboux symplectic form `ω₀((q₁, p₁), (q₂, p₂)) = ∑_i (q₁ i * p₂ i - p₁ i * q₂ i)`. -/
def omega0 {n : ℕ} (u v : PhaseSpace n) : ℝ :=
  ∑ i : Fin n, (u.1 i * v.2 i - u.2 i * v.1 i)

/-- Skew-symmetry: `ω₀(u, v) = -ω₀(v, u)`. -/
theorem omega0_skew {n : ℕ} (u v : PhaseSpace n) : omega0 u v = -omega0 v u := by
  unfold omega0
  rw [← Finset.sum_neg_distrib]
  refine Finset.sum_congr rfl fun i _ => by ring

/-- Alternating property: `ω₀(u, u) = 0`. -/
theorem omega0_self {n : ℕ} (u : PhaseSpace n) : omega0 u u = 0 := by
  have h := omega0_skew u u
  linarith

/-- Non-degeneracy of `ω₀`: if `ω₀(u, v) = 0` for all `v`, then `u = 0`. -/
theorem omega0_nondegenerate {n : ℕ} (u : PhaseSpace n)
    (h : ∀ v : PhaseSpace n, omega0 u v = 0) : u = (0, 0) := by
  ext i
  · have hv := h (0, fun j => if j = i then (1 : ℝ) else 0)
    unfold omega0 at hv
    simpa using hv
  · have hv := h (fun j => if j = i then (1 : ℝ) else 0, 0)
    unfold omega0 at hv
    have hneg : -u.2 i = 0 := by simpa using hv
    simp only [Pi.zero_apply]
    linarith

/-- Canonical 2D symplectic pairing `u₀ v₁ - u₁ v₀` on `ℝ²`. -/
def omega2 (u v : Fin 2 → ℝ) : ℝ :=
  u 0 * v 1 - u 1 * v 0

/-- **`Sp(2, ℝ) = SL(2, ℝ)`**: A real `2 × 2` matrix `M` preserves the canonical 2D symplectic
    form `ω₂` if and only if `det M = 1`. -/
theorem symplectic2_iff_det_eq_one (M : Matrix (Fin 2) (Fin 2) ℝ) :
    (∀ u v : Fin 2 → ℝ, omega2 (M.mulVec u) (M.mulVec v) = omega2 u v) ↔ M.det = 1 := by
  constructor
  · intro h
    have h01 := h ![1, 0] ![0, 1]
    simp only [omega2, Matrix.mulVec, dotProduct, Fin.sum_univ_two, Matrix.cons_val_zero,
      Matrix.cons_val_one, Matrix.det_fin_two] at h01 ⊢
    linarith
  · intro hdet u v
    rw [Matrix.det_fin_two] at hdet
    simp only [omega2, Matrix.mulVec, dotProduct, Fin.sum_univ_two]
    calc (M 0 0 * u 0 + M 0 1 * u 1) * (M 1 0 * v 0 + M 1 1 * v 1) -
          (M 1 0 * u 0 + M 1 1 * u 1) * (M 0 0 * v 0 + M 0 1 * v 1)
        = (M 0 0 * M 1 1 - M 0 1 * M 1 0) * (u 0 * v 1 - u 1 * v 0) := by ring
      _ = 1 * (u 0 * v 1 - u 1 * v 0) := by rw [hdet]
      _ = u 0 * v 1 - u 1 * v 0 := one_mul _

/-!
## Part 2: Axiomatic Symplectic Capacity & Gromov's Nonsqueezing Theorem
-/

/-- Symplectic ball `B^{2n}(r) = {(q, p) | ∑_i (q_i² + p_i²) ≤ r²}`. -/
def sympBall (n : ℕ) (r : ℝ) : Set (PhaseSpace n) :=
  { x | ∑ i : Fin n, (x.1 i ^ 2 + x.2 i ^ 2) ≤ r ^ 2 }

/-- Symplectic cylinder `Z^{2n}(R) = {(q, p) | q_0² + p_0² ≤ R²}` (for `n ≥ 1`). -/
def sympCylinder (n : ℕ) [NeZero n] (R : ℝ) : Set (PhaseSpace n) :=
  { x | x.1 0 ^ 2 + x.2 0 ^ 2 ≤ R ^ 2 }

/-- An abstract symplectic embedding relation `SympEmbed U V` between domains in `ℝ^{2n}`. -/
structure SymplecticCapacity (n : ℕ) [NeZero n] (SympEmbed : Set (PhaseSpace n) → Set (PhaseSpace n) → Prop) where
  /-- Capacity functional `c : Set (PhaseSpace n) → ℝ`. -/
  cap : Set (PhaseSpace n) → ℝ
  /-- Nonnegativity of capacity. -/
  cap_nonneg : ∀ U, 0 ≤ cap U
  /-- Monotonicity under symplectic embeddings: `U ↪_ω V → c(U) ≤ c(V)`. -/
  mono : ∀ {U V}, SympEmbed U V → cap U ≤ cap V
  /-- Quadratic conformality: `c(λ · U) = λ² · c(U)`. -/
  conformal : ∀ (lam : ℝ) (U : Set (PhaseSpace n)),
    cap ((fun x : PhaseSpace n => (fun i => lam * x.1 i, fun i => lam * x.2 i)) '' U) =
      lam ^ 2 * cap U
  /-- Normalization on symplectic balls: `c(B^{2n}(r)) = π r²` for `r ≥ 0`. -/
  ball_norm : ∀ r : ℝ, 0 ≤ r → cap (sympBall n r) = Real.pi * r ^ 2
  /-- Normalization on symplectic cylinders: `c(Z^{2n}(R)) = π R²` for `R ≥ 0`. -/
  cyl_norm : ∀ R : ℝ, 0 ≤ R → cap (sympCylinder n R) = Real.pi * R ^ 2

/-- **Gromov's Nonsqueezing Theorem (Capacity Obstruction)**:
    Given any normalized symplectic capacity `C`, if the symplectic ball `B^{2n}(r)` embeds
    symplectically into the symplectic cylinder `Z^{2n}(R)` (`r, R ≥ 0`), then `r ≤ R`. -/
theorem gromov_nonsqueezing_from_capacity {n : ℕ} [NeZero n]
    {SympEmbed : Set (PhaseSpace n) → Set (PhaseSpace n) → Prop}
    (C : SymplecticCapacity n SympEmbed) {r R : ℝ} (hr : 0 ≤ r) (hR : 0 ≤ R)
    (hemb : SympEmbed (sympBall n r) (sympCylinder n R)) :
    r ≤ R := by
  have hle : C.cap (sympBall n r) ≤ C.cap (sympCylinder n R) := C.mono hemb
  rw [C.ball_norm r hr, C.cyl_norm R hR] at hle
  have hsq : r ^ 2 ≤ R ^ 2 := le_of_mul_le_mul_left hle Real.pi_pos
  nlinarith

/-!
## Part 3: Robertson–Schrödinger Symplectic Uncertainty & Dimensional Identification of `ħ`
-/

/-- **Quantum Feasibility (Hermitian Positivity `Σ + (i ħ / 2) J ⪰ 0`)**:
    For a 1-mode phase-space covariance matrix `Σ = [[σ_q², c_qp], [c_qp, σ_p²]]` and complex
    test vector `z = (a, b + i d)` (`a, b, d ∈ ℝ`), the Hermitian quadratic form
    `zᴴ (Σ + (i ħ / 2) J) z = σ_q² a² + σ_p² (b² + d²) + 2 c_qp a b - ħ a d` is nonnegative. -/
def IsQuantumFeasibleCov (σq2 σp2 cqp hbar : ℝ) : Prop :=
  ∀ a b d : ℝ, 0 ≤ σq2 * a ^ 2 + σp2 * (b ^ 2 + d ^ 2) + 2 * cqp * a * b - hbar * a * d

/-- **Exact Robertson–Schrödinger Symplectic Determinant Bound**:
    Every quantum-feasible covariance matrix satisfies `det Σ = σ_q² σ_p² - c_qp² ≥ ħ² / 4`. -/
theorem robertson_schrodinger_det_bound {σq2 σp2 cqp hbar : ℝ}
    (hfeas : IsQuantumFeasibleCov σq2 σp2 cqp hbar) :
    hbar ^ 2 / 4 ≤ σq2 * σp2 - cqp ^ 2 := by
  have hσp2_nonneg : 0 ≤ σp2 := by
    have h0 := hfeas 0 1 0
    linarith
  rcases eq_or_lt_of_le hσp2_nonneg with hzero | hpos
  · -- Degenerate case σ_p² = 0 forces both hbar = 0 and c_qp = 0
    subst hzero
    have hh : hbar = 0 := by
      by_contra hne
      have hbad := hfeas 1 0 ((σq2 + 1) / hbar)
      have hsimp : hbar * 1 * ((σq2 + 1) / hbar) = σq2 + 1 := by field_simp [hne]
      linarith
    have hc : cqp = 0 := by
      by_contra hne
      have hbad := hfeas 1 (-(σq2 + 1) / (2 * cqp)) 0
      have hsimp : 2 * cqp * 1 * (-(σq2 + 1) / (2 * cqp)) = -(σq2 + 1) := by field_simp [hne]
      linarith
    simp [hh, hc]
  · -- Non-degenerate case σ_p² > 0: test vector (a, b, d) = (σ_p², -c_qp, ħ / 2)
    have htest := hfeas σp2 (-cqp) (hbar / 2)
    have hfactor : σq2 * σp2 ^ 2 + σp2 * ((-cqp) ^ 2 + (hbar / 2) ^ 2) +
        2 * cqp * σp2 * (-cqp) - hbar * σp2 * (hbar / 2) =
        σp2 * (σq2 * σp2 - cqp ^ 2 - hbar ^ 2 / 4) := by ring
    rw [hfactor] at htest
    have hinner : 0 ≤ σq2 * σp2 - cqp ^ 2 - hbar ^ 2 / 4 :=
      nonneg_of_mul_nonneg_right htest hpos
    linarith

/-- Symplectic capacity (phase-space area `π √(det Σ)`) of the 2D Wigner uncertainty ellipsoid. -/
noncomputable def uncertaintyEllipsoidCapacity (σq2 σp2 cqp : ℝ) : ℝ :=
  Real.pi * Real.sqrt (σq2 * σp2 - cqp ^ 2)

/-- **Symplectic Capacity Uncertainty Floor (`c_symp(E_Σ) ≥ π ħ / 2 = h / 4`)**:
    The symplectic capacity of every quantum-feasible phase-space uncertainty ellipsoid is
    strictly bounded below by `π ħ / 2`. -/
theorem symplectic_capacity_uncertainty_floor {σq2 σp2 cqp hbar : ℝ}
    (hhbar : 0 ≤ hbar) (hfeas : IsQuantumFeasibleCov σq2 σp2 cqp hbar) :
    Real.pi * hbar / 2 ≤ uncertaintyEllipsoidCapacity σq2 σp2 cqp := by
  have hdet := robertson_schrodinger_det_bound hfeas
  have hsqrt : hbar / 2 ≤ Real.sqrt (σq2 * σp2 - cqp ^ 2) := by
    have hsq : (hbar / 2) ^ 2 ≤ σq2 * σp2 - cqp ^ 2 := by linarith
    calc hbar / 2 = Real.sqrt ((hbar / 2) ^ 2) := (Real.sqrt_sq (by linarith)).symm
      _ ≤ Real.sqrt (σq2 * σp2 - cqp ^ 2) := Real.sqrt_le_sqrt hsq
  unfold uncertaintyEllipsoidCapacity
  have hmul := mul_le_mul_of_nonneg_left hsqrt Real.pi_pos.le
  linarith

/-- **Exact Gaussian Saturation**: Every minimum-uncertainty coherent/squeezed Gaussian state
    (`σ_q > 0`, `σ_p = ħ / (2 σ_q)`, `c_qp = 0`) is quantum-feasible and saturates the symplectic
    capacity floor identically (`c_symp(E_Σ) = π ħ / 2`). -/
theorem symplectic_uncertainty_gaussian_saturation {σq hbar : ℝ}
    (hσq : 0 < σq) (hhbar : 0 ≤ hbar) :
    IsQuantumFeasibleCov (σq ^ 2) ((hbar / (2 * σq)) ^ 2) 0 hbar ∧
    uncertaintyEllipsoidCapacity (σq ^ 2) ((hbar / (2 * σq)) ^ 2) 0 = Real.pi * hbar / 2 := by
  have hσq_ne : σq ≠ 0 := ne_of_gt hσq
  refine ⟨fun a b d => ?_, ?_⟩
  · have hident : σq ^ 2 * a ^ 2 + (hbar / (2 * σq)) ^ 2 * (b ^ 2 + d ^ 2) +
        2 * 0 * a * b - hbar * a * d =
        (σq * a - (hbar / (2 * σq)) * d) ^ 2 + (hbar / (2 * σq) * b) ^ 2 := by
      field_simp [hσq_ne]
      ring
    rw [hident]
    positivity
  · unfold uncertaintyEllipsoidCapacity
    have hdet : σq ^ 2 * (hbar / (2 * σq)) ^ 2 - 0 ^ 2 = (hbar / 2) ^ 2 := by
      field_simp [hσq_ne]
      ring
    rw [hdet, Real.sqrt_sq (by linarith)]
    ring

end D0.Geometry.SymplecticCapacityUncertainty
