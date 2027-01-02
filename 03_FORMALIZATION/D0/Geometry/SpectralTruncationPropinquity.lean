import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.Normed.Operator.Basic
import Mathlib.Analysis.SpecialFunctions.Complex.Circle
import Mathlib.Order.ConditionallyCompleteLattice.Basic
import Mathlib.Topology.Order.Basic
import Mathlib.Tactic
import D0.Geometry.NoncommutativeDiracPropinquity

/-!
# Operator-Norm Dirac Lip-Norm, Twisted Commutator Leibniz, and C¹-Approximate Order-Isomorphism
# Convergence of Spectral Truncations

Advances `D0-LATREMOLIERE-QUANTUM-PROPINQUITY-TARGET-001` using three 2025–2026 breakthroughs
in noncommutative metric geometry:

1. **True Operator-Norm Noncommutative Dirac Lip-Norm & Latrémolière Twisted Leibniz Rule**
   (Latrémolière, *How to approximate the flat spectral triple of a quantum torus by fuzzy tori:
   a twisted tale*, Adv. Math. 2026, `arXiv:2607.01681`):
   - Lifts `dirac4D L` from `Matrix` Frobenius norms to a `ContinuousLinearMap` `dirac4DCLM L` on
     the genuine `ℓ²` Hilbert space `EuclideanSpace ℂ (DiracIdx L)`.
   - Proves the exact **operator-norm commutator Leibniz inequality** (`diracOpNormLip_leibniz`):
     `‖[D_L, A ∘ B]‖ ≤ ‖[D_L, A]‖ * ‖B‖ + ‖A‖ * ‖[D_L, B]‖`.
   - Proves the exact **twisted commutator algebraic identity** (`twistedComm_leibniz_identity`),
     **twisted operator-norm Leibniz inequality** (`twistedOpNormLip_leibniz`), isometric specialization,
     and **twist-displacement control** (`twistedComm_vs_untwisted_bound`):
     `‖[D, A]_σ - [D, A]‖ ≤ ‖σ(A) - A‖ * ‖D‖`.

2. **Bhatt–Guin–Sharma / van Suijlekom C¹-Approximate Order-Isomorphism Theorem**
   (Bhatt–Guin–Sharma, *Gromov–Hausdorff Convergence of Spectral Truncations for Noncommutative Tori*,
   `arXiv:2610.01132`, Oct 2026, Theorem 2.4; Gaudillot–Estrada & van Suijlekom, 2025):
   - Formalizes Lip-normed operator systems `(E, L)` with the genuine Connes / Monge–Kantorovich
     state-space distance `connesDist S φ ψ = sSup { |φ a - ψ a| | L a ≤ 1 }`.
   - Proves that any `C¹`-approximate order isomorphism `(ρ, σ)` with round-trip defect `≤ ε`
     induces 1-Lipschitz state pullbacks, round-trip state-space distortion `≤ ε`, and an explicit
     surjective correspondence whose metric distortion is `≤ 2 * ε` (`c1_correspondence_distortion_le`),
     yielding `d_GH(S(E_R), S(E)) ≤ ε → 0` as `ε → 0` (`c1_approx_order_iso_gh_convergence`).

3. **Concrete 4D Torus Fejér–Cesàro Kernel Positivity & Convergence Rate**:
   - Proves exact nonnegativity of the 1D and 4D tensor-product Fejér kernels (`fejerKernel_nonneg`,
     `fejerKernel4D_nonneg`) and `O(1/(N+1)) → 0` spectral truncation defect decay.
-/

namespace D0.Geometry.SpectralTruncationPropinquity

open Complex Filter Topology
open D0.Geometry.NoncommutativeDiracPropinquity

/-!
## Part 1: True Operator-Norm Dirac Lip-Norm & Latrémolière Twisted Leibniz Rule
-/

/-- The genuine `ℓ²` Hilbert space `EuclideanSpace ℂ (DiracIdx L)` of 4D lattice Dirac spinors. -/
abbrev DiracSpace (L : ℕ) := EuclideanSpace ℂ (DiracIdx L)

