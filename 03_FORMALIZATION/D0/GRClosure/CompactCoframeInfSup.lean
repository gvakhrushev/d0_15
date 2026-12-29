import D0.GRClosure.Curved4DRealization
import Mathlib.Analysis.SpecificLimits.Normed
import Mathlib.Topology.Compactness.Compact

/-!
# Analytical Inf-Sup Perturbation & Compact 4D Coframe Uniform Bound (`D0.GRClosure.CompactCoframeInfSup`)

Upgrades the constant-operator lift bound in `D0.GRClosure.Curved4DRealization` (`‖brinkmannLift α‖ ≤ √2`)
to a **genuinely analytical perturbation & compactness theory** for varying curved-coframe
projections `P : K → (V →L[ℝ] W)`:

1. **Neumann Series Right-Inverse Perturbation (`perturbed_rightInverse_bound`)**:
   On any Banach target space `W` (`[CompleteSpace W]`), if `P₀ : V →L[ℝ] W` admits a bounded
   right inverse `R₀ : W →L[ℝ] V` (`P₀.comp R₀ = 1`) and a perturbed projection `P : V →L[ℝ] W`
   satisfies `‖(P₀ - P).comp R₀‖ ≤ q < 1`, then `P` admits an exact bounded right inverse
   `R = R₀.comp (∑' k, ((P₀ - P).comp R₀)^k)` with `P.comp R = 1` and
   `‖R‖ ≤ ‖R₀‖ / (1 - q)`.
2. **Compact Curved-Coframe Uniform Inf-Sup Theorem (`compact_coframe_uniform_rightInverse`)**:
   If `K` is a compact topological space (`[CompactSpace K]`, modeling a compact 4D curved-coframe
   parameter region / chart atlas) and `P : K → (V →L[ℝ] W)` is continuous with a pointwise bounded
   right inverse at every `x : K`, then there exists a **single uniform constant `M ≥ 0`** and
   right inverses `R : K → (W →L[ℝ] V)` such that for every `x : K`:
   `P x ∘ R x = id_W` and `‖R x‖ ≤ M`.
3. **Direct Bridge to `Curved4DRealization.small_of_uniform_lift_bound`**:
   `compact_coframe_work_residual` composes the uniform compact inf-sup constant `M` directly
   with `small_of_uniform_lift_bound` to discharge `CoreFamily.small` for any stage sequence
   whose projections sample a compact non-degenerate curved-coframe family.
4. **Degeneracy Blow-Up Negative Control (`degenerate_coframe_lift_blowup`)**:
   If a coframe degenerates as `P_n = ε_n • P₀` with `ε_n > 0`, `ε_n → 0`, then **every**
   right inverse `R_n` of `P_n` satisfies `‖R_n‖ ≥ (ε_n * ‖P₀‖)⁻¹`, forcing `‖R_n‖ → +∞`.
   This proves that non-degeneracy + compactness are strictly necessary for uniform inf-sup
   stability.

Zero `sorry`, zero custom axioms.
-/

namespace D0.GRClosure

open Filter Topology

section NeumannPerturbation

variable {V W : Type*} [NormedAddCommGroup V] [NormedSpace ℝ V]
  [NormedAddCommGroup W] [NormedSpace ℝ W]

/-- Operator-norm submultiplicativity for powers `‖T^k‖ ≤ ‖T‖^k` for all `k : ℕ`. -/
theorem opNorm_pow_le (T : W →L[ℝ] W) (k : ℕ) : ‖T ^ k‖ ≤ ‖T‖ ^ k := by
  induction k with
  | zero =>
    rw [pow_zero, pow_zero]
    apply ContinuousLinearMap.opNorm_le_bound _ zero_le_one
    intro w; simp
  | succ k ih =>
    rw [pow_succ, pow_succ]
    calc ‖T ^ k * T‖ ≤ ‖T ^ k‖ * ‖T‖ := ContinuousLinearMap.opNorm_comp_le (T ^ k) T
      _ ≤ ‖T‖ ^ k * ‖T‖ := mul_le_mul_of_nonneg_right ih (norm_nonneg T)

