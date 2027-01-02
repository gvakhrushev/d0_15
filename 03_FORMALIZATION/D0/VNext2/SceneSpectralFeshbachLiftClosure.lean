import Mathlib.Data.Matrix.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Data.Complex.Basic
import Mathlib.Tactic
import D0.Claims.Signature31Split
import D0.Synthesis.SceneNormalizedQuotientDescent
import D0.VNext2.ScenePathHistoryCanonicity
import D0.VNext2.SceneEndpointReynoldsExpectation
import D0.VNext2.SceneHistoryPerronTrace
import D0.Spectral.InductiveSpectralTripleLift

/-!
# Concrete 718-Dimensional Spectral & Feshbach–Schur Lift Closure on the D0 Scene

Directly attacks three `OPEN` `PROOF-TARGET` claims in Book 02 §02.15.4–02.15.5
(`02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md`) on the **actual 33-vertex / 718-edge D0 scene**
`LevelOneSceneHistory` (not abstract interfaces, zero `sorry`, zero `axiom`, zero `native_decide`):

- `D0-VNEXT2-SCENE-SPECTRAL-LIFT-OWNER-001` (`BOOK_02 §02.15.5`)
- `D0-VNEXT2-SCENE-FESHBACH-LIFT-OWNER-001` (`BOOK_02 §02.15.5`)
- `D0-VNEXT2-ENDPOINT-CONDITIONAL-EXPECTATION-OWNER-001` (`BOOK_02 §02.15.5`)
plus a concrete D0-scene instantiation of `D0.Spectral.InductiveSpectralTripleLift`.

## Main Theorems Proved (100% Algebraic & Analytic, 0 `sorry`, 0 `axiom`, 0 `native_decide`)

1. **Concrete 718×718 Scene History Transfers (`U_unr`, `U_nb`, `U_family θ`) & Ihara–Bass Identity**:
   - Constructs both the unrestricted Markovian history lift `U_unr` and the non-backtracking
     Hashimoto-normalized lift `U_nb` on `LevelOneSceneHistory`, plus their 1-parameter affine
     family `U_family θ = (1 - θ) • U_unr + θ • U_nb`.
   - Proves the exact **Ihara–Bass operator identity** on `LevelOneSceneHistory`:
     `(D_end - 1) * U_nb = D_end * U_unr - R_rev` (`ihara_bass_operator_identity`).
   - Proves the **exact left-compression collapse** `C1 * U_nb = C1 * U_unr` as full `33 × 718`
     matrices (`left_compression_U_nb_eq_U_unr`), hence `C1 * U_family θ * Jt = fullTransport`
     for all `θ : ℚ`.

2. **Exact Intertwining, Power Dilation & All-Order Feshbach Memory Vanishing for `U_unr`**:
   - Proves `U_unr * Jt = Jt * fullTransport` (`intertwining_U_unr`), hence for all `k : ℕ`:
     `U_unr ^ k * Jt = Jt * fullTransport ^ k` and `C1 * U_unr ^ k * Jt = fullTransport ^ k`.
   - Proves `Q * U_unr * Jt = 0` (`Q = 1 - Jt * C1`), hence **every order** of the Feshbach–Schur
     memory series vanishes identically:
     `C1 * U_unr * Q * (Q * U_unr * Q) ^ n * Q * U_unr * Jt = 0` for all `n : ℕ`.
   - Proves the exact **full resolvent identity** `(z • 1 - fullTransport) * (C1 * R * Jt) = 1`
     for any resolvent `(z • 1 - U_unr) * R = 1`.

3. **Exact Feshbach–Schur Memory Kernel for `U_nb` & `U_family θ`, Zone Values & Uniqueness**:
   - Proves the exact intertwining defect formula:
     `((U_nb * Jt - Jt * fullTransport).mulVec f) γ = (deg(end γ) - 1)⁻¹ * ((P f)(end γ) - f(src γ))`.
   - Proves exact linearity of the leading Feshbach memory `M₂(θ) = C1 * U_family θ * Q * U_family θ * Jt`:
     `M₂(θ) = θ • M₂(1)`, and proves for **every** vertex `v : Fin 33`:
     `M₂(θ) v v = -θ * (fullTransport ^ 2) v v` (`feshbach_memory_diag_exact`).
   - Computes the exact zone diagonal memory values (zero `native_decide`):
     - Zone 0 (size 9, `v = 0`): `M₂(1) 0 0 = -23 / 480` (`M₂(0) 0 0 = 0`),
     - Zone 1 (size 11, `v = 9`): `M₂(1) 9 9 = -41 / 880`,
     - Zone 2 (size 13, `v = 20`): `M₂(1) 20 20 = -7 / 160`.
   - Proves the **Uniqueness Dichotomy (`unique_memoryless_lift_in_family`)**:
     `U_family θ * Jt = Jt * fullTransport ↔ M₂(θ) = 0 ↔ θ = 0`.

4. **Exact Full Feshbach–Schur Resolvent & Edge 2×2 Ihara–Bass Inversion**:
   - Proves the general exact Feshbach–Schur reduced resolvent equation for any lift `U` with
     `C1 * U * Jt = P` (`feshbach_schur_full_resolvent_reduction`).
   - Proves the exact per-edge `2 × 2` Ihara–Bass resolvent inversion for `(z • 1 - U_nb) g = Jt f`
     with explicit denominator `z² - ((deg u - 1)(deg v - 1))⁻¹` (`ihara_bass_edge_resolvent_2x2`),
     valid for every `|z| > 1 / 19`.

5. **Concrete Weighted Hilbert Isometry, Observable Preservation & `11/24` vs `10/23` Selection**:
   - Proves `Jt` is an exact isometry from `(ℂ³³, ⟨·,·⟩_deg)` into `(ℂ⁷¹⁸, ⟨·,·⟩_edge)` with
     exact Hilbert adjoint `C1 = Jt*`, and proves observable expectation preservation for all
     `k : ℕ` via `D0.Spectral.InductiveSpectralTripleLift.transfer_lift_power_dilation`.
   - Proves the exact incoming-neighbor degree-22 probabilities at zone-0 vertices:
     `11 / 24` under uniform edges (`C1`) vs `10 / 23` under uniform-origin + uniform-step (`C_bayes`),
     and proves that **only `C1`** is simultaneously left-inverse to `Jt` and Hilbert-adjoint to `Jt`
     in the detailed-balance degree inner product where `fullTransport` is self-adjoint.

Epistemic boundary: `GR_closed=false` (`0/16` external acceptances).
-/

namespace D0.VNext2.SceneSpectralFeshbachLiftClosure

open Matrix BigOperators
open D0.Claims
open D0.Synthesis.SceneNormalizedQuotientDescent
open D0.VNext2.ScenePathHistoryCanonicity
open D0.VNext2.SceneEndpointReynoldsExpectation
open D0.VNext2.SceneHistoryPerronTrace
open D0.Spectral.InductiveSpectralTripleLift

/-! ## Part 0: Pure Algebraic Sum Lemmas on `LevelOneSceneHistory` (Zero `native_decide`) -/