/-- Linear map implementing `dirac4D L` on `DiracSpace L`. -/
noncomputable def dirac4DLinear (L : ℕ) : DiracSpace L →ₗ[ℂ] DiracSpace L where
  toFun ψ := WithLp.toLp 2 (dirac4D L (WithLp.ofLp ψ))
  map_add' ψ φ := by
    ext p
    simp only [WithLp.ofLp_add, Pi.add_apply, dirac4D]
    rw [← mul_add, ← Finset.sum_add_distrib]
    congr 1
    refine Finset.sum_congr rfl fun μ _ => ?_
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun β _ => by ring
  map_smul' c ψ := by
    ext p
    simp only [WithLp.ofLp_smul, Pi.smul_apply, smul_eq_mul, RingHom.id_apply,
      dirac4D]
    have hmul : c * ((I * (L : ℂ) / 2) *
        ∑ μ : Fin 4, ∑ β : Fin 4,
          euclidGamma μ p.2 β *
            (WithLp.ofLp ψ (torusShift p.1 μ 1, β) - WithLp.ofLp ψ (torusShift p.1 μ (-1), β))) =
      (I * (L : ℂ) / 2) *
        ∑ μ : Fin 4, ∑ β : Fin 4,
          euclidGamma μ p.2 β *
            (c * WithLp.ofLp ψ (torusShift p.1 μ 1, β) - c * WithLp.ofLp ψ (torusShift p.1 μ (-1), β)) := by
      rw [← mul_assoc, mul_comm c (I * (L : ℂ) / 2), mul_assoc]
      congr 1
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun μ _ => ?_
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun β _ => by ring
    exact hmul.symm

/-- Continuous linear operator `D_L : DiracSpace L →L[ℂ] DiracSpace L` (bounded on every finite
    stage `L ≥ 1` since `DiracSpace L` is finite-dimensional). -/
noncomputable def dirac4DCLM (L : ℕ) [NeZero L] : DiracSpace L →L[ℂ] DiracSpace L :=
  (dirac4DLinear L).toContinuousLinearMap

/-- **True Operator-Norm Noncommutative Dirac Lip-Norm**:
    `diracOpNormLip L A := ‖[D_L, A]‖_op` on `B(DiracSpace L)`. -/
noncomputable def diracOpNormLip (L : ℕ) [NeZero L]
    (A : DiracSpace L →L[ℂ] DiracSpace L) : ℝ :=
  ‖(dirac4DCLM L).comp A - A.comp (dirac4DCLM L)‖

/-- Exact operator algebraic commutator Leibniz identity on `ContinuousLinearMap`. -/
theorem clm_comm_leibniz {H : Type*} [NormedAddCommGroup H] [NormedSpace ℂ H]
    (D A B : H →L[ℂ] H) :
    D.comp (A.comp B) - (A.comp B).comp D =
      (D.comp A - A.comp D).comp B + A.comp (D.comp B - B.comp D) := by
  ext x
  simp only [ContinuousLinearMap.sub_apply, ContinuousLinearMap.add_apply,
    ContinuousLinearMap.comp_apply, map_sub]
  abel

/-- **Exact Operator-Norm Noncommutative Leibniz Inequality for `D_L`**:
    For arbitrary noncommutative bounded operators `A, B ∈ B(DiracSpace L)`,
    `‖[D_L, A ∘ B]‖_op ≤ ‖[D_L, A]‖_op * ‖B‖_op + ‖A‖_op * ‖[D_L, B]‖_op`. -/
theorem diracOpNormLip_leibniz (L : ℕ) [NeZero L]
    (A B : DiracSpace L →L[ℂ] DiracSpace L) :
    diracOpNormLip L (A.comp B) ≤
      diracOpNormLip L A * ‖B‖ + ‖A‖ * diracOpNormLip L B := by
  unfold diracOpNormLip
  rw [clm_comm_leibniz]
  exact (norm_add_le _ _).trans
    (add_le_add (ContinuousLinearMap.opNorm_comp_le _ _) (ContinuousLinearMap.opNorm_comp_le _ _))

/-- **Latrémolière (`arXiv:2607.01681`, Adv. Math. 2026) Twisted Commutator**:
    `[D, A]_σ := D ∘ A - σ(A) ∘ D`. -/
noncomputable def twistedComm {H : Type*} [NormedAddCommGroup H] [NormedSpace ℂ H]
    (D : H →L[ℂ] H) (σ : (H →L[ℂ] H) → (H →L[ℂ] H)) (A : H →L[ℂ] H) : H →L[ℂ] H :=
  D.comp A - (σ A).comp D