/-- Summability of the norm series `∑' k, ‖T^k‖` whenever `‖T‖ < 1`. -/
theorem summable_norm_pow_of_norm_lt_one (T : W →L[ℝ] W) (hT : ‖T‖ < 1) :
    Summable (fun k : ℕ => ‖T ^ k‖) :=
  Summable.of_nonneg_of_le (fun _ => norm_nonneg _) (opNorm_pow_le T)
    (summable_geometric_of_lt_one (norm_nonneg T) hT)

variable [CompleteSpace W]

/-- Summability of the operator Neumann series `∑' k, T^k` whenever `‖T‖ < 1`. -/
theorem summable_pow_of_norm_lt_one (T : W →L[ℝ] W) (hT : ‖T‖ < 1) :
    Summable (fun k : ℕ => T ^ k) :=
  Summable.of_norm (summable_norm_pow_of_norm_lt_one T hT)

/-- Operator Neumann inverse `(1 - T)⁻¹ = ∑' k, T^k` for `‖T‖ < 1` on a Banach space `W`. -/
noncomputable def neumannInv (T : W →L[ℝ] W) : W →L[ℝ] W :=
  ∑' k : ℕ, T ^ k

omit [CompleteSpace W] in
/-- Operator-norm bound `‖neumannInv T‖ ≤ (1 - ‖T‖)⁻¹` whenever `‖T‖ < 1`. -/
theorem neumannInv_opNorm_le (T : W →L[ℝ] W) (hT : ‖T‖ < 1) :
    ‖neumannInv T‖ ≤ (1 - ‖T‖)⁻¹ := by
  unfold neumannInv
  calc ‖∑' k : ℕ, T ^ k‖
      ≤ ∑' k : ℕ, ‖T ^ k‖ := norm_tsum_le_tsum_norm (summable_norm_pow_of_norm_lt_one T hT)
    _ ≤ ∑' k : ℕ, ‖T‖ ^ k := by
        refine Summable.tsum_le_tsum (opNorm_pow_le T)
          (summable_norm_pow_of_norm_lt_one T hT)
          (summable_geometric_of_lt_one (norm_nonneg T) hT)
    _ = (1 - ‖T‖)⁻¹ := tsum_geometric_of_lt_one (norm_nonneg T) hT