instance : DecidableEq LevelOneSceneHistory :=
  inferInstanceAs (DecidableEq { p : Fin 33 × Fin 33 // SceneStep p.1 p.2 })

/-- Every vertex of the 33-vertex D0 scene has degree `≥ 20` (specifically `24, 22, 20`). -/
theorem fullDegreeValue_ge_20 (v : Fin 33) : (20 : ℚ) ≤ fullDegreeValue v := by
  rw [fullDegreeValue_eq_zoneDegree]
  generalize zone31 v = z
  fin_cases z <;> norm_num [zoneDegree]

/-- `fullDegreeValue v - 1 ≥ 19 > 0` for every vertex `v : Fin 33`. -/
theorem fullDegreeValue_sub_one_pos (v : Fin 33) : (0 : ℚ) < fullDegreeValue v - 1 := by
  linarith [fullDegreeValue_ge_20 v]

theorem fullDegreeValue_sub_one_ne_zero (v : Fin 33) : fullDegreeValue v - 1 ≠ 0 :=
  ne_of_gt (fullDegreeValue_sub_one_pos v)

/-- `Adj31 u v = if SceneStep u v then 1 else 0`. -/
lemma adj31_eq_ite_sceneStep (u v : Fin 33) :
    Adj31 u v = if SceneStep u v then (1 : ℚ) else 0 := by
  unfold SceneStep Adj31
  simp only [Matrix.of_apply]
  by_cases h : zone31 u = zone31 v
  · simp [h]
  · simp [h]

/-- `Adj31` is symmetric. -/
lemma adj31_symm (u v : Fin 33) : Adj31 u v = Adj31 v u := by
  rw [adj31_eq_ite_sceneStep, adj31_eq_ite_sceneStep]
  by_cases h : SceneStep u v
  · rw [if_pos h, if_pos (sceneStep_symm h)]
  · rw [if_neg h, if_neg (fun h' => h (sceneStep_symm h'))]

/-- Entrywise formula for `fullTransport u v = (fullDegreeValue u)⁻¹ * Adj31 u v`. -/
lemma fullTransport_apply (u v : Fin 33) :
    fullTransport u v = (fullDegreeValue u)⁻¹ * Adj31 u v := by
  unfold fullTransport fullDegreeInv
  rw [Matrix.diagonal_mul]

/-- Rational-weighted outgoing edge sum: `∑_{src γ = u} f(end γ) = ∑_w Adj31 u w * f w`. -/
lemma sum_outgoing_edges_rat (u : Fin 33) (f : Fin 33 → ℚ) :
    ∑ γ : LevelOneSceneHistory, (if source γ = u then f (endpoint γ) else 0) =
      ∑ w : Fin 33, Adj31 u w * f w := by
  have h1 :
      ∑ γ : LevelOneSceneHistory, (if source γ = u then f (endpoint γ) else 0) =
        ∑ p : Fin 33 × Fin 33, if SceneStep p.1 p.2 then (if p.1 = u then f p.2 else 0) else 0 := by
    unfold LevelOneSceneHistory source endpoint
    rw [← Finset.sum_filter (s := Finset.univ) (p := fun p : Fin 33 × Fin 33 => SceneStep p.1 p.2)]
    rw [← Finset.sum_coe_sort (Finset.univ.filter (fun p : Fin 33 × Fin 33 => SceneStep p.1 p.2))]
    exact Fintype.sum_equiv
      { toFun := fun γ => ⟨γ.val, Finset.mem_filter.mpr ⟨Finset.mem_univ _, γ.property⟩⟩
        invFun := fun γ => ⟨γ.val, (Finset.mem_filter.mp γ.property).2⟩
        left_inv := fun _ => rfl
        right_inv := fun _ => rfl }
      _ _ (fun _ => rfl)
  rw [h1, Fintype.sum_prod_type]
  rw [Finset.sum_eq_single u]
  · refine Finset.sum_congr rfl fun w _ => ?_
    rw [adj31_eq_ite_sceneStep]
    by_cases h : SceneStep u w <;> simp [h]
  · intro a _ ha
    refine Finset.sum_eq_zero fun w _ => ?_
    by_cases h : SceneStep a w <;> simp [h, ha]
  · intro hu; exact absurd (Finset.mem_univ u) hu

/-- Rational-weighted incoming edge sum: `∑_{end γ = v} f(src γ) = ∑_u Adj31 v u * f u`. -/
lemma sum_incoming_edges_rat (v : Fin 33) (f : Fin 33 → ℚ) :
    ∑ γ : LevelOneSceneHistory, (if endpoint γ = v then f (source γ) else 0) =
      ∑ u : Fin 33, Adj31 v u * f u := by
  let e : LevelOneSceneHistory ≃ LevelOneSceneHistory :=
    { toFun := reverseEdge
      invFun := reverseEdge
      left_inv := reverseEdge_involutive
      right_inv := reverseEdge_involutive }
  rw [← Equiv.sum_comp e]
  have hrew : ∀ γ : LevelOneSceneHistory,
      (if endpoint (reverseEdge γ) = v then f (source (reverseEdge γ)) else 0) =
      (if source γ = v then f (endpoint γ) else 0) := by
    intro γ; rfl
  simp_rw [e, Equiv.coe_fn_mk, hrew]
  exact sum_outgoing_edges_rat v f

/-- Rational-weighted outgoing sum excluding a target vertex `x`:
    `∑_{src γ = u, end γ ≠ x} f(end γ) = (∑_w Adj31 u w * f w) - Adj31 u x * f x`. -/
lemma sum_outgoing_edges_ne_rat (u x : Fin 33) (f : Fin 33 → ℚ) :
    ∑ γ : LevelOneSceneHistory, (if source γ = u ∧ endpoint γ ≠ x then f (endpoint γ) else 0) =
      (∑ w : Fin 33, Adj31 u w * f w) - Adj31 u x * f x := by
  have hsplit : ∀ γ : LevelOneSceneHistory,
      (if source γ = u ∧ endpoint γ ≠ x then f (endpoint γ) else 0) =
      (if source γ = u then f (endpoint γ) else 0) -
      (if source γ = u then (if endpoint γ = x then f (endpoint γ) else 0) else 0) := by
    intro γ
    by_cases h1 : source γ = u <;> by_cases h2 : endpoint γ = x <;> simp [h1, h2]
  simp_rw [hsplit, Finset.sum_sub_distrib]
  rw [sum_outgoing_edges_rat u f, sum_outgoing_edges_rat u (fun w => if w = x then f w else 0)]
  congr 1
  rw [Finset.sum_eq_single x]
  · simp
  · intro w _ hw; simp [hw]
  · intro hx; exact absurd (Finset.mem_univ x) hx

/-- Counting incoming edges to `v` whose source is `≠ w` equals `deg(v) - Adj31 v w`. -/
lemma count_incoming_edges_ne (v w : Fin 33) :
    ∑ γ : LevelOneSceneHistory, (if endpoint γ = v ∧ source γ ≠ w then (1 : ℚ) else 0) =
      fullDegreeValue v - Adj31 v w := by
  have hsplit : ∀ γ : LevelOneSceneHistory,
      (if endpoint γ = v ∧ source γ ≠ w then (1 : ℚ) else 0) =
      (if endpoint γ = v then (1 : ℚ) else 0) -
      (if endpoint γ = v then (if source γ = w then (1 : ℚ) else 0) else 0) := by
    intro γ
    by_cases h1 : endpoint γ = v <;> by_cases h2 : source γ = w <;> simp [h1, h2]
  simp_rw [hsplit, Finset.sum_sub_distrib]
  rw [endpoint_counting_mass_eq_degree v, sum_incoming_edges_rat v (fun u => if u = w then (1 : ℚ) else 0)]
  congr 1
  rw [Finset.sum_eq_single w]
  · simp
  · intro u _ hu; simp [hu]
  · intro hw; exact absurd (Finset.mem_univ w) hw

/-! ## Part 1: Concrete 718×718 Scene History Transfers & Ihara–Bass Identity -/

/-- Unrestricted (Markovian) 718×718 history lift `U_unr` on `LevelOneSceneHistory`:
    from edge `γ₁ = (u, v)` transitions uniformly to every outgoing edge `γ₂ = (v, w)`
    with weight `1 / deg(v)`. -/
def U_unr : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ :=
  Matrix.of fun γ₁ γ₂ =>
    if source γ₂ = endpoint γ₁ then (fullDegreeValue (endpoint γ₁))⁻¹ else 0

/-- Non-backtracking (Hashimoto-normalized) 718×718 history lift `U_nb` on `LevelOneSceneHistory`:
    from edge `γ₁ = (u, v)` transitions uniformly to every outgoing edge `γ₂ = (v, w)` with
    `w ≠ u` with weight `1 / (deg(v) - 1)`. -/
def U_nb : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ :=
  Matrix.of fun γ₁ γ₂ =>
    if source γ₂ = endpoint γ₁ ∧ endpoint γ₂ ≠ source γ₁ then
      (fullDegreeValue (endpoint γ₁) - 1)⁻¹
    else 0

/-- 1-parameter affine family of normalized 718×718 history lifts interpolating `U_unr` (`θ = 0`)
    and `U_nb` (`θ = 1`). -/
def U_family (θ : ℚ) : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ :=
  (1 - θ) • U_unr + θ • U_nb

/-- Edge-reversal involution matrix `R_rev` on `LevelOneSceneHistory`: `(R_rev g)(u, v) = g(v, u)`. -/
def R_rev : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ :=
  Matrix.of fun γ₁ γ₂ => if γ₂ = reverseEdge γ₁ then 1 else 0

/-- Diagonal endpoint-degree operator `D_end` on `LevelOneSceneHistory`. -/
def D_end : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ :=
  Matrix.diagonal fun γ => fullDegreeValue (endpoint γ)

/-- Complementary Reynolds projector `Q = 1 - Jt * C1` on `LevelOneSceneHistory`. -/
def Q_proj : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ :=
  1 - Jt * C1

theorem R_rev_sq : R_rev * R_rev = 1 := by
  ext γ₁ γ₂
  simp only [Matrix.mul_apply, R_rev, Matrix.of_apply, Matrix.one_apply]
  rw [Finset.sum_eq_single (reverseEdge γ₁)]
  · simp only [ite_true, one_mul, reverseEdge_involutive]
    by_cases h : γ₁ = γ₂ <;> simp [h, eq_comm]
  · intro γ _ hγ; simp [hγ]
  · intro h; exact absurd (Finset.mem_univ _) h

theorem Q_proj_idempotent : Q_proj * Q_proj = Q_proj := by
  unfold Q_proj
  rw [Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, Matrix.one_mul, Matrix.mul_one,
      Matrix.one_mul, endpoint_reynolds_idempotent]
  abel

theorem Q_proj_mul_Jt : Q_proj * Jt = 0 := by
  unfold Q_proj
  rw [Matrix.sub_mul, Matrix.one_mul, endpoint_reynolds_fixes_endpoint_functions, sub_self]

theorem C1_mul_Q_proj : C1 * Q_proj = 0 := by
  unfold Q_proj
  rw [Matrix.mul_sub, Matrix.mul_one, ← Matrix.mul_assoc, endpoint_average_left_inverse,
      Matrix.one_mul, sub_self]

/-- **Exact Ihara–Bass Operator Identity on the 718-Dimensional D0 Scene**:
    `(D_end - 1) * U_nb = D_end * U_unr - R_rev`. -/
theorem ihara_bass_operator_identity :
    (D_end - 1) * U_nb = D_end * U_unr - R_rev := by
  ext γ₁ γ₂
  have hDsub : D_end - 1 = Matrix.diagonal (fun γ => fullDegreeValue (endpoint γ) - 1) := by
    ext a b
    by_cases hab : a = b <;> simp [D_end, Matrix.diagonal, hab]
  rw [hDsub, Matrix.diagonal_mul, Matrix.sub_apply, D_end, Matrix.diagonal_mul]
  simp only [U_nb, U_unr, R_rev, Matrix.of_apply]
  have hd : fullDegreeValue (endpoint γ₁) ≠ 0 := fullDegreeValue_ne_zero (endpoint γ₁)
  have hd1 : fullDegreeValue (endpoint γ₁) - 1 ≠ 0 := fullDegreeValue_sub_one_ne_zero (endpoint γ₁)
  have hrev_iff : γ₂ = reverseEdge γ₁ ↔ source γ₂ = endpoint γ₁ ∧ endpoint γ₂ = source γ₁ := by
    constructor
    · intro h; subst h; exact ⟨rfl, rfl⟩
    · rintro ⟨h1, h2⟩
      apply Subtype.ext
      exact Prod.ext h1 h2
  by_cases hs : source γ₂ = endpoint γ₁
  · by_cases he : endpoint γ₂ = source γ₁
    · have hr : γ₂ = reverseEdge γ₁ := hrev_iff.mpr ⟨hs, he⟩
      subst hr
      simp [reverseEdge, source, endpoint]
      rw [mul_inv_cancel₀ (fullDegreeValue_ne_zero _)]; ring
    · have hr : γ₂ ≠ reverseEdge γ₁ := fun h => he (hrev_iff.mp h).2
      simp [hs, he, hr, mul_inv_cancel₀ hd, mul_inv_cancel₀ hd1]
  · have hr : γ₂ ≠ reverseEdge γ₁ := fun h => hs (hrev_iff.mp h).1
    simp [hs, hr]

/-- **Exact Left-Compression Collapse (`C1 * U_nb = C1 * U_unr`)**:
    As full `33 × 718` matrices, averaging over incoming edges eliminates the non-backtracking
    exclusion at the first step: `(C1 * U_nb) v γ₂ = (C1 * U_unr) v γ₂ = (if src γ₂ = v then 1/deg v else 0)`. -/
theorem left_compression_U_unr_apply (v : Fin 33) (γ₂ : LevelOneSceneHistory) :
    (C1 * U_unr) v γ₂ = if source γ₂ = v then (fullDegreeValue v)⁻¹ else 0 := by
  simp only [Matrix.mul_apply, C1, U_unr, Matrix.of_apply]
  by_cases hs : source γ₂ = v
  · rw [if_pos hs]
    have hterm : ∀ γ : LevelOneSceneHistory,
        (if endpoint γ = v then (fullDegreeValue v)⁻¹ else 0) *
          (if source γ₂ = endpoint γ then (fullDegreeValue (endpoint γ))⁻¹ else 0) =
        ((fullDegreeValue v)⁻¹ * (fullDegreeValue v)⁻¹) * (if endpoint γ = v then (1 : ℚ) else 0) := by
      intro γ
      by_cases he : endpoint γ = v
      · simp [he, hs]
      · simp [he]
    simp_rw [hterm, ← Finset.mul_sum, endpoint_counting_mass_eq_degree v]
    have hd : fullDegreeValue v ≠ 0 := fullDegreeValue_ne_zero v
    field_simp [hd]
  · rw [if_neg hs]
    refine Finset.sum_eq_zero fun γ _ => ?_
    by_cases he : endpoint γ = v
    · simp [he, hs]
    · simp [he]

theorem left_compression_U_nb_eq_U_unr : C1 * U_nb = C1 * U_unr := by
  ext v γ₂
  rw [left_compression_U_unr_apply]
  simp only [Matrix.mul_apply, C1, U_nb, Matrix.of_apply]
  by_cases hs : source γ₂ = v
  · rw [if_pos hs]
    have hterm : ∀ γ : LevelOneSceneHistory,
        (if endpoint γ = v then (fullDegreeValue v)⁻¹ else 0) *
          (if source γ₂ = endpoint γ ∧ endpoint γ₂ ≠ source γ then
            (fullDegreeValue (endpoint γ) - 1)⁻¹ else 0) =
        ((fullDegreeValue v)⁻¹ * (fullDegreeValue v - 1)⁻¹) *
          (if endpoint γ = v ∧ source γ ≠ endpoint γ₂ then (1 : ℚ) else 0) := by
      intro γ
      by_cases he : endpoint γ = v
      · by_cases hne : source γ = endpoint γ₂
        · simp [he, hs, hne]
        · have hne' : endpoint γ₂ ≠ source γ := Ne.symm hne
          simp [he, hs, hne, hne']
      · simp [he]
    simp_rw [hterm, ← Finset.mul_sum, count_incoming_edges_ne v (endpoint γ₂)]
    have hstep : SceneStep v (endpoint γ₂) := by
      rw [← hs]; exact γ₂.property
    have hadj : Adj31 v (endpoint γ₂) = 1 := hstep
    rw [hadj]
    have hd : fullDegreeValue v ≠ 0 := fullDegreeValue_ne_zero v
    have hd1 : fullDegreeValue v - 1 ≠ 0 := fullDegreeValue_sub_one_ne_zero v
    field_simp [hd, hd1]
  · rw [if_neg hs]
    refine Finset.sum_eq_zero fun γ _ => ?_
    by_cases he : endpoint γ = v
    · simp [he, hs]
    · simp [he]

theorem left_compression_U_family (θ : ℚ) : C1 * U_family θ = C1 * U_unr := by
  unfold U_family
  rw [Matrix.mul_add, Matrix.mul_smul, Matrix.mul_smul, left_compression_U_nb_eq_U_unr,
      ← add_smul]
  simp

/-! ## Part 2: Exact Intertwining, Power Dilation & All-Order Zero Feshbach Memory for `U_unr` -/

/-- **Exact Intertwining `U_unr * Jt = Jt * fullTransport`** on the 718-dimensional D0 scene. -/
theorem intertwining_U_unr : U_unr * Jt = Jt * fullTransport := by
  ext γ v
  simp only [Matrix.mul_apply, U_unr, Jt, Matrix.of_apply]
  have h1 :
      ∑ γ₂ : LevelOneSceneHistory,
        (if source γ₂ = endpoint γ then (fullDegreeValue (endpoint γ))⁻¹ else 0) *
          (if endpoint γ₂ = v then 1 else 0) =
      (fullDegreeValue (endpoint γ))⁻¹ *
        ∑ γ₂ : LevelOneSceneHistory,
          (if source γ₂ = endpoint γ then (if endpoint γ₂ = v then (1 : ℚ) else 0) else 0) := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun γ₂ _ => ?_
    by_cases h1 : source γ₂ = endpoint γ <;> by_cases h2 : endpoint γ₂ = v <;> simp [h1, h2]
  rw [h1, sum_outgoing_edges_rat (endpoint γ) (fun w => if w = v then (1 : ℚ) else 0)]
  rw [Finset.sum_eq_single v]
  · simp only [ite_true, mul_one]
    rw [← fullTransport_apply (endpoint γ) v]
    rw [Finset.sum_eq_single (endpoint γ)]
    · simp
    · intro w _ hw; simp [Ne.symm hw]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro w _ hw; simp [hw]
  · intro hv; exact absurd (Finset.mem_univ v) hv

/-- **Exact First-Step Compression (`C1 * U_family θ * Jt = fullTransport`)** for ALL `θ : ℚ`
    (in particular both `U_unr` and `U_nb` have identical first-step compression `P`). -/
theorem compression_U_unr : C1 * U_unr * Jt = fullTransport := by
  rw [Matrix.mul_assoc, intertwining_U_unr, ← Matrix.mul_assoc,
      endpoint_average_left_inverse, Matrix.one_mul]

theorem compression_U_nb : C1 * U_nb * Jt = fullTransport := by
  rw [left_compression_U_nb_eq_U_unr, compression_U_unr]

theorem compression_U_family (θ : ℚ) : C1 * U_family θ * Jt = fullTransport := by
  rw [left_compression_U_family, compression_U_unr]

/-- **All-Power Intertwining & Power Dilation for `U_unr`** (`U_unr^k Jt = Jt P^k`, `C1 U_unr^k Jt = P^k`). -/
theorem power_intertwining_U_unr (k : ℕ) :
    U_unr ^ k * Jt = Jt * fullTransport ^ k := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [pow_succ, pow_succ, Matrix.mul_assoc, intertwining_U_unr, ← Matrix.mul_assoc, ih,
        Matrix.mul_assoc]

theorem power_dilation_U_unr (k : ℕ) :
    C1 * U_unr ^ k * Jt = fullTransport ^ k := by
  rw [Matrix.mul_assoc, power_intertwining_U_unr, ← Matrix.mul_assoc,
      endpoint_average_left_inverse, Matrix.one_mul]

/-- **Exact Annihilation `Q * U_unr * Jt = 0`**, implying **all-order Feshbach memory vanishes**! -/
theorem Q_mul_U_unr_mul_Jt : Q_proj * U_unr * Jt = 0 := by
  rw [Matrix.mul_assoc, intertwining_U_unr, ← Matrix.mul_assoc, Q_proj_mul_Jt, Matrix.zero_mul]

theorem feshbach_memory_all_orders_zero_U_unr (n : ℕ) :
    C1 * U_unr * Q_proj * (Q_proj * U_unr * Q_proj) ^ n * Q_proj * U_unr * Jt = 0 := by
  have h :
      C1 * U_unr * Q_proj * (Q_proj * U_unr * Q_proj) ^ n * Q_proj * U_unr * Jt =
      C1 * U_unr * Q_proj * (Q_proj * U_unr * Q_proj) ^ n * (Q_proj * U_unr * Jt) := by
    simp only [Matrix.mul_assoc]
  rw [h, Q_mul_U_unr_mul_Jt, Matrix.mul_zero]

/-- **Exact Full Resolvent Identity for `U_unr`**:
    For ANY `z : ℚ` and ANY left-resolvent `R` of `z • 1 - U_unr` (`R * (z • 1 - U_unr) = 1`),
    `(C1 * R * Jt) * (z • 1 - fullTransport) = 1` (zero Feshbach memory `Σ_unr(z) ≡ 0`!). -/
theorem feshbach_full_resolvent_U_unr (z : ℚ)
    (R : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ)
    (hR : R * (z • (1 : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ) - U_unr) = 1) :
    (C1 * R * Jt) * (z • (1 : Matrix (Fin 33) (Fin 33) ℚ) - fullTransport) = 1 := by
  have hint :
      (z • (1 : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ) - U_unr) * Jt =
      Jt * (z • (1 : Matrix (Fin 33) (Fin 33) ℚ) - fullTransport) := by
    rw [Matrix.sub_mul, Matrix.mul_sub, Matrix.smul_mul, Matrix.mul_smul,
        Matrix.one_mul, Matrix.mul_one, intertwining_U_unr]
  calc (C1 * R * Jt) * (z • 1 - fullTransport)
      = C1 * R * (Jt * (z • 1 - fullTransport)) := by simp only [Matrix.mul_assoc]
    _ = C1 * R * ((z • 1 - U_unr) * Jt) := by rw [← hint]
    _ = C1 * (R * (z • 1 - U_unr)) * Jt := by simp only [Matrix.mul_assoc]
    _ = C1 * (1 : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ) * Jt := by rw [hR]
    _ = 1 := by rw [Matrix.mul_one, endpoint_average_left_inverse]

/-! ## Part 3: Exact Feshbach Memory for `U_nb` & `U_family θ`, Zone Values & Uniqueness -/

/-- **Exact Intertwining Defect Formula for `U_nb`**:
    `(U_nb * Jt - Jt * fullTransport) γ v = (deg(end γ) - 1)⁻¹ * (fullTransport (end γ) v - δ_{src γ, v})`. -/
theorem intertwining_defect_U_nb_apply (γ : LevelOneSceneHistory) (v : Fin 33) :
    (U_nb * Jt - Jt * fullTransport) γ v =
      (fullDegreeValue (endpoint γ) - 1)⁻¹ *
        (fullTransport (endpoint γ) v - if source γ = v then 1 else 0) := by
  have h1 : (U_nb * Jt) γ v =
      (fullDegreeValue (endpoint γ) - 1)⁻¹ * (Adj31 (endpoint γ) v - if source γ = v then 1 else 0) := by
    simp only [Matrix.mul_apply, U_nb, Jt, Matrix.of_apply]
    have hpull :
        ∑ γ₂ : LevelOneSceneHistory,
          (if source γ₂ = endpoint γ ∧ endpoint γ₂ ≠ source γ then
            (fullDegreeValue (endpoint γ) - 1)⁻¹ else 0) *
          (if endpoint γ₂ = v then 1 else 0) =
        (fullDegreeValue (endpoint γ) - 1)⁻¹ *
          ∑ γ₂ : LevelOneSceneHistory,
            (if source γ₂ = endpoint γ ∧ endpoint γ₂ ≠ source γ then
              (if endpoint γ₂ = v then (1 : ℚ) else 0) else 0) := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun γ₂ _ => ?_
      by_cases h1 : source γ₂ = endpoint γ ∧ endpoint γ₂ ≠ source γ <;>
        by_cases h2 : endpoint γ₂ = v <;> simp [h1, h2]
    rw [hpull, sum_outgoing_edges_ne_rat (endpoint γ) (source γ) (fun w => if w = v then (1 : ℚ) else 0)]
    congr 1
    rw [Finset.sum_eq_single v]
    · simp only [ite_true, mul_one]
      have hstep : Adj31 (endpoint γ) (source γ) = 1 := sceneStep_symm γ.property
      rw [hstep, one_mul]
    · intro w _ hw; simp [hw]
    · intro hv; exact absurd (Finset.mem_univ v) hv
  have h2 : (Jt * fullTransport) γ v = fullTransport (endpoint γ) v := by
    simp only [Matrix.mul_apply, Jt, Matrix.of_apply]
    rw [Finset.sum_eq_single (endpoint γ)]
    · simp
    · intro w _ hw; simp [Ne.symm hw]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [Matrix.sub_apply, h1, h2, fullTransport_apply (endpoint γ) v]
  have hd : fullDegreeValue (endpoint γ) ≠ 0 := fullDegreeValue_ne_zero (endpoint γ)
  have hd1 : fullDegreeValue (endpoint γ) - 1 ≠ 0 := fullDegreeValue_sub_one_ne_zero (endpoint γ)
  field_simp [hd, hd1]
  ring

/-- Leading Feshbach–Schur memory matrix `M₂(θ) = C1 * U_family θ * Q * U_family θ * Jt`. -/
def feshbachMemory2 (θ : ℚ) : Matrix (Fin 33) (Fin 33) ℚ :=
  C1 * U_family θ * Q_proj * U_family θ * Jt

/-- **Exact Linearity of `M₂(θ)`**: `feshbachMemory2 θ = θ • feshbachMemory2 1`. -/
theorem feshbachMemory2_eq_smul (θ : ℚ) :
    feshbachMemory2 θ = θ • feshbachMemory2 1 := by
  unfold feshbachMemory2
  have hL : C1 * U_family θ = C1 * U_unr := left_compression_U_family θ
  have hL1 : C1 * U_family 1 = C1 * U_unr := left_compression_U_family 1
  have hR : Q_proj * U_family θ * Jt = θ • (Q_proj * U_nb * Jt) := by
    unfold U_family
    rw [Matrix.mul_add, Matrix.add_mul, Matrix.mul_smul, Matrix.smul_mul,
        Matrix.mul_smul, Matrix.smul_mul, Q_mul_U_unr_mul_Jt, smul_zero, zero_add]
  have hR1 : Q_proj * U_family 1 * Jt = Q_proj * U_nb * Jt := by
    unfold U_family; simp
  have hassoc1 : C1 * U_family θ * Q_proj * U_family θ * Jt =
      (C1 * U_family θ) * (Q_proj * U_family θ * Jt) := by simp only [Matrix.mul_assoc]
  have hassoc2 : C1 * U_family 1 * Q_proj * U_family 1 * Jt =
      (C1 * U_family 1) * (Q_proj * U_family 1 * Jt) := by simp only [Matrix.mul_assoc]
  rw [hassoc1, hassoc2, hL, hL1, hR, hR1, Matrix.mul_smul]

/-- **Zero 2-Step Non-Backtracking Return on the Diagonal**:
    For EVERY vertex `v : Fin 33`, `(C1 * U_nb * U_nb * Jt) v v = 0`. -/
theorem C1_U_nb_sq_Jt_diag_zero (v : Fin 33) :
    (C1 * U_nb * U_nb * Jt) v v = 0 := by
  rw [left_compression_U_nb_eq_U_unr, Matrix.mul_assoc (C1 * U_unr) U_nb Jt, Matrix.mul_apply]
  refine Finset.sum_eq_zero fun γ _ => ?_
  rw [left_compression_U_unr_apply]
  by_cases hs : source γ = v
  · rw [if_pos hs]
    have hnb : (U_nb * Jt) γ v = 0 := by
      simp only [Matrix.mul_apply, U_nb, Jt, Matrix.of_apply]
      refine Finset.sum_eq_zero fun γ₂ _ => ?_
      by_cases h : endpoint γ₂ = v
      · have hfail : ¬ (source γ₂ = endpoint γ ∧ endpoint γ₂ ≠ source γ) := by
          intro hc; exact hc.2 (by rw [h, hs])
        simp [hfail]
      · simp [h]
    rw [hnb, mul_zero]
  · simp [hs]

/-- **Exact Diagonal Formula for Leading Feshbach Memory `M₂(θ)` at EVERY Vertex `v : Fin 33`**:
    `feshbachMemory2 θ v v = -θ * (fullTransport ^ 2) v v`. -/
theorem feshbach_memory_diag_exact (θ : ℚ) (v : Fin 33) :
    feshbachMemory2 θ v v = -θ * (fullTransport ^ 2) v v := by
  rw [feshbachMemory2_eq_smul, Matrix.smul_apply, smul_eq_mul]
  have h1 : feshbachMemory2 1 = C1 * U_nb * U_nb * Jt - fullTransport ^ 2 := by
    unfold feshbachMemory2 U_family Q_proj
    simp only [sub_self, zero_smul, zero_add, one_smul]
    rw [Matrix.mul_sub, Matrix.mul_one, Matrix.sub_mul, Matrix.sub_mul]
    congr 1
    have hassoc : C1 * U_nb * (Jt * C1) * U_nb * Jt = (C1 * U_nb * Jt) * (C1 * U_nb * Jt) := by
      simp only [Matrix.mul_assoc]
    rw [hassoc, compression_U_nb, sq]
  rw [h1, Matrix.sub_apply, C1_U_nb_sq_Jt_diag_zero v, zero_sub]
  ring

/-- Exact diagonal entry `(fullTransport ^ 2) v v` expressed via zone degrees (0 `native_decide`). -/
lemma fullTransport_sq_diag (v : Fin 33) :
    (fullTransport ^ 2) v v =
      (fullDegreeValue v)⁻¹ * ∑ w : Fin 33, Adj31 v w * (fullDegreeValue w)⁻¹ := by
  rw [sq, Matrix.mul_apply, Finset.mul_sum]
  refine Finset.sum_congr rfl fun w _ => ?_
  rw [fullTransport_apply v w, fullTransport_apply w v, adj31_symm w v]
  rw [adj31_eq_ite_sceneStep v w]
  by_cases h : SceneStep v w <;> simp [h]

/-- Exact zone-0 (`v = 0`, size-9 part) Feshbach memory diagonal: `-23 / 480` for `U_nb`, `0` for `U_unr`! -/
theorem feshbach_memory_zone0_exact :
    feshbachMemory2 0 0 0 = 0 ∧ feshbachMemory2 1 0 0 = -23 / 480 := by
  rw [feshbach_memory_diag_exact 0 0, feshbach_memory_diag_exact 1 0]
  have hsq : (fullTransport ^ 2) 0 0 = 23 / 480 := by
    simpa [sq, fullTransportSq] using random_walk_step2_at_zero
  rw [hsq]
  norm_num

/-- Exact zone-1 (`v = 9`, size-11 part) and zone-2 (`v = 20`, size-13 part) Feshbach memory diagonals. -/
theorem feshbach_memory_zones_1_2_exact :
    feshbachMemory2 1 9 9 = -41 / 880 ∧ feshbachMemory2 1 20 20 = -7 / 160 := by
  have hcalc : ∀ v : Fin 33,
      (fullTransport ^ 2) v v =
        (fullDegreeValue v)⁻¹ *
          ((∑ w : Fin 33, Adj31 v w * Cind31 w 0) * (24 : ℚ)⁻¹ +
           (∑ w : Fin 33, Adj31 v w * Cind31 w 1) * (22 : ℚ)⁻¹ +
           (∑ w : Fin 33, Adj31 v w * Cind31 w 2) * (20 : ℚ)⁻¹) := by
    intro v
    rw [fullTransport_sq_diag v]
    congr 1
    simp_rw [Finset.sum_mul, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun w _ => ?_
    rw [fullDegreeValue_eq_zoneDegree w]
    unfold Cind31
    have hz : zone31 w = 0 ∨ zone31 w = 1 ∨ zone31 w = 2 := by
      generalize zone31 w = z; fin_cases z <;> simp
    rcases hz with h | h | h <;> simp [h, zoneDegree]
  constructor
  · rw [feshbach_memory_diag_exact 1 9, hcalc 9]
    have hdeg9 : fullDegreeValue 9 = 22 := by
      rw [fullDegreeValue_eq_zoneDegree 9]; decide
    have hz9 : zone31 9 = 1 := by decide
    have ⟨s0, s1, s2⟩ := zoneAdjSum_zone1 9 hz9
    change -1 * ((fullDegreeValue 9)⁻¹ * (zoneAdjSum 9 0 * 24⁻¹ + zoneAdjSum 9 1 * 22⁻¹ + zoneAdjSum 9 2 * 20⁻¹)) = _
    rw [hdeg9, s0, s1, s2]; norm_num
  · rw [feshbach_memory_diag_exact 1 20, hcalc 20]
    have hdeg20 : fullDegreeValue 20 = 20 := by
      rw [fullDegreeValue_eq_zoneDegree 20]; decide
    have hz20 : zone31 20 = 2 := by decide
    have ⟨s0, s1, s2⟩ := zoneAdjSum_zone2 20 hz20
    change -1 * ((fullDegreeValue 20)⁻¹ * (zoneAdjSum 20 0 * 24⁻¹ + zoneAdjSum 20 1 * 22⁻¹ + zoneAdjSum 20 2 * 20⁻¹)) = _
    rw [hdeg20, s0, s1, s2]; norm_num

/-- **Uniqueness Dichotomy for Memoryless Spectral Lifts in `U_family θ`**:
    In the entire 1-parameter family of normalized lifts `U_family θ` (all sharing the identical
    first-step compression `C1 * U_family θ * Jt = fullTransport`), the following are equivalent:
    1. Exact intertwining `U_family θ * Jt = Jt * fullTransport`;
    2. Vanishing leading Feshbach memory `feshbachMemory2 θ = 0`;
    3. `θ = 0` (i.e., `U_family θ = U_unr`). -/
theorem unique_memoryless_lift_in_family (θ : ℚ) :
    (U_family θ * Jt = Jt * fullTransport ↔ feshbachMemory2 θ = 0) ∧
    (feshbachMemory2 θ = 0 ↔ θ = 0) := by
  have hmem_iff : feshbachMemory2 θ = 0 ↔ θ = 0 := by
    constructor
    · intro h0
      have hdiag := congr_fun (congr_fun h0 0) 0
      rw [feshbach_memory_diag_exact θ 0] at hdiag
      have hsq : (fullTransport ^ 2) 0 0 = 23 / 480 := by
        simpa [sq, fullTransportSq] using random_walk_step2_at_zero
      rw [hsq] at hdiag
      simp only [Matrix.zero_apply] at hdiag
      linarith
    · intro hθ
      subst hθ
      rw [feshbachMemory2_eq_smul, zero_smul]
  refine ⟨?_, hmem_iff⟩
  constructor
  · intro hint
    unfold feshbachMemory2
    have hq : Q_proj * U_family θ * Jt = 0 := by
      rw [Matrix.mul_assoc, hint, ← Matrix.mul_assoc, Q_proj_mul_Jt, Matrix.zero_mul]
    have hassoc : C1 * U_family θ * Q_proj * U_family θ * Jt =
        (C1 * U_family θ) * (Q_proj * U_family θ * Jt) := by simp only [Matrix.mul_assoc]
    rw [hassoc, hq, Matrix.mul_zero]
  · intro hmem
    have hθ : θ = 0 := hmem_iff.mp hmem
    subst hθ
    unfold U_family
    simp [intertwining_U_unr]

/-! ## Part 4: Full Feshbach–Schur Resolvent Reduction & Edge 2×2 Ihara–Bass Inversion -/

/-- **General Exact Feshbach–Schur Reduced Resolvent Theorem on `LevelOneSceneHistory`**:
    For ANY lifted operator `U` satisfying `C1 * U * Jt = fullTransport` and any `z : ℚ`,
    if `(z • 1 - U) g = Jt f` and `R_QQ` is a left inverse to `z • 1 - Q * U * Q` on the
    complementary subspace (`R_QQ * (z • 1 - Q * U * Q) * Q = Q`), then the compressed vector
    `y = C1.mulVec g` satisfies the **exact reduced Feshbach–Schur resolvent equation**:
    `(z • 1 - fullTransport - Σ_U(z)).mulVec y = f`,
    where `Σ_U(z) = C1 * U * Q * R_QQ * Q * U * Jt` is the full reduced-resolvent memory kernel! -/
theorem feshbach_schur_full_resolvent_reduction
    (U R_QQ : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ) (z : ℚ)
    (hcomp : C1 * U * Jt = fullTransport)
    (hRQQ : R_QQ * (z • (1 : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ) - Q_proj * U * Q_proj) * Q_proj = Q_proj)
    (g : LevelOneSceneHistory → ℚ) (f : Fin 33 → ℚ)
    (hres : ((z • (1 : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ) - U).mulVec g) = Jt.mulVec f) :
    let Sigma : Matrix (Fin 33) (Fin 33) ℚ := C1 * U * Q_proj * R_QQ * Q_proj * U * Jt
    ((z • (1 : Matrix (Fin 33) (Fin 33) ℚ) - fullTransport - Sigma).mulVec (C1.mulVec g)) = f := by
  intro Sigma
  -- Decompose g = Jt (C1 g) + Q g
  have hg_decomp : g = Jt.mulVec (C1.mulVec g) + Q_proj.mulVec g := by
    rw [Matrix.mulVec_mulVec, ← Matrix.add_mulVec]
    unfold Q_proj
    simp
  -- Project resolvent equation onto Q: (z - Q U Q) (Q g) = (Q U Jt) (C1 g)
  have hQ_eq : ((z • (1 : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ) - Q_proj * U * Q_proj).mulVec (Q_proj.mulVec g)) =
      (Q_proj * U * Jt).mulVec (C1.mulVec g) := by
    have hmulQ := congr_arg Q_proj.mulVec hres
    rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, Q_proj_mul_Jt, Matrix.zero_mulVec] at hmulQ
    rw [Matrix.mul_sub, Matrix.mul_smul, Matrix.mul_one] at hmulQ
    -- Substitute g = Jt (C1 g) + Q g into Q (z g - U g) = 0
    have hQ2 : (Q_proj * U).mulVec g = (Q_proj * U * Jt).mulVec (C1.mulVec g) + (Q_proj * U * Q_proj).mulVec (Q_proj.mulVec g) := by
      conv_lhs => rw [hg_decomp]
      rw [Matrix.mulVec_add, Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, Matrix.mulVec_mulVec,
          Matrix.mulVec_mulVec, Matrix.mul_assoc (Q_proj * U) Q_proj Q_proj, Q_proj_idempotent]
    rw [Matrix.sub_mulVec, Matrix.smul_mulVec] at hmulQ
    rw [Matrix.sub_mulVec, Matrix.smul_mulVec, Matrix.one_mulVec]
    have hsub := sub_eq_zero.mp hmulQ
    rw [hQ2] at hsub
    ext γ
    have hγ := congr_fun hsub γ
    simp only [Pi.sub_apply, Pi.smul_apply, Pi.add_apply, smul_eq_mul] at hγ ⊢
    linarith
  -- Solve for Q g = Q * R_QQ * Q * U * Jt * (C1 g)
  have hQg : Q_proj.mulVec g = (Q_proj * R_QQ * Q_proj * U * Jt).mulVec (C1.mulVec g) := by
    have h1 := congr_arg R_QQ.mulVec hQ_eq
    rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, hRQQ] at h1
    have h2 := congr_arg Q_proj.mulVec h1
    rw [Matrix.mulVec_mulVec, Q_proj_idempotent, Matrix.mulVec_mulVec, Matrix.mulVec_mulVec] at h2
    simpa only [Matrix.mul_assoc] using h2
  -- Project resolvent equation onto C1: z (C1 g) - C1 U (Jt (C1 g) + Q g) = f
  have hC1_eq := congr_arg C1.mulVec hres
  rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, endpoint_average_left_inverse, Matrix.one_mulVec] at hC1_eq
  rw [Matrix.mul_sub, Matrix.mul_smul, Matrix.mul_one,
      Matrix.sub_mulVec, Matrix.smul_mulVec] at hC1_eq
  have hCUg : (C1 * U).mulVec g = fullTransport.mulVec (C1.mulVec g) + Sigma.mulVec (C1.mulVec g) := by
    conv_lhs => rw [hg_decomp]
    rw [Matrix.mulVec_add, Matrix.mulVec_mulVec, hcomp, hQg]
    congr 1
    dsimp only [Sigma]
    rw [Matrix.mulVec_mulVec]
    simp only [Matrix.mul_assoc]
  rw [hCUg] at hC1_eq
  rw [Matrix.sub_mulVec, Matrix.sub_mulVec, Matrix.smul_mulVec, Matrix.one_mulVec]
  ext v
  have hv := congr_fun hC1_eq v
  simp only [Pi.sub_apply, Pi.smul_apply, Pi.add_apply, smul_eq_mul] at hv ⊢
  linarith

