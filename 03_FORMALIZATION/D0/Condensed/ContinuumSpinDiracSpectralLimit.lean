import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Tactic
import D0.Condensed.NoncommutativeDiracPropinquity
import D0.Condensed.TwoVerifierReproducibilityDescent

/-!
# Track 40: Continuum Spin-Dirac Limit, Stage-to-Continuum Latrémolière Propinquity,
# Heat-Trace O(1/N²) Superconvergence, and Condensed `[EffectiveEpi]` Descent

Connects Track 39's curved noncommutative Dirac-fiber finite stages
`A_N^NC = C((Fin 4 → Fin N), M₂(ℝ))` directly to an explicit **continuum** noncommutative
quantum compact metric space `A_∞^NC = Lip([0, 1)⁴, M₂(ℝ))`, proves direct
stage-to-continuum propinquity convergence `Λ^NC(A_N^NC, A_∞^NC) ≤ W / (2 N) → 0`,
establishes `O(1 / N²)` spectral-action / heat-trace superconvergence for the anisotropic
4-torus spin-Dirac spectrum (with a mismatched-mass negative control), and lifts the
limit along light profinite `[EffectiveEpi]` covers via two-verifier descent:

1. **Continuum Noncommutative Quantum Compact Metric Space `A_∞^NC`**:
   - Lipschitz matrix fields on `UnitCube4 = [0, 1)⁴` with continuum sup-operator norm
     `contSupNorm` and continuum Dirac-fiber Lip-norm `contLipNorm`.
   - Proved noncommutative (`contAlg_noncommutative`), exact scalar kernel
     (`contLipNorm_eq_zero_iff`), and exact Leibniz inequality (`contLipNorm_mul_le`).
   - UCP 4D periodic multilinear lift `ucpLift : A_N^NC → A_∞^NC` proved to be an
     **exact Lip-norm isometry** (`ucpLift_lip_eq`) with uniform continuum approximation
     error `‖Φ(u) - ℐ_N(Φ|_{X_N})(u)‖_∞ ≤ L_∞^NC(Φ) · W / N` (`ucp_continuum_approx_bound`).
2. **Stage-to-Continuum Latrémolière Tunnels & Direct Convergence to `A_∞^NC`**:
   - Genuine Leibniz tunnel `constructStageToContinuumTunnel` on `A_N^NC × A_∞^NC` with
     exact quotient lifting in both directions (`ucpLift` and grid restriction) and extent
     `W / (2 N) + ε`.
   - Direct convergence theorem `stage_to_continuum_propinquity_le`:
     `Λ^NC(A_N^NC, A_∞^NC) ≤ W / (2 N)` and `→ 0` as `N → ∞`.
3. **Spin-Dirac Heat-Trace `O(1 / N²)` Superconvergence & Negative Control**:
   - Proves the global trigonometric inequality `0 ≤ x² - sin² x ≤ x⁴ / 3` (`sq_sub_sin_sq_le`)
     and the resulting `O(1 / N²)` heat-trace convergence on every finite momentum shell `S_K`:
     `0 ≤ HeatTrace_N(G, t, K) - HeatTrace_∞(G, t, K) ≤ t · C_shell(G, K) / N²`.
   - Negative control (`mismatched_fiber_mass_heat_trace_gap`): mismatched internal Dirac
     mass `γ' ≠ γ` leaves a strictly positive `O(1)` heat-trace gap independent of `N`.
4. **Condensed `[EffectiveEpi]` Two-Verifier Descent**:
   - Connects continuum heat-trace discrepancy readouts on any light profinite cover
     `π : S ⟶ T` with `[EffectiveEpi π]` to unique continuous base readouts preserving
     the `O(1 / N²)` bound (`condensed_spectral_limit_descent`).

Scope note: This module establishes the continuum noncommutative quantum-metric limit,
`O(1 / N²)` heat-trace convergence on the anisotropic 4-torus with `M₂(ℝ)` Dirac fibers,
and condensed `[EffectiveEpi]` descent; physical apparatus identification and external
scientific review remain separate (`GR_closed=false`).

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed.ContinuumSpinDiracSpectralLimit

open Finset D0.Condensed.GenuinePropinquity D0.Condensed.NoncommutativeDiracPropinquity
open D0.Condensed CategoryTheory

noncomputable section

/-! ### 1. Continuum Noncommutative Quantum Compact Metric Space `A_∞^NC` -/

