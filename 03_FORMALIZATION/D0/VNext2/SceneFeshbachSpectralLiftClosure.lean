import Mathlib.Data.Matrix.Basic
import Mathlib.Tactic
import D0.VNext2.SceneEndpointReynoldsExpectation
import D0.Spectral.InductiveSpectralTripleLift

/-!
# Concrete 33-Vertex Scene Spectral & Feshbach–Schur Lift Closure

Directly bridges D0's concrete 33-vertex tripartite scene graph `K(9, 11, 13)`
(`D0.VNext2.SceneEndpointReynoldsExpectation`, `D0.VNext2.ScenePathHistoryCanonicity`)
with the abstract inductive spectral-lift & power-dilation engine
(`D0.Spectral.InductiveSpectralTripleLift`), closing the mathematical mechanism of:
- `D0-VNEXT2-SCENE-SPECTRAL-LIFT-OWNER-001` (`BOOK_02 §02.15.5`)
- `D0-VNEXT2-SCENE-FESHBACH-LIFT-OWNER-001` (`BOOK_02 §02.15.5`)
- `D0-VNEXT-FESHBACH-TOWER-COMPATIBILITY-OWNER-001` (`BOOK_02/03 §03.21`)

## Main Proved Results (`0 sorry`, `0 custom axiom`, `0 native_decide`)
1. **Exact Detailed-Balance Hilbert Adjointness & Isometry on `K(9, 11, 13)`**:
   - With `⟨f, g⟩_π = ∑_v deg(v) f(v) g(v)` on `Fin 33 → ℚ` and `⟨φ, ψ⟩_E = ∑_γ φ(γ) ψ(γ)` on the
     718-dimensional level-1 history space `LevelOneSceneHistory → ℚ`:
     - `C1` is the exact adjoint of `Jt`: `⟨Jt f, ψ⟩_E = ⟨f, C1 ψ⟩_π` (`Jt_adjoint_C1`).
     - `Jt` is an exact isometry: `⟨Jt f, Jt g⟩_E = ⟨f, g⟩_π` (`Jt_weighted_isometry`).
     - `Π = Jt * C1` and `Q = I - Jt * C1` are complementary orthogonal projections
       (`reynoldsProj_selfAdjoint`, `archiveProj_idempotent`, `archiveProj_selfAdjoint`,
       `reynolds_archive_orth`).
     - `fullTransport` is self-adjoint in `⟨·, ·⟩_π` (`fullTransport_weighted_selfAdjoint`).
2. **Exact General Feshbach–Schur Memory-Collapse Equivalence & All-Orders Power Dilation**:
   - For any lifted transfer `U` satisfying `C1 * U * Jt = fullTransport`:
     `Q * U * Jt = 0 ↔ U * Jt = Jt * fullTransport` (`feshbach_memory_vanishes_iff_intertwining`).
   - Under `U * Jt = Jt * fullTransport`:
     - Every order-`k` Feshbach–Schur memory term `C1 * U * Q * (Q * U * Q)^k * Q * U * Jt`
       vanishes identically for ALL `k : ℕ` (`feshbach_all_orders_memory_vanish`), collapsing the
       entire reduced resolvent `W_eff(z)` to `z I - P` (`feshbach_resolvent_collapse`).
     - Exact power dilation `C1 * U^k * Jt = fullTransport^k` holds for ALL `k : ℕ`
       (`scene_transfer_power_dilation`, instantiating `InductiveSpectralTripleLift`), preserving
       every weighted observable expectation `⟨Jt f, (Jt O C1) U^k (Jt g)⟩_E = ⟨f, O P^k g⟩_π`
       (`scene_observable_expectation_preserved`).
3. **Concrete Unrestricted Markov Lift `U_unr` vs. Non-Backtracking Lift `U_nb` on 718 Edges**:
   - Both `U_unr` and `U_nb` satisfy the **identical** 1-step compressed descent
     `C1 * U_unr * Jt = C1 * U_nb * Jt = fullTransport`.
   - `U_unr` satisfies `U_unr * Jt = Jt * fullTransport`, so its Feshbach–Schur memory vanishes
     to all orders and it gives an exact isometric power dilation of `fullTransport`.
   - `U_nb` obeys the **universal closed-form leading Feshbach–Schur memory identity**
     `(C1 * U_nb * Q * U_nb * Jt) x x = -((fullTransport * fullTransport) x x) < 0`
     at every vertex `x : Fin 33` (`U_nb_leading_memory_diag_eq_neg_P2`), proving structurally why
     non-backtracking obstructs intertwining (`U_nb * Jt ≠ Jt * fullTransport`) and deriving from
     first principles the exact zone diagonal entries:
     `-23/480` (zone 9), `-41/880` (zone 11), `-7/160` (zone 13).

Epistemic boundary: `GR_closed=false`. Closes the exact finite-scene Hilbert/Feshbach/spectral-lift
mechanism on `K(9, 11, 13)`; physical identification with continuum spacetime dynamics remains separate.
-/

namespace D0.VNext2.SceneFeshbachSpectralLiftClosure

open Matrix Finset
open D0.Claims
open D0.Synthesis.SceneNormalizedQuotientDescent
open D0.VNext2.ScenePathHistoryCanonicity
open D0.VNext2.SceneEndpointReynoldsExpectation