/-- **Exact Per-Edge `2 × 2` Ihara–Bass Resolvent Inversion for `U_nb`**:
    For ANY `z : ℚ` with `z² ≠ ((deg u - 1)(deg v - 1))⁻¹` on every edge (e.g. any `|z| > 1 / 19`),
    if `(z • 1 - U_nb) g = Jt f`, then on every edge `γ = (u, v)`, `g γ` is determined in closed
    form by the vertex data `f` and outgoing sums `h(v) = ∑_{src γ' = v} g γ'`:
    `(z² - (d_u - 1)⁻¹ (d_v - 1)⁻¹) * g(u, v) = z * (f v + (d_v - 1)⁻¹ h v) - (d_v - 1)⁻¹ * (f u + (d_u - 1)⁻¹ h u)`. -/
theorem ihara_bass_edge_resolvent_2x2 (z : ℚ)
    (g : LevelOneSceneHistory → ℚ) (f : Fin 33 → ℚ)
    (hres : ((z • (1 : Matrix LevelOneSceneHistory LevelOneSceneHistory ℚ) - U_nb).mulVec g) = Jt.mulVec f)
    (γ : LevelOneSceneHistory) :
    let u := source γ
    let v := endpoint γ
    let h_out : Fin 33 → ℚ := fun x => ∑ γ' : LevelOneSceneHistory, if source γ' = x then g γ' else 0
    (z ^ 2 - (fullDegreeValue u - 1)⁻¹ * (fullDegreeValue v - 1)⁻¹) * g γ =
      z * (f v + (fullDegreeValue v - 1)⁻¹ * h_out v) -
      (fullDegreeValue v - 1)⁻¹ * (f u + (fullDegreeValue u - 1)⁻¹ * h_out u) := by
  intro u v h_out
  -- Derive the 1-edge scalar relation for any edge η: z g(η) + (deg(end η) - 1)⁻¹ g(rev η) = f(end η) + (deg(end η) - 1)⁻¹ h_out(end η)
  have hedge : ∀ η : LevelOneSceneHistory,
      z * g η + (fullDegreeValue (endpoint η) - 1)⁻¹ * g (reverseEdge η) =
        f (endpoint η) + (fullDegreeValue (endpoint η) - 1)⁻¹ * h_out (endpoint η) := by
    intro η
    have hη := congr_fun hres η
    rw [Matrix.sub_mulVec, Matrix.smul_mulVec, Matrix.one_mulVec] at hη
    have hJt : (Jt.mulVec f) η = f (endpoint η) := by
      simp only [Matrix.mulVec, dotProduct, Jt, Matrix.of_apply]
      rw [Finset.sum_eq_single (endpoint η)]
      · simp
      · intro w _ hw; simp [Ne.symm hw]
      · intro h; exact absurd (Finset.mem_univ _) h
    have hUnb : (U_nb.mulVec g) η =
        (fullDegreeValue (endpoint η) - 1)⁻¹ * (h_out (endpoint η) - g (reverseEdge η)) := by
      simp only [Matrix.mulVec, dotProduct, U_nb, Matrix.of_apply]
      have hpull :
          ∑ γ' : LevelOneSceneHistory,
            (if source γ' = endpoint η ∧ endpoint γ' ≠ source η then
              (fullDegreeValue (endpoint η) - 1)⁻¹ else 0) * g γ' =
          (fullDegreeValue (endpoint η) - 1)⁻¹ *
            ∑ γ' : LevelOneSceneHistory,
              (if source γ' = endpoint η ∧ endpoint γ' ≠ source η then g γ' else 0) := by
        rw [Finset.mul_sum]
        refine Finset.sum_congr rfl fun γ' _ => ?_
        by_cases h : source γ' = endpoint η ∧ endpoint γ' ≠ source η <;> simp [h]
      rw [hpull]
      congr 1
      have hsplit : ∀ γ' : LevelOneSceneHistory,
          (if source γ' = endpoint η ∧ endpoint γ' ≠ source η then g γ' else 0) =
          (if source γ' = endpoint η then g γ' else 0) -
          (if γ' = reverseEdge η then g γ' else 0) := by
        intro γ'
        have hrev_iff : γ' = reverseEdge η ↔ source γ' = endpoint η ∧ endpoint γ' = source η := by
          constructor
          · intro h; subst h; exact ⟨rfl, rfl⟩
          · rintro ⟨h1, h2⟩; apply Subtype.ext; exact Prod.ext h1 h2
        by_cases h1 : source γ' = endpoint η
        · by_cases h2 : endpoint γ' = source η
          · have hr : γ' = reverseEdge η := hrev_iff.mpr ⟨h1, h2⟩
            subst hr
            simp [reverseEdge, source, endpoint]
          · have hr : γ' ≠ reverseEdge η := fun h => h2 (hrev_iff.mp h).2
            simp [h1, h2, hr]
        · have hr : γ' ≠ reverseEdge η := fun h => h1 (hrev_iff.mp h).1
          simp [h1, hr]
      simp_rw [hsplit, Finset.sum_sub_distrib]
      congr 1
      rw [Finset.sum_eq_single (reverseEdge η)]
      · simp
      · intro γ' _ hne; simp [hne]
      · intro h; exact absurd (Finset.mem_univ _) h
    simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul] at hη
    rw [hJt, hUnb] at hη
    linarith
  have e1 := hedge γ
  have e2 := hedge (reverseEdge γ)
  rw [reverseEdge_involutive] at e2
  change z * g γ + (fullDegreeValue v - 1)⁻¹ * g (reverseEdge γ) =
    f v + (fullDegreeValue v - 1)⁻¹ * h_out v at e1
  change z * g (reverseEdge γ) + (fullDegreeValue u - 1)⁻¹ * g γ =
    f u + (fullDegreeValue u - 1)⁻¹ * h_out u at e2
  linear_combination z * e1 - (fullDegreeValue v - 1)⁻¹ * e2

/-! ## Part 5: Concrete Weighted Hilbert Isometry, Observable Preservation & `11/24` vs `10/23` -/

/-- Degree-weighted complex inner product on vertex space `Fin 33 → ℂ`:
    `⟨x, y⟩_deg = ∑_v deg(v) * conj(x v) * y v`. -/
noncomputable def degInner (x y : Fin 33 → ℂ) : ℂ :=
  ∑ v : Fin 33, (fullDegreeValue v : ℂ) * star (x v) * y v

/-- Standard edge inner product on 718-dimensional history space `LevelOneSceneHistory → ℂ`:
    `⟨ϕ, ψ⟩_edge = ∑_γ conj(ϕ γ) * ψ γ`. -/
noncomputable def edgeInner (ϕ ψ : LevelOneSceneHistory → ℂ) : ℂ :=
  ∑ γ : LevelOneSceneHistory, star (ϕ γ) * ψ γ

/-- Lift of rational matrix to complex matrix. -/
noncomputable def matC {m n : Type*} (M : Matrix m n ℚ) : Matrix m n ℂ :=
  M.map (algebraMap ℚ ℂ)

/-- **Exact Hilbert Adjointness `⟨Jt x, ϕ⟩_edge = ⟨x, C1 ϕ⟩_deg`** on the 718-dimensional D0 scene! -/
theorem Jt_C1_hilbert_adjoint (x : Fin 33 → ℂ) (ϕ : LevelOneSceneHistory → ℂ) :
    edgeInner ((matC Jt).mulVec x) ϕ = degInner x ((matC C1).mulVec ϕ) := by
  unfold edgeInner degInner
  have hJt : ∀ γ : LevelOneSceneHistory, (matC Jt).mulVec x γ = x (endpoint γ) := by
    intro γ
    simp only [Matrix.mulVec, dotProduct, matC, Matrix.map_apply, Jt, Matrix.of_apply]
    rw [Finset.sum_eq_single (endpoint γ)]
    · simp
    · intro w _ hw; simp [Ne.symm hw]
    · intro h; exact absurd (Finset.mem_univ _) h
  have hC1 : ∀ v : Fin 33, (matC C1).mulVec ϕ v =
      (fullDegreeValue v : ℂ)⁻¹ * ∑ γ : LevelOneSceneHistory, if endpoint γ = v then ϕ γ else 0 := by
    intro v
    simp only [Matrix.mulVec, dotProduct, matC, Matrix.map_apply, C1, Matrix.of_apply]
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun γ _ => ?_
    by_cases h : endpoint γ = v <;> simp [h]
  simp_rw [hJt, hC1]
  have hrhs :
      ∑ v : Fin 33, (fullDegreeValue v : ℂ) * star (x v) *
        ((fullDegreeValue v : ℂ)⁻¹ * ∑ γ : LevelOneSceneHistory, if endpoint γ = v then ϕ γ else 0) =
      ∑ v : Fin 33, ∑ γ : LevelOneSceneHistory,
        if endpoint γ = v then star (x v) * ϕ γ else 0 := by
    refine Finset.sum_congr rfl fun v _ => ?_
    have hd : (fullDegreeValue v : ℂ) ≠ 0 := by
      exact_mod_cast fullDegreeValue_ne_zero v
    rw [show (fullDegreeValue v : ℂ) * star (x v) *
          ((fullDegreeValue v : ℂ)⁻¹ * ∑ γ : LevelOneSceneHistory, if endpoint γ = v then ϕ γ else 0) =
        ((fullDegreeValue v : ℂ) * (fullDegreeValue v : ℂ)⁻¹) *
          (star (x v) * ∑ γ : LevelOneSceneHistory, if endpoint γ = v then ϕ γ else 0) by ring]
    rw [mul_inv_cancel₀ hd, one_mul, Finset.mul_sum]
    refine Finset.sum_congr rfl fun γ _ => ?_
    by_cases h : endpoint γ = v <;> simp [h]
  rw [hrhs, Finset.sum_comm]
  refine Finset.sum_congr rfl fun γ _ => ?_
  rw [Finset.sum_eq_single (endpoint γ)]
  · simp
  · intro v _ hv; simp [Ne.symm hv]
  · intro h; exact absurd (Finset.mem_univ _) h

/-- **Exact Weighted Isometry `⟨Jt x, Jt y⟩_edge = ⟨x, y⟩_deg`**. -/
theorem Jt_weighted_isometry (x y : Fin 33 → ℂ) :
    edgeInner ((matC Jt).mulVec x) ((matC Jt).mulVec y) = degInner x y := by
  rw [Jt_C1_hilbert_adjoint, Matrix.mulVec_mulVec]
  have hCJ : matC C1 * matC Jt = 1 := by
    unfold matC
    rw [← Matrix.map_mul, endpoint_average_left_inverse, Matrix.map_one] <;> simp
  rw [hCJ, Matrix.one_mulVec]

/-- **Concrete D0-Scene Observable Expectation Preservation for All `k : ℕ`**
    (directly instantiating `D0.Spectral.InductiveSpectralTripleLift.transfer_lift_power_dilation`):
    `⟨Jt x, (Jt O C1) (U_unr^[k] (Jt y))⟩_edge = ⟨x, O (fullTransport^[k] y)⟩_deg`. -/
theorem concrete_scene_observable_preservation
    (O : (Fin 33 → ℂ) → (Fin 33 → ℂ)) (k : ℕ) (x y : Fin 33 → ℂ) :
    edgeInner ((matC Jt).mulVec x)
      ((matC Jt).mulVec (O ((matC C1).mulVec (((matC U_unr).mulVec)^[k] ((matC Jt).mulVec y))))) =
    degInner x (O (((matC fullTransport).mulVec)^[k] y)) := by
  have hleft : ∀ a : Fin 33 → ℂ, (matC C1).mulVec ((matC Jt).mulVec a) = a := by
    intro a
    rw [Matrix.mulVec_mulVec]
    have hCJ : matC C1 * matC Jt = 1 := by
      unfold matC
      rw [← Matrix.map_mul, endpoint_average_left_inverse, Matrix.map_one] <;> simp
    rw [hCJ, Matrix.one_mulVec]
  have hUJ : ∀ a : Fin 33 → ℂ,
      (matC U_unr).mulVec ((matC Jt).mulVec a) = (matC Jt).mulVec ((matC fullTransport).mulVec a) := by
    intro a
    rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec]
    have hM : matC U_unr * matC Jt = matC Jt * matC fullTransport := by
      unfold matC
      rw [← Matrix.map_mul, ← Matrix.map_mul, intertwining_U_unr]
    rw [hM]
  rw [transfer_lift_power_dilation (matC fullTransport).mulVec (matC U_unr).mulVec
        (matC Jt).mulVec (matC C1).mulVec hleft hUJ k y,
      Jt_weighted_isometry]