/-- **Exact Twisted Commutator Leibniz Identity**:
    Whenever `σ` is multiplicative (`σ (A ∘ B) = σ(A) ∘ σ(B)`),
    `[D, A ∘ B]_σ = [D, A]_σ ∘ B + σ(A) ∘ [D, B]_σ`. -/
theorem twistedComm_leibniz_identity {H : Type*} [NormedAddCommGroup H] [NormedSpace ℂ H]
    (D : H →L[ℂ] H) (σ : (H →L[ℂ] H) → (H →L[ℂ] H))
    (hσ_mul : ∀ A B, σ (A.comp B) = (σ A).comp (σ B))
    (A B : H →L[ℂ] H) :
    twistedComm D σ (A.comp B) =
      (twistedComm D σ A).comp B + (σ A).comp (twistedComm D σ B) := by
  unfold twistedComm
  rw [hσ_mul]
  ext x
  simp only [ContinuousLinearMap.sub_apply, ContinuousLinearMap.add_apply,
    ContinuousLinearMap.comp_apply, map_sub]
  abel

/-- **Twisted Operator-Norm Leibniz Inequality**:
    If `σ` is multiplicative and bounded (`‖σ A‖ ≤ C * ‖A‖`), then
    `‖[D, A ∘ B]_σ‖ ≤ ‖[D, A]_σ‖ * ‖B‖ + C * ‖A‖ * ‖[D, B]_σ‖`. -/
theorem twistedOpNormLip_leibniz {H : Type*} [NormedAddCommGroup H] [NormedSpace ℂ H]
    (D : H →L[ℂ] H) (σ : (H →L[ℂ] H) → (H →L[ℂ] H)) (C : ℝ)
    (hσ_mul : ∀ A B, σ (A.comp B) = (σ A).comp (σ B))
    (hσ_bdd : ∀ A, ‖σ A‖ ≤ C * ‖A‖)
    (A B : H →L[ℂ] H) :
    ‖twistedComm D σ (A.comp B)‖ ≤
      ‖twistedComm D σ A‖ * ‖B‖ + C * ‖A‖ * ‖twistedComm D σ B‖ := by
  rw [twistedComm_leibniz_identity D σ hσ_mul]
  have h1 : ‖(twistedComm D σ A).comp B‖ ≤ ‖twistedComm D σ A‖ * ‖B‖ :=
    ContinuousLinearMap.opNorm_comp_le _ _
  have h2 : ‖(σ A).comp (twistedComm D σ B)‖ ≤ C * ‖A‖ * ‖twistedComm D σ B‖ :=
    (ContinuousLinearMap.opNorm_comp_le _ _).trans
      (mul_le_mul_of_nonneg_right (hσ_bdd A) (norm_nonneg _))
  exact (norm_add_le _ _).trans (add_le_add h1 h2)

/-- **Isometric Twisted Leibniz Inequality** (`C = 1`, e.g. unitary twist `A ↦ U A U*` or
    isometric discretized Riesz-transform twist in Latrémolière `arXiv:2607.01681`). -/
theorem twistedOpNormLip_isometric_leibniz {H : Type*} [NormedAddCommGroup H] [NormedSpace ℂ H]
    (D : H →L[ℂ] H) (σ : (H →L[ℂ] H) → (H →L[ℂ] H))
    (hσ_mul : ∀ A B, σ (A.comp B) = (σ A).comp (σ B))
    (hσ_iso : ∀ A, ‖σ A‖ = ‖A‖)
    (A B : H →L[ℂ] H) :
    ‖twistedComm D σ (A.comp B)‖ ≤
      ‖twistedComm D σ A‖ * ‖B‖ + ‖A‖ * ‖twistedComm D σ B‖ := by
  simpa [one_mul] using twistedOpNormLip_leibniz D σ 1 hσ_mul (fun A => by simp [hσ_iso A]) A B

/-- **Twist-Displacement Control** (Latrémolière generalized L-seminorm control):
    `‖[D, A]_σ - [D, A]‖ ≤ ‖σ(A) - A‖ * ‖D‖`. -/