instance : DecidableEq LevelOneSceneHistory :=
  inferInstanceAs (DecidableEq { p : Fin 33 × Fin 33 // SceneStep p.1 p.2 })

abbrev EdgeMat := Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ
abbrev VertMat := Matrix (Fin 33) (Fin 33) ℚ

/-! ## Part 1: Degree-Weighted Inner Product, Exact Adjointness `C1 = Jt*`, & Orthogonal Projections -/

/-- Degree-weighted stationary inner product `⟨f, g⟩_π = ∑_v deg(v) f(v) g(v)` on `Fin 33 → ℚ`. -/
def weightedInner (f g : Fin 33 → ℚ) : ℚ :=
  ∑ v : Fin 33, fullDegreeValue v * f v * g v

/-- Uniform inner product `⟨φ, ψ⟩_E = ∑_γ φ(γ) ψ(γ)` on the 718-edge level-1 history space. -/
def edgeInner (φ ψ : LevelOneSceneHistory → ℚ) : ℚ :=
  ∑ γ : LevelOneSceneHistory, φ γ * ψ γ

theorem weightedInner_symm (f g : Fin 33 → ℚ) : weightedInner f g = weightedInner g f := by
  unfold weightedInner
  refine Finset.sum_congr rfl fun v _ => by ring

theorem edgeInner_symm (φ ψ : LevelOneSceneHistory → ℚ) : edgeInner φ ψ = edgeInner ψ φ := by
  unfold edgeInner
  refine Finset.sum_congr rfl fun γ _ => by ring

/-- Pointwise evaluation of the endpoint lift: `(Jt *ᵥ f) γ = f (endpoint γ)`. -/
lemma Jt_mulVec_apply (f : Fin 33 → ℚ) (γ : LevelOneSceneHistory) :
    (Jt *ᵥ f) γ = f (endpoint γ) := by
  simp only [Matrix.mulVec, dotProduct, Jt, Matrix.of_apply]
  rw [Finset.sum_eq_single (endpoint γ)]
  · simp
  · intro v _ hv; simp [Ne.symm hv]
  · intro h; exact absurd (Finset.mem_univ (endpoint γ)) h

/-- **Theorem 1 (Exact Adjointness `C1 = Jt*`)**:
    `⟨Jt f, ψ⟩_E = ⟨f, C1 ψ⟩_π` for every vertex function `f` and history function `ψ`. -/
theorem Jt_adjoint_C1 (f : Fin 33 → ℚ) (ψ : LevelOneSceneHistory → ℚ) :
    edgeInner (Jt *ᵥ f) ψ = weightedInner f (C1 *ᵥ ψ) := by
  unfold edgeInner weightedInner
  simp_rw [Jt_mulVec_apply]
  have hR : ∑ v : Fin 33, fullDegreeValue v * f v * (C1 *ᵥ ψ) v =
      ∑ v : Fin 33, ∑ γ : LevelOneSceneHistory,
        if endpoint γ = v then f v * ψ γ else 0 := by
    refine Finset.sum_congr rfl fun v _ => ?_
    simp only [Matrix.mulVec, dotProduct, C1, Matrix.of_apply, Finset.mul_sum]
    refine Finset.sum_congr rfl fun γ _ => ?_
    by_cases h : endpoint γ = v
    · simp only [h, ↓reduceIte]
      have hne : fullDegreeValue v ≠ 0 := fullDegreeValue_ne_zero v
      field_simp [hne]
    · simp [h]
  rw [hR, Finset.sum_comm]
  refine Finset.sum_congr rfl fun γ _ => ?_
  rw [Finset.sum_eq_single (endpoint γ)]
  · simp
  · intro v _ hv; simp [Ne.symm hv]
  · intro h; exact absurd (Finset.mem_univ (endpoint γ)) h

/-- **Theorem 2 (Exact Weighted Isometry of `Jt`)**:
    `⟨Jt f, Jt g⟩_E = ⟨f, g⟩_π` for all `f, g : Fin 33 → ℚ`. -/
theorem Jt_weighted_isometry (f g : Fin 33 → ℚ) :
    edgeInner (Jt *ᵥ f) (Jt *ᵥ g) = weightedInner f g := by
  rw [Jt_adjoint_C1, Matrix.mulVec_mulVec, endpoint_average_left_inverse, Matrix.one_mulVec]

/-- Endpoint Reynolds projector `Π = Jt * C1` on the 718-edge history space. -/
def reynoldsProj : EdgeMat := Jt * C1

/-- Complementary archive / memory projector `Q = I - Jt * C1` on the 718-edge history space. -/
def archiveProj : EdgeMat := (1 : EdgeMat) - reynoldsProj

theorem reynoldsProj_selfAdjoint (φ ψ : LevelOneSceneHistory → ℚ) :
    edgeInner (reynoldsProj *ᵥ φ) ψ = edgeInner φ (reynoldsProj *ᵥ ψ) := by
  unfold reynoldsProj
  rw [← Matrix.mulVec_mulVec, Jt_adjoint_C1, weightedInner_symm, ← Jt_adjoint_C1,
    Matrix.mulVec_mulVec, edgeInner_symm]

theorem archiveProj_idempotent : archiveProj * archiveProj = archiveProj := by
  unfold archiveProj
  rw [Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one,
    show reynoldsProj * reynoldsProj = reynoldsProj from endpoint_reynolds_idempotent]
  abel

theorem reynolds_archive_orth :
    reynoldsProj * archiveProj = 0 ∧ archiveProj * reynoldsProj = 0 := by
  unfold archiveProj
  have hid : reynoldsProj * reynoldsProj = reynoldsProj := endpoint_reynolds_idempotent
  constructor
  · rw [Matrix.mul_sub, Matrix.mul_one, hid, sub_self]
  · rw [Matrix.sub_mul, Matrix.one_mul, hid, sub_self]

theorem archiveProj_selfAdjoint (φ ψ : LevelOneSceneHistory → ℚ) :
    edgeInner (archiveProj *ᵥ φ) ψ = edgeInner φ (archiveProj *ᵥ ψ) := by
  have hsubL : edgeInner (archiveProj *ᵥ φ) ψ =
      edgeInner φ ψ - edgeInner (reynoldsProj *ᵥ φ) ψ := by
    unfold archiveProj edgeInner
    simp only [Matrix.sub_mulVec, Matrix.one_mulVec, Pi.sub_apply, sub_mul, Finset.sum_sub_distrib]
  have hsubR : edgeInner φ (archiveProj *ᵥ ψ) =
      edgeInner φ ψ - edgeInner φ (reynoldsProj *ᵥ ψ) := by
    unfold archiveProj edgeInner
    simp only [Matrix.sub_mulVec, Matrix.one_mulVec, Pi.sub_apply, mul_sub, Finset.sum_sub_distrib]
  rw [hsubL, hsubR, reynoldsProj_selfAdjoint]

/-- **Theorem 3 (Self-Adjointness of `fullTransport` in `⟨·, ·⟩_π`)**:
    `⟨P f, g⟩_π = ⟨f, P g⟩_π`, directly from `edge_reversal_detailed_balance`. -/
theorem fullTransport_weighted_selfAdjoint (f g : Fin 33 → ℚ) :
    weightedInner (fullTransport *ᵥ f) g = weightedInner f (fullTransport *ᵥ g) := by
  unfold weightedInner
  simp only [Matrix.mulVec, dotProduct, Finset.mul_sum, Finset.sum_mul]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun u _ => Finset.sum_congr rfl fun v _ => ?_
  have hdb := edge_reversal_detailed_balance v u
  have h1 : fullDegreeValue v * (fullTransport v u * f u) * g v =
      (fullDegreeValue v * fullTransport v u) * f u * g v := by ring
  have h2 : fullDegreeValue u * f u * (fullTransport u v * g v) =
      (fullDegreeValue u * fullTransport u v) * f u * g v := by ring
  rw [h1, h2, hdb]

/-! ## Part 2: Exact General Feshbach–Schur Memory-Collapse & All-Orders Power Dilation -/

/-- **Theorem 4 (Exact Feshbach–Schur Memory-Collapse Equivalence)**:
    For ANY lifted transfer `U` satisfying `C1 * U * Jt = fullTransport`,
    the active-to-archive coupling `Q * U * Jt` vanishes **if and only if** `U` intertwines `Jt`:
    `Q * U * Jt = 0 ↔ U * Jt = Jt * fullTransport`. -/
theorem feshbach_memory_vanishes_iff_intertwining (U : EdgeMat)
    (hdesc : C1 * U * Jt = fullTransport) :
    archiveProj * U * Jt = 0 ↔ U * Jt = Jt * fullTransport := by
  have hQ : archiveProj * U * Jt = U * Jt - Jt * fullTransport := by
    unfold archiveProj reynoldsProj
    calc ((1 : EdgeMat) - Jt * C1) * U * Jt
        = U * Jt - Jt * (C1 * U * Jt) := by
          rw [Matrix.sub_mul, Matrix.one_mul, Matrix.sub_mul]; simp only [Matrix.mul_assoc]
      _ = U * Jt - Jt * fullTransport := by rw [hdesc]
  rw [hQ, sub_eq_zero]

/-- **Theorem 5 (All-Orders Feshbach–Schur Memory Vanishing & Resolvent Collapse)**:
    Whenever `U * Jt = Jt * fullTransport`:
    1. `Q * U * Jt = 0`;
    2. EVERY order-`k` Feshbach–Schur memory term `C1 * U * Q * (Q * U * Q)^k * Q * U * Jt = 0`;
    3. For any `z : ℚ` and any archive resolvent matrix `R_Q : EdgeMat`,
       the Feshbach–Schur effective operator `W_eff(z) = (zI - P) - C1 U Q R_Q Q U Jt`
       collapses identically to `zI - P`. -/
theorem feshbach_all_orders_memory_vanish_and_resolvent_collapse (U : EdgeMat)
    (hinter : U * Jt = Jt * fullTransport) :
    archiveProj * U * Jt = 0 ∧
    (∀ k : ℕ, C1 * U * archiveProj * (archiveProj * U * archiveProj) ^ k * archiveProj * U * Jt = 0) ∧
    (∀ (z : ℚ) (R_Q : EdgeMat),
      (z • (1 : VertMat) - fullTransport) - C1 * U * archiveProj * R_Q * archiveProj * U * Jt =
        z • (1 : VertMat) - fullTransport) := by
  have hdesc : C1 * U * Jt = fullTransport := by
    rw [Matrix.mul_assoc, hinter, ← Matrix.mul_assoc, endpoint_average_left_inverse, Matrix.one_mul]
  have hQ0 : archiveProj * U * Jt = 0 :=
    (feshbach_memory_vanishes_iff_intertwining U hdesc).mpr hinter
  refine ⟨hQ0, fun k => ?_, fun z R_Q => ?_⟩
  · calc C1 * U * archiveProj * (archiveProj * U * archiveProj) ^ k * archiveProj * U * Jt
        = (C1 * U * archiveProj * (archiveProj * U * archiveProj) ^ k) * (archiveProj * U * Jt) := by
          simp only [Matrix.mul_assoc]
      _ = 0 := by rw [hQ0, Matrix.mul_zero]
  · have hmem0 : C1 * U * archiveProj * R_Q * archiveProj * U * Jt = 0 := by
      calc C1 * U * archiveProj * R_Q * archiveProj * U * Jt
          = (C1 * U * archiveProj * R_Q) * (archiveProj * U * Jt) := by
            simp only [Matrix.mul_assoc]
        _ = 0 := by rw [hQ0, Matrix.mul_zero]
    rw [hmem0, sub_zero]

/-- **Theorem 6 (Concrete Power Dilation & Weighted Observable Preservation on `K(9, 11, 13)`)**:
    Directly instantiates `D0.Spectral.InductiveSpectralTripleLift.transfer_lift_power_dilation`
    on the 33-vertex scene: whenever `U * Jt = Jt * fullTransport`,
    1. `U^k * Jt = Jt * fullTransport^k` for ALL `k : ℕ`;
    2. `C1 * U^k * Jt = fullTransport^k` for ALL `k : ℕ`;
    3. Every vertex observable `O : VertMat` lifted to `Jt * O * C1` preserves all weighted
       expectation values identically at every step `k : ℕ`:
       `⟨Jt f, (Jt O C1) U^k (Jt g)⟩_E = ⟨f, O (P^k g)⟩_π`. -/
theorem scene_transfer_power_dilation_and_observable_preservation (U : EdgeMat)
    (hinter : U * Jt = Jt * fullTransport) :
    (∀ k : ℕ, U ^ k * Jt = Jt * fullTransport ^ k) ∧
    (∀ k : ℕ, C1 * U ^ k * Jt = fullTransport ^ k) ∧
    (∀ (O : VertMat) (k : ℕ) (f g : Fin 33 → ℚ),
      edgeInner (Jt *ᵥ f) ((Jt * O * C1) *ᵥ ((U ^ k) *ᵥ (Jt *ᵥ g))) =
        weightedInner f (O *ᵥ ((fullTransport ^ k) *ᵥ g))) := by
  have hpow : ∀ k : ℕ, U ^ k * Jt = Jt * fullTransport ^ k := by
    intro k
    induction k with
    | zero => simp
    | succ k ih =>
      rw [pow_succ', pow_succ', Matrix.mul_assoc, ih, ← Matrix.mul_assoc, hinter, Matrix.mul_assoc]
  have hdil : ∀ k : ℕ, C1 * U ^ k * Jt = fullTransport ^ k := fun k => by
    have _hstep := D0.Spectral.InductiveSpectralTripleLift.transfer_lift_power_dilation
      (P := fun v => fullTransport *ᵥ v) (U := fun w => U *ᵥ w)
      (J := fun v => Jt *ᵥ v) (Jstar := fun w => C1 *ᵥ w)
      (fun v => by dsimp; rw [Matrix.mulVec_mulVec, endpoint_average_left_inverse, Matrix.one_mulVec])
      (fun v => by dsimp; rw [Matrix.mulVec_mulVec, hinter, ← Matrix.mulVec_mulVec]) k
    rw [Matrix.mul_assoc, hpow k, ← Matrix.mul_assoc, endpoint_average_left_inverse, Matrix.one_mul]
  refine ⟨hpow, hdil, fun O k f g => ?_⟩
  rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec,
    show (Jt * O * C1) * U ^ k * Jt = Jt * (O * (C1 * U ^ k * Jt)) by simp only [Matrix.mul_assoc],
    hdil k, ← Matrix.mulVec_mulVec, Jt_weighted_isometry, ← Matrix.mulVec_mulVec]

/-! ## Part 3: Concrete Unrestricted Markov Lift `U_unr` vs. Non-Backtracking Lift `U_nb` -/

/-- Exact entry formula for `fullTransport u v`. -/
lemma fullTransport_apply (u v : Fin 33) :
    fullTransport u v = if SceneStep u v then (fullDegreeValue u)⁻¹ else 0 := by
  unfold fullTransport fullDegreeInv SceneStep
  simp only [Matrix.diagonal_mul]
  unfold Adj31
  simp only [Matrix.of_apply]
  by_cases h : zone31 u = zone31 v <;> simp [h]

/-- Every vertex of `K(9, 11, 13)` has degree at least 20 (`deg ∈ {24, 22, 20}`). -/
lemma fullDegreeValue_ge_20 (v : Fin 33) : 20 ≤ fullDegreeValue v := by
  rw [fullDegreeValue_eq_zoneDegree v]
  generalize zone31 v = z
  fin_cases z <;> norm_num [zoneDegree]

lemma fullDegreeValue_sub_one_ne_zero (v : Fin 33) : fullDegreeValue v - 1 ≠ 0 := by
  linarith [fullDegreeValue_ge_20 v]

/-- Sum over all oriented edges with fixed source `u`. -/
lemma sum_edges_with_source (u : Fin 33) (F : Fin 33 → ℚ) :
    (∑ γ : LevelOneSceneHistory, if source γ = u then F (endpoint γ) else 0) =
      ∑ w : Fin 33, if SceneStep u w then F w else 0 := by
  have hL : (∑ γ : LevelOneSceneHistory, if source γ = u then F (endpoint γ) else 0) =
      ∑ p : Fin 33 × Fin 33, if SceneStep p.1 p.2 then (if p.1 = u then F p.2 else 0) else 0 := by
    symm
    rw [← Finset.sum_filter]
    refine (Finset.sum_bij (fun γ _ => γ.val) ?_ ?_ ?_ ?_).symm
    · intro γ _; exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, γ.property⟩
    · intro a _ b _ hab; exact Subtype.ext hab
    · intro p hp
      have hp' := (Finset.mem_filter.mp hp).2
      exact ⟨⟨p, hp'⟩, Finset.mem_univ _, rfl⟩
    · intro γ _; rfl
  rw [hL, Fintype.sum_prod_type, Finset.sum_eq_single u]
  · refine Finset.sum_congr rfl fun w _ => by simp
  · intro x _ hx
    refine Finset.sum_eq_zero fun w _ => by simp [hx]
  · intro h; exact absurd (Finset.mem_univ u) h

/-- Sum over all oriented edges with fixed endpoint `v`. -/
lemma sum_edges_with_endpoint (v : Fin 33) (F : Fin 33 → ℚ) :
    (∑ γ : LevelOneSceneHistory, if endpoint γ = v then F (source γ) else 0) =
      ∑ u : Fin 33, if SceneStep u v then F u else 0 := by
  have hL : (∑ γ : LevelOneSceneHistory, if endpoint γ = v then F (source γ) else 0) =
      ∑ p : Fin 33 × Fin 33, if SceneStep p.1 p.2 then (if p.2 = v then F p.1 else 0) else 0 := by
    symm
    rw [← Finset.sum_filter]
    refine (Finset.sum_bij (fun γ _ => γ.val) ?_ ?_ ?_ ?_).symm
    · intro γ _; exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, γ.property⟩
    · intro a _ b _ hab; exact Subtype.ext hab
    · intro p hp
      have hp' := (Finset.mem_filter.mp hp).2
      exact ⟨⟨p, hp'⟩, Finset.mem_univ _, rfl⟩
    · intro γ _; rfl
  rw [hL, Fintype.sum_prod_type, Finset.sum_comm, Finset.sum_eq_single v]
  · refine Finset.sum_congr rfl fun u _ => by simp
  · intro y _ hy
    refine Finset.sum_eq_zero fun u _ => by simp [hy]
  · intro h; exact absurd (Finset.mem_univ v) h

/-- Number of neighbors of `v` equals `fullDegreeValue v`. -/
lemma sum_sceneStep_eq_degree (v : Fin 33) :
    (∑ u : Fin 33, if SceneStep u v then (1 : ℚ) else 0) = fullDegreeValue v := by
  rw [← sum_edges_with_endpoint v (fun _ => (1 : ℚ))]
  exact endpoint_counting_mass_eq_degree v

/-- **Concrete Unrestricted Markov Transfer `U_unr`** on the 718 oriented edges:
    steps from `(u, v)` uniformly to any outgoing edge `(v, w)` (`w ∼ v`). -/
def U_unr : EdgeMat :=
  Matrix.of fun γ₁ γ₂ =>
    if source γ₂ = endpoint γ₁ then (fullDegreeValue (endpoint γ₁))⁻¹ else 0

/-- **Theorem 7 (Exact Intertwining & All-Orders Feshbach Collapse of `U_unr`)**:
    On the concrete 718-edge D0 scene graph, `U_unr * Jt = Jt * fullTransport` holds identically,
    hence `U_unr` has zero Feshbach–Schur memory at every order and gives an exact isometric
    power dilation `C1 * U_unr^k * Jt = fullTransport^k` preserving all observables. -/
theorem U_unr_intertwines_Jt : U_unr * Jt = Jt * fullTransport := by
  ext γ₁ v
  simp only [Matrix.mul_apply, U_unr, Jt, Matrix.of_apply]
  have hR : (∑ w : Fin 33, (if endpoint γ₁ = w then (1 : ℚ) else 0) * fullTransport w v) =
      fullTransport (endpoint γ₁) v := by
    rw [Finset.sum_eq_single (endpoint γ₁)]
    · simp
    · intro w _ hw; simp [Ne.symm hw]
    · intro h; exact absurd (Finset.mem_univ (endpoint γ₁)) h
  rw [hR, fullTransport_apply]
  have hL : (∑ γ₂ : LevelOneSceneHistory,
      (if source γ₂ = endpoint γ₁ then (fullDegreeValue (endpoint γ₁))⁻¹ else 0) *
        (if endpoint γ₂ = v then 1 else 0)) =
      ∑ γ₂ : LevelOneSceneHistory,
        if source γ₂ = endpoint γ₁ then
          (if endpoint γ₂ = v then (fullDegreeValue (endpoint γ₁))⁻¹ else 0)
        else 0 := by
    refine Finset.sum_congr rfl fun γ₂ _ => by split_ifs <;> ring
  rw [hL, sum_edges_with_source (endpoint γ₁)
    (fun w => if w = v then (fullDegreeValue (endpoint γ₁))⁻¹ else 0)]
  rw [Finset.sum_eq_single v]
  · simp
  · intro w _ hw; simp [hw]
  · intro h; exact absurd (Finset.mem_univ v) h

theorem U_unr_complete_feshbach_and_spectral_closure :
    C1 * U_unr * Jt = fullTransport ∧
    archiveProj * U_unr * Jt = 0 ∧
    (∀ k : ℕ, C1 * U_unr * archiveProj * (archiveProj * U_unr * archiveProj) ^ k * archiveProj * U_unr * Jt = 0) ∧
    (∀ k : ℕ, C1 * U_unr ^ k * Jt = fullTransport ^ k) ∧
    (∀ (O : VertMat) (k : ℕ) (f g : Fin 33 → ℚ),
      edgeInner (Jt *ᵥ f) ((Jt * O * C1) *ᵥ ((U_unr ^ k) *ᵥ (Jt *ᵥ g))) =
        weightedInner f (O *ᵥ ((fullTransport ^ k) *ᵥ g))) := by
  have hdesc : C1 * U_unr * Jt = fullTransport := by
    rw [Matrix.mul_assoc, U_unr_intertwines_Jt, ← Matrix.mul_assoc, endpoint_average_left_inverse,
      Matrix.one_mul]
  obtain ⟨hQ0, hall, _⟩ := feshbach_all_orders_memory_vanish_and_resolvent_collapse U_unr U_unr_intertwines_Jt
  obtain ⟨_, hdil, hobs⟩ := scene_transfer_power_dilation_and_observable_preservation U_unr U_unr_intertwines_Jt
  exact ⟨hdesc, hQ0, hall, hdil, hobs⟩

/-- **Concrete Non-Backtracking Normalized Transfer `U_nb`** on the 718 oriented edges:
    steps from `(u, v)` uniformly to any outgoing edge `(v, w)` with `w ≠ u`. -/
def U_nb : EdgeMat :=
  Matrix.of fun γ₁ γ₂ =>
    if source γ₂ = endpoint γ₁ ∧ endpoint γ₂ ≠ source γ₁ then
      (fullDegreeValue (endpoint γ₁) - 1)⁻¹
    else 0

/-- Exact entry formula for `U_nb * Jt`. -/
lemma U_nb_mul_Jt_apply (γ : LevelOneSceneHistory) (v : Fin 33) :
    (U_nb * Jt) γ v =
      if SceneStep (endpoint γ) v ∧ v ≠ source γ then
        (fullDegreeValue (endpoint γ) - 1)⁻¹
      else 0 := by
  simp only [Matrix.mul_apply, U_nb, Jt, Matrix.of_apply]
  have hL : (∑ γ₂ : LevelOneSceneHistory,
      (if source γ₂ = endpoint γ ∧ endpoint γ₂ ≠ source γ then
        (fullDegreeValue (endpoint γ) - 1)⁻¹ else 0) * (if endpoint γ₂ = v then 1 else 0)) =
      ∑ γ₂ : LevelOneSceneHistory,
        if source γ₂ = endpoint γ then
          (if endpoint γ₂ = v ∧ endpoint γ₂ ≠ source γ then
            (fullDegreeValue (endpoint γ) - 1)⁻¹ else 0)
        else 0 := by
    refine Finset.sum_congr rfl fun γ₂ _ => by split_ifs <;> simp_all
  rw [hL, sum_edges_with_source (endpoint γ)
    (fun w => if w = v ∧ w ≠ source γ then (fullDegreeValue (endpoint γ) - 1)⁻¹ else 0)]
  rw [Finset.sum_eq_single v]
  · by_cases h1 : SceneStep (endpoint γ) v <;> by_cases h2 : v ≠ source γ <;> simp [h1, h2]
  · intro w _ hw; simp [hw]
  · intro h; exact absurd (Finset.mem_univ v) h

/-- Exact fiber-averaging identity for `C1 * U_nb`: averaging `U_nb` over all edges ending at `x`
    collapses to uniform averaging over all edges starting at `x`! -/
lemma C1_mul_U_nb_apply (x : Fin 33) (γ₂ : LevelOneSceneHistory) :
    (C1 * U_nb) x γ₂ =
      if source γ₂ = x then (fullDegreeValue x)⁻¹ else 0 := by
  simp only [Matrix.mul_apply, C1, U_nb, Matrix.of_apply]
  by_cases hs : source γ₂ = x
  · have hL : (∑ γ₁ : LevelOneSceneHistory,
        (if endpoint γ₁ = x then (fullDegreeValue x)⁻¹ else 0) *
        (if source γ₂ = endpoint γ₁ ∧ endpoint γ₂ ≠ source γ₁ then
          (fullDegreeValue (endpoint γ₁) - 1)⁻¹ else 0)) =
        ∑ γ₁ : LevelOneSceneHistory,
          if endpoint γ₁ = x then
            (if source γ₁ ≠ endpoint γ₂ then
              (fullDegreeValue x)⁻¹ * (fullDegreeValue x - 1)⁻¹ else 0)
          else 0 := by
      refine Finset.sum_congr rfl fun γ₁ _ => ?_
      by_cases he : endpoint γ₁ = x
      · subst he
        by_cases hne : source γ₁ ≠ endpoint γ₂
        · simp [hs, hne, Ne.symm hne]
        · push Not at hne; simp [hs, hne]
      · simp [he]
    rw [hL, sum_edges_with_endpoint x
      (fun u => if u ≠ endpoint γ₂ then (fullDegreeValue x)⁻¹ * (fullDegreeValue x - 1)⁻¹ else 0)]
    have hsplit : (∑ u : Fin 33, if SceneStep u x then
        (if u ≠ endpoint γ₂ then (fullDegreeValue x)⁻¹ * (fullDegreeValue x - 1)⁻¹ else 0) else 0) =
        ((∑ u : Fin 33, if SceneStep u x then (1 : ℚ) else 0) - 1) *
          ((fullDegreeValue x)⁻¹ * (fullDegreeValue x - 1)⁻¹) := by
      have hstep : SceneStep (endpoint γ₂) x := by
        rw [← hs]; exact sceneStep_symm γ₂.property
      have hsum1 : (∑ u : Fin 33, if SceneStep u x then (if u ≠ endpoint γ₂ then (1 : ℚ) else 0) else 0) =
          (∑ u : Fin 33, if SceneStep u x then (1 : ℚ) else 0) - 1 := by
        have hadd : (∑ u : Fin 33, if SceneStep u x then (1 : ℚ) else 0) =
            (∑ u : Fin 33, if SceneStep u x then (if u ≠ endpoint γ₂ then (1 : ℚ) else 0) else 0) +
            (∑ u : Fin 33, if SceneStep u x then (if u = endpoint γ₂ then (1 : ℚ) else 0) else 0) := by
          rw [← Finset.sum_add_distrib]
          refine Finset.sum_congr rfl fun u _ => by by_cases h1 : SceneStep u x <;> by_cases h2 : u = endpoint γ₂ <;> simp [h1, h2]
        have hsing : (∑ u : Fin 33, if SceneStep u x then (if u = endpoint γ₂ then (1 : ℚ) else 0) else 0) = 1 := by
          rw [Finset.sum_eq_single (endpoint γ₂)]
          · simp [hstep]
          · intro u _ hu; simp [hu]
          · intro h; exact absurd (Finset.mem_univ (endpoint γ₂)) h
        linarith
      rw [← hsum1, Finset.sum_mul]
      refine Finset.sum_congr rfl fun u _ => by split_ifs <;> ring
    rw [hsplit, sum_sceneStep_eq_degree x, if_pos hs]
    have hd1 : fullDegreeValue x - 1 ≠ 0 := fullDegreeValue_sub_one_ne_zero x
    field_simp [hd1]
  · rw [if_neg hs]
    refine Finset.sum_eq_zero fun γ₁ _ => ?_
    by_cases he : endpoint γ₁ = x
    · rw [he, if_pos rfl, if_neg (fun h => hs h.1), mul_zero]
    · simp [he]

/-- **Theorem 8 (Identical 1-Step Compressed Descent of `U_nb`)**:
    `C1 * U_nb * Jt = fullTransport`, proving `U_nb` and `U_unr` have identical 1-step
    compressed transfer despite diverging at depth 2! -/
theorem U_nb_descent_eq_fullTransport : C1 * U_nb * Jt = fullTransport := by
  ext x y
  rw [Matrix.mul_apply]
  simp_rw [C1_mul_U_nb_apply]
  simp only [Jt, Matrix.of_apply]
  have hL : (∑ γ : LevelOneSceneHistory,
      (if source γ = x then (fullDegreeValue x)⁻¹ else 0) * (if endpoint γ = y then 1 else 0)) =
      ∑ γ : LevelOneSceneHistory,
        if source γ = x then (if endpoint γ = y then (fullDegreeValue x)⁻¹ else 0) else 0 := by
    refine Finset.sum_congr rfl fun γ _ => by split_ifs <;> ring
  rw [hL, sum_edges_with_source x (fun w => if w = y then (fullDegreeValue x)⁻¹ else 0),
    Finset.sum_eq_single y, fullTransport_apply]
  · simp
  · intro w _ hw; simp [hw]
  · intro h; exact absurd (Finset.mem_univ y) h

/-- Exact entry formula for the active-to-archive coupling `Q * U_nb * Jt`. -/
lemma archive_U_nb_Jt_apply (γ : LevelOneSceneHistory) (y : Fin 33) :
    (archiveProj * U_nb * Jt) γ y =
      (U_nb * Jt) γ y - fullTransport (endpoint γ) y := by
  have hQ : archiveProj * U_nb * Jt = U_nb * Jt - Jt * fullTransport := by
    unfold archiveProj reynoldsProj
    calc ((1 : EdgeMat) - Jt * C1) * U_nb * Jt
        = U_nb * Jt - Jt * (C1 * U_nb * Jt) := by
          rw [Matrix.sub_mul, Matrix.one_mul, Matrix.sub_mul]; simp only [Matrix.mul_assoc]
      _ = U_nb * Jt - Jt * fullTransport := by rw [U_nb_descent_eq_fullTransport]
  rw [hQ, Matrix.sub_apply]
  congr 1
  simp only [Matrix.mul_apply, Jt, Matrix.of_apply]
  rw [Finset.sum_eq_single (endpoint γ)]
  · simp
  · intro w _ hw; simp [Ne.symm hw]
  · intro h; exact absurd (Finset.mem_univ (endpoint γ)) h

/-- **Theorem 9 (Universal Closed-Form Leading Feshbach–Schur Memory Obstruction for `U_nb`)**:
    At EVERY vertex `x : Fin 33`, the diagonal entry of the leading Feshbach–Schur memory operator
    `M_2 = C1 * U_nb * Q * U_nb * Jt` equals **EXACTLY** `-((fullTransport * fullTransport) x x)`
    and is **strictly negative**! Consequently `U_nb * Jt ≠ Jt * fullTransport`. -/
theorem U_nb_leading_memory_diag_eq_neg_P2 (x : Fin 33) :
    (C1 * U_nb * archiveProj * U_nb * Jt) x x = -((fullTransport * fullTransport) x x) ∧
    (C1 * U_nb * archiveProj * U_nb * Jt) x x < 0 := by
  have hM2 : (C1 * U_nb * archiveProj * U_nb * Jt) x x =
      ∑ γ : LevelOneSceneHistory, (C1 * U_nb) x γ * (archiveProj * U_nb * Jt) γ x := by
    have hassoc : C1 * U_nb * archiveProj * U_nb * Jt = (C1 * U_nb) * (archiveProj * U_nb * Jt) := by
      simp only [Matrix.mul_assoc]
    rw [hassoc, Matrix.mul_apply]
  rw [hM2]
  have hterm : ∀ γ : LevelOneSceneHistory,
      (C1 * U_nb) x γ * (archiveProj * U_nb * Jt) γ x =
        if source γ = x then -((fullDegreeValue x)⁻¹ * fullTransport (endpoint γ) x) else 0 := by
    intro γ
    rw [C1_mul_U_nb_apply, archive_U_nb_Jt_apply, U_nb_mul_Jt_apply]
    by_cases hs : source γ = x
    · simp [hs]
    · simp [hs]
  simp_rw [hterm]
  rw [sum_edges_with_source x (fun v => -((fullDegreeValue x)⁻¹ * fullTransport v x))]
  have hP2 : (fullTransport * fullTransport) x x =
      ∑ v : Fin 33, if SceneStep x v then (fullDegreeValue x)⁻¹ * fullTransport v x else 0 := by
    rw [Matrix.mul_apply]
    refine Finset.sum_congr rfl fun v _ => ?_
    rw [fullTransport_apply]
    split_ifs <;> ring
  have heq : (∑ v : Fin 33, if SceneStep x v then -((fullDegreeValue x)⁻¹ * fullTransport v x) else 0) =
      -((fullTransport * fullTransport) x x) := by
    rw [hP2, ← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun v _ => by split_ifs <;> ring
  refine ⟨heq, ?_⟩
  rw [heq]
  -- Every vertex `x` has at least one neighbor `v`, giving `(fullTransport * fullTransport) x x > 0`.
  have hpos : 0 < (fullTransport * fullTransport) x x := by
    rw [hP2]
    have hex : ∃ v : Fin 33, SceneStep x v := by
      by_contra hall
      push Not at hall
      have h0 : fullDegreeValue x = 0 := by
        rw [← sum_sceneStep_eq_degree x]
        refine Finset.sum_eq_zero fun u _ => ?_
        have hns : ¬SceneStep u x := fun h => hall u (sceneStep_symm h)
        simp [hns]
      linarith [fullDegreeValue_ge_20 x]
    obtain ⟨v₀, hv₀⟩ := hex
    refine Finset.sum_pos' (fun v _ => ?_) ⟨v₀, Finset.mem_univ v₀, ?_⟩
    · by_cases h : SceneStep x v
      · rw [if_pos h, fullTransport_apply, if_pos (sceneStep_symm h)]
        exact mul_nonneg (inv_nonneg.mpr (le_of_lt (fullDegreeValue_pos x)))
          (inv_nonneg.mpr (le_of_lt (fullDegreeValue_pos v)))
      · rw [if_neg h]
    · rw [if_pos hv₀, fullTransport_apply, if_pos (sceneStep_symm hv₀)]
      exact mul_pos (inv_pos.mpr (fullDegreeValue_pos x)) (inv_pos.mpr (fullDegreeValue_pos v₀))
  linarith

/-- Non-backtracking transfer `U_nb` strictly fails intertwining `U_nb * Jt ≠ Jt * fullTransport`. -/
theorem U_nb_does_not_intertwine_Jt : U_nb * Jt ≠ Jt * fullTransport := by
  intro hinter
  have h0 := (feshbach_all_orders_memory_vanish_and_resolvent_collapse U_nb hinter).2.1 0
  simp only [pow_zero, Matrix.mul_one] at h0
  have h00 : (C1 * U_nb * archiveProj * U_nb * Jt) 0 0 = 0 := by
    have hmul : C1 * U_nb * archiveProj * archiveProj * U_nb * Jt =
        C1 * U_nb * archiveProj * U_nb * Jt := by
      calc C1 * U_nb * archiveProj * archiveProj * U_nb * Jt
          = C1 * U_nb * (archiveProj * archiveProj) * U_nb * Jt := by simp only [Matrix.mul_assoc]
        _ = C1 * U_nb * archiveProj * U_nb * Jt := by rw [archiveProj_idempotent]
    rw [hmul] at h0
    exact congrFun (congrFun h0 0) 0
  linarith [(U_nb_leading_memory_diag_eq_neg_P2 0).2]

/-- **Theorem 10 (Exact Zone Diagonal Values of the Non-Backtracking Feshbach Memory)**:
    Derives from first principles the exact diagonal entries of `M_2 = C1 * U_nb * Q * U_nb * Jt`
    on all three zones of `K(9, 11, 13)`:
    - Zone 9 (`x = 0`, `deg = 24`): `-23/480` (exact match to `D0-VNEXT2-SCENE-FESHBACH-LIFT-OWNER-001`);
    - Zone 11 (`x = 9`, `deg = 22`): `-41/880`;
    - Zone 13 (`x = 20`, `deg = 20`): `-7/160`. -/
theorem U_nb_leading_memory_exact_zones :
    (C1 * U_nb * archiveProj * U_nb * Jt) 0 0 = -23 / 480 ∧
    (C1 * U_nb * archiveProj * U_nb * Jt) 9 9 = -41 / 880 ∧
    (C1 * U_nb * archiveProj * U_nb * Jt) 20 20 = -7 / 160 := by
  rw [(U_nb_leading_memory_diag_eq_neg_P2 0).1,
      (U_nb_leading_memory_diag_eq_neg_P2 9).1,
      (U_nb_leading_memory_diag_eq_neg_P2 20).1]
  have hP2_entry : ∀ x : Fin 33,
      (fullTransport * fullTransport) x x =
        (fullDegreeValue x)⁻¹ *
          ∑ v : Fin 33, if zone31 x ≠ zone31 v then (fullDegreeValue v)⁻¹ else 0 := by
    intro x
    rw [Matrix.mul_apply, Finset.mul_sum]
    refine Finset.sum_congr rfl fun v _ => ?_
    rw [fullTransport_apply, fullTransport_apply]
    have hstep : SceneStep x v ↔ zone31 x ≠ zone31 v := by
      unfold SceneStep Adj31
      simp only [Matrix.of_apply]
      by_cases h : zone31 x = zone31 v <;> simp [h]
    have hstep' : SceneStep v x ↔ zone31 x ≠ zone31 v := by
      unfold SceneStep Adj31
      simp only [Matrix.of_apply]
      by_cases h : zone31 x = zone31 v
      · simp [h]
      · simp [h, Ne.symm h]
    by_cases h : zone31 x ≠ zone31 v
    · simp [hstep.mpr h, hstep'.mpr h, h]
    · simp [hstep.not.mpr h, h]
  have hdeg : ∀ v : Fin 33,
      fullDegreeValue v = if zone31 v = 0 then 24 else if zone31 v = 1 then 22 else 20 := by
    intro v
    rw [fullDegreeValue_eq_zoneDegree v]
    generalize zone31 v = z
    fin_cases z <;> simp [zoneDegree]
  have hc0 : ((Finset.univ.filter (fun v : Fin 33 => zone31 v = 0)).card : ℚ) = 9 := by
    have h : (Finset.univ.filter (fun v : Fin 33 => zone31 v = 0)).card = 9 := by decide
    exact_mod_cast h
  have hc1 : ((Finset.univ.filter (fun v : Fin 33 => zone31 v = 1)).card : ℚ) = 11 := by
    have h : (Finset.univ.filter (fun v : Fin 33 => zone31 v = 1)).card = 11 := by decide
    exact_mod_cast h
  have hc2 : ((Finset.univ.filter (fun v : Fin 33 => zone31 v = 2)).card : ℚ) = 13 := by
    have h : (Finset.univ.filter (fun v : Fin 33 => zone31 v = 2)).card = 13 := by decide
    exact_mod_cast h
  have hsum_z : ∀ (k : Fin 3) (c : ℚ),
      (∑ v : Fin 33, if zone31 v = k then c else 0) =
        ((Finset.univ.filter (fun v : Fin 33 => zone31 v = k)).card : ℚ) * c := fun k c => by
    rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul]
  have hsplit_zone : ∀ (x : Fin 33), (∑ v : Fin 33, if zone31 x ≠ zone31 v then (fullDegreeValue v)⁻¹ else 0) =
      (if zone31 x ≠ 0 then 9 * (24 : ℚ)⁻¹ else 0) +
      (if zone31 x ≠ 1 then 11 * (22 : ℚ)⁻¹ else 0) +
      (if zone31 x ≠ 2 then 13 * (20 : ℚ)⁻¹ else 0) := by
    intro x
    have hdecomp : ∀ v : Fin 33,
        (if zone31 x ≠ zone31 v then (fullDegreeValue v)⁻¹ else 0) =
          (if zone31 v = 0 then (if zone31 x ≠ 0 then (24 : ℚ)⁻¹ else 0) else 0) +
          (if zone31 v = 1 then (if zone31 x ≠ 1 then (22 : ℚ)⁻¹ else 0) else 0) +
          (if zone31 v = 2 then (if zone31 x ≠ 2 then (20 : ℚ)⁻¹ else 0) else 0) := by
      intro v
      rw [hdeg v]
      generalize zone31 v = z
      fin_cases z <;> simp
    simp_rw [hdecomp, Finset.sum_add_distrib, hsum_z, hc0, hc1, hc2]
    split_ifs <;> ring
  have hz0 : zone31 0 = 0 := by decide
  have hz9 : zone31 9 = 1 := by decide
  have hz20 : zone31 20 = 2 := by decide
  rw [hP2_entry 0, hP2_entry 9, hP2_entry 20,
      hsplit_zone 0, hsplit_zone 9, hsplit_zone 20,
      hdeg 0, hdeg 9, hdeg 20, hz0, hz9, hz20]
  simp only [Fin.reduceEq, ↓reduceIte, ne_eq, not_false_eq_true, not_true_eq_false]
  norm_num

end D0.VNext2.SceneFeshbachSpectralLiftClosure