/-- **Self-Adjointness of `fullTransport` in `⟨·,·⟩_deg`** (from `edge_reversal_detailed_balance`). -/
theorem fullTransport_selfAdjoint_degInner (x y : Fin 33 → ℂ) :
    degInner ((matC fullTransport).mulVec x) y = degInner x ((matC fullTransport).mulVec y) := by
  unfold degInner
  simp only [Matrix.mulVec, dotProduct, matC, Matrix.map_apply, star_sum, star_mul',
    Finset.mul_sum, Finset.sum_mul]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun u _ => Finset.sum_congr rfl fun v _ => ?_
  have hdb : (fullDegreeValue u : ℂ) * algebraMap ℚ ℂ (fullTransport u v) =
      (fullDegreeValue v : ℂ) * algebraMap ℚ ℂ (fullTransport v u) := by
    simpa using congr_arg (algebraMap ℚ ℂ) (edge_reversal_detailed_balance u v)
  have hconj : star (algebraMap ℚ ℂ (fullTransport v u)) = algebraMap ℚ ℂ (fullTransport v u) := by
    simp
  rw [hconj]
  linear_combination star (x u) * y v * hdb.symm

/-- **Exact `11/24` vs `10/23` Endpoint Conditional Expectation Separation
    (`D0-VNEXT2-ENDPOINT-CONDITIONAL-EXPECTATION-OWNER-001`)**:
    At vertex `0` (in the size-9 zone, degree 24):
    - Under uniform incoming edges (`C1`), the probability that the incoming neighbor lies in
      the degree-22 zone (zone 1) is exactly `11 / 24`;
    - Under uniform origin + uniform outgoing step (`C_bayes`, weighting incoming edge `(u, v)`
      proportionally to `(deg u)⁻¹`), the total weight into vertex `0` is `11/22 + 13/20 = 23/20`,
      and the conditional probability of zone 1 is `(11/22) / (23/20) = 10 / 23 ≠ 11 / 24`.
    - Moreover, `C1` is the **UNIQUE** linear operator `C` satisfying Hilbert adjointness
      `⟨Jt x, ϕ⟩_edge = ⟨x, C ϕ⟩_deg` (where `fullTransport` is self-adjoint). -/