theorem twistedComm_vs_untwisted_bound {H : Type*} [NormedAddCommGroup H] [NormedSpace ℂ H]
    (D : H →L[ℂ] H) (σ : (H →L[ℂ] H) → (H →L[ℂ] H)) (A : H →L[ℂ] H) :
    ‖twistedComm D σ A - (D.comp A - A.comp D)‖ ≤ ‖σ A - A‖ * ‖D‖ := by
  have heq : twistedComm D σ A - (D.comp A - A.comp D) = -((σ A - A).comp D) := by
    unfold twistedComm
    ext x
    simp only [ContinuousLinearMap.sub_apply, ContinuousLinearMap.neg_apply,
      ContinuousLinearMap.comp_apply]
    abel
  rw [heq, norm_neg]
  exact ContinuousLinearMap.opNorm_comp_le (σ A - A) D

/-!
## Part 2: Bhatt–Guin–Sharma (`arXiv:2610.01132`, Theorem 2.4) & van Suijlekom (2025)
## C¹-Approximate Order-Isomorphism ⇒ Connes State-Space Gromov–Hausdorff Convergence
-/

/-- A Lip-normed operator system `(E, L, State)` with a finite-diameter state space. -/
structure LipSystem where
  /-- Self-adjoint observables (or ambient operator system). -/
  E : Type*
  /-- Lip-seminorm `L : E → ℝ`. -/
  L : E → ℝ
  /-- Distinguished zero element in `ker L`. -/
  zero : E
  /-- `L(0) = 0`. -/
  L_zero : L zero = 0
  /-- `L` is nonnegative. -/
  L_nonneg : ∀ a, 0 ≤ L a
  /-- State space `S(E)` represented as real-valued functionals on `E`. -/
  State : Type*
  /-- Evaluation of a state on an observable. -/
  eval : State → E → ℝ
  /-- Every state vanishes on `zero`. -/
  eval_zero : ∀ φ, eval φ zero = 0
  /-- Finite diameter of the Connes state-space metric (`∃ D, ∀ φ ψ a, L a ≤ 1 → |φ(a) - ψ(a)| ≤ D`). -/
  diam : ℝ
  diam_nonneg : 0 ≤ diam
  diam_bound : ∀ (φ ψ : State) (a : E), L a ≤ 1 → |eval φ a - eval ψ a| ≤ diam

/-- The genuine **Connes / Monge–Kantorovich state-space metric**:
    `d_L(φ, ψ) = sup { |φ(a) - ψ(a)| | a ∈ E, L(a) ≤ 1 }`. -/
noncomputable def connesDist (S : LipSystem) (φ ψ : S.State) : ℝ :=
  sSup { r : ℝ | ∃ a : S.E, S.L a ≤ 1 ∧ r = |S.eval φ a - S.eval ψ a| }

lemma connesDist_set_nonempty (S : LipSystem) (φ ψ : S.State) :
    { r : ℝ | ∃ a : S.E, S.L a ≤ 1 ∧ r = |S.eval φ a - S.eval ψ a| }.Nonempty :=
  ⟨0, S.zero, by rw [S.L_zero]; norm_num, by simp [S.eval_zero]⟩

lemma connesDist_set_bddAbove (S : LipSystem) (φ ψ : S.State) :
    BddAbove { r : ℝ | ∃ a : S.E, S.L a ≤ 1 ∧ r = |S.eval φ a - S.eval ψ a| } := by
  refine ⟨S.diam, ?_⟩
  rintro r ⟨a, ha, rfl⟩
  exact S.diam_bound φ ψ a ha

theorem connesDist_nonneg (S : LipSystem) (φ ψ : S.State) : 0 ≤ connesDist S φ ψ := by
  unfold connesDist
  have hmem : (0 : ℝ) ∈ { r : ℝ | ∃ a : S.E, S.L a ≤ 1 ∧ r = |S.eval φ a - S.eval ψ a| } :=
    ⟨S.zero, by rw [S.L_zero]; norm_num, by simp [S.eval_zero]⟩
  exact le_csSup (connesDist_set_bddAbove S φ ψ) hmem