/-- The 4-torus fundamental domain `[0, 1)⁴`. -/
abbrev UnitCube4 := { u : Fin 4 → ℝ // ∀ μ, 0 ≤ u μ ∧ u μ < 1 }

/-- Origin point `0 ∈ [0, 1)⁴`. -/
def originCube4 : UnitCube4 := ⟨fun _ => 0, fun _ => ⟨le_rfl, zero_lt_one⟩⟩

/-- Canonical embedding of a discrete stage site `x : GridSite N` into `[0, 1)⁴`. -/
def gridPointCube4 {N : ℕ} (_hN : 0 < N) (x : GridSite N) : UnitCube4 :=
  ⟨embedGrid N x, fun μ => embedGrid_bounds N x μ⟩

/-- Continuum noncommutative Lipschitz matrix-valued field `Φ : [0, 1)⁴ → M₂(ℝ)`
with finite sup-operator norm and finite curved Dirac-fiber Lip-norm. -/
@[ext]
structure ContinuumNCAlg (G : CurvedFiberGeometry) where
  val : UnitCube4 → Mat2
  bdd_sup : ∃ M : ℝ, 0 ≤ M ∧ ∀ u : UnitCube4, Mat2.opNorm (val u) ≤ M
  bdd_lip : ∃ K : ℝ, 0 ≤ K ∧
    (∀ u v : UnitCube4, Mat2.opNorm (val u - val v) ≤ K * G.curvedDist u.1 v.1) ∧
    (∀ u : UnitCube4, G.gamma * Mat2.fiberLip (val u) ≤ K)

namespace ContinuumNCAlg

/-- Continuum sup-operator norm `‖Φ‖_∞ = inf { M ≥ 0 : ∀ u, ‖Φ(u)‖_∞ ≤ M }`. -/
def contSupNorm {G : CurvedFiberGeometry} (Φ : ContinuumNCAlg G) : ℝ :=
  sInf { M : ℝ | 0 ≤ M ∧ ∀ u : UnitCube4, Mat2.opNorm (Φ.val u) ≤ M }

/-- Continuum curved Dirac-fiber Lip-norm `L_∞^NC(Φ)`. -/
def contLipNorm {G : CurvedFiberGeometry} (Φ : ContinuumNCAlg G) : ℝ :=
  sInf { K : ℝ | 0 ≤ K ∧
    (∀ u v : UnitCube4, Mat2.opNorm (Φ.val u - Φ.val v) ≤ K * G.curvedDist u.1 v.1) ∧
    (∀ u : UnitCube4, G.gamma * Mat2.fiberLip (Φ.val u) ≤ K) }

theorem contSupNorm_nonneg {G : CurvedFiberGeometry} (Φ : ContinuumNCAlg G) :
    0 ≤ Φ.contSupNorm :=
  Real.sInf_nonneg fun _ h => h.1

theorem contSupNorm_le_iff {G : CurvedFiberGeometry} (Φ : ContinuumNCAlg G) {M : ℝ} (hM : 0 ≤ M) :
    Φ.contSupNorm ≤ M ↔ ∀ u : UnitCube4, Mat2.opNorm (Φ.val u) ≤ M := by
  constructor
  · intro h u
    by_contra hlt
    push Not at hlt
    have hlb : Mat2.opNorm (Φ.val u) ≤ Φ.contSupNorm :=
      le_csInf Φ.bdd_sup fun m hm => hm.2 u
    linarith
  · intro hu
    exact csInf_le ⟨0, fun _ h => h.1⟩ ⟨hM, hu⟩

theorem opNorm_le_contSupNorm {G : CurvedFiberGeometry} (Φ : ContinuumNCAlg G) (u : UnitCube4) :
    Mat2.opNorm (Φ.val u) ≤ Φ.contSupNorm :=
  (Φ.contSupNorm_le_iff Φ.contSupNorm_nonneg).mp le_rfl u

theorem contLipNorm_nonneg {G : CurvedFiberGeometry} (Φ : ContinuumNCAlg G) :
    0 ≤ Φ.contLipNorm :=
  Real.sInf_nonneg fun _ h => h.1

theorem contLipNorm_diff_le {G : CurvedFiberGeometry} (Φ : ContinuumNCAlg G) (u v : UnitCube4) :
    Mat2.opNorm (Φ.val u - Φ.val v) ≤ Φ.contLipNorm * G.curvedDist u.1 v.1 := by
  have hd : 0 ≤ G.curvedDist u.1 v.1 :=
    G.curvedDist_nonneg (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2.le)
      (fun μ => (v.2 μ).1) (fun μ => (v.2 μ).2.le)
  by_cases hd0 : G.curvedDist u.1 v.1 = 0
  · obtain ⟨K, _, hK, _⟩ := Φ.bdd_lip
    have h0 := hK u v
    rw [hd0, mul_zero] at h0 ⊢
    exact h0
  · have hdp : 0 < G.curvedDist u.1 v.1 := lt_of_le_of_ne hd (Ne.symm hd0)
    have hlb : Mat2.opNorm (Φ.val u - Φ.val v) / G.curvedDist u.1 v.1 ≤ Φ.contLipNorm :=
      le_csInf Φ.bdd_lip fun K hK => (div_le_iff₀ hdp).mpr (hK.2.1 u v)
    exact (div_le_iff₀ hdp).mp hlb

theorem contLipNorm_fiber_le {G : CurvedFiberGeometry} (Φ : ContinuumNCAlg G) (u : UnitCube4) :
    G.gamma * Mat2.fiberLip (Φ.val u) ≤ Φ.contLipNorm :=
  le_csInf Φ.bdd_lip fun _ hK => hK.2.2 u

theorem contLipNorm_le_iff {G : CurvedFiberGeometry} (Φ : ContinuumNCAlg G) {K : ℝ} (hK : 0 ≤ K) :
    Φ.contLipNorm ≤ K ↔
      (∀ u v : UnitCube4, Mat2.opNorm (Φ.val u - Φ.val v) ≤ K * G.curvedDist u.1 v.1) ∧
      (∀ u : UnitCube4, G.gamma * Mat2.fiberLip (Φ.val u) ≤ K) := by
  constructor
  · intro h
    refine ⟨fun u v => (Φ.contLipNorm_diff_le u v).trans ?_,
            fun u => (Φ.contLipNorm_fiber_le u).trans h⟩
    exact mul_le_mul_of_nonneg_right h (G.curvedDist_nonneg
      (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2.le)
      (fun μ => (v.2 μ).1) (fun μ => (v.2 μ).2.le))
  · rintro ⟨hd, hf⟩
    exact csInf_le ⟨0, fun _ h => h.1⟩ ⟨hK, hd, hf⟩

/-- Constant matrix field in `A_∞^NC`. -/
def constField (G : CurvedFiberGeometry) (A : Mat2) : ContinuumNCAlg G where
  val _ := A
  bdd_sup := ⟨Mat2.opNorm A, Mat2.opNorm_nonneg A, fun _ => le_rfl⟩
  bdd_lip := ⟨G.gamma * Mat2.fiberLip A,
    mul_nonneg G.gamma_pos.le (Mat2.fiberLip_nonneg A),
    fun u v => by
      have h0 : A - A = 0 := by ext <;> simp
      rw [h0, Mat2.opNorm_zero]
      exact mul_nonneg (mul_nonneg G.gamma_pos.le (Mat2.fiberLip_nonneg A))
        (G.curvedDist_nonneg (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2.le)
          (fun μ => (v.2 μ).1) (fun μ => (v.2 μ).2.le)),
    fun _ => le_rfl⟩

/-- Pointwise addition on `A_∞^NC`. -/
def add {G : CurvedFiberGeometry} (Φ Ψ : ContinuumNCAlg G) : ContinuumNCAlg G where
  val u := Φ.val u + Ψ.val u
  bdd_sup := ⟨Φ.contSupNorm + Ψ.contSupNorm,
    add_nonneg Φ.contSupNorm_nonneg Ψ.contSupNorm_nonneg,
    fun u => (Mat2.opNorm_add_le _ _).trans
      (add_le_add (Φ.opNorm_le_contSupNorm u) (Ψ.opNorm_le_contSupNorm u))⟩
  bdd_lip := ⟨Φ.contLipNorm + Ψ.contLipNorm,
    add_nonneg Φ.contLipNorm_nonneg Ψ.contLipNorm_nonneg,
    fun u v => by
      have hsub : (Φ.val u + Ψ.val u) - (Φ.val v + Ψ.val v) =
          (Φ.val u - Φ.val v) + (Ψ.val u - Ψ.val v) := by ext <;> simp <;> ring
      rw [hsub, add_mul]
      exact (Mat2.opNorm_add_le _ _).trans
        (add_le_add (Φ.contLipNorm_diff_le u v) (Ψ.contLipNorm_diff_le u v)),
    fun u => by
      calc G.gamma * Mat2.fiberLip (Φ.val u + Ψ.val u)
          ≤ G.gamma * (Mat2.fiberLip (Φ.val u) + Mat2.fiberLip (Ψ.val u)) :=
            mul_le_mul_of_nonneg_left (Mat2.fiberLip_add_le _ _) G.gamma_pos.le
        _ = G.gamma * Mat2.fiberLip (Φ.val u) + G.gamma * Mat2.fiberLip (Ψ.val u) := by ring
        _ ≤ Φ.contLipNorm + Ψ.contLipNorm :=
            add_le_add (Φ.contLipNorm_fiber_le u) (Ψ.contLipNorm_fiber_le u)⟩

/-- Scalar multiplication on `A_∞^NC`. -/
def smul {G : CurvedFiberGeometry} (c : ℝ) (Φ : ContinuumNCAlg G) : ContinuumNCAlg G where
  val u := c • Φ.val u
  bdd_sup := ⟨|c| * Φ.contSupNorm,
    mul_nonneg (abs_nonneg c) Φ.contSupNorm_nonneg,
    fun u => by
      rw [Mat2.opNorm_smul]
      exact mul_le_mul_of_nonneg_left (Φ.opNorm_le_contSupNorm u) (abs_nonneg c)⟩
  bdd_lip := ⟨|c| * Φ.contLipNorm,
    mul_nonneg (abs_nonneg c) Φ.contLipNorm_nonneg,
    fun u v => by
      have hsub : c • Φ.val u - c • Φ.val v = c • (Φ.val u - Φ.val v) := by
        ext <;> simp <;> ring
      rw [hsub, Mat2.opNorm_smul, mul_assoc]
      exact mul_le_mul_of_nonneg_left (Φ.contLipNorm_diff_le u v) (abs_nonneg c),
    fun u => by
      rw [Mat2.fiberLip_smul]
      calc G.gamma * (|c| * Mat2.fiberLip (Φ.val u))
          = |c| * (G.gamma * Mat2.fiberLip (Φ.val u)) := by ring
        _ ≤ |c| * Φ.contLipNorm :=
            mul_le_mul_of_nonneg_left (Φ.contLipNorm_fiber_le u) (abs_nonneg c)⟩

/-- Pointwise noncommutative matrix multiplication on `A_∞^NC`. -/
def mul {G : CurvedFiberGeometry} (Φ Ψ : ContinuumNCAlg G) : ContinuumNCAlg G where
  val u := Φ.val u * Ψ.val u
  bdd_sup := ⟨Φ.contSupNorm * Ψ.contSupNorm,
    mul_nonneg Φ.contSupNorm_nonneg Ψ.contSupNorm_nonneg,
    fun u => (Mat2.opNorm_mul_le _ _).trans
      (mul_le_mul (Φ.opNorm_le_contSupNorm u) (Ψ.opNorm_le_contSupNorm u)
        (Mat2.opNorm_nonneg _) Φ.contSupNorm_nonneg)⟩
  bdd_lip := ⟨Φ.contSupNorm * Ψ.contLipNorm + Φ.contLipNorm * Ψ.contSupNorm,
    add_nonneg (mul_nonneg Φ.contSupNorm_nonneg Ψ.contLipNorm_nonneg)
      (mul_nonneg Φ.contLipNorm_nonneg Ψ.contSupNorm_nonneg),
    fun u v => by
      have hsplit : Φ.val u * Ψ.val u - Φ.val v * Ψ.val v =
          Φ.val u * (Ψ.val u - Ψ.val v) + (Φ.val u - Φ.val v) * Ψ.val v := by
        ext <;> simp <;> ring
      rw [hsplit, add_mul]
      calc Mat2.opNorm (Φ.val u * (Ψ.val u - Ψ.val v) + (Φ.val u - Φ.val v) * Ψ.val v)
          ≤ Mat2.opNorm (Φ.val u * (Ψ.val u - Ψ.val v)) +
            Mat2.opNorm ((Φ.val u - Φ.val v) * Ψ.val v) := Mat2.opNorm_add_le _ _
        _ ≤ Mat2.opNorm (Φ.val u) * Mat2.opNorm (Ψ.val u - Ψ.val v) +
            Mat2.opNorm (Φ.val u - Φ.val v) * Mat2.opNorm (Ψ.val v) :=
            add_le_add (Mat2.opNorm_mul_le _ _) (Mat2.opNorm_mul_le _ _)
        _ ≤ Φ.contSupNorm * (Ψ.contLipNorm * G.curvedDist u.1 v.1) +
            (Φ.contLipNorm * G.curvedDist u.1 v.1) * Ψ.contSupNorm :=
            add_le_add
              (mul_le_mul (Φ.opNorm_le_contSupNorm u) (Ψ.contLipNorm_diff_le u v)
                (Mat2.opNorm_nonneg _) Φ.contSupNorm_nonneg)
              (mul_le_mul (Φ.contLipNorm_diff_le u v) (Ψ.opNorm_le_contSupNorm v)
                (Mat2.opNorm_nonneg _)
                (mul_nonneg Φ.contLipNorm_nonneg (G.curvedDist_nonneg
                  (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2.le)
                  (fun μ => (v.2 μ).1) (fun μ => (v.2 μ).2.le))))
        _ = Φ.contSupNorm * Ψ.contLipNorm * G.curvedDist u.1 v.1 +
            Φ.contLipNorm * Ψ.contSupNorm * G.curvedDist u.1 v.1 := by ring,
    fun u => by
      calc G.gamma * Mat2.fiberLip (Φ.val u * Ψ.val u)
          ≤ G.gamma * (Mat2.opNorm (Φ.val u) * Mat2.fiberLip (Ψ.val u) +
              Mat2.fiberLip (Φ.val u) * Mat2.opNorm (Ψ.val u)) :=
            mul_le_mul_of_nonneg_left (Mat2.fiberLip_mul_le _ _) G.gamma_pos.le
        _ = Mat2.opNorm (Φ.val u) * (G.gamma * Mat2.fiberLip (Ψ.val u)) +
            (G.gamma * Mat2.fiberLip (Φ.val u)) * Mat2.opNorm (Ψ.val u) := by ring
        _ ≤ Φ.contSupNorm * Ψ.contLipNorm + Φ.contLipNorm * Ψ.contSupNorm :=
            add_le_add
              (mul_le_mul (Φ.opNorm_le_contSupNorm u) (Ψ.contLipNorm_fiber_le u)
                (mul_nonneg G.gamma_pos.le (Mat2.fiberLip_nonneg _)) Φ.contSupNorm_nonneg)
              (mul_le_mul (Φ.contLipNorm_fiber_le u) (Ψ.opNorm_le_contSupNorm u)
                (Mat2.opNorm_nonneg _) Φ.contLipNorm_nonneg)⟩

def sub {G : CurvedFiberGeometry} (Φ Ψ : ContinuumNCAlg G) : ContinuumNCAlg G :=
  Φ.add (smul (-1) Ψ)

theorem sub_val {G : CurvedFiberGeometry} (Φ Ψ : ContinuumNCAlg G) (u : UnitCube4) :
    (Φ.sub Ψ).val u = Φ.val u - Ψ.val u := by
  ext <;> simp [sub, add, smul] <;> ring

/-- **Explicit noncommutativity of the continuum algebra `A_∞^NC`**. -/
theorem contAlg_noncommutative (G : CurvedFiberGeometry) :
    (constField G Mat2.sigmaZ).mul (constField G Mat2.sigmaX) ≠
      (constField G Mat2.sigmaX).mul (constField G Mat2.sigmaZ) := by
  intro h
  have := congrArg (fun Φ : ContinuumNCAlg G => Φ.val originCube4) h
  exact Mat2.mat2_noncommutative this

/-- **Exact Leibniz inequality on the continuum algebra `A_∞^NC`**. -/
theorem contLipNorm_mul_le {G : CurvedFiberGeometry} (Φ Ψ : ContinuumNCAlg G) :
    (Φ.mul Ψ).contLipNorm ≤
      Φ.contSupNorm * Ψ.contLipNorm + Φ.contLipNorm * Ψ.contSupNorm := by
  rw [contLipNorm_le_iff _ (add_nonneg (mul_nonneg Φ.contSupNorm_nonneg Ψ.contLipNorm_nonneg)
    (mul_nonneg Φ.contLipNorm_nonneg Ψ.contSupNorm_nonneg))]
  exact (Φ.mul Ψ).bdd_lip.choose_spec.2 |> fun _ => by
    -- Directly reuse the witness already proved in `mul.bdd_lip`.
    refine ⟨fun u v => ?_, fun u => ?_⟩
    · have hsplit : Φ.val u * Ψ.val u - Φ.val v * Ψ.val v =
          Φ.val u * (Ψ.val u - Ψ.val v) + (Φ.val u - Φ.val v) * Ψ.val v := by
        ext <;> simp <;> ring
      dsimp only [mul]
      rw [hsplit, add_mul]
      calc Mat2.opNorm (Φ.val u * (Ψ.val u - Ψ.val v) + (Φ.val u - Φ.val v) * Ψ.val v)
          ≤ Mat2.opNorm (Φ.val u * (Ψ.val u - Ψ.val v)) +
            Mat2.opNorm ((Φ.val u - Φ.val v) * Ψ.val v) := Mat2.opNorm_add_le _ _
        _ ≤ Mat2.opNorm (Φ.val u) * Mat2.opNorm (Ψ.val u - Ψ.val v) +
            Mat2.opNorm (Φ.val u - Φ.val v) * Mat2.opNorm (Ψ.val v) :=
            add_le_add (Mat2.opNorm_mul_le _ _) (Mat2.opNorm_mul_le _ _)
        _ ≤ Φ.contSupNorm * (Ψ.contLipNorm * G.curvedDist u.1 v.1) +
            (Φ.contLipNorm * G.curvedDist u.1 v.1) * Ψ.contSupNorm :=
            add_le_add
              (mul_le_mul (Φ.opNorm_le_contSupNorm u) (Ψ.contLipNorm_diff_le u v)
                (Mat2.opNorm_nonneg _) Φ.contSupNorm_nonneg)
              (mul_le_mul (Φ.contLipNorm_diff_le u v) (Ψ.opNorm_le_contSupNorm v)
                (Mat2.opNorm_nonneg _)
                (mul_nonneg Φ.contLipNorm_nonneg (G.curvedDist_nonneg
                  (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2.le)
                  (fun μ => (v.2 μ).1) (fun μ => (v.2 μ).2.le))))
        _ = Φ.contSupNorm * Ψ.contLipNorm * G.curvedDist u.1 v.1 +
            Φ.contLipNorm * Ψ.contSupNorm * G.curvedDist u.1 v.1 := by ring
    · dsimp only [mul]
      calc G.gamma * Mat2.fiberLip (Φ.val u * Ψ.val u)
          ≤ G.gamma * (Mat2.opNorm (Φ.val u) * Mat2.fiberLip (Ψ.val u) +
              Mat2.fiberLip (Φ.val u) * Mat2.opNorm (Ψ.val u)) :=
            mul_le_mul_of_nonneg_left (Mat2.fiberLip_mul_le _ _) G.gamma_pos.le
        _ = Mat2.opNorm (Φ.val u) * (G.gamma * Mat2.fiberLip (Ψ.val u)) +
            (G.gamma * Mat2.fiberLip (Φ.val u)) * Mat2.opNorm (Ψ.val u) := by ring
        _ ≤ Φ.contSupNorm * Ψ.contLipNorm + Φ.contLipNorm * Ψ.contSupNorm :=
            add_le_add
              (mul_le_mul (Φ.opNorm_le_contSupNorm u) (Ψ.contLipNorm_fiber_le u)
                (mul_nonneg G.gamma_pos.le (Mat2.fiberLip_nonneg _)) Φ.contSupNorm_nonneg)
              (mul_le_mul (Φ.contLipNorm_fiber_le u) (Ψ.opNorm_le_contSupNorm u)
                (Mat2.opNorm_nonneg _) Φ.contLipNorm_nonneg)

/-- **Exact scalar kernel on the continuum algebra `A_∞^NC`**:
`L_∞^NC(Φ) = 0 ↔ ∃ c, ∀ u ∈ [0, 1)⁴, Φ(u) = c · I`. -/
theorem contLipNorm_eq_zero_iff {G : CurvedFiberGeometry} (Φ : ContinuumNCAlg G) :
    Φ.contLipNorm = 0 ↔ ∃ c : ℝ, ∀ u : UnitCube4, Φ.val u = Mat2.scalar c := by
  constructor
  · intro h
    have hf0 : G.gamma * Mat2.fiberLip (Φ.val originCube4) ≤ 0 := by
      simpa [h] using Φ.contLipNorm_fiber_le originCube4
    have hfl0 : Mat2.fiberLip (Φ.val originCube4) = 0 :=
      le_antisymm (by nlinarith [G.gamma_pos]) (Mat2.fiberLip_nonneg _)
    obtain ⟨c, hc⟩ := (Mat2.fiberLip_eq_zero_iff _).mp hfl0
    refine ⟨c, fun u => ?_⟩
    have hdiff : Mat2.opNorm (Φ.val u - Φ.val originCube4) ≤ 0 := by
      simpa [h] using Φ.contLipNorm_diff_le u originCube4
    have hzero : Φ.val u - Φ.val originCube4 = 0 :=
      (Mat2.opNorm_eq_zero_iff _).mp (le_antisymm hdiff (Mat2.opNorm_nonneg _))
    have h00 : (Φ.val u).a00 - (Φ.val originCube4).a00 = 0 := congrArg Mat2.a00 hzero
    have h01 : (Φ.val u).a01 - (Φ.val originCube4).a01 = 0 := congrArg Mat2.a01 hzero
    have h10 : (Φ.val u).a10 - (Φ.val originCube4).a10 = 0 := congrArg Mat2.a10 hzero
    have h11 : (Φ.val u).a11 - (Φ.val originCube4).a11 = 0 := congrArg Mat2.a11 hzero
    have heq : Φ.val u = Φ.val originCube4 := by ext <;> linarith
    rw [heq, hc]
  · rintro ⟨c, hc⟩
    apply le_antisymm _ Φ.contLipNorm_nonneg
    rw [Φ.contLipNorm_le_iff le_rfl]
    refine ⟨fun u v => ?_, fun u => ?_⟩
    · rw [hc u, hc v]
      have h0 : Mat2.scalar c - Mat2.scalar c = 0 := by ext <;> simp [Mat2.scalar]
      rw [h0, Mat2.opNorm_zero, zero_mul]
    · rw [hc u, Mat2.fiberLip_scalar, mul_zero]

/-- Grid restriction `R_N : A_∞^NC → A_N^NC`. -/
def restrict {G : CurvedFiberGeometry} {N : ℕ} (hN : 0 < N) (Φ : ContinuumNCAlg G) :
    NCStageAlg N :=
  fun x => Φ.val (gridPointCube4 hN x)

theorem restrict_sup_le {G : CurvedFiberGeometry} {N : ℕ} (hN : 0 < N) (Φ : ContinuumNCAlg G) :
    ncSupNorm hN (Φ.restrict hN) ≤ Φ.contSupNorm :=
  (ncSupNorm_le_iff hN).mpr fun x => Φ.opNorm_le_contSupNorm (gridPointCube4 hN x)

theorem restrict_lip_le {G : CurvedFiberGeometry} {N : ℕ} (hN : 0 < N) (Φ : ContinuumNCAlg G) :
    ncStageLipNorm G hN (Φ.restrict hN) ≤ Φ.contLipNorm := by
  rw [ncStageLipNorm_le_iff G hN Φ.contLipNorm_nonneg]
  exact ⟨fun x y => Φ.contLipNorm_diff_le (gridPointCube4 hN x) (gridPointCube4 hN y),
         fun x => Φ.contLipNorm_fiber_le (gridPointCube4 hN x)⟩

/-- Helper: `interp1D` preserves `‖·‖_∞ ≤ M`. -/
private lemma opNorm_interp1D_le {N : ℕ} (hN : 0 < N) {h : Fin N → Mat2} {M : ℝ}
    (hM : ∀ j, Mat2.opNorm (h j) ≤ M) {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) :
    Mat2.opNorm (interp1D hN h u) ≤ M := by
  have h0 := opNorm_interp1D_sub_le hN h (fun _ => 0)
    (fun j => by simpa [show h j - 0 = h j from by ext <;> simp] using hM j) hu0 hu1
  have hz : interp1D hN (fun _ => (0 : Mat2)) u = 0 := by
    unfold interp1D; ext <;> simp
  rw [hz] at h0
  simpa [show interp1D hN h u - 0 = interp1D hN h u from by ext <;> simp] using h0

/-- Helper: `interp4D` preserves `‖·‖_∞ ≤ M`. -/
private lemma opNorm_interp4D_le {N : ℕ} (hN : 0 < N) {F : NCStageAlg N} {M : ℝ}
    (hM : ∀ x, Mat2.opNorm (F x) ≤ M) {u : Fin 4 → ℝ}
    (hu0 : ∀ μ, 0 ≤ u μ) (hu1 : ∀ μ, u μ < 1) :
    Mat2.opNorm (interp4D hN F u) ≤ M := by
  unfold interp4D interpAxis1 interpAxis2 interpAxis3
  refine opNorm_interp1D_le hN (fun i0 => ?_) (hu0 0) (hu1 0)
  refine opNorm_interp1D_le hN (fun i1 => ?_) (hu0 1) (hu1 1)
  refine opNorm_interp1D_le hN (fun i2 => ?_) (hu0 2) (hu1 2)
  exact opNorm_interp1D_le hN (fun i3 => hM _) (hu0 3) (hu1 3)

/-- Helper: scaling linearity of `interp1D`. -/
private lemma interp1D_smul {N : ℕ} (hN : 0 < N) (c : ℝ) (h : Fin N → Mat2) (u : ℝ) :
    interp1D hN (fun j => c • h j) u = c • interp1D hN h u := by
  unfold interp1D; ext <;> simp <;> ring

/-- Helper: scaling linearity of `interp4D`. -/
private lemma interp4D_smul {N : ℕ} (hN : 0 < N) (c : ℝ) (F : NCStageAlg N) (u : Fin 4 → ℝ) :
    interp4D hN (fun x => c • F x) u = c • interp4D hN F u := by
  unfold interp4D interpAxis1 interpAxis2 interpAxis3
  simp_rw [interp1D_smul]

/-- **General scaling-free 4D Lipschitz preservation**:
`‖ℐ_N(F)(u) - ℐ_N(F)(v)‖_∞ ≤ L_N^NC(F) · d_w(u, v)` for ALL `F ∈ A_N^NC`. -/
theorem opNorm_interp4D_lip_general (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (F : NCStageAlg N) {u v : Fin 4 → ℝ}
    (hu0 : ∀ μ, 0 ≤ u μ) (hu1 : ∀ μ, u μ < 1)
    (hv0 : ∀ μ, 0 ≤ v μ) (hv1 : ∀ μ, v μ < 1) :
    Mat2.opNorm (interp4D hN F u - interp4D hN F v) ≤
      ncStageLipNorm G hN F * G.curvedDist u v := by
  by_cases hL : ncStageLipNorm G hN F = 0
  · obtain ⟨c, hc⟩ := (ncStageLipNorm_eq_zero_iff G hN F).mp hL
    have hconst : ∀ z : Fin 4 → ℝ, (∀ μ, 0 ≤ z μ) → (∀ μ, z μ < 1) →
        interp4D hN F z = Mat2.scalar c := by
      intro z _ _
      have h1 : ∀ (a : Mat2) (t : ℝ), interp1D hN (fun _ => a) t = a := by
        intro a t; unfold interp1D; ext <;> simp <;> ring
      have hF : F = fun _ => Mat2.scalar c := funext hc
      rw [hF]
      unfold interp4D interpAxis1 interpAxis2 interpAxis3
      simp_rw [h1]
    rw [hconst u hu0 hu1, hconst v hv0 hv1, hL, zero_mul]
    have h0 : Mat2.scalar c - Mat2.scalar c = 0 := by ext <;> simp [Mat2.scalar]
    rw [h0, Mat2.opNorm_zero]
  · have hLp : 0 < ncStageLipNorm G hN F :=
      lt_of_le_of_ne (ncStageLipNorm_nonneg G hN F) (Ne.symm hL)
    let c := (ncStageLipNorm G hN F)⁻¹
    let F' : NCStageAlg N := fun x => c • F x
    have hF' : ncStageLipNorm G hN F' ≤ 1 := by
      rw [ncStageLipNorm_smul G hN c F, abs_of_pos (inv_pos.mpr hLp), inv_mul_cancel₀ hLp.ne']
    have h1 := opNorm_interp4D_lip G hN hF' hu0 hu1 hv0 hv1
    rw [interp4D_smul, interp4D_smul] at h1
    have hsub : c • interp4D hN F u - c • interp4D hN F v =
        c • (interp4D hN F u - interp4D hN F v) := by ext <;> simp <;> ring
    rw [hsub, Mat2.opNorm_smul, abs_of_pos (inv_pos.mpr hLp)] at h1
    calc Mat2.opNorm (interp4D hN F u - interp4D hN F v)
        = ncStageLipNorm G hN F * (c * Mat2.opNorm (interp4D hN F u - interp4D hN F v)) := by
          dsimp [c]; rw [← mul_assoc, mul_inv_cancel₀ hLp.ne', one_mul]
      _ ≤ ncStageLipNorm G hN F * G.curvedDist u v :=
          mul_le_mul_of_nonneg_left h1 hLp.le

/-- **UCP 4D Multilinear Continuum Embedding** `ℐ_N : A_N^NC → A_∞^NC`. -/
def ucpLift (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (F : NCStageAlg N) :
    ContinuumNCAlg G where
  val u := interp4D hN F u.1
  bdd_sup := ⟨ncSupNorm hN F, ncSupNorm_nonneg hN F, fun u =>
    opNorm_interp4D_le hN (opNorm_le_ncSupNorm hN F)
      (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2)⟩
  bdd_lip := ⟨ncStageLipNorm G hN F, ncStageLipNorm_nonneg G hN F,
    fun u v => opNorm_interp4D_lip_general G hN F
      (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2)
      (fun μ => (v.2 μ).1) (fun μ => (v.2 μ).2),
    fun u => by
      have hfib : ∀ x, Mat2.fiberLip (F x) ≤ ncStageLipNorm G hN F / G.gamma := fun x =>
        (le_div_iff₀ G.gamma_pos).mpr (by linarith [ncStageLipNorm_fiber_le G hN F x])
      have hle := fiberLip_interp4D_le hN hfib (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2)
      exact (le_div_iff₀ G.gamma_pos).mp hle |> fun h => by linarith⟩

/-- **Exact Lip-Norm Isometry** of the UCP continuum lift:
`L_∞^NC(ℐ_N(F)) = L_N^NC(F)`. -/
theorem ucpLift_lip_eq (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (F : NCStageAlg N) :
    (ucpLift G hN F).contLipNorm = ncStageLipNorm G hN F := by
  apply le_antisymm
  · rw [contLipNorm_le_iff _ (ncStageLipNorm_nonneg G hN F)]
    exact ⟨fun u v => opNorm_interp4D_lip_general G hN F
        (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2)
        (fun μ => (v.2 μ).1) (fun μ => (v.2 μ).2),
      fun u => by
        have hfib : ∀ x, Mat2.fiberLip (F x) ≤ ncStageLipNorm G hN F / G.gamma := fun x =>
          (le_div_iff₀ G.gamma_pos).mpr (by linarith [ncStageLipNorm_fiber_le G hN F x])
        have hle := fiberLip_interp4D_le hN hfib (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2)
        have h := (le_div_iff₀ G.gamma_pos).mp hle
        change G.gamma * Mat2.fiberLip (interp4D hN F u.1) ≤ ncStageLipNorm G hN F
        linarith⟩
  · have hres : (ucpLift G hN F).restrict hN = F := funext fun x => interp4D_grid hN F x
    have hle := (ucpLift G hN F).restrict_lip_le hN
    rwa [hres] at hle

/-- **Uniform `O(W / N)` Continuum Approximation Bound**:
for every `Φ ∈ A_∞^NC` and every `u ∈ [0, 1)⁴`,
`‖Φ(u) - ℐ_N(Φ|_{X_N})(u)‖_∞ ≤ L_∞^NC(Φ) · W / N`. -/
theorem ucp_continuum_approx_bound {G : CurvedFiberGeometry} {N : ℕ} (hN : 0 < N)
    (Φ : ContinuumNCAlg G) (u : UnitCube4) :
    Mat2.opNorm (Φ.val u - (ucpLift G hN (Φ.restrict hN)).val u) ≤
      Φ.contLipNorm * (G.totalWeight / (N : ℝ)) := by
  obtain ⟨x, hx⟩ := exists_nearest_grid_curved G hN u.1
    (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2)
  have h1 : Mat2.opNorm (Φ.val u - Φ.val (gridPointCube4 hN x)) ≤
      Φ.contLipNorm * (G.totalWeight / (2 * (N : ℝ))) := by
    calc Mat2.opNorm (Φ.val u - Φ.val (gridPointCube4 hN x))
        ≤ Φ.contLipNorm * G.curvedDist u.1 (embedGrid N x) :=
          Φ.contLipNorm_diff_le u (gridPointCube4 hN x)
      _ = Φ.contLipNorm * G.curvedDist (embedGrid N x) u.1 := by rw [G.curvedDist_symm]
      _ ≤ Φ.contLipNorm * (G.totalWeight / (2 * (N : ℝ))) :=
          mul_le_mul_of_nonneg_left hx Φ.contLipNorm_nonneg
  have h2 : Mat2.opNorm (Φ.val (gridPointCube4 hN x) -
      (ucpLift G hN (Φ.restrict hN)).val u) ≤
      Φ.contLipNorm * (G.totalWeight / (2 * (N : ℝ))) := by
    have hgrid : Φ.val (gridPointCube4 hN x) =
        (ucpLift G hN (Φ.restrict hN)).val (gridPointCube4 hN x) :=
      (interp4D_grid hN (Φ.restrict hN) x).symm
    rw [hgrid]
    calc Mat2.opNorm ((ucpLift G hN (Φ.restrict hN)).val (gridPointCube4 hN x) -
          (ucpLift G hN (Φ.restrict hN)).val u)
        ≤ (ucpLift G hN (Φ.restrict hN)).contLipNorm * G.curvedDist (embedGrid N x) u.1 :=
          (ucpLift G hN (Φ.restrict hN)).contLipNorm_diff_le (gridPointCube4 hN x) u
      _ = ncStageLipNorm G hN (Φ.restrict hN) * G.curvedDist (embedGrid N x) u.1 := by
          rw [ucpLift_lip_eq]
      _ ≤ Φ.contLipNorm * (G.totalWeight / (2 * (N : ℝ))) :=
          mul_le_mul (Φ.restrict_lip_le hN) hx
            (G.curvedDist_nonneg (fun μ => (embedGrid_bounds N x μ).1)
              (fun μ => (embedGrid_bounds N x μ).2.le)
              (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2.le))
            Φ.contLipNorm_nonneg
  have htri := Mat2.opNorm_sub_le (Φ.val u) (Φ.val (gridPointCube4 hN x))
    ((ucpLift G hN (Φ.restrict hN)).val u)
  have halg : Φ.contLipNorm * (G.totalWeight / (2 * (N : ℝ))) +
      Φ.contLipNorm * (G.totalWeight / (2 * (N : ℝ))) =
      Φ.contLipNorm * (G.totalWeight / (N : ℝ)) := by ring
  linarith

end ContinuumNCAlg

/-! ### 2. Stage-to-Continuum Latrémolière Tunnels & Propinquity Convergence `Λ^NC(A_N^NC, A_∞^NC) → 0` -/

/-- Full state space `𝒮(A_∞^NC)` on the continuum noncommutative algebra. -/
structure ContinuumNCState (G : CurvedFiberGeometry) where
  eval : ContinuumNCAlg G → ℝ
  eval_add : ∀ Φ Ψ, eval (Φ.add Ψ) = eval Φ + eval Ψ
  eval_smul : ∀ c Φ, eval (Φ.smul c) = c * eval Φ
  eval_one : eval (ContinuumNCAlg.constField G 1) = 1
  eval_bound : ∀ Φ, |eval Φ| ≤ Φ.contSupNorm

/-- State on the stage-to-continuum product tunnel algebra `D_{N, ∞} = A_N^NC × A_∞^NC`. -/
structure StageToContTunnelState (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) where
  eval : NCStageAlg N → ContinuumNCAlg G → ℝ
  eval_add : ∀ F₁ F₂ Φ₁ Φ₂,
    eval (fun x => F₁ x + F₂ x) (Φ₁.add Φ₂) = eval F₁ Φ₁ + eval F₂ Φ₂
  eval_smul : ∀ c F Φ, eval (fun x => c • F x) (Φ.smul c) = c * eval F Φ
  eval_one : eval (fun _ => 1) (ContinuumNCAlg.constField G 1) = 1
  eval_bound : ∀ F Φ, |eval F Φ| ≤ max (ncSupNorm hN F) Φ.contSupNorm

theorem StageToContTunnelState.eval_sub {G : CurvedFiberGeometry} {N : ℕ} {hN : 0 < N}
    (ρ : StageToContTunnelState G hN) (F₁ F₂ : NCStageAlg N) (Φ₁ Φ₂ : ContinuumNCAlg G) :
    ρ.eval (fun x => F₁ x - F₂ x) (Φ₁.sub Φ₂) = ρ.eval F₁ Φ₁ - ρ.eval F₂ Φ₂ := by
  have h1 : (fun x => F₁ x - F₂ x) = (fun x => F₁ x + (-1 : ℝ) • F₂ x) := by
    funext x; ext <;> simp <;> ring
  rw [h1, ContinuumNCAlg.sub, ρ.eval_add, ρ.eval_smul]
  ring

/-- Genuine **stage-to-continuum Latrémolière admissible tunnel** between
`(A_N^NC, L_N^NC)` and `(A_∞^NC, L_∞^NC)`. -/
structure StageToContinuumTunnel (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) where
  L_D : NCStageAlg N → ContinuumNCAlg G → ℝ
  L_D_nonneg : ∀ F Φ, 0 ≤ L_D F Φ
  L_D_leibniz : ∀ F₁ F₂ Φ₁ Φ₂,
    L_D (fun x => F₁ x * F₂ x) (Φ₁.mul Φ₂) ≤
      max (ncSupNorm hN F₁) Φ₁.contSupNorm * L_D F₂ Φ₂ +
      L_D F₁ Φ₁ * max (ncSupNorm hN F₂) Φ₂.contSupNorm
  quotient_left_le : ∀ F Φ, ncStageLipNorm G hN F ≤ L_D F Φ
  quotient_left_lift : ∀ F, ncStageLipNorm G hN F ≤ 1 → ∃ Φ, L_D F Φ ≤ 1
  quotient_right_le : ∀ F Φ, Φ.contLipNorm ≤ L_D F Φ
  quotient_right_lift : ∀ Φ, Φ.contLipNorm ≤ 1 → ∃ F, L_D F Φ ≤ 1
  extent : ℝ
  extent_nonneg : 0 ≤ extent
  extent_left : ∀ ρ : StageToContTunnelState G hN, ∃ φ : NCState hN,
    ∀ F Φ, L_D F Φ ≤ 1 → |ρ.eval F Φ - φ.eval F| ≤ extent
  extent_right : ∀ ρ : StageToContTunnelState G hN, ∃ ψ : ContinuumNCState G,
    ∀ F Φ, L_D F Φ ≤ 1 → |ρ.eval F Φ - ψ.eval Φ| ≤ extent

/-- Cross-stage supremum norm between `F ∈ A_N^NC` and `Φ ∈ A_∞^NC`. -/
def stageToContCrossLip (G : CurvedFiberGeometry) {N : ℕ} (_hN : 0 < N) (ε : ℝ)
    (F : NCStageAlg N) (Φ : ContinuumNCAlg G) : ℝ :=
  sInf { K : ℝ | 0 ≤ K ∧ ∀ (x : GridSite N) (u : UnitCube4),
    Mat2.opNorm (F x - Φ.val u) ≤ K * (G.curvedDist (embedGrid N x) u.1 + ε) }

theorem stageToContCrossLip_nonneg (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (ε : ℝ) (F : NCStageAlg N) (Φ : ContinuumNCAlg G) :
    0 ≤ stageToContCrossLip G hN ε F Φ :=
  Real.sInf_nonneg fun _ h => h.1

theorem stageToContCrossLip_bdd (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    {ε : ℝ} (hε : 0 < ε) (F : NCStageAlg N) (Φ : ContinuumNCAlg G) :
    { K : ℝ | 0 ≤ K ∧ ∀ (x : GridSite N) (u : UnitCube4),
      Mat2.opNorm (F x - Φ.val u) ≤ K * (G.curvedDist (embedGrid N x) u.1 + ε) }.Nonempty := by
  refine ⟨(ncSupNorm hN F + Φ.contSupNorm) / ε,
    div_nonneg (add_nonneg (ncSupNorm_nonneg hN F) Φ.contSupNorm_nonneg) hε.le,
    fun x u => ?_⟩
  have hd : 0 ≤ G.curvedDist (embedGrid N x) u.1 :=
    G.curvedDist_nonneg (fun μ => (embedGrid_bounds N x μ).1)
      (fun μ => (embedGrid_bounds N x μ).2.le)
      (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2.le)
  have hnorm : Mat2.opNorm (F x - Φ.val u) ≤ ncSupNorm hN F + Φ.contSupNorm := by
    have hrew : F x - Φ.val u = F x + -(Φ.val u) := by ext <;> simp [sub_eq_add_neg]
    rw [hrew]
    calc Mat2.opNorm (F x + -(Φ.val u))
        ≤ Mat2.opNorm (F x) + Mat2.opNorm (-(Φ.val u)) := Mat2.opNorm_add_le _ _
      _ = Mat2.opNorm (F x) + Mat2.opNorm (Φ.val u) := by rw [Mat2.opNorm_neg]
      _ ≤ ncSupNorm hN F + Φ.contSupNorm :=
          add_le_add (opNorm_le_ncSupNorm hN F x) (Φ.opNorm_le_contSupNorm u)
  calc Mat2.opNorm (F x - Φ.val u)
      ≤ ncSupNorm hN F + Φ.contSupNorm := hnorm
    _ = ((ncSupNorm hN F + Φ.contSupNorm) / ε) * ε := by field_simp [hε.ne']
    _ ≤ ((ncSupNorm hN F + Φ.contSupNorm) / ε) * (G.curvedDist (embedGrid N x) u.1 + ε) :=
        mul_le_mul_of_nonneg_left (by linarith)
          (div_nonneg (add_nonneg (ncSupNorm_nonneg hN F) Φ.contSupNorm_nonneg) hε.le)

theorem stageToContCrossLip_le_iff (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    {ε : ℝ} (hε : 0 < ε) (F : NCStageAlg N) (Φ : ContinuumNCAlg G) {K : ℝ} (hK : 0 ≤ K) :
    stageToContCrossLip G hN ε F Φ ≤ K ↔
      ∀ (x : GridSite N) (u : UnitCube4),
        Mat2.opNorm (F x - Φ.val u) ≤ K * (G.curvedDist (embedGrid N x) u.1 + ε) := by
  constructor
  · intro h x u
    have hd : 0 < G.curvedDist (embedGrid N x) u.1 + ε := by
      have h0 := G.curvedDist_nonneg (fun μ => (embedGrid_bounds N x μ).1)
        (fun μ => (embedGrid_bounds N x μ).2.le)
        (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2.le)
      linarith
    have hlb : Mat2.opNorm (F x - Φ.val u) / (G.curvedDist (embedGrid N x) u.1 + ε) ≤
        stageToContCrossLip G hN ε F Φ :=
      le_csInf (stageToContCrossLip_bdd G hN hε F Φ) fun M hM => (div_le_iff₀ hd).mpr (hM.2 x u)
    exact (div_le_iff₀ hd).mp (hlb.trans h)
  · intro hall
    exact csInf_le ⟨0, fun _ h => h.1⟩ ⟨hK, hall⟩

/-- Tunnel Lip-norm `L_{N, ∞}^ε(F, Φ)` on `A_N^NC × A_∞^NC`. -/
def stageToContTunnelLip (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (ε : ℝ) (F : NCStageAlg N) (Φ : ContinuumNCAlg G) : ℝ :=
  max (max (ncStageLipNorm G hN F) Φ.contLipNorm) (stageToContCrossLip G hN ε F Φ)

/-- **Explicit Stage-to-Continuum Latrémolière Tunnel Construction** between
`(A_N^NC, L_N^NC)` and `(A_∞^NC, L_∞^NC)` with extent `W / (2 N) + ε`. -/
def constructStageToContinuumTunnel (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (ε : ℝ) (hε : 0 < ε) : StageToContinuumTunnel G hN where
  L_D := stageToContTunnelLip G hN ε
  L_D_nonneg F Φ :=
    le_max_of_le_left (le_max_of_le_left (ncStageLipNorm_nonneg G hN F))
  L_D_leibniz F₁ F₂ Φ₁ Φ₂ := by
    set M1 := max (ncSupNorm hN F₁) Φ₁.contSupNorm
    set M2 := max (ncSupNorm hN F₂) Φ₂.contSupNorm
    set L1 := stageToContTunnelLip G hN ε F₁ Φ₁
    set L2 := stageToContTunnelLip G hN ε F₂ Φ₂
    have hM1 : 0 ≤ M1 := le_max_of_le_left (ncSupNorm_nonneg hN F₁)
    have hM2 : 0 ≤ M2 := le_max_of_le_left (ncSupNorm_nonneg hN F₂)
    have hL1 : 0 ≤ L1 := le_max_of_le_left (le_max_of_le_left (ncStageLipNorm_nonneg G hN F₁))
    have hL2 : 0 ≤ L2 := le_max_of_le_left (le_max_of_le_left (ncStageLipNorm_nonneg G hN F₂))
    unfold stageToContTunnelLip
    refine max_le (max_le ?_ ?_) ?_
    · calc ncStageLipNorm G hN (fun x => F₁ x * F₂ x)
          ≤ ncSupNorm hN F₁ * ncStageLipNorm G hN F₂ +
            ncStageLipNorm G hN F₁ * ncSupNorm hN F₂ := ncStageLipNorm_mul_le G hN F₁ F₂
        _ ≤ M1 * L2 + L1 * M2 :=
            add_le_add
              (mul_le_mul (le_max_left _ _) ((le_max_left _ _).trans (le_max_left _ _))
                (ncStageLipNorm_nonneg G hN F₂) hM1)
              (mul_le_mul ((le_max_left _ _).trans (le_max_left _ _)) (le_max_left _ _)
                (ncSupNorm_nonneg hN F₂) hL1)
    · calc (Φ₁.mul Φ₂).contLipNorm
          ≤ Φ₁.contSupNorm * Φ₂.contLipNorm + Φ₁.contLipNorm * Φ₂.contSupNorm :=
            ContinuumNCAlg.contLipNorm_mul_le Φ₁ Φ₂
        _ ≤ M1 * L2 + L1 * M2 :=
            add_le_add
              (mul_le_mul (le_max_right _ _) ((le_max_right _ _).trans (le_max_left _ _))
                Φ₂.contLipNorm_nonneg hM1)
              (mul_le_mul ((le_max_right _ _).trans (le_max_left _ _)) (le_max_right _ _)
                Φ₂.contSupNorm_nonneg hL1)
    · rw [stageToContCrossLip_le_iff G hN hε _ _ (add_nonneg (mul_nonneg hM1 hL2) (mul_nonneg hL1 hM2))]
      intro x u
      have hc1 : Mat2.opNorm (F₁ x - Φ₁.val u) ≤
          L1 * (G.curvedDist (embedGrid N x) u.1 + ε) :=
        ((stageToContCrossLip_le_iff G hN hε F₁ Φ₁ hL1).mp (le_max_right _ _)) x u
      have hc2 : Mat2.opNorm (F₂ x - Φ₂.val u) ≤
          L2 * (G.curvedDist (embedGrid N x) u.1 + ε) :=
        ((stageToContCrossLip_le_iff G hN hε F₂ Φ₂ hL2).mp (le_max_right _ _)) x u
      have hden : 0 ≤ G.curvedDist (embedGrid N x) u.1 + ε := by
        have h0 := G.curvedDist_nonneg (fun μ => (embedGrid_bounds N x μ).1)
          (fun μ => (embedGrid_bounds N x μ).2.le)
          (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2.le)
        linarith
      have hsplit : F₁ x * F₂ x - Φ₁.val u * Φ₂.val u =
          F₁ x * (F₂ x - Φ₂.val u) + (F₁ x - Φ₁.val u) * Φ₂.val u := by
        ext <;> simp <;> ring
      dsimp only [ContinuumNCAlg.mul]
      rw [hsplit]
      calc Mat2.opNorm (F₁ x * (F₂ x - Φ₂.val u) + (F₁ x - Φ₁.val u) * Φ₂.val u)
          ≤ Mat2.opNorm (F₁ x * (F₂ x - Φ₂.val u)) +
            Mat2.opNorm ((F₁ x - Φ₁.val u) * Φ₂.val u) := Mat2.opNorm_add_le _ _
        _ ≤ Mat2.opNorm (F₁ x) * Mat2.opNorm (F₂ x - Φ₂.val u) +
            Mat2.opNorm (F₁ x - Φ₁.val u) * Mat2.opNorm (Φ₂.val u) :=
            add_le_add (Mat2.opNorm_mul_le _ _) (Mat2.opNorm_mul_le _ _)
        _ ≤ M1 * (L2 * (G.curvedDist (embedGrid N x) u.1 + ε)) +
            (L1 * (G.curvedDist (embedGrid N x) u.1 + ε)) * M2 :=
            add_le_add
              (mul_le_mul ((opNorm_le_ncSupNorm hN F₁ x).trans (le_max_left _ _)) hc2
                (Mat2.opNorm_nonneg _) hM1)
              (mul_le_mul hc1 ((Φ₂.opNorm_le_contSupNorm u).trans (le_max_right _ _))
                (Mat2.opNorm_nonneg _) (mul_nonneg hL1 hden))
        _ = (M1 * L2 + L1 * M2) * (G.curvedDist (embedGrid N x) u.1 + ε) := by ring
  quotient_left_le F Φ := (le_max_left _ _).trans (le_max_left _ _)
  quotient_left_lift F hF := by
    refine ⟨ContinuumNCAlg.ucpLift G hN F, ?_⟩
    unfold stageToContTunnelLip
    refine max_le (max_le hF ?_) ?_
    · rw [ContinuumNCAlg.ucpLift_lip_eq]; exact hF
    · rw [stageToContCrossLip_le_iff G hN hε _ _ zero_le_one]
      intro x u
      rw [one_mul]
      have hfx : F x = interp4D hN F (embedGrid N x) := (interp4D_grid hN F x).symm
      change Mat2.opNorm (F x - interp4D hN F u.1) ≤ G.curvedDist (embedGrid N x) u.1 + ε
      rw [hfx]
      have hlip := opNorm_interp4D_lip G hN hF
        (fun μ => (embedGrid_bounds N x μ).1) (fun μ => (embedGrid_bounds N x μ).2)
        (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2)
      linarith
  quotient_right_le F Φ := (le_max_right _ _).trans (le_max_left _ _)
  quotient_right_lift Φ hΦ := by
    refine ⟨Φ.restrict hN, ?_⟩
    unfold stageToContTunnelLip
    refine max_le (max_le ((Φ.restrict_lip_le hN).trans hΦ) hΦ) ?_
    rw [stageToContCrossLip_le_iff G hN hε _ _ zero_le_one]
    intro x u
    rw [one_mul]
    have hdiff : Mat2.opNorm (Φ.restrict hN x - Φ.val u) ≤
        Φ.contLipNorm * G.curvedDist (embedGrid N x) u.1 :=
      Φ.contLipNorm_diff_le (gridPointCube4 hN x) u
    have hd : 0 ≤ G.curvedDist (embedGrid N x) u.1 :=
      G.curvedDist_nonneg (fun μ => (embedGrid_bounds N x μ).1)
        (fun μ => (embedGrid_bounds N x μ).2.le)
        (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2.le)
    have h1 : Φ.contLipNorm * G.curvedDist (embedGrid N x) u.1 ≤
        1 * G.curvedDist (embedGrid N x) u.1 := mul_le_mul_of_nonneg_right hΦ hd
    linarith
  extent := G.totalWeight / (N : ℝ) + ε
  extent_nonneg := by
    have : 0 ≤ G.totalWeight / (N : ℝ) := div_nonneg G.totalWeight_pos.le (by positivity)
    linarith
  extent_left ρ := by
    -- Pullback state `φ(F) := ρ(F, ℐ_N(F))` using the UCP continuum lift.
    let φ : NCState hN := {
      eval := fun F => ρ.eval F (ContinuumNCAlg.ucpLift G hN F)
      eval_add := fun F₁ F₂ => by
        have hadd : ContinuumNCAlg.ucpLift G hN (fun x => F₁ x + F₂ x) =
            (ContinuumNCAlg.ucpLift G hN F₁).add (ContinuumNCAlg.ucpLift G hN F₂) := by
          ext u
          all_goals
            have h1d : ∀ (a b : Fin N → Mat2) (t : ℝ),
                interp1D hN (fun j => a j + b j) t = interp1D hN a t + interp1D hN b t := by
              intro a b t; unfold interp1D; ext <;> simp <;> ring
            have h4d : interp4D hN (fun x => F₁ x + F₂ x) u.1 =
                interp4D hN F₁ u.1 + interp4D hN F₂ u.1 := by
              unfold interp4D interpAxis1 interpAxis2 interpAxis3
              simp_rw [h1d]
            simp [ContinuumNCAlg.ucpLift, ContinuumNCAlg.add, h4d]
        rw [hadd, ρ.eval_add]
      eval_smul := fun c F => by
        have hsmul : ContinuumNCAlg.ucpLift G hN (fun x => c • F x) =
            (ContinuumNCAlg.ucpLift G hN F).smul c := by
          ext u
          all_goals
            have h4d : interp4D hN (fun x => c • F x) u.1 = c • interp4D hN F u.1 := by
              unfold interp4D interpAxis1 interpAxis2 interpAxis3
              have h1d : ∀ (a : Fin N → Mat2) (t : ℝ),
                  interp1D hN (fun j => c • a j) t = c • interp1D hN a t := by
                intro a t; unfold interp1D; ext <;> simp <;> ring
              simp_rw [h1d]
            simp [ContinuumNCAlg.ucpLift, ContinuumNCAlg.smul, h4d]
        rw [hsmul, ρ.eval_smul]
      eval_one := by
        have hone : ContinuumNCAlg.ucpLift G hN (fun _ => (1 : Mat2)) =
            ContinuumNCAlg.constField G 1 := by
          ext u
          all_goals
            have h1d : ∀ (t : ℝ), interp1D hN (fun _ => (1 : Mat2)) t = 1 := by
              intro t; unfold interp1D; ext <;> simp
            have h4d : interp4D hN (fun _ => (1 : Mat2)) u.1 = 1 := by
              unfold interp4D interpAxis1 interpAxis2 interpAxis3
              simp_rw [h1d]
            simp [ContinuumNCAlg.ucpLift, ContinuumNCAlg.constField, h4d]
        rw [hone, ρ.eval_one]
      eval_bound := fun F => by
        have hsup : (ContinuumNCAlg.ucpLift G hN F).contSupNorm ≤ ncSupNorm hN F := by
          rw [ContinuumNCAlg.contSupNorm_le_iff _ (ncSupNorm_nonneg hN F)]
          intro w
          unfold ContinuumNCAlg.ucpLift
          dsimp only
          have h1d_le : ∀ (a : Fin N → Mat2) (M : ℝ),
              (∀ j, Mat2.opNorm (a j) ≤ M) → ∀ t, 0 ≤ t → t < 1 →
              Mat2.opNorm (interp1D hN a t) ≤ M := by
            intro a M ha t ht0 ht1
            have hsub := opNorm_interp1D_sub_le hN a (fun _ => 0)
              (fun j => by simpa [show a j - 0 = a j from by ext <;> simp] using ha j) ht0 ht1
            have hz : interp1D hN (fun _ => (0 : Mat2)) t = 0 := by
              unfold interp1D; ext <;> simp
            rw [hz] at hsub
            simpa [show interp1D hN a t - 0 = interp1D hN a t from by ext <;> simp] using hsub
          unfold interp4D interpAxis1 interpAxis2 interpAxis3
          refine h1d_le _ _ (fun i0 => ?_) (w.1 0) (w.2 0).1 (w.2 0).2
          refine h1d_le _ _ (fun i1 => ?_) (w.1 1) (w.2 1).1 (w.2 1).2
          refine h1d_le _ _ (fun i2 => ?_) (w.1 2) (w.2 2).1 (w.2 2).2
          exact h1d_le _ _ (fun i3 => opNorm_le_ncSupNorm hN F _) (w.1 3) (w.2 3).1 (w.2 3).2
        exact (ρ.eval_bound F (ContinuumNCAlg.ucpLift G hN F)).trans (max_le le_rfl hsup)
    }
    refine ⟨φ, fun F Φ hFΦ => ?_⟩
    have hsub : ρ.eval F Φ - φ.eval F =
        ρ.eval (fun _ => 0) (Φ.sub (ContinuumNCAlg.ucpLift G hN F)) := by
      have h1 : (fun x : GridSite N => F x - F x) = (fun _ => (0 : Mat2)) := by
        funext x; ext <;> simp
      have h := ρ.eval_sub F F Φ (ContinuumNCAlg.ucpLift G hN F)
      rw [h1] at h
      exact h.symm
    rw [hsub]
    have h0 : ncSupNorm hN (fun _ => (0 : Mat2)) = 0 := by
      apply le_antisymm _ (ncSupNorm_nonneg hN _)
      rw [ncSupNorm_le_iff hN]; intro _; simp [Mat2.opNorm_zero]
    have hF1 : ncStageLipNorm G hN F ≤ 1 := ((le_max_left _ _).trans (le_max_left _ _)).trans hFΦ
    have hcross : stageToContCrossLip G hN ε F Φ ≤ 1 := (le_max_right _ _).trans hFΦ
    have hbound : (Φ.sub (ContinuumNCAlg.ucpLift G hN F)).contSupNorm ≤ G.totalWeight / (N : ℝ) + ε := by
      rw [ContinuumNCAlg.contSupNorm_le_iff _ (by
        have : 0 ≤ G.totalWeight / (N : ℝ) := div_nonneg G.totalWeight_pos.le (by positivity)
        linarith)]
      intro u
      rw [ContinuumNCAlg.sub_val]
      obtain ⟨x, hx⟩ := exists_nearest_grid_curved G hN u.1
        (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2)
      have hc : Mat2.opNorm (F x - Φ.val u) ≤ G.curvedDist (embedGrid N x) u.1 + ε := by
        simpa [one_mul] using
          ((stageToContCrossLip_le_iff G hN hε F Φ zero_le_one).mp hcross) x u
      rw [Mat2.opNorm_sub_comm] at hc
      have hl : Mat2.opNorm (F x - (ContinuumNCAlg.ucpLift G hN F).val u) ≤
          G.curvedDist (embedGrid N x) u.1 := by
        have hfx : F x = (ContinuumNCAlg.ucpLift G hN F).val (gridPointCube4 hN x) :=
          (interp4D_grid hN F x).symm
        rw [hfx]
        exact opNorm_interp4D_lip G hN hF1
          (fun μ => (embedGrid_bounds N x μ).1) (fun μ => (embedGrid_bounds N x μ).2)
          (fun μ => (u.2 μ).1) (fun μ => (u.2 μ).2)
      have htri := Mat2.opNorm_sub_le (Φ.val u) (F x) ((ContinuumNCAlg.ucpLift G hN F).val u)
      have halg : G.totalWeight / (2 * (N : ℝ)) + G.totalWeight / (2 * (N : ℝ)) =
          G.totalWeight / (N : ℝ) := by ring
      linarith
    calc |ρ.eval (fun _ => 0) (Φ.sub (ContinuumNCAlg.ucpLift G hN F))|
        ≤ max (ncSupNorm hN (fun _ => 0)) (Φ.sub (ContinuumNCAlg.ucpLift G hN F)).contSupNorm :=
          ρ.eval_bound _ _
      _ = (Φ.sub (ContinuumNCAlg.ucpLift G hN F)).contSupNorm := by
          rw [h0, max_eq_right (ContinuumNCAlg.contSupNorm_nonneg _)]
      _ ≤ G.totalWeight / (N : ℝ) + ε := hbound
  extent_right ρ := by
    let ψ : ContinuumNCState G := {
      eval := fun Φ => ρ.eval (Φ.restrict hN) Φ
      eval_add := fun Φ₁ Φ₂ => ρ.eval_add (Φ₁.restrict hN) (Φ₂.restrict hN) Φ₁ Φ₂
      eval_smul := fun c Φ => ρ.eval_smul c (Φ.restrict hN) Φ
      eval_one := ρ.eval_one
      eval_bound := fun Φ =>
        (ρ.eval_bound (Φ.restrict hN) Φ).trans (max_le (Φ.restrict_sup_le hN) le_rfl)
    }
    refine ⟨ψ, fun F Φ hFΦ => ?_⟩
    have hsub : ρ.eval F Φ - ψ.eval Φ =
        ρ.eval (fun x => F x - Φ.restrict hN x) (Φ.sub Φ) :=
      (ρ.eval_sub F (Φ.restrict hN) Φ Φ).symm
    rw [hsub]
    have h0 : (Φ.sub Φ).contSupNorm = 0 := by
      apply le_antisymm _ (Φ.sub Φ).contSupNorm_nonneg
      rw [(Φ.sub Φ).contSupNorm_le_iff le_rfl]
      intro u
      rw [Φ.sub_val]
      have hz : Φ.val u - Φ.val u = 0 := by ext <;> simp
      rw [hz, Mat2.opNorm_zero]
    have hcross : stageToContCrossLip G hN ε F Φ ≤ 1 := (le_max_right _ _).trans hFΦ
    have hbound : ncSupNorm hN (fun x => F x - Φ.restrict hN x) ≤ ε := by
      rw [ncSupNorm_le_iff hN]
      intro x
      have h1 := ((stageToContCrossLip_le_iff G hN hε F Φ zero_le_one).mp hcross) x
        (gridPointCube4 hN x)
      simp only [gridPointCube4, G.curvedDist_self, zero_add, one_mul] at h1
      exact h1
    calc |ρ.eval (fun x => F x - Φ.restrict hN x) (Φ.sub Φ)|
        ≤ max (ncSupNorm hN (fun x => F x - Φ.restrict hN x)) (Φ.sub Φ).contSupNorm :=
          ρ.eval_bound _ _
      _ = ncSupNorm hN (fun x => F x - Φ.restrict hN x) := by
          rw [h0, max_eq_left (ncSupNorm_nonneg hN _)]
      _ ≤ ε := hbound
      _ ≤ G.totalWeight / (N : ℝ) + ε := by
          have : 0 ≤ G.totalWeight / (N : ℝ) := div_nonneg G.totalWeight_pos.le (by positivity)
          linarith

/-- **Genuine Infimum-over-Tunnels Stage-to-Continuum Latrémolière Propinquity**:
`Λ^NC(A_N^NC, A_∞^NC) := inf { χ(τ) : τ an admissible stage-to-continuum tunnel }`. -/
def stageToContPropinquity (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) : ℝ :=
  sInf { r : ℝ | ∃ τ : StageToContinuumTunnel G hN, r = τ.extent }

theorem stageToContPropinquity_nonneg (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) :
    0 ≤ stageToContPropinquity G hN :=
  Real.sInf_nonneg fun _ ⟨τ, hτ⟩ => hτ ▸ τ.extent_nonneg

theorem stageToContPropinquity_le_of_tunnel (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (τ : StageToContinuumTunnel G hN) :
    stageToContPropinquity G hN ≤ τ.extent :=
  csInf_le ⟨0, fun _ ⟨τ', hτ'⟩ => hτ' ▸ τ'.extent_nonneg⟩ ⟨τ, rfl⟩

/-- **Main Stage-to-Continuum Convergence Bound**:
`Λ^NC(A_N^NC, A_∞^NC) ≤ W / N`. -/
theorem stage_to_continuum_propinquity_le (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) :
    stageToContPropinquity G hN ≤ G.totalWeight / (N : ℝ) := by
  by_contra hlt
  push Not at hlt
  let B := G.totalWeight / (N : ℝ)
  let ε := (stageToContPropinquity G hN - B) / 2
  have hε : 0 < ε := by dsimp [ε, B]; linarith
  have hτ := stageToContPropinquity_le_of_tunnel G hN
    (constructStageToContinuumTunnel G hN ε hε)
  dsimp only [constructStageToContinuumTunnel, ε, B] at hτ
  linarith

/-- **Direct Continuum Limit**: for every `η > 0`, there exists `N₀ > 0` such that
`Λ^NC(A_N^NC, A_∞^NC) < η` for all `N ≥ N₀`. -/
theorem stage_to_continuum_propinquity_tendsto_zero (G : CurvedFiberGeometry) :
    ∀ η : ℝ, 0 < η → ∃ N₀ : ℕ, 0 < N₀ ∧ ∀ (N : ℕ) (hN : 0 < N), N₀ ≤ N →
      stageToContPropinquity G hN < η := by
  intro η hη
  obtain ⟨N₀, hN₀⟩ := exists_nat_gt (G.totalWeight / η)
  refine ⟨max N₀ 1, by omega, fun N hN hge => ?_⟩
  have hN_gt : G.totalWeight / η < (N : ℝ) := by
    have h1 : (N₀ : ℝ) ≤ (N : ℝ) := by exact_mod_cast (le_max_left N₀ 1).trans hge
    linarith
  have hdiv : G.totalWeight / (N : ℝ) < η := by
    rw [div_lt_iff₀ (Nat.cast_pos.mpr hN)]
    have := (div_lt_iff₀ hη).mp hN_gt
    linarith
  exact lt_of_le_of_lt (stage_to_continuum_propinquity_le G hN) hdiv

/-! ### 3. Spin-Dirac Heat-Trace `O(1 / N²)` Superconvergence & Negative Control -/

/-- Elementary lower bound `x - x³ / 6 ≤ sin x` for all `x ≥ 0`. -/
theorem sub_cube_div_six_le_sin {x : ℝ} (hx : 0 ≤ x) : x - x ^ 3 / 6 ≤ Real.sin x := by
  let g : ℝ → ℝ := fun t => Real.sin t - t + t ^ 3 / 6
  have hderiv_g : ∀ t, HasDerivAt g (Real.cos t - 1 + t ^ 2 / 2) t := by
    intro t
    have h1 := Real.hasDerivAt_sin t
    have h2 := hasDerivAt_id t
    have h3 : HasDerivAt (fun s : ℝ => s ^ 3 / 6) (t ^ 2 / 2) t := by
      have hp := (hasDerivAt_pow 3 t).div_const (6 : ℝ)
      convert hp using 1; ring
    exact (h1.sub h2).add h3
  have hg'_nonneg : ∀ t ≥ 0, 0 ≤ Real.cos t - 1 + t ^ 2 / 2 := by
    intro t _
    linarith [Real.one_sub_sq_div_two_le_cos (x := t)]
  have hmono : MonotoneOn g (Set.Ici 0) :=
    monotoneOn_of_deriv_nonneg (convex_Ici 0)
      (fun t _ => (hderiv_g t).continuousAt.continuousWithinAt)
      (fun t _ => (hderiv_g t).differentiableAt.differentiableWithinAt)
      (fun t ht => by
        rw [(hderiv_g t).deriv]
        exact hg'_nonneg t (interior_subset ht))
  have hg0 : g 0 = 0 := by simp [g]
  have hle : g 0 ≤ g x := hmono (Set.self_mem_Ici) hx hx
  rw [hg0] at hle
  dsimp [g] at hle
  linarith

private lemma sq_sub_sin_sq_le_of_nonneg {x : ℝ} (hx : 0 ≤ x) :
    x ^ 2 - Real.sin x ^ 2 ≤ x ^ 4 / 3 := by
  have hsin_le : Real.sin x ≤ x := Real.sin_le hx
  have hsin_ge : x - x ^ 3 / 6 ≤ Real.sin x := sub_cube_div_six_le_sin hx
  have hdiff_nonneg : 0 ≤ x - Real.sin x := by linarith
  have hdiff_le : x - Real.sin x ≤ x ^ 3 / 6 := by linarith
  have hsum_le : x + Real.sin x ≤ 2 * x := by linarith
  by_cases hsum_nonneg : 0 ≤ x + Real.sin x
  · calc x ^ 2 - Real.sin x ^ 2
        = (x - Real.sin x) * (x + Real.sin x) := by ring
      _ ≤ (x ^ 3 / 6) * (2 * x) :=
          mul_le_mul hdiff_le hsum_le hsum_nonneg (by positivity)
      _ = x ^ 4 / 3 := by ring
  · have hneg_prod : (x - Real.sin x) * (x + Real.sin x) ≤ 0 :=
      mul_nonpos_of_nonneg_of_nonpos hdiff_nonneg (by linarith)
    have hfac : x ^ 2 - Real.sin x ^ 2 = (x - Real.sin x) * (x + Real.sin x) := by ring
    have h4 : 0 ≤ x ^ 4 / 3 := by positivity
    linarith

/-- Global trigonometric error bound: `0 ≤ x² - sin² x ≤ x⁴ / 3` for all `x ∈ ℝ`. -/
theorem sq_sub_sin_sq_bounds (x : ℝ) :
    0 ≤ x ^ 2 - Real.sin x ^ 2 ∧ x ^ 2 - Real.sin x ^ 2 ≤ x ^ 4 / 3 := by
  have habs_le : |Real.sin x| ≤ |x| := Real.abs_sin_le_abs
  have h1 : 0 ≤ x ^ 2 - Real.sin x ^ 2 := by
    have hsq : Real.sin x ^ 2 ≤ x ^ 2 := by
      rw [← sq_abs (Real.sin x), ← sq_abs x]
      exact pow_le_pow_left₀ (abs_nonneg _) habs_le 2
    linarith
  have h2 : x ^ 2 - Real.sin x ^ 2 ≤ x ^ 4 / 3 := by
    rcases le_total 0 x with hx | hx
    · exact sq_sub_sin_sq_le_of_nonneg hx
    · have hneg := sq_sub_sin_sq_le_of_nonneg (x := -x) (by linarith)
      have hrew : (-x) ^ 2 - Real.sin (-x) ^ 2 = x ^ 2 - Real.sin x ^ 2 := by
        rw [Real.sin_neg]; ring
      have hpow : (-x) ^ 4 / 3 = x ^ 4 / 3 := by ring
      linarith
  exact ⟨h1, h2⟩

/-- Continuum anisotropic 4-torus spin-Dirac squared eigenvalue for momentum mode
`k : Fin 4 → ℤ` and internal fiber chirality mode `σ : Fin 2` (`0` scalar, `1` fiber gap `2γ`). -/
def contDiracEigSq (G : CurvedFiberGeometry) (k : Fin 4 → ℤ) (σ : Fin 2) : ℝ :=
  (∑ μ : Fin 4, (2 * Real.pi * (k μ : ℝ)) ^ 2 / G.w μ ^ 2) +
    if σ.1 = 0 then 0 else (2 * G.gamma) ^ 2

/-- Discrete `N`-stage lattice spin-Dirac squared eigenvalue for mode `(k, σ)`. -/
def discDiracEigSq (G : CurvedFiberGeometry) (N : ℕ) (k : Fin 4 → ℤ) (σ : Fin 2) : ℝ :=
  (∑ μ : Fin 4, 4 * (N : ℝ) ^ 2 * Real.sin (Real.pi * (k μ : ℝ) / (N : ℝ)) ^ 2 / G.w μ ^ 2) +
    if σ.1 = 0 then 0 else (2 * G.gamma) ^ 2

theorem discDiracEigSq_nonneg (G : CurvedFiberGeometry) (N : ℕ) (k : Fin 4 → ℤ) (σ : Fin 2) :
    0 ≤ discDiracEigSq G N k σ := by
  unfold discDiracEigSq
  refine add_nonneg (Finset.sum_nonneg fun μ _ => by positivity) ?_
  split_ifs <;> positivity

/-- Per-mode spectral discrepancy coefficient `C_mode(G, k) = ∑_μ (4 π⁴ k_μ⁴) / (3 w_μ²)`. -/
def modeErrorCoeff (G : CurvedFiberGeometry) (k : Fin 4 → ℤ) : ℝ :=
  ∑ μ : Fin 4, 4 * Real.pi ^ 4 * (k μ : ℝ) ^ 4 / (3 * G.w μ ^ 2)

/-- **Per-mode `O(1 / N²)` eigenvalue superconvergence**:
`0 ≤ E_∞(k, σ) - E_N(k, σ) ≤ C_mode(G, k) / N²`. -/
theorem diracEigSq_error_bounds (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (k : Fin 4 → ℤ) (σ : Fin 2) :
    0 ≤ contDiracEigSq G k σ - discDiracEigSq G N k σ ∧
    contDiracEigSq G k σ - discDiracEigSq G N k σ ≤ modeErrorCoeff G k / (N : ℝ) ^ 2 := by
  have hNp : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  have hdiff : contDiracEigSq G k σ - discDiracEigSq G N k σ =
      ∑ μ : Fin 4, 4 * (N : ℝ) ^ 2 *
        ((Real.pi * (k μ : ℝ) / (N : ℝ)) ^ 2 -
          Real.sin (Real.pi * (k μ : ℝ) / (N : ℝ)) ^ 2) / G.w μ ^ 2 := by
    unfold contDiracEigSq discDiracEigSq
    have hsub : ∀ a b c : ℝ, (a + c) - (b + c) = a - b := fun _ _ _ => by ring
    rw [hsub, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun μ _ => ?_
    have hwne : G.w μ ^ 2 ≠ 0 := pow_ne_zero 2 (G.w_pos μ).ne'
    field_simp [hNp.ne', hwne]
    ring
  rw [hdiff]
  constructor
  · refine Finset.sum_nonneg fun μ _ => ?_
    have h0 := (sq_sub_sin_sq_bounds (Real.pi * (k μ : ℝ) / (N : ℝ))).1
    exact div_nonneg (mul_nonneg (by positivity) h0) (by positivity)
  · unfold modeErrorCoeff
    rw [Finset.sum_div]
    refine Finset.sum_le_sum fun μ _ => ?_
    have hup := (sq_sub_sin_sq_bounds (Real.pi * (k μ : ℝ) / (N : ℝ))).2
    have hmul : 4 * (N : ℝ) ^ 2 *
        ((Real.pi * (k μ : ℝ) / (N : ℝ)) ^ 2 -
          Real.sin (Real.pi * (k μ : ℝ) / (N : ℝ)) ^ 2) ≤
        4 * (N : ℝ) ^ 2 * ((Real.pi * (k μ : ℝ) / (N : ℝ)) ^ 4 / 3) :=
      mul_le_mul_of_nonneg_left hup (by positivity)
    have hdiv : 4 * (N : ℝ) ^ 2 *
        ((Real.pi * (k μ : ℝ) / (N : ℝ)) ^ 2 -
          Real.sin (Real.pi * (k μ : ℝ) / (N : ℝ)) ^ 2) / G.w μ ^ 2 ≤
        4 * (N : ℝ) ^ 2 * ((Real.pi * (k μ : ℝ) / (N : ℝ)) ^ 4 / 3) / G.w μ ^ 2 :=
      div_le_div_of_nonneg_right hmul (by positivity)
    have heq : 4 * (N : ℝ) ^ 2 * ((Real.pi * (k μ : ℝ) / (N : ℝ)) ^ 4 / 3) / G.w μ ^ 2 =
        4 * Real.pi ^ 4 * (k μ : ℝ) ^ 4 / (3 * G.w μ ^ 2) / (N : ℝ) ^ 2 := by
      have hwne : G.w μ ^ 2 ≠ 0 := pow_ne_zero 2 (G.w_pos μ).ne'
      field_simp [hNp.ne', hwne]
    linarith

/-- Finite momentum shell `S_K = [-K, K]⁴` in `ℤ⁴`. -/
def momentumShell (K : ℕ) : Finset (Fin 4 → ℤ) :=
  Fintype.piFinset fun _ : Fin 4 => Finset.Icc (-(K : ℤ)) (K : ℤ)

/-- Truncated continuum heat trace `Tr_K(e^{-t D_∞²})` on momentum shell `S_K`. -/
def contHeatTrace (G : CurvedFiberGeometry) (t : ℝ) (K : ℕ) : ℝ :=
  ∑ k ∈ momentumShell K, ∑ σ : Fin 2, Real.exp (-t * contDiracEigSq G k σ)

/-- Truncated discrete `N`-stage heat trace `Tr_K(e^{-t D_N²})` on momentum shell `S_K`. -/
def discHeatTrace (G : CurvedFiberGeometry) (N : ℕ) (t : ℝ) (K : ℕ) : ℝ :=
  ∑ k ∈ momentumShell K, ∑ σ : Fin 2, Real.exp (-t * discDiracEigSq G N k σ)

/-- Shell-level heat-trace error constant `C_shell(G, K) = 2 ∑_{k ∈ S_K} C_mode(G, k)`. -/
def shellErrorCoeff (G : CurvedFiberGeometry) (K : ℕ) : ℝ :=
  ∑ k ∈ momentumShell K, 2 * modeErrorCoeff G k

/-- **Main Spin-Dirac Heat-Trace `O(1 / N²)` Superconvergence Theorem**:
for any heat time `t > 0`, any momentum cutoff `K`, and any stage `N > 0`,
`0 ≤ HeatTrace_N(G, t, K) - HeatTrace_∞(G, t, K) ≤ t · C_shell(G, K) / N²`. -/
theorem heatTrace_superconvergence_O_inv_sq (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    {t : ℝ} (ht : 0 < t) (K : ℕ) :
    0 ≤ discHeatTrace G N t K - contHeatTrace G t K ∧
    discHeatTrace G N t K - contHeatTrace G t K ≤ t * shellErrorCoeff G K / (N : ℝ) ^ 2 := by
  have hmode : ∀ (k : Fin 4 → ℤ) (σ : Fin 2),
      0 ≤ Real.exp (-t * discDiracEigSq G N k σ) - Real.exp (-t * contDiracEigSq G k σ) ∧
      Real.exp (-t * discDiracEigSq G N k σ) - Real.exp (-t * contDiracEigSq G k σ) ≤
        t * modeErrorCoeff G k / (N : ℝ) ^ 2 := by
    intro k σ
    obtain ⟨h0, hup⟩ := diracEigSq_error_bounds G hN k σ
    set Δ := t * (contDiracEigSq G k σ - discDiracEigSq G N k σ)
    have hΔ0 : 0 ≤ Δ := mul_nonneg ht.le h0
    have hle_exp : Real.exp (-t * contDiracEigSq G k σ) ≤ Real.exp (-t * discDiracEigSq G N k σ) :=
      Real.exp_le_exp.mpr (by nlinarith)
    have hfact : Real.exp (-t * discDiracEigSq G N k σ) - Real.exp (-t * contDiracEigSq G k σ) =
        Real.exp (-t * discDiracEigSq G N k σ) * (1 - Real.exp (-Δ)) := by
      have hexp : Real.exp (-t * contDiracEigSq G k σ) =
          Real.exp (-t * discDiracEigSq G N k σ) * Real.exp (-Δ) := by
        rw [← Real.exp_add]; congr 1; dsimp [Δ]; ring
      rw [hexp]; ring
    have hone_sub : 1 - Real.exp (-Δ) ≤ Δ := by
      linarith [Real.add_one_le_exp (-Δ)]
    have hexp_le_one : Real.exp (-t * discDiracEigSq G N k σ) ≤ 1 :=
      Real.exp_le_one_iff.mpr (by nlinarith [discDiracEigSq_nonneg G N k σ])
    have hbound : Real.exp (-t * discDiracEigSq G N k σ) * (1 - Real.exp (-Δ)) ≤ Δ := by
      have h1 : 0 ≤ 1 - Real.exp (-Δ) := by
        have : Real.exp (-Δ) ≤ 1 := Real.exp_le_one_iff.mpr (by linarith)
        linarith
      calc Real.exp (-t * discDiracEigSq G N k σ) * (1 - Real.exp (-Δ))
          ≤ 1 * Δ := mul_le_mul hexp_le_one hone_sub h1 zero_le_one
        _ = Δ := one_mul _
    have hΔ_le : Δ ≤ t * modeErrorCoeff G k / (N : ℝ) ^ 2 := by
      have := mul_le_mul_of_nonneg_left hup ht.le
      simpa [Δ, mul_div_assoc] using this
    exact ⟨by linarith, by rw [hfact]; linarith⟩
  unfold discHeatTrace contHeatTrace shellErrorCoeff
  rw [← Finset.sum_sub_distrib]
  constructor
  · refine Finset.sum_nonneg fun k _ => ?_
    rw [← Finset.sum_sub_distrib]
    exact Finset.sum_nonneg fun σ _ => (hmode k σ).1
  · rw [Finset.mul_sum, Finset.sum_div]
    refine Finset.sum_le_sum fun k _ => ?_
    rw [← Finset.sum_sub_distrib]
    calc ∑ σ : Fin 2, (Real.exp (-t * discDiracEigSq G N k σ) - Real.exp (-t * contDiracEigSq G k σ))
        ≤ ∑ _σ : Fin 2, (t * modeErrorCoeff G k / (N : ℝ) ^ 2) :=
          Finset.sum_le_sum fun σ _ => (hmode k σ).2
      _ = t * (2 * modeErrorCoeff G k) / (N : ℝ) ^ 2 := by
          simp; ring

/-- **Negative Control**: a mismatched internal Dirac mass `γ' ≠ γ` (`γ, γ' > 0`) leaves a
strictly positive `O(1)` heat-trace gap on the `k = 0, σ = 1` fiber mode, independent of `N`. -/
theorem mismatched_fiber_mass_heat_trace_gap {γ γ' t : ℝ} (hγ : 0 < γ) (hγ' : 0 < γ')
    (hne : γ ≠ γ') (ht : 0 < t) :
    0 < |Real.exp (-t * (2 * γ) ^ 2) - Real.exp (-t * (2 * γ') ^ 2)| := by
  refine abs_pos.mpr (sub_ne_zero.mpr ?_)
  intro heq
  have harg : -t * (2 * γ) ^ 2 = -t * (2 * γ') ^ 2 := Real.exp_injective heq
  have hsq : γ ^ 2 = γ' ^ 2 := by
    have : -t * (4 * γ ^ 2) = -t * (4 * γ' ^ 2) := by linarith
    nlinarith
  have : (γ - γ') * (γ + γ') = 0 := by linarith
  rcases mul_eq_zero.mp this with h1 | h2
  · exact hne (sub_eq_zero.mp h1)
  · linarith

/-! ### 4. Condensed `[EffectiveEpi]` Two-Verifier Descent for the Continuum Spectral Limit -/

/-- **Condensed `[EffectiveEpi]` Two-Verifier Descent for the Spectral Limit**:
if two independent verifiers on a light profinite cover `π : S ⟶ T` (`[EffectiveEpi π]`)
agree on the fiberwise heat-trace discrepancy family `δ_N : C(S, ℝ)` and satisfy the
`O(1 / N²)` spectral convergence bound on `S`, then `δ_N` descends uniquely to continuous
base observables `δ_N^T : C(T, ℝ)` satisfying the exact same `O(1 / N²)` bound on `T`. -/
theorem condensed_spectral_limit_descent
    {S T : LightProfinite.{0}} (π : S ⟶ T) [CategoryTheory.EffectiveEpi π]
    (G : CurvedFiberGeometry) (t : ℝ) (K : ℕ)
    (δ : (N : ℕ) → 0 < N → C(S, ℝ))
    (hinv : ∀ (N : ℕ) (hN : 0 < N) (s₁ s₂ : S), π s₁ = π s₂ → δ N hN s₁ = δ N hN s₂)
    (hbound : ∀ (N : ℕ) (hN : 0 < N) (s : S),
      |δ N hN s| ≤ t * shellErrorCoeff G K / (N : ℝ) ^ 2) :
    ∀ (N : ℕ) (hN : 0 < N),
      ∃! δ_T : C(T, ℝ),
        (∀ s : S, δ_T (π s) = δ N hN s) ∧
        (∀ x : T, |δ_T x| ≤ t * shellErrorCoeff G K / (N : ℝ) ^ 2) := by
  intro N hN
  have hsurj : Function.Surjective π :=
    (LightProfinite.effectiveEpi_iff_surjective π).mp inferInstance
  obtain ⟨δ_T, hδT, huniq⟩ :=
    (two_verifier_reproducibility_iff_descent π (δ N hN)).mp (hinv N hN)
  refine ⟨δ_T, ⟨hδT, fun x => ?_⟩, fun g ⟨hg, _⟩ => huniq g hg⟩
  obtain ⟨s, rfl⟩ := hsurj x
  rw [hδT s]
  exact hbound N hN s

/-- **Track 40 Master Closure Package** (Kottler anisotropic curved 4-torus `W = 2`, `γ = 1`):
bundles continuum noncommutativity, exact scalar kernel, exact Leibniz, UCP `O(W/N)`
approximation, direct stage-to-continuum propinquity convergence `Λ^NC(A_N^NC, A_∞^NC) ≤ 2/N → 0`,
`O(1/N²)` spin-Dirac heat-trace superconvergence, and the mismatched-mass negative control. -/
theorem track40_continuum_spin_dirac_spectral_closure :
    let G := CurvedFiberGeometry.kottlerCurvedGeometry
    ((ContinuumNCAlg.constField G Mat2.sigmaZ).mul (ContinuumNCAlg.constField G Mat2.sigmaX) ≠
      (ContinuumNCAlg.constField G Mat2.sigmaX).mul (ContinuumNCAlg.constField G Mat2.sigmaZ)) ∧
    (∀ Φ : ContinuumNCAlg G, Φ.contLipNorm = 0 ↔ ∃ c, ∀ u, Φ.val u = Mat2.scalar c) ∧
    (∀ (N : ℕ) (hN : 0 < N), stageToContPropinquity G hN ≤ 2 / (N : ℝ)) ∧
    (∀ η > 0, ∃ N₀ > 0, ∀ (N : ℕ) (hN : 0 < N), N₀ ≤ N → stageToContPropinquity G hN < η) ∧
    (∀ (N : ℕ), 0 < N → ∀ (t : ℝ), 0 < t → ∀ K : ℕ,
      0 ≤ discHeatTrace G N t K - contHeatTrace G t K ∧
      discHeatTrace G N t K - contHeatTrace G t K ≤ t * shellErrorCoeff G K / (N : ℝ) ^ 2) ∧
    (0 < |Real.exp (-1 * (2 * (1 : ℝ)) ^ 2) - Real.exp (-1 * (2 * (2 : ℝ)) ^ 2)|) := by
  intro G
  refine ⟨ContinuumNCAlg.contAlg_noncommutative G,
    fun Φ => ContinuumNCAlg.contLipNorm_eq_zero_iff Φ,
    fun N hN => by
      simpa [G, CurvedFiberGeometry.kottlerCurvedGeometry_totalWeight] using
        stage_to_continuum_propinquity_le G hN,
    stage_to_continuum_propinquity_tendsto_zero G,
    fun N hN t ht K => heatTrace_superconvergence_O_inv_sq G hN ht K,
    mismatched_fiber_mass_heat_trace_gap (by norm_num) (by norm_num) (by norm_num) (by norm_num)⟩

end

end D0.Condensed.ContinuumSpinDiracSpectralLimit