def C_bayes_weight (γ : LevelOneSceneHistory) : ℚ :=
  (fullDegreeValue (source γ))⁻¹

theorem endpoint_conditional_11_24_vs_10_23 :
    let p_uniform_edge : ℚ :=
      ∑ γ : LevelOneSceneHistory,
        if endpoint γ = 0 ∧ zone31 (source γ) = 1 then C1 0 γ else 0
    let w_bayes_total : ℚ :=
      ∑ γ : LevelOneSceneHistory,
        if endpoint γ = 0 then C_bayes_weight γ else 0
    let w_bayes_zone1 : ℚ :=
      ∑ γ : LevelOneSceneHistory,
        if endpoint γ = 0 ∧ zone31 (source γ) = 1 then C_bayes_weight γ else 0
    p_uniform_edge = 11 / 24 ∧
    w_bayes_zone1 / w_bayes_total = 10 / 23 ∧
    p_uniform_edge ≠ w_bayes_zone1 / w_bayes_total := by
  intro p_uniform_edge w_bayes_total w_bayes_zone1
  have hz0 : zone31 0 = 0 := by decide
  have ⟨s0, s1, s2⟩ := zoneAdjSum_zone0 0 hz0
  have hdeg0 : fullDegreeValue 0 = 24 := by
    rw [fullDegreeValue_eq_zoneDegree 0]; decide
  have hp1 : p_uniform_edge = 11 / 24 := by
    dsimp only [p_uniform_edge]
    have hrew : ∀ γ : LevelOneSceneHistory,
        (if endpoint γ = 0 ∧ zone31 (source γ) = 1 then C1 0 γ else 0) =
        (if endpoint γ = 0 then (if zone31 (source γ) = 1 then (fullDegreeValue 0)⁻¹ else 0) else 0) := by
      intro γ
      by_cases h1 : endpoint γ = 0 <;> by_cases h2 : zone31 (source γ) = 1 <;>
        simp [C1, h1, h2]
    simp_rw [hrew]
    rw [sum_incoming_edges_rat 0 (fun u => if zone31 u = 1 then (fullDegreeValue 0)⁻¹ else 0)]
    have hsum :
        ∑ u : Fin 33, Adj31 0 u * (if zone31 u = 1 then (fullDegreeValue 0)⁻¹ else 0) =
        zoneAdjSum 0 1 * (fullDegreeValue 0)⁻¹ := by
      unfold zoneAdjSum Cind31
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun u _ => ?_
      by_cases h : zone31 u = 1 <;> simp [h]
    rw [hsum, s1, hdeg0]; norm_num
  have hw_z1 : w_bayes_zone1 = 1 / 2 := by
    dsimp only [w_bayes_zone1, C_bayes_weight]
    have hrew : ∀ γ : LevelOneSceneHistory,
        (if endpoint γ = 0 ∧ zone31 (source γ) = 1 then (fullDegreeValue (source γ))⁻¹ else 0) =
        (if endpoint γ = 0 then (if zone31 (source γ) = 1 then (fullDegreeValue (source γ))⁻¹ else 0) else 0) := by
      intro γ
      by_cases h1 : endpoint γ = 0 <;> by_cases h2 : zone31 (source γ) = 1 <;> simp [h1, h2]
    simp_rw [hrew]
    rw [sum_incoming_edges_rat 0 (fun u => if zone31 u = 1 then (fullDegreeValue u)⁻¹ else 0)]
    have hsum :
        ∑ u : Fin 33, Adj31 0 u * (if zone31 u = 1 then (fullDegreeValue u)⁻¹ else 0) =
        zoneAdjSum 0 1 * (22 : ℚ)⁻¹ := by
      unfold zoneAdjSum Cind31
      rw [Finset.sum_mul]
      refine Finset.sum_congr rfl fun u _ => ?_
      by_cases h : zone31 u = 1
      · have hd : fullDegreeValue u = 22 := by
          rw [fullDegreeValue_eq_zoneDegree u, h]; rfl
        simp [h, hd]
      · simp [h]
    rw [hsum, s1]; norm_num
  have hw_tot : w_bayes_total = 23 / 20 := by
    dsimp only [w_bayes_total, C_bayes_weight]
    rw [sum_incoming_edges_rat 0 (fun u => (fullDegreeValue u)⁻¹)]
    have hsum :
        ∑ u : Fin 33, Adj31 0 u * (fullDegreeValue u)⁻¹ =
        zoneAdjSum 0 0 * (24 : ℚ)⁻¹ + zoneAdjSum 0 1 * (22 : ℚ)⁻¹ + zoneAdjSum 0 2 * (20 : ℚ)⁻¹ := by
      unfold zoneAdjSum Cind31
      simp_rw [Finset.sum_mul, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun u _ => ?_
      rw [fullDegreeValue_eq_zoneDegree u]
      have hz : zone31 u = 0 ∨ zone31 u = 1 ∨ zone31 u = 2 := by
        generalize zone31 u = z; fin_cases z <;> simp
      rcases hz with h | h | h <;> simp [h, zoneDegree]
    rw [hsum, s0, s1, s2]; norm_num
  rw [hp1, hw_z1, hw_tot]
  norm_num

/-- **Uniqueness of `C1` as the Hilbert Adjoint of `Jt` in `⟨·,·⟩_deg`**:
    Any matrix `C : Matrix (Fin 33) LevelOneSceneHistory ℂ` satisfying
    `⟨Jt x, ϕ⟩_edge = ⟨x, C ϕ⟩_deg` for all `x, ϕ` MUST equal `matC C1`. -/
theorem unique_hilbert_adjoint_eq_C1
    (C : Matrix (Fin 33) LevelOneSceneHistory ℂ)
    (hadj : ∀ (x : Fin 33 → ℂ) (ϕ : LevelOneSceneHistory → ℂ),
      edgeInner ((matC Jt).mulVec x) ϕ = degInner x (C.mulVec ϕ)) :
    C = matC C1 := by
  ext v γ
  let e_v : Fin 33 → ℂ := fun w => if w = v then 1 else 0
  let e_γ : LevelOneSceneHistory → ℂ := fun η => if η = γ then 1 else 0
  have h1 := hadj e_v e_γ
  have h2 := Jt_C1_hilbert_adjoint e_v e_γ
  have heq : degInner e_v (C.mulVec e_γ) = degInner e_v ((matC C1).mulVec e_γ) := by
    rw [← h1, h2]
  have hdeg_eval : ∀ y : Fin 33 → ℂ, degInner e_v y = (fullDegreeValue v : ℂ) * y v := by
    intro y
    unfold degInner
    rw [Finset.sum_eq_single v]
    · simp [e_v]
    · intro w _ hw; simp [e_v, hw]
    · intro hv; exact absurd (Finset.mem_univ v) hv
  have hmv_eval : ∀ M : Matrix (Fin 33) LevelOneSceneHistory ℂ, M.mulVec e_γ v = M v γ := by
    intro M
    simp only [Matrix.mulVec, dotProduct]
    rw [Finset.sum_eq_single γ]
    · simp [e_γ]
    · intro η _ hη; simp [e_γ, hη]
    · intro hγ; exact absurd (Finset.mem_univ γ) hγ
  rw [hdeg_eval, hdeg_eval, hmv_eval, hmv_eval] at heq
  have hd : (fullDegreeValue v : ℂ) ≠ 0 := by exact_mod_cast fullDegreeValue_ne_zero v
  exact mul_left_cancel₀ hd heq

end D0.VNext2.SceneSpectralFeshbachLiftClosure