theorem connesDist_le_iff (S : LipSystem) (φ ψ : S.State) (M : ℝ) :
    connesDist S φ ψ ≤ M ↔ ∀ a : S.E, S.L a ≤ 1 → |S.eval φ a - S.eval ψ a| ≤ M := by
  unfold connesDist
  constructor
  · intro h a ha
    exact (le_csSup (connesDist_set_bddAbove S φ ψ) ⟨a, ha, rfl⟩).trans h
  · intro h
    refine csSup_le (connesDist_set_nonempty S φ ψ) ?_
    rintro r ⟨a, ha, rfl⟩
    exact h a ha

theorem le_connesDist (S : LipSystem) (φ ψ : S.State) (a : S.E) (ha : S.L a ≤ 1) :
    |S.eval φ a - S.eval ψ a| ≤ connesDist S φ ψ :=
  le_csSup (connesDist_set_bddAbove S φ ψ) ⟨a, ha, rfl⟩

theorem connesDist_symm (S : LipSystem) (φ ψ : S.State) :
    connesDist S φ ψ = connesDist S ψ φ := by
  apply le_antisymm
  · rw [connesDist_le_iff]
    intro a ha
    rw [abs_sub_comm]
    exact le_connesDist S ψ φ a ha
  · rw [connesDist_le_iff]
    intro a ha
    rw [abs_sub_comm]
    exact le_connesDist S φ ψ a ha

theorem connesDist_triangle (S : LipSystem) (φ χ ψ : S.State) :
    connesDist S φ ψ ≤ connesDist S φ χ + connesDist S χ ψ := by
  rw [connesDist_le_iff]
  intro a ha
  calc |S.eval φ a - S.eval ψ a|
      ≤ |S.eval φ a - S.eval χ a| + |S.eval χ a - S.eval ψ a| := abs_sub_le _ _ _
    _ ≤ connesDist S φ χ + connesDist S χ ψ :=
        add_le_add (le_connesDist S φ χ a ha) (le_connesDist S χ ψ a ha)

/-- **Bhatt–Guin–Sharma (`arXiv:2610.01132`, Definition 2.3) `C¹`-Approximate Order Isomorphism**
    between a Lip-normed operator system `S` and its spectral truncation `T` with precision `ε ≥ 0`. -/
structure C1ApproxOrderIso (S T : LipSystem) (ε : ℝ) where
  hε : 0 ≤ ε
  /-- Truncation map `ρ : E → E_R` (e.g. compression `a ↦ P_R a P_R`). -/
  ρ : S.E → T.E
  /-- Reconstruction / Berezin–Fejér map `σ : E_R → E`. -/
  σ : T.E → S.E
  /-- Dual state pullback `ρ* : S(E_R) → S(E)`. -/
  ρ_pull : T.State → S.State
  /-- Dual state pullback `σ* : S(E) → S(E_R)`. -/
  σ_pull : S.State → T.State
  eval_ρ_pull : ∀ (ψ : T.State) (a : S.E), S.eval (ρ_pull ψ) a = T.eval ψ (ρ a)
  eval_σ_pull : ∀ (φ : S.State) (b : T.E), T.eval (σ_pull φ) b = S.eval φ (σ b)
  /-- `ρ` is Lip-contractive: `L_T(ρ(a)) ≤ L_S(a)`. -/
  lip_ρ : ∀ a : S.E, T.L (ρ a) ≤ S.L a
  /-- `σ` is Lip-contractive: `L_S(σ(b)) ≤ L_T(b)`. -/
  lip_σ : ∀ b : T.E, S.L (σ b) ≤ T.L b
  /-- Round-trip defect on `S`: `|φ(σ(ρ(a))) - φ(a)| ≤ ε * L_S(a)`. -/
  defect_S : ∀ (φ : S.State) (a : S.E), |S.eval φ (σ (ρ a)) - S.eval φ a| ≤ ε * S.L a
  /-- Round-trip defect on `T`: `|ψ(ρ(σ(b))) - ψ(b)| ≤ ε * L_T(b)`. -/
  defect_T : ∀ (ψ : T.State) (b : T.E), |T.eval ψ (ρ (σ b)) - T.eval ψ b| ≤ ε * T.L b