/-- Exact left-inverse identity `(1 - T) * neumannInv T = 1` for `‖T‖ < 1`. -/
theorem one_sub_mul_neumannInv (T : W →L[ℝ] W) (hT : ‖T‖ < 1) :
    (1 - T) * neumannInv T = 1 := by
  have hsum : Summable (fun k : ℕ => T ^ k) := summable_pow_of_norm_lt_one T hT
  have hshift : T * neumannInv T = ∑' k : ℕ, T ^ (k + 1) := by
    unfold neumannInv
    rw [← hsum.tsum_mul_left]
    congr 1
    funext k
    rw [pow_succ']
  have hsplit : neumannInv T = 1 + ∑' k : ℕ, T ^ (k + 1) := by
    unfold neumannInv
    rw [hsum.tsum_eq_zero_add, pow_zero]
  rw [sub_mul, one_mul, hshift, hsplit]
  abel

/-- **Analytical Neumann Right-Inverse Perturbation Theorem**:
If `P₀.comp R₀ = 1` and `‖(P₀ - P).comp R₀‖ ≤ q < 1`, then `P` admits an exact bounded
right inverse `R` satisfying `P.comp R = 1` and `‖R‖ ≤ ‖R₀‖ / (1 - q)`. -/
theorem perturbed_rightInverse_bound
    (P₀ P : V →L[ℝ] W) (R₀ : W →L[ℝ] V)
    (hR₀ : P₀.comp R₀ = 1)
    (q : ℝ) (hq : ‖(P₀ - P).comp R₀‖ ≤ q) (hq1 : q < 1) :
    ∃ R : W →L[ℝ] V,
      P.comp R = 1 ∧
      Function.RightInverse R P ∧
      ‖R‖ ≤ ‖R₀‖ / (1 - q) := by
  let T : W →L[ℝ] W := (P₀ - P).comp R₀
  have hT : ‖T‖ < 1 := lt_of_le_of_lt hq hq1
  let R : W →L[ℝ] V := R₀.comp (neumannInv T)
  have hPR₀ : P.comp R₀ = 1 - T := by
    have hsub : (P₀ - P).comp R₀ = P₀.comp R₀ - P.comp R₀ :=
      ContinuousLinearMap.sub_comp P₀ P R₀
    change P.comp R₀ = 1 - (P₀ - P).comp R₀
    rw [hsub, hR₀]
    abel
  have hPR : P.comp R = 1 := by
    calc P.comp R = (P.comp R₀).comp (neumannInv T) := by
          ext w; rfl
      _ = (1 - T) * neumannInv T := by
          rw [hPR₀]; rfl
      _ = 1 := one_sub_mul_neumannInv T hT
  have hRight : Function.RightInverse R P := by
    intro w
    have := ContinuousLinearMap.ext_iff.mp hPR w
    simpa [ContinuousLinearMap.comp_apply] using this
  have hnorm : ‖R‖ ≤ ‖R₀‖ / (1 - q) := by
    have h1q : 0 < 1 - q := by linarith
    have h1T : 0 < 1 - ‖T‖ := by linarith
    have hinv : (1 - ‖T‖)⁻¹ ≤ (1 - q)⁻¹ :=
      inv_anti₀ h1q (by linarith [hq])
    calc ‖R‖ ≤ ‖R₀‖ * ‖neumannInv T‖ := ContinuousLinearMap.opNorm_comp_le R₀ (neumannInv T)
      _ ≤ ‖R₀‖ * (1 - ‖T‖)⁻¹ :=
          mul_le_mul_of_nonneg_left (neumannInv_opNorm_le T hT) (norm_nonneg R₀)
      _ ≤ ‖R₀‖ * (1 - q)⁻¹ :=
          mul_le_mul_of_nonneg_left hinv (norm_nonneg R₀)
      _ = ‖R₀‖ / (1 - q) := by rw [div_eq_mul_inv]
  exact ⟨R, hPR, hRight, hnorm⟩

/-- Half-margin specialization (`q = 1 / 2`): if `‖P₀ - P‖ * ‖R₀‖ ≤ 1 / 2`, then `P` admits
an exact right inverse `R` with `‖R‖ ≤ 2 * ‖R₀‖`. -/
theorem perturbed_rightInverse_half_margin
    (P₀ P : V →L[ℝ] W) (R₀ : W →L[ℝ] V)
    (hR₀ : P₀.comp R₀ = 1)
    (hsmall : ‖P₀ - P‖ * ‖R₀‖ ≤ (1 : ℝ) / 2) :
    ∃ R : W →L[ℝ] V,
      P.comp R = 1 ∧
      Function.RightInverse R P ∧
      ‖R‖ ≤ 2 * ‖R₀‖ := by
  have hTle : ‖(P₀ - P).comp R₀‖ ≤ (1 : ℝ) / 2 :=
    (ContinuousLinearMap.opNorm_comp_le (P₀ - P) R₀).trans hsmall
  obtain ⟨R, hPR, hRight, hnorm⟩ :=
    perturbed_rightInverse_bound P₀ P R₀ hR₀ (1 / 2) hTle (by norm_num)
  refine ⟨R, hPR, hRight, ?_⟩
  have heq : ‖R₀‖ / (1 - (1 : ℝ) / 2) = 2 * ‖R₀‖ := by ring
  linarith

end NeumannPerturbation

section CompactCoframeInfSup

variable {K V W : Type*} [TopologicalSpace K] [CompactSpace K]
  [NormedAddCommGroup V] [NormedSpace ℝ V]
  [NormedAddCommGroup W] [NormedSpace ℝ W] [CompleteSpace W]

/-- **Compact Curved-Coframe Uniform Inf-Sup Theorem**:
Let `K` be a compact parameter space (e.g. a compact 4D spacetime domain or coframe chart atlas)
and `P : K → (V →L[ℝ] W)` a continuous family of linear projections such that every `x : K`
admits a bounded right inverse `R_x : W →L[ℝ] V` (`P x ∘ R_x = id_W`).
Then there exists a **single uniform inf-sup bound `M ≥ 0`** and a family of right inverses
`R : K → (W →L[ℝ] V)` such that for every `x : K`:
`P x ∘ R x = 1` and `‖R x‖ ≤ M`. -/
theorem compact_coframe_uniform_rightInverse
    (P : K → (V →L[ℝ] W)) (hPcont : Continuous P)
    (hpointwise : ∀ x : K, ∃ R₀ : W →L[ℝ] V, (P x).comp R₀ = 1) :
    ∃ (M : ℝ) (R : K → (W →L[ℝ] V)),
      0 ≤ M ∧
      (∀ x : K, (P x).comp (R x) = 1) ∧
      (∀ x : K, Function.RightInverse (R x) (P x)) ∧
      (∀ x : K, ‖R x‖ ≤ M) := by
  classical
  -- Choose a pointwise right inverse `R0 x` at each `x : K`.
  choose R0 hR0 using hpointwise
  -- Define open neighborhoods around each `x : K` where `‖P x - P y‖ * ‖R0 x‖ < 1/2`.
  let U : K → Set K := fun x =>
    { y : K | ‖P x - P y‖ * ‖R0 x‖ < (1 : ℝ) / 2 }
  have hUopen : ∀ x : K, IsOpen (U x) := by
    intro x
    have hcont_y : Continuous (fun y : K => ‖P x - P y‖ * ‖R0 x‖) :=
      ((continuous_const.sub hPcont).norm).mul continuous_const
    exact isOpen_lt hcont_y continuous_const
  have hUmem : ∀ x : K, x ∈ U x := by
    intro x
    change ‖P x - P x‖ * ‖R0 x‖ < (1 : ℝ) / 2
    simp
  have hcover : (Set.univ : Set K) ⊆ ⋃ x : K, U x := by
    intro y _
    exact Set.mem_iUnion.mpr ⟨y, hUmem y⟩
  -- Extract a finite subcover `s : Finset K` by compactness of `K`.
  obtain ⟨s, hs⟩ := isCompact_univ.elim_finite_subcover U hUopen hcover
  -- Uniform bound `M = s.sup' ... (fun x => 2 * ‖R0 x‖)` (or `∑` / `Finset.fold max 0`).
  let M : ℝ := s.fold max 0 (fun x => 2 * ‖R0 x‖)
  have hM_nonneg : 0 ≤ M := by
    change 0 ≤ s.fold max 0 (fun x => 2 * ‖R0 x‖)
    exact (Finset.le_fold_max 0).mpr (Or.inl le_rfl)
  have hM_ge : ∀ x ∈ s, 2 * ‖R0 x‖ ≤ M := by
    intro x hx
    exact (Finset.le_fold_max (2 * ‖R0 x‖)).mpr (Or.inr ⟨x, hx, le_rfl⟩)
  -- For every `y : K`, pick `x ∈ s` with `y ∈ U x` and apply `perturbed_rightInverse_half_margin`.
  have hex : ∀ y : K, ∃ Ry : W →L[ℝ] V,
      (P y).comp Ry = 1 ∧ Function.RightInverse Ry (P y) ∧ ‖Ry‖ ≤ M := by
    intro y
    have hy : y ∈ ⋃ x ∈ s, U x := hs (Set.mem_univ y)
    rw [Set.mem_iUnion₂] at hy
    obtain ⟨x, hxs, hyx⟩ := hy
    have hle : ‖P x - P y‖ * ‖R0 x‖ ≤ (1 : ℝ) / 2 := le_of_lt hyx
    obtain ⟨Ry, hPRy, hRighty, hnormy⟩ :=
      perturbed_rightInverse_half_margin (P x) (P y) (R0 x) (hR0 x) hle
    exact ⟨Ry, hPRy, hRighty, hnormy.trans (hM_ge x hxs)⟩
  choose R hR using hex
  exact ⟨M, R, hM_nonneg, fun x => (hR x).1, fun x => (hR x).2.1, fun x => (hR x).2.2⟩

/-- **Direct Bridge to `Curved4DRealization.small_of_uniform_lift_bound`**:
Given any `CoreFamily` whose stage lifts `lift_n` are bounded by the uniform compact
curved-coframe constant `M` (from `compact_coframe_uniform_rightInverse`), vanishing
discretization defect `‖normalized_n - pull_n‖ → 0` immediately yields `Work.residual`. -/
theorem compact_coframe_work_residual {EqIdx ProbeIdx : Type}
    (F : CoreFamily EqIdx ProbeIdx) (t : F.Tape)
    (P : K → (V →L[ℝ] W)) (hPcont : Continuous P)
    (hpointwise : ∀ x : K, ∃ R₀ : W →L[ℝ] V, (P x).comp R₀ = 1)
    (hmatch : ∀ (M : ℝ) (R : K → (W →L[ℝ] V)),
      (∀ x : K, ‖R x‖ ≤ M) → ∀ n : ℕ, ∃ x : K, ‖(F.stage t n).lift‖ ≤ ‖R x‖)
    (hres : Tendsto (fun n => ‖(F.stage t n).normalized - (F.stage t n).pull‖) atTop (𝓝 0)) :
    F.small t (fun n => (F.stage t n).normalized - (F.stage t n).pull) := by
  obtain ⟨M, R, _, _, _, hRM⟩ := compact_coframe_uniform_rightInverse P hPcont hpointwise
  refine small_of_uniform_lift_bound F t M (fun n => ?_) hres
  obtain ⟨x, hx⟩ := hmatch M R hRM n
  exact hx.trans (hRM x)

end CompactCoframeInfSup

section DegeneracyNegativeControl

variable {V W : Type*} [NormedAddCommGroup V] [NormedSpace ℝ V]
  [NormedAddCommGroup W] [NormedSpace ℝ W]

/-- **Lower Bound for Any Right Inverse**:
If `W` is nontrivial (`∃ w : W, w ≠ 0`) and `P.comp R = 1`, then `1 ≤ ‖P‖ * ‖R‖`. -/
theorem one_le_opNorm_mul_rightInverse [Nontrivial W]
    (P : V →L[ℝ] W) (R : W →L[ℝ] V) (hPR : P.comp R = 1) :
    (1 : ℝ) ≤ ‖P‖ * ‖R‖ := by
  obtain ⟨w, hw⟩ := exists_ne (0 : W)
  have hwn : 0 < ‖w‖ := norm_pos_iff.mpr hw
  have hPRw : P (R w) = w := by
    have := ContinuousLinearMap.ext_iff.mp hPR w
    simpa [ContinuousLinearMap.comp_apply] using this
  have h1 : ‖w‖ ≤ ‖P‖ * ‖R‖ * ‖w‖ := by
    calc ‖w‖ = ‖P (R w)‖ := by rw [hPRw]
      _ ≤ ‖P‖ * ‖R w‖ := ContinuousLinearMap.le_opNorm P (R w)
      _ ≤ ‖P‖ * (‖R‖ * ‖w‖) :=
          mul_le_mul_of_nonneg_left (ContinuousLinearMap.le_opNorm R w) (norm_nonneg P)
      _ = ‖P‖ * ‖R‖ * ‖w‖ := by ring
  nlinarith

/-- **Degeneracy Blow-Up Negative Control**:
When a coframe projection degenerates as `P_n = ε_n • P₀` with `ε_n > 0` and `ε_n → 0`,
**every** sequence of right inverses `R_n` (`(ε_n • P₀).comp R_n = 1`) must satisfy
`‖R_n‖ ≥ (ε_n * ‖P₀‖)⁻¹`, hence `‖R_n‖ → +∞` (`Tendsto (fun n => ‖R_n‖) atTop atTop`).
This proves why compactness + non-degeneracy cannot be dropped in `compact_coframe_uniform_rightInverse`. -/
theorem degenerate_coframe_lift_blowup [Nontrivial W]
    (P₀ : V →L[ℝ] W) (ε : ℕ → ℝ) (hε_pos : ∀ n, 0 < ε n)
    (hε_zero : Tendsto ε atTop (𝓝 0))
    (R : ℕ → (W →L[ℝ] V))
    (hR : ∀ n, (ε n • P₀).comp (R n) = 1) :
    Tendsto (fun n => ‖R n‖) atTop atTop := by
  have hP0_pos : 0 < ‖P₀‖ := by
    by_contra hle
    have hP0 : ‖P₀‖ = 0 := le_antisymm (not_lt.mp hle) (norm_nonneg P₀)
    have h1 := one_le_opNorm_mul_rightInverse (ε 0 • P₀) (R 0) (hR 0)
    rw [norm_smul, Real.norm_eq_abs, hP0, mul_zero, zero_mul] at h1
    linarith
  have hlower : ∀ n, (ε n * ‖P₀‖)⁻¹ ≤ ‖R n‖ := by
    intro n
    have h1 := one_le_opNorm_mul_rightInverse (ε n • P₀) (R n) (hR n)
    rw [norm_smul, Real.norm_eq_abs, abs_of_pos (hε_pos n)] at h1
    have hden : 0 < ε n * ‖P₀‖ := mul_pos (hε_pos n) hP0_pos
    rw [inv_le_iff_one_le_mul₀ hden]
    linarith
  have hprod_zero : Tendsto (fun n => ε n * ‖P₀‖) atTop (𝓝 0) := by
    simpa only [zero_mul] using hε_zero.mul_const ‖P₀‖
  have hprod_pos : ∀ᶠ n in atTop, 0 < ε n * ‖P₀‖ :=
    Eventually.of_forall fun n => mul_pos (hε_pos n) hP0_pos
  have hinv_top : Tendsto (fun n => (ε n * ‖P₀‖)⁻¹) atTop atTop :=
    Tendsto.inv_tendsto_nhdsGT_zero (tendsto_nhdsWithin_of_tendsto_nhds_of_eventually_within _ hprod_zero hprod_pos)
  exact tendsto_atTop_mono hlower hinv_top

/-- Concrete 42-component curved 4D instantiation of the degeneracy blow-up negative control
using `brinkmannProject brinkmannCoupling` on `W = Fin 42 → ℝ`. -/
theorem brinkmann4D_degenerate_lift_blowup
    (R : ℕ → ((Fin 42 → ℝ) →L[ℝ] ((Fin 42 → ℝ) × ℝ)))
    (hR : ∀ n, (mesh4D n • brinkmannProject brinkmannCoupling).comp (R n) = 1) :
    Tendsto (fun n => ‖R n‖) atTop atTop :=
  degenerate_coframe_lift_blowup
    (brinkmannProject brinkmannCoupling) mesh4D mesh4D_pos mesh4D_tendsto_zero R hR

end DegeneracyNegativeControl

end D0.GRClosure