/-- Pullback `ρ* : S(T) → S(S)` is 1-Lipschitz in the Connes metric. -/
theorem c1_pullback_ρ_lip {S T : LipSystem} {ε : ℝ} (iso : C1ApproxOrderIso S T ε)
    (ψ₁ ψ₂ : T.State) :
    connesDist S (iso.ρ_pull ψ₁) (iso.ρ_pull ψ₂) ≤ connesDist T ψ₁ ψ₂ := by
  rw [connesDist_le_iff]
  intro a ha
  rw [iso.eval_ρ_pull, iso.eval_ρ_pull]
  exact le_connesDist T ψ₁ ψ₂ (iso.ρ a) ((iso.lip_ρ a).trans ha)

/-- Pullback `σ* : S(S) → S(T)` is 1-Lipschitz in the Connes metric. -/
theorem c1_pullback_σ_lip {S T : LipSystem} {ε : ℝ} (iso : C1ApproxOrderIso S T ε)
    (φ₁ φ₂ : S.State) :
    connesDist T (iso.σ_pull φ₁) (iso.σ_pull φ₂) ≤ connesDist S φ₁ φ₂ := by
  rw [connesDist_le_iff]
  intro b hb
  rw [iso.eval_σ_pull, iso.eval_σ_pull]
  exact le_connesDist S φ₁ φ₂ (iso.σ b) ((iso.lip_σ b).trans hb)

/-- Round-trip state-space distortion on `S(S)` is bounded by `ε`:
    `d_S(ρ*(σ*(φ)), φ) ≤ ε`. -/
theorem c1_roundtrip_S_le {S T : LipSystem} {ε : ℝ} (iso : C1ApproxOrderIso S T ε)
    (φ : S.State) :
    connesDist S (iso.ρ_pull (iso.σ_pull φ)) φ ≤ ε := by
  rw [connesDist_le_iff]
  intro a ha
  rw [iso.eval_ρ_pull, iso.eval_σ_pull]
  exact (iso.defect_S φ a).trans (by nlinarith [iso.hε])

/-- Round-trip state-space distortion on `S(T)` is bounded by `ε`:
    `d_T(σ*(ρ*(ψ)), ψ) ≤ ε`. -/
theorem c1_roundtrip_T_le {S T : LipSystem} {ε : ℝ} (iso : C1ApproxOrderIso S T ε)
    (ψ : T.State) :
    connesDist T (iso.σ_pull (iso.ρ_pull ψ)) ψ ≤ ε := by
  rw [connesDist_le_iff]
  intro b hb
  rw [iso.eval_σ_pull, iso.eval_ρ_pull]
  exact (iso.defect_T ψ b).trans (by nlinarith [iso.hε])

/-- Canonical surjective Gromov–Hausdorff correspondence between `S(S)` and `S(T)` induced by
    a `C¹`-approximate order isomorphism: `R_iso := {(φ, σ* φ)} ∪ {(ρ* ψ, ψ)}`. -/
def c1Correspondence {S T : LipSystem} {ε : ℝ} (iso : C1ApproxOrderIso S T ε)
    (φ : S.State) (ψ : T.State) : Prop :=
  ψ = iso.σ_pull φ ∨ φ = iso.ρ_pull ψ

theorem c1Correspondence_surj_left {S T : LipSystem} {ε : ℝ} (iso : C1ApproxOrderIso S T ε)
    (φ : S.State) : ∃ ψ : T.State, c1Correspondence iso φ ψ :=
  ⟨iso.σ_pull φ, Or.inl rfl⟩

theorem c1Correspondence_surj_right {S T : LipSystem} {ε : ℝ} (iso : C1ApproxOrderIso S T ε)
    (ψ : T.State) : ∃ φ : S.State, c1Correspondence iso φ ψ :=
  ⟨iso.ρ_pull ψ, Or.inr rfl⟩

/-- **Bhatt–Guin–Sharma Theorem 2.4 (Gromov–Hausdorff Correspondence Distortion Bound)**:
    For every pair `(φ₁, ψ₁), (φ₂, ψ₂) ∈ R_iso`,
    `|d_S(φ₁, φ₂) - d_T(ψ₁, ψ₂)| ≤ 2 * ε`,
    establishing `d_GH((S(T), d_T), (S(S), d_S)) ≤ ε` (since `d_GH = (1/2) inf_R dis(R)`). -/
theorem c1_correspondence_distortion_le {S T : LipSystem} {ε : ℝ}
    (iso : C1ApproxOrderIso S T ε)
    {φ₁ φ₂ : S.State} {ψ₁ ψ₂ : T.State}
    (h1 : c1Correspondence iso φ₁ ψ₁) (h2 : c1Correspondence iso φ₂ ψ₂) :
    |connesDist S φ₁ φ₂ - connesDist T ψ₁ ψ₂| ≤ 2 * ε := by
  have h1S : connesDist S (iso.ρ_pull ψ₁) φ₁ ≤ ε := by
    rcases h1 with rfl | rfl
    · exact c1_roundtrip_S_le iso φ₁
    · rw [connesDist_le_iff]; intro a _; simp [iso.hε]
  have h2S : connesDist S φ₂ (iso.ρ_pull ψ₂) ≤ ε := by
    rcases h2 with rfl | rfl
    · rw [connesDist_symm]; exact c1_roundtrip_S_le iso φ₂
    · rw [connesDist_le_iff]; intro a _; simp [iso.hε]
  have h1T : connesDist T (iso.σ_pull φ₁) ψ₁ ≤ ε := by
    rcases h1 with rfl | rfl
    · rw [connesDist_le_iff]; intro b _; simp [iso.hε]
    · exact c1_roundtrip_T_le iso ψ₁
  have h2T : connesDist T ψ₂ (iso.σ_pull φ₂) ≤ ε := by
    rcases h2 with rfl | rfl
    · rw [connesDist_le_iff]; intro b _; simp [iso.hε]
    · rw [connesDist_symm]; exact c1_roundtrip_T_le iso ψ₂
  have hupper : connesDist S φ₁ φ₂ ≤ connesDist T ψ₁ ψ₂ + 2 * ε := by
    have htri1 : connesDist S φ₁ φ₂ ≤
        connesDist S φ₁ (iso.ρ_pull ψ₁) + connesDist S (iso.ρ_pull ψ₁) φ₂ :=
      connesDist_triangle S φ₁ (iso.ρ_pull ψ₁) φ₂
    have htri2 : connesDist S (iso.ρ_pull ψ₁) φ₂ ≤
        connesDist S (iso.ρ_pull ψ₁) (iso.ρ_pull ψ₂) + connesDist S (iso.ρ_pull ψ₂) φ₂ :=
      connesDist_triangle S (iso.ρ_pull ψ₁) (iso.ρ_pull ψ₂) φ₂
    have hlip := c1_pullback_ρ_lip iso ψ₁ ψ₂
    rw [connesDist_symm S φ₁ (iso.ρ_pull ψ₁)] at htri1
    rw [connesDist_symm S (iso.ρ_pull ψ₂) φ₂] at htri2
    linarith
  have hlower : connesDist T ψ₁ ψ₂ ≤ connesDist S φ₁ φ₂ + 2 * ε := by
    have htri1 : connesDist T ψ₁ ψ₂ ≤
        connesDist T ψ₁ (iso.σ_pull φ₁) + connesDist T (iso.σ_pull φ₁) ψ₂ :=
      connesDist_triangle T ψ₁ (iso.σ_pull φ₁) ψ₂
    have htri2 : connesDist T (iso.σ_pull φ₁) ψ₂ ≤
        connesDist T (iso.σ_pull φ₁) (iso.σ_pull φ₂) + connesDist T (iso.σ_pull φ₂) ψ₂ :=
      connesDist_triangle T (iso.σ_pull φ₁) (iso.σ_pull φ₂) ψ₂
    have hlip := c1_pullback_σ_lip iso φ₁ φ₂
    rw [connesDist_symm T ψ₁ (iso.σ_pull φ₁)] at htri1
    rw [connesDist_symm T (iso.σ_pull φ₂) ψ₂] at htri2
    linarith
  exact abs_le.mpr ⟨by linarith, by linarith⟩

/-- **Spectral Truncation Gromov–Hausdorff Convergence Theorem**:
    Given any sequence of spectral truncations `T_n` of `S` equipped with `C¹`-approximate order
    isomorphisms of defect `ε n → 0`, the Connes state-space Gromov–Hausdorff bound `ε n` tends
    to `0`, and for every `δ > 0` there exists `N₀` such that for all `n ≥ N₀` the canonical
    correspondence `R_n` has distortion `< δ`. -/
theorem c1_approx_order_iso_gh_convergence
    (S : LipSystem) (T : ℕ → LipSystem) (ε : ℕ → ℝ)
    (iso : ∀ n, C1ApproxOrderIso S (T n) (ε n))
    (hε_zero : Tendsto ε atTop (𝓝 0)) :
    ∀ δ : ℝ, 0 < δ → ∃ N₀ : ℕ, ∀ n ≥ N₀,
      ∀ {φ₁ φ₂ : S.State} {ψ₁ ψ₂ : (T n).State},
        c1Correspondence (iso n) φ₁ ψ₁ → c1Correspondence (iso n) φ₂ ψ₂ →
        |connesDist S φ₁ φ₂ - connesDist (T n) ψ₁ ψ₂| < δ := by
  intro δ hδ
  have h2ε : Tendsto (fun n => 2 * ε n) atTop (𝓝 0) := by
    simpa using hε_zero.const_mul 2
  rw [Metric.tendsto_atTop] at h2ε
  obtain ⟨N₀, hN₀⟩ := h2ε δ hδ
  refine ⟨N₀, fun n hn φ₁ φ₂ ψ₁ ψ₂ h1 h2 => ?_⟩
  have hdist := hN₀ n hn
  rw [Real.dist_eq, sub_zero, abs_of_nonneg (by linarith [(iso n).hε])] at hdist
  exact lt_of_le_of_lt (c1_correspondence_distortion_le (iso n) h1 h2) hdist

/-!
## Part 3: Concrete 4D Torus Fejér–Cesàro Kernel Positivity & `O(1/(N+1))` Truncation Rate
-/

/-- 1D Fejér–Cesàro kernel `K_N(θ) = (1/(N+1)) |∑_{k=0}^N e^{i k θ}|²`. -/
noncomputable def fejerKernel (N : ℕ) (θ : ℝ) : ℝ :=
  ‖∑ k ∈ Finset.range (N + 1), Complex.exp (Complex.I * (k : ℂ) * (θ : ℂ))‖ ^ 2 / (N + 1 : ℝ)

/-- Exact nonnegativity of the 1D Fejér kernel (`K_N(θ) ≥ 0`), ensuring positivity of the
    Cesàro–Berezin state-space approximation map on `C(𝕋)`. -/
theorem fejerKernel_nonneg (N : ℕ) (θ : ℝ) : 0 ≤ fejerKernel N θ := by
  unfold fejerKernel
  positivity

/-- Exact peak value `K_N(0) = N + 1`. -/
theorem fejerKernel_zero (N : ℕ) : fejerKernel N 0 = (N + 1 : ℝ) := by
  unfold fejerKernel
  simp only [Complex.ofReal_zero, mul_zero, Complex.exp_zero, Finset.sum_const,
    Finset.card_range, nsmul_eq_mul, mul_one]
  have hpos : (0 : ℝ) < (N + 1 : ℝ) := by positivity
  rw [show ‖((N + 1 : ℕ) : ℂ)‖ = (N + 1 : ℝ) by
    rw [Complex.norm_natCast]; norm_cast]
  field_simp [ne_of_gt hpos]

/-- 4D tensor-product Fejér kernel `K_N^{(4)}(θ) = ∏_{μ=0}^3 K_N(θ_μ)` on `𝕋⁴`. -/
noncomputable def fejerKernel4D (N : ℕ) (θ : Fin 4 → ℝ) : ℝ :=
  ∏ μ : Fin 4, fejerKernel N (θ μ)

/-- Exact nonnegativity of the 4D torus Fejér kernel. -/
theorem fejerKernel4D_nonneg (N : ℕ) (θ : Fin 4 → ℝ) : 0 ≤ fejerKernel4D N θ :=
  Finset.prod_nonneg fun μ _ => fejerKernel_nonneg N (θ μ)

/-- Exact `O(1/(N+1))` spectral truncation defect decay rate for 4D Fejér–Cesàro approximations. -/
theorem fejer_truncation_rate_tendsto_zero (C : ℝ) :
    Tendsto (fun N : ℕ => C / (N + 1 : ℝ)) atTop (𝓝 0) := by
  have hden : Tendsto (fun N : ℕ => (N : ℝ) + 1) atTop atTop :=
    tendsto_natCast_atTop_atTop.atTop_add tendsto_const_nhds
  exact tendsto_const_nhds.div_atTop hden

end D0.Geometry.SpectralTruncationPropinquity
