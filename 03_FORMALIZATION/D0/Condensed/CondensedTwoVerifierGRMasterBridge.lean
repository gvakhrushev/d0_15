import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.LinearAlgebra.Matrix.Adjugate
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Topology.Instances.Matrix
import D0.Condensed.TwoVerifierReproducibilityDescent
import D0.Condensed.TwoVerifierContradictionSeams
import D0.Condensed.ResourceClosedChannelBound
import D0.Condensed.CondensedGRFinish42Realization
import D0.Condensed.MissingEnergyBianchiClosure

/-!
# Track 36B. Conditional results and the missing scalar on a curve

The original conjunction below keeps its statement. Its five parts have
different inputs. In particular, the count does not choose a geometry,
the curve supplies the contracted balance, and the 42-coordinate family
does not identify its free vector with those residuals.

The second part derives the zero needed by the curve theorem from two
crossed submissions at each coframe address, under a specified measurement
map. It bounds the possible error ranks and supplies controls at the
boundary. A separate scalar argument uses two ordinary single steps on
the same scale. Its finite identity and weak bound require no fitted
coefficient or error rank. Identifying the limiting physical current
is a further step discussed in the GRClosure guide.
-/

namespace D0.Condensed.MasterBridge

open CategoryTheory D0.Condensed D0.Condensed.MissingEnergyBianchiClosure
open Matrix Filter Topology

/-- The five conclusions are stated independently with their own hypotheses. -/
theorem condensed_two_verifier_gr_master_bridge
    {S T : LightProfinite.{0}} (p : S ⟶ T) [EffectiveEpi p]
    (obs : C(S, ℝ))
    (N : ℕ) (hN : 1 ≤ N)
    (lam Sigma D b0 b15 : ℝ → ℝ) (t0 : ℝ)
    (hlam_diff : Differentiable ℝ lam)
    (hSigma_diff : Differentiable ℝ Sigma)
    (hRstar_zero : ∀ t, 4 * lam t + 3 * (b0 t + b15 t) = 0)
    (hbMinus_zero : ∀ t, b0 t - b15 t = 0)
    (hBianchi : ∀ t, deriv lam t =
      -(3 / 2 : ℝ) * (b0 t + b15 t) * deriv Sigma t - (3 / 2 : ℝ) * (b0 t - b15 t) * deriv D t)
    (hlam_t0 : lam t0 = 0) :
    -- (I) All pairs on each fiber are compared
    ((∀ s₁ s₂ : S, p s₁ = p s₂ → obs s₁ = obs s₂) ↔
      ∃! g : C(T, ℝ), ∀ s : S, g (p s) = obs s) ∧
    -- (II) Both arithmetic restrictions on s are inputs
    (∀ s : ℕ, 2 ≤ s → s * (s - 1) / 2 ≤ 1 → s = 2 ∧ s * (s - 1) / 2 = 1 ∧ s ^ 2 = 4) ∧
    -- (III) A collision for 3^N labels in a fixed binary word
    (∀ enc : Fin (3 ^ N) → (Fin N → Bool), ∃ x y : Fin (3 ^ N), x ≠ y ∧ enc x = enc y) ∧
    -- (IV) Missing-energy contracted Bianchi closure from one interior energy reading
    (∀ t : ℝ, lam t = 0 ∧ b0 t = 0 ∧ b15 t = 0) ∧
    -- (V) Exact `(Fin 42, Fin 74)` `CoreFamily.Conclusion` via `sameFamily_of_row_error`
    condensedGRFinish42Family.Conclusion := by
  refine ⟨two_verifier_reproducibility_iff_descent p obs,
    fun s hs h1 => d0_signature_uniqueness_4d s hs h1,
    fun enc => resource_closed_single_channel_kills_hidden1 N hN enc,
    global_closure_from_one_interior_point lam Sigma D b0 b15 t0
      hlam_diff hSigma_diff hRstar_zero hbMinus_zero hBianchi hlam_t0,
    condensedGRFinish42_realization⟩

/-- Four checks of separate models. The third is a pointwise algebraic
example. The curve and its differential identity are checked in the
companion module. -/
theorem master_bridge_four_way_negative_controls
    (N : ℕ) (c : ℝ) (hc : 0 < c) :
    -- (1) A single report can agree with itself on a nonzero vector
    (∃ (E : Fin 4 → ℝ) (v : Fin 1 → Unit → (Fin 4 → ℝ)),
      E ≠ 0 ∧ VerifierAgreement 1 v ∧ (∀ a : Unit, v 0 a = E)) ∧
    -- (2) Two bits per site suffice for all ternary labels (4^N ≥ 3^N)
    (∃ enc : Fin (3 ^ N) → (Fin N → Bool × Bool), Function.Injective enc) ∧
    -- (3) Algebraic residuals at the reference point of the C = 15/16 example
    (∃ lam b0 b15 : ℝ → ℝ,
      (∀ t, 4 * lam t + 3 * (b0 t + b15 t) = 0) ∧
      (∀ t, b0 t - b15 t = 0) ∧
      lam 0 = 15 / 16 ∧ b0 0 = -(5 / 8 : ℝ) ∧ b15 0 = -(5 / 8 : ℝ) ∧ lam 0 ≠ 0) ∧
    -- (4) Constant nonzero apparatus leakage breaks CoreFamily.small
    (¬ Filter.Tendsto (fun _ : ℕ => (1 + ‖lift42‖) * c) Filter.atTop (nhds 0)) := by
  refine ⟨single_verifier_admits_nonzero_einstein_defect Unit,
    free_side_bit_per_site_restores_sr N,
    ?_,
    constant_leakage42_breaks_small_work c hc⟩
  have h15 := extra_expanding_branch_15_16_passes_reduced_fails_full
    (fun _ => 0) (fun _ => 0) (differentiable_const 0) 0 rfl
  exact ⟨fun _ => (15 / 16 : ℝ) * Real.exp (2 * 0),
    fun _ => -(5 / 8 : ℝ) * Real.exp (2 * 0),
    fun _ => -(5 / 8 : ℝ) * Real.exp (2 * 0),
    h15.1, h15.2.1, h15.2.2.2.1, h15.2.2.2.2.1, h15.2.2.2.2.2.1, h15.2.2.2.2.2.2.2⟩

/-! ## Testing the missing coefficient with the old letter

Fix one sign, one copy and the paired order of Book 03 §03.27.4.
The first min(A₀,A₁) ranks keep the answer in both versions.
Then come the joint losses and finally the excess in one version.
At the last interior rank total − g − 1 exactly g entries follow.
-/

/-- The shared part is ordered with successes first. -/
def pairedMark (total a b rank : ℕ) (v : Bool) : Bool :=
  decide (rank < min a b ∨ total ≤ rank + ((if v then b else a) - min a b))

/-- m is the old pair and v is the last version. The bit at the turn
is distinct from the old letter delivered after the return exchange. -/
def firstBit (total g a b : ℕ) (m v : Bool) : Bool :=
  let rank := total - g - 1
  m ^^ pairedMark total a b rank false ^^ pairedMark total a b rank v

/-- Only the two crossed submissions must be answered. If the excess
reaches the fixed address, both give true but require different answers.
All other inputs of the reader must agree on these submissions. -/
theorem old_address_gap {total g a b : ℕ} (hg : g < total) (ha : a ≤ total) (hb : b ≤ total)
    (decode : Bool → Bool)
    (h₀ : decode (firstBit total g a b false true) = false)
    (h₁ : decode (firstBit total g a b true false) = true) :
    a ≤ b + g ∧ b ≤ a + g := by
  have one : decode true = true := by simpa [firstBit] using h₁
  by_contra h
  have collision : firstBit total g a b false true = true := by
    simp only [firstBit, pairedMark, Bool.false_xor, Bool.false_eq_true, ↓reduceIte]
    by_cases hab : a ≤ b
    · rw [min_eq_left hab, decide_eq_false (by omega), decide_eq_true (by omega)]
      rfl
    · rw [min_eq_right (by omega), decide_eq_true (by omega), decide_eq_false (by omega)]
      rfl
  rw [collision, one] at h₀
  contradiction

/-- A last-version tag really can defeat this two-input obstruction. -/
theorem old_address_version_control (total g a b : ℕ) :
    ∃ decode : Bool → Bool → Bool,
      ∀ m v, decode v (firstBit total g a b m v) = m := by
  refine ⟨fun v bit => firstBit total g a b bit v, ?_⟩
  intro m v
  simp only [firstBit]
  generalize pairedMark total a b (total - g - 1) false = x
  generalize pairedMark total a b (total - g - 1) v = y
  cases m <;> cases x <;> cases y <;> rfl

abbrev Frame4 := Matrix (Fin 4) (Fin 4) ℝ

/-- Work density on the reduced sector from Book 07 §07.53, with the
fields fixed. The sign here is that of W, opposite to the price. -/
def frameDensity (e : Frame4) (lam : ℝ) : Frame4 := (-lam) • e.adjugateᵀ

/-- Vary a single entry. Multilinearity of the determinant makes this
identity exact at every step size, with no linearization error. -/
theorem frameDensity_finite_step (e : Frame4) (lam h : ℝ) (i j : Fin 4) :
    -lam * ((e.updateRow i (e i + h • Pi.single j 1)).det - e.det) =
      h * frameDensity e lam i j := by
  rw [Matrix.det_updateRow_add, Matrix.det_updateRow_smul, Matrix.updateRow_eq_self]
  simp only [frameDensity, Matrix.smul_apply, smul_eq_mul, Matrix.transpose_apply, Matrix.adjugate_apply]
  ring

theorem frameDensity_det (e : Frame4) (lam : ℝ) :
    (frameDensity e lam).det = lam ^ 4 * e.det ^ 3 := by
  simp only [frameDensity, Matrix.det_smul, Matrix.det_transpose, Matrix.det_adjugate,
    Fintype.card_fin]
  ring

/-- Each channel is at the same point, scale and time. The receiver
sees its address and the public issue number, but has the same decoder
on the two crossed inputs. No conclusion about the counts is assumed. -/
structure PairedFrameReadout where
  total : ℕ → ℕ
  block : ℕ → ℕ
  positive : ∀ n, 0 < block n
  interior : ∀ n, block n < total n
  count : ℕ → Fin 4 → Fin 4 → Bool → ℕ
  fits : ∀ n i j v, count n i j v ≤ total n
  decode : ℕ → Fin 4 → Fin 4 → Bool → Bool
  correct : ∀ n i j m, decode n i j
    (firstBit (total n) (block n) (count n i j false) (count n i j true) m (!m)) = m

/-- Both one-sided differences are oriented toward increasing coordinates
before normalization. Use a separate instance for each physical sign. -/
noncomputable def pairedDensity (r : PairedFrameReadout) (step : ℕ → ℝ) (n : ℕ) : Frame4 :=
  Matrix.of fun i j => step n *
    (((r.count n i j true : ℝ) - (r.count n i j false : ℝ)) / (r.block n : ℝ))

theorem pairedDensity_bound (r : PairedFrameReadout) (step : ℕ → ℝ)
    (n : ℕ) (i j : Fin 4) : |pairedDensity r step n i j| ≤ |step n| := by
  obtain ⟨ha, hb⟩ := old_address_gap (r.interior n) (r.fits n i j false) (r.fits n i j true)
    (r.decode n i j) (r.correct n i j false) (r.correct n i j true)
  have hg : 0 < (r.block n : ℝ) := by exact_mod_cast r.positive n
  simp only [pairedDensity, Matrix.of_apply, abs_mul, abs_div, abs_of_pos hg]
  apply mul_le_of_le_one_right (abs_nonneg _)
  rw [div_le_iff₀ hg, one_mul, abs_le]
  constructor
  · have h : (r.count n i j false : ℝ) ≤ r.count n i j true + (r.block n : ℝ) := by exact_mod_cast ha
    linarith
  · have h : (r.count n i j true : ℝ) ≤ r.count n i j false + (r.block n : ℝ) := by exact_mod_cast hb
    linarith

theorem pairedDensity_zero (r : PairedFrameReadout) (step : ℕ → ℝ)
    (hs : Tendsto step atTop (𝓝 0)) :
    Tendsto (pairedDensity r step) atTop (𝓝 0) := by
  apply tendsto_pi_nhds.mpr
  intro i
  apply tendsto_pi_nhds.mpr
  intro j
  change Tendsto (fun n => pairedDensity r step n i j) atTop (𝓝 0)
  exact squeeze_zero_norm (fun n => pairedDensity_bound r step n i j)
    (by simpa only [abs_zero] using hs.abs)

/-! ## Identifying a scalar coefficient in the presence of matrix errors

Both decompositions use the same known matrix. The bounds below concern
the errors of the two candidates, without any sign or symmetry condition.
-/

lemma rank_sub_le_four (A B : Matrix (Fin 4) (Fin 4) ℝ) :
    (A - B).rank ≤ A.rank + B.rank := by
  have h : LinearMap.range (A - B).mulVecLin ≤
      LinearMap.range A.mulVecLin ⊔ LinearMap.range B.mulVecLin := by
    rintro _ ⟨x, rfl⟩
    rw [Matrix.mulVecLin_apply, Matrix.sub_mulVec]
    exact sub_mem (Submodule.mem_sup_left ⟨x, rfl⟩) (Submodule.mem_sup_right ⟨x, rfl⟩)
  exact (Submodule.finrank_mono h).trans (Submodule.finrank_add_le_finrank_add_finrank _ _)

/-- Distinct scalar coefficients would make the difference of the two
errors invertible. Its rank is at most the sum of the error ranks. -/
theorem scalar_eq_of_rank_sum_lt_four {F U V : Matrix (Fin 4) (Fin 4) ℝ} {a b : ℝ}
    (hF : F.det ≠ 0) (heq : a • F + U = b • F + V) (hr : U.rank + V.rank < 4) :
    a = b := by
  by_contra hne
  have hdiff : U - V = (b - a) • F := by
    rw [sub_smul]
    exact sub_eq_sub_iff_add_eq_add.mpr (by simpa [add_comm] using heq)
  have hu : IsUnit (U - V) := by
    rw [Matrix.isUnit_iff_isUnit_det, hdiff, Matrix.det_smul]
    exact isUnit_iff_ne_zero.mpr (mul_ne_zero (pow_ne_zero _ (sub_ne_zero.mpr (Ne.symm hne))) hF)
  have hfull : (U - V).rank = 4 := by
    simpa using Matrix.rank_of_isUnit (U - V) hu
  exact (ne_of_lt ((rank_sub_le_four U V).trans_lt hr)) hfull

/-- Two complementary pairs of columns give a collision at the boundary.
The construction works for every matrix, including every invertible one. -/
theorem scalar_collision_rank_le_two (F : Matrix (Fin 4) (Fin 4) ℝ) :
    ∃ U V : Matrix (Fin 4) (Fin 4) ℝ, U.rank ≤ 2 ∧ V.rank ≤ 2 ∧
      (1 : ℝ) • F + U = (0 : ℝ) • F + V := by
  classical
  let P := Matrix.diagonal (fun i : Fin 4 => if i.val < 2 then (-1 : ℝ) else 0)
  let Q := Matrix.diagonal (fun i : Fin 4 => if 2 ≤ i.val then (1 : ℝ) else 0)
  have hP : P.rank ≤ 2 := by
    simp [P, Matrix.rank_diagonal]
    decide
  have hQ : Q.rank ≤ 2 := by
    simp [Q, Matrix.rank_diagonal]
    decide
  have hPQ : 1 + P = Q := by
    ext i j
    by_cases hij : i = j
    · subst j
      simp only [P, Q, Matrix.add_apply, Matrix.one_apply_eq, Matrix.diagonal_apply_eq]
      by_cases hi : i.val < 2
      · rw [if_pos hi, if_neg (not_le.mpr hi), add_neg_cancel]
      · rw [if_neg hi, if_pos (le_of_not_gt hi), add_zero]
    · simp [P, Q, hij]
  refine ⟨F * P, F * Q, (Matrix.rank_mul_le_right F P).trans hP,
    (Matrix.rank_mul_le_right F Q).trans hQ, ?_⟩
  rw [one_smul, zero_smul, zero_add, ← hPQ, Matrix.mul_add, Matrix.mul_one]

/-! ## From the old comparisons to the missing scalar

The model must independently identify the gain-normalized, oriented
counts up to the stated disturbance and an error tending to zero.
No separate exact reading of the energy is used.
-/

private theorem singular_limit {z : ℕ → Frame4} {Z : Frame4}
    (hz : Tendsto z atTop (𝓝 Z)) (hr : ∀ n, (z n).rank < 4) : Z.det = 0 := by
  have hdet (n : ℕ) : (z n).det = 0 := by
    by_contra hn
    have unit := (Matrix.isUnit_iff_isUnit_det _).mpr (isUnit_iff_ne_zero.mpr hn)
    have h := hr n
    rw [Matrix.rank_of_isUnit _ unit, Fintype.card_fin] at h
    exact lt_irrefl _ h
  have cont : Continuous (fun m : Frame4 => m.det) := continuous_id.matrix_det
  have hlim : Tendsto (fun n => (z n).det) atTop (𝓝 Z.det) := (cont.tendsto Z).comp hz
  simp only [hdet] at hlim
  exact tendsto_nhds_unique hlim tendsto_const_nhds

/-- Sharp comparison of two unknown sources from one sequence of readings.
The two nuisance matrices may change at every issue and need not converge. -/
theorem same_observations_force_same_coefficient {e : Frame4} (he : e.det ≠ 0)
    {a b : ℝ} (Y U V : ℕ → Frame4)
    (h₁ : Tendsto (fun n => Y n - U n) atTop (𝓝 (frameDensity e a)))
    (h₂ : Tendsto (fun n => Y n - V n) atTop (𝓝 (frameDensity e b)))
    (hr : ∀ n, (U n).rank + (V n).rank < 4) : a = b := by
  have hz : Tendsto (fun n => U n - V n) atTop (𝓝 (frameDensity e (b-a))) := by
    have h := h₂.sub h₁
    have hf : frameDensity e b - frameDensity e a = frameDensity e (b-a) := by
      unfold frameDensity
      rw [← sub_smul, neg_sub, neg_sub_neg]
    simpa only [sub_sub_sub_cancel_left, hf] using h
  have h := singular_limit hz fun n => (rank_sub_le_four _ _).trans_lt (hr n)
  rw [frameDensity_det] at h
  by_contra ne
  exact mul_ne_zero (pow_ne_zero _ (sub_ne_zero.mpr (Ne.symm ne))) (pow_ne_zero _ he) h

/-- The old letter gives a known zero comparator, so a single disturbance
of rank at most three is allowed. It must be fixed or bounded independently
of the claimed vanishing of the response. -/
theorem paired_frame_forces_zero {e : Frame4} (he : e.det ≠ 0) {a : ℝ}
    (r : PairedFrameReadout) (step : ℕ → ℝ) (hs : Tendsto step atTop (𝓝 0))
    (U : ℕ → Frame4) (hr : ∀ n, (U n).rank < 4)
    (hmap : Tendsto (fun n => pairedDensity r step n - U n) atTop (𝓝 (frameDensity e a))) :
    a = 0 := by
  apply same_observations_force_same_coefficient he (pairedDensity r step) U
    (fun _ => 0) hmap
  · simpa only [frameDensity, neg_zero, zero_smul, sub_zero] using pairedDensity_zero r step hs
  · simpa using hr

/-- With four independent nuisance directions the signal can be cancelled
identically. This is an algebraic control, not a proposed physical bias. -/
theorem full_rank_can_cancel (e : Frame4) (he : e.det ≠ 0) (a : ℝ) (ha : a ≠ 0) :
    ∃ U : Frame4, U.rank = 4 ∧ frameDensity e a + U = 0 := by
  refine ⟨-frameDensity e a, ?_, add_neg_cancel _⟩
  have unit : IsUnit (frameDensity e a) := by
    apply (Matrix.isUnit_iff_isUnit_det _).mpr
    rw [frameDensity_det]
    exact isUnit_iff_ne_zero.mpr (mul_ne_zero (pow_ne_zero _ ha) (pow_ne_zero _ he))
  exact Matrix.rank_of_isUnit _ unit.neg

/-- Substitute the result for the exact energy input in the original
scalar curve theorem. The contracted balance and the identification of
the measured coframe density on the reduced sector are still required. -/
theorem reduced_global_from_old_letter
    (lam Sigma D b0 b15 : ℝ → ℝ) (t0 : ℝ)
    (hlam_diff : Differentiable ℝ lam)
    (hSigma_diff : Differentiable ℝ Sigma)
    (hRstar_zero : ∀ t, 4 * lam t + 3 * (b0 t + b15 t) = 0)
    (hbMinus_zero : ∀ t, b0 t - b15 t = 0)
    (hBianchi : ∀ t, deriv lam t =
      -(3 / 2 : ℝ) * (b0 t + b15 t) * deriv Sigma t - (3 / 2 : ℝ) * (b0 t - b15 t) * deriv D t)
    {e : Frame4} (he : e.det ≠ 0)
    (r : PairedFrameReadout) (step : ℕ → ℝ) (hs : Tendsto step atTop (𝓝 0))
    (U : ℕ → Frame4) (hr : ∀ n, (U n).rank < 4)
    (hmap : Tendsto (fun n => pairedDensity r step n - U n) atTop
      (𝓝 (frameDensity e (lam t0)))) :
    ∀ t, lam t = 0 ∧ b0 t = 0 ∧ b15 t = 0 :=
  global_closure_from_one_interior_point lam Sigma D b0 b15 t0
    hlam_diff hSigma_diff hRstar_zero hbMinus_zero hBianchi
    (paired_frame_forces_zero he r step hs U hr hmap)

/-- A nontrivial valid comparison. The counts differ by one whole block
and the first interior address still returns the correct old letter. -/
def boundaryFrame : PairedFrameReadout where
  total _ := 16
  block _ := 2
  positive _ := by decide
  interior _ := by decide
  count _ _ _ v := if v then 9 else 7
  fits _ _ _ v := by cases v <;> decide
  decode _ _ _ m := m
  correct _ _ _ m := by cases m <;> decide

theorem boundaryFrame_at_limit_of_tolerance (step : ℕ → ℝ) (n : ℕ) (i j : Fin 4) :
    pairedDensity boundaryFrame step n i j = step n := by
  norm_num [pairedDensity, boundaryFrame]

/-- Book 03 window n = 4^(j+2), Δ = 9/(8√n). -/
theorem paired_window_scale :
    Tendsto (fun j : ℕ => (9 / 32 : ℝ) * (1 / 2 : ℝ)^j) atTop (𝓝 0) := by
  simpa only [mul_zero] using
    (tendsto_pow_atTop_nhds_zero_of_lt_one (r := (1/2 : ℝ)) (by norm_num) (by norm_num)).const_mul
      (9 / 32 : ℝ)

/-- A finite check of the transport hypothesis. The signed count is compared
with the actual change in the volume polynomial on the supplied frames.
Both directions use the signed step in the denominator. -/
theorem density_map_of_finite_variations
    (r : PairedFrameReadout) (step : ℕ → ℝ) (U : ℕ → Frame4)
    (frames : ℕ → Frame4) {e : Frame4} (he : Tendsto frames atTop (𝓝 e))
    (coeff : ℕ → ℝ) {a : ℝ} (ha : Tendsto coeff atTop (𝓝 a))
    (h err : ℕ → ℝ) (hne : ∀ n, h n ≠ 0) (herr : Tendsto err atTop (𝓝 0))
    (check : ∀ n i j, |pairedDensity r step n i j - U n i j -
      (-coeff n * (((frames n).updateRow i (frames n i + h n • Pi.single j 1)).det -
        (frames n).det) / h n)| ≤ err n) :
    Tendsto (fun n => pairedDensity r step n - U n) atTop (𝓝 (frameDensity e a)) := by
  have cont : Continuous (fun m : Frame4 => m.adjugateᵀ) :=
    continuous_id.matrix_adjugate.matrix_transpose
  have hden : Tendsto (fun n => frameDensity (frames n) (coeff n)) atTop (𝓝 (frameDensity e a)) :=
    ha.neg.smul ((cont.tendsto e).comp he)
  have hzero : Tendsto (fun n => pairedDensity r step n - U n -
      frameDensity (frames n) (coeff n)) atTop (𝓝 0) := by
    apply tendsto_pi_nhds.mpr
    intro i
    apply tendsto_pi_nhds.mpr
    intro j
    change Tendsto (fun n => pairedDensity r step n i j - U n i j -
      frameDensity (frames n) (coeff n) i j) atTop (𝓝 0)
    refine squeeze_zero_norm (fun n => ?_) herr
    have hc := check n i j
    rw [frameDensity_finite_step, mul_div_cancel_left₀ _ (hne n)] at hc
    exact hc
  simpa only [sub_add_cancel, zero_add] using hzero.add hden

/-- All reduced equations and the same scalar balance are retained.
An unbounded sequence of issues can use different signs. One of the two
calibrations must have deficient error rank at each of these issues.
There is no premise of a vanishing timelike energy at any point. -/
theorem reduced_tensor_closure_from_paired_counts
    (P : ℝ → CoupledResidualPoint) (Sigma D : ℝ → ℝ) (t0 : ℝ)
    (hlam : Differentiable ℝ (fun t => (P t).lam))
    (hSigma : Differentiable ℝ Sigma)
    (reduced : ∀ t, (P t).S = 0 ∧ (P t).Rstar = 0 ∧ (P t).bMinus = 0)
    (balance : ∀ t, deriv (fun u => (P u).lam) t =
      -(3 / 2 : ℝ) * ((P t).b0 + (P t).b15) * deriv Sigma t -
      (3 / 2 : ℝ) * ((P t).b0 - (P t).b15) * deriv D t)
    (r : Bool → PairedFrameReadout) (step : ℕ → ℝ) (hs : Tendsto step atTop (𝓝 0))
    (frames : ℕ → Frame4) {e : Frame4} (he : Tendsto frames atTop (𝓝 e)) (reg : e.det ≠ 0)
    (coeff : ℕ → ℝ) (ha : Tendsto coeff atTop (𝓝 (P t0).lam))
    (U : Bool → ℕ → Frame4) (h : Bool → ℕ → ℝ) (err : ℕ → ℝ)
    (orient : ∀ n, h false n < 0 ∧ 0 < h true n) (herr : Tendsto err atTop (𝓝 0))
    (check : ∀ p n i j, |pairedDensity (r p) step n i j - U p n i j -
      (-coeff n * (((frames n).updateRow i (frames n i + h p n • Pi.single j 1)).det -
        (frames n).det) / h p n)| ≤ err n)
    (rank : ∀ N, ∃ n ≥ N, ∃ p, (U p n).rank < 4) :
    ∀ t, (P t).lam = 0 ∧ (P t).E = 0 ∧ (P t).b0 = 0 ∧ (P t).b15 = 0 := by
  have hne (p : Bool) (n : ℕ) : h p n ≠ 0 := by
    cases p
    · exact (orient n).1.ne
    · exact (orient n).2.ne'
  have hU (p : Bool) : Tendsto (U p) atTop (𝓝 (-frameDensity e (P t0).lam)) := by
    have hc := density_map_of_finite_variations (r p) step (U p) frames he coeff ha
      (h p) err (hne p) herr (check p)
    simpa only [sub_sub_cancel, zero_sub] using (pairedDensity_zero (r p) step hs).sub hc
  choose n hn p hp using rank
  have hn' : Tendsto n atTop atTop :=
    tendsto_atTop.2 fun k => (eventually_ge_atTop k).mono fun l hl => hl.trans (hn l)
  have lim : Tendsto (fun k => U (p k) (n k)) atTop (𝓝 (-frameDensity e (P t0).lam)) := by
    intro s hmem
    have hh (sign : Bool) : ∀ᶠ k in atTop, U sign (n k) ∈ s := ((hU sign).comp hn') hmem
    change ∀ᶠ k in atTop, U (p k) (n k) ∈ s
    filter_upwards [hh false, hh true] with k hf ht
    cases p k
    · exact hf
    · exact ht
  have hdet := singular_limit lim hp
  have zero : (P t0).lam = 0 := by
    by_contra bad
    have hu : IsUnit (frameDensity e (P t0).lam) := by
      apply (Matrix.isUnit_iff_isUnit_det _).mpr
      rw [frameDensity_det]
      exact isUnit_iff_ne_zero.mpr (mul_ne_zero (pow_ne_zero _ bad) (pow_ne_zero _ reg))
    exact (isUnit_iff_ne_zero.mp ((Matrix.isUnit_iff_isUnit_det _).mp hu.neg)) hdet
  have all := global_closure_from_one_interior_point (fun t => (P t).lam) Sigma D
    (fun t => (P t).b0) (fun t => (P t).b15) t0 hlam hSigma
    (fun t => (reduced t).2.1) (fun t => (reduced t).2.2) balance zero
  intro t
  obtain ⟨hl, h0, h15⟩ := all t
  change (P t).lam = 0 at hl
  exact ⟨hl, by rw [((reduced_iff_one_parameter _).mp (reduced t)).1, hl, zero_smul], h0, h15⟩

/-- A finite rest-frame test. Use a nonzero null vector of the
disturbance, at a coordinate of largest absolute value. -/
theorem rest_frame_finite_bound (a δ : ℝ) (U : Frame4) (hs : U.det = 0)
    (h : ∀ i j, |(frameDensity 1 a + U) i j| ≤ δ) : |a| ≤ 4 * δ := by
  obtain ⟨v, hv, hz⟩ := Matrix.exists_mulVec_eq_zero_iff.mpr hs
  obtain ⟨i, _, hi⟩ := Finset.exists_max_image Finset.univ (fun j => |v j|) Finset.univ_nonempty
  have hi' (j : Fin 4) : |v j| ≤ |v i| := hi j (Finset.mem_univ _)
  have pos : 0 < |v i| := by
    by_contra! hn
    apply hv
    funext j
    exact abs_nonpos_iff.mp ((hi' j).trans hn)
  have hδ := (abs_nonneg _).trans (h i i)
  have hm : (frameDensity 1 a + U) *ᵥ v = (-a) • v := by
    rw [Matrix.add_mulVec, hz, add_zero, frameDensity, Matrix.adjugate_one,
      Matrix.transpose_one, Matrix.smul_mulVec, Matrix.one_mulVec]
  apply le_of_mul_le_mul_right _ pos
  calc
    |a| * |v i| = |((frameDensity 1 a + U) *ᵥ v) i| := by
      rw [hm, Pi.smul_apply, smul_eq_mul, abs_mul, abs_neg]
    _ ≤ ∑ j, |(frameDensity 1 a + U) i j * v j| :=
      Finset.abs_sum_le_sum_abs (fun j => (frameDensity 1 a + U) i j * v j) Finset.univ
    _ ≤ ∑ _j : Fin 4, δ * |v i| := by
      apply Finset.sum_le_sum
      intro j _
      rw [abs_mul]
      exact mul_le_mul (h i j) (hi' j) (abs_nonneg _) hδ
    _ = 4 * δ * |v i| := by simp [mul_assoc]

/-- The coefficient four is attained by the complementary projection
to the constant vector. All entries of the measured matrix are equal. -/
theorem rest_frame_sharp (a : ℝ) :
    ∃ U : Frame4, U.det = 0 ∧ ∀ i j, (frameDensity 1 a + U) i j = -a / 4 := by
  let U : Frame4 := Matrix.of (fun i j => (if i = j then a else 0) - a / 4)
  refine ⟨U, Matrix.exists_mulVec_eq_zero_iff.mp ⟨fun _ => 1, ?_, ?_⟩, ?_⟩
  · intro h
    have hh := congrFun h 0
    norm_num at hh
  · funext i
    simp only [Matrix.mulVec, dotProduct, U, Matrix.of_apply, mul_one, Finset.sum_sub_distrib]
    simp
    ring
  · intro i j
    simp only [frameDensity, Matrix.adjugate_one, Matrix.transpose_one, Matrix.add_apply,
      Matrix.smul_apply, smul_eq_mul, Matrix.one_apply, U, Matrix.of_apply]
    split <;> ring

/-- At n = 64 the old tolerance is 9/64. Even with a singular disturbance
the C = 15/16 branch at Σ = 0 requires an extra entrywise error of at
least 3/32. Equality is allowed. -/
theorem branch_15_16_needs_error (U : Frame4) (hs : U.det = 0)
    (Y : Frame4) (hy : ∀ i j, |Y i j| ≤ 9 / 64)
    (err : ℝ) (hc : ∀ i j, |(frameDensity 1 (15/16) + U) i j - Y i j| ≤ err) :
    3 / 32 ≤ err := by
  have hm := rest_frame_finite_bound (15/16) (err + 9/64) U hs (by
    intro i j
    have q := (abs_add_le ((frameDensity 1 (15/16) + U) i j - Y i j) (Y i j)).trans
      (add_le_add (hc i j) (hy i j))
    rwa [sub_add_cancel] at q)
  norm_num at hm
  linarith

/-- On the very same valid counts, every scalar can fit if one allows
a separate unconstrained calibration offset for each entry. This also
exhibits a zero-coefficient witness with zero offset and nonzero counts. -/
theorem boundaryFrame_all_coefficients (e : Frame4) (a : ℝ) (step : ℕ → ℝ)
    (hs : Tendsto step atTop (𝓝 0)) :
    Tendsto (fun n => pairedDensity boundaryFrame step n - (-frameDensity e a))
      atTop (𝓝 (frameDensity e a)) := by
  simpa only [zero_sub, neg_neg] using
    (pairedDensity_zero boundaryFrame step hs).sub
      (tendsto_const_nhds (x := -frameDensity e a))

/-- At the tolerance boundary equality in the extra error bound really
occurs in the real matrix model. No integer realization of the added
disturbance is assumed. -/
theorem branch_15_16_boundary_attained :
    ∃ U Y : Frame4, U.det = 0 ∧
      ∀ i j, |Y i j| = 9 / 64 ∧ |(frameDensity 1 (15/16) + U) i j - Y i j| = 3 / 32 := by
  obtain ⟨U, hs, hu⟩ := rest_frame_sharp (15/16)
  refine ⟨U, Matrix.of (fun _ _ => -9/64), hs, ?_⟩
  intro i j
  rw [hu]
  norm_num

/-! ## Two ordinary unit changes of one scale on the issued centre

For the scalar sector of Book 03 §03.27.2, keep all other inputs
independent. After summing over all starts and dividing by h⁴, the
unrounded work as a function of this scale has the form L + A s + B/s.
No fitted value of the missing coefficient occurs in the two tests.
-/

/-- The logarithmic derivative from the two actual additive steps.
The coefficients A and B may be arbitrarily large and of either sign. -/
theorem two_detent_current (L A B s u : ℝ) (hu : 0 < u) (hs : u < s) :
    let W := fun t : ℝ => L + A*t + B/t
    (s-u)/2 * ((W s - W (s-u))/u) + (s+u)/2 * ((W (s+u) - W s)/u) =
      A*s - B/s := by
  dsimp
  have h : 0 < s := hu.trans hs
  have h₁ : s-u ≠ 0 := (sub_pos.mpr hs).ne'
  have h₂ : s+u ≠ 0 := (add_pos h hu).ne'
  field_simp
  ring

/-- One directed scalar comparison, in the same fixed paired order. -/
structure ScalarCount where
  total : ℕ
  block : ℕ
  a : ℕ
  b : ℕ
  positive : 0 < block
  interior : block < total
  fits : a ≤ total ∧ b ≤ total
  decode : Bool → Bool
  correct : ∀ m, decode (firstBit total block a b m (!m)) = m

noncomputable def ScalarCount.reading (c : ScalarCount) (Δ : ℝ) : ℝ :=
  Δ * (((c.b : ℝ) - c.a) / c.block)

/-- Include the threshold error at the same gain, with no derivative of
the threshold function and no bound on the curvature of the secant. -/
theorem scalar_secant_bound (c : ScalarCount) {Δ d ε : ℝ}
    (ht : |d - c.reading Δ| ≤ ε) : |d| ≤ |Δ| + ε := by
  obtain ⟨ha, hb⟩ := old_address_gap c.interior c.fits.1 c.fits.2
    c.decode (c.correct false) (c.correct true)
  have hg : 0 < (c.block : ℝ) := by exact_mod_cast c.positive
  have hc : |c.reading Δ| ≤ |Δ| := by
    rw [ScalarCount.reading, abs_mul, abs_div, abs_of_pos hg]
    apply mul_le_of_le_one_right (abs_nonneg _)
    rw [div_le_iff₀ hg, one_mul, abs_le]
    constructor
    · have h : (c.a : ℝ) ≤ c.b + (c.block : ℝ) := by exact_mod_cast ha
      linarith
    · have h : (c.b : ℝ) ≤ c.a + (c.block : ℝ) := by exact_mod_cast hb
      linarith
  calc
    |d| = |c.reading Δ + (d - c.reading Δ)| := by rw [add_sub_cancel]
    _ ≤ _ := (abs_add_le _ _).trans (add_le_add hc ht)

/-- The same centre and the same three coefficients on both sides. -/
structure ScaleSample (Δ ε : ℝ) where
  L : ℝ
  A : ℝ
  B : ℝ
  s : ℝ
  u : ℝ
  positive : 0 < u
  margin : u < s
  lo : ScalarCount
  hi : ScalarCount
  compareLo : |((L + A*s + B/s) - (L + A*(s-u) + B/(s-u)))/u - lo.reading Δ| ≤ ε
  compareHi : |((L + A*(s+u) + B/(s+u)) - (L + A*s + B/s))/u - hi.reading Δ| ≤ ε

theorem scalar_current_bound {Δ ε : ℝ} (z : ScaleSample Δ ε) :
    |z.A*z.s - z.B/z.s| ≤ z.s * (|Δ| + ε) := by
  have h₁ := scalar_secant_bound z.lo z.compareLo
  have h₂ := scalar_secant_bound z.hi z.compareHi
  have hn : 0 < z.s := z.positive.trans z.margin
  have a : 0 ≤ (z.s-z.u)/2 := half_pos (sub_pos.mpr z.margin) |>.le
  have b : 0 ≤ (z.s+z.u)/2 := half_pos (add_pos hn z.positive) |>.le
  rw [← two_detent_current z.L z.A z.B z.s z.u z.positive z.margin]
  refine (abs_add_le _ _).trans ?_
  rw [abs_mul, abs_mul ((z.s+z.u)/2), abs_of_nonneg a, abs_of_nonneg b]
  exact (add_le_add (mul_le_mul_of_nonneg_left h₁ a)
    (mul_le_mul_of_nonneg_left h₂ b)).trans (le_of_eq (by ring))

/-- Weights include h⁴ and a compactly supported test. They are used
after the independent trials. No joint change of counters is required.
The finite support, data and number of sites may vary with n. -/
theorem scalar_weak_limit {Δ ε : ℕ → ℝ}
    (hd : Tendsto Δ atTop (𝓝 0)) (he : Tendsto ε atTop (𝓝 0))
    (sites : ℕ → Finset ℕ) (weight : ℕ → ℕ → ℝ)
    (z : ∀ n, ℕ → ScaleSample (Δ n) (ε n))
    (C : ℝ) (budget : ∀ n, ∑ i ∈ sites n, |weight n i| * (z n i).s ≤ C) :
    Tendsto (fun n => ∑ i ∈ sites n,
      weight n i * ((z n i).A * (z n i).s - (z n i).B / (z n i).s)) atTop (𝓝 0) := by
  have ht : Tendsto (fun n => C * (|Δ n| + ε n)) atTop (𝓝 0) := by
    simpa using (hd.abs.add he).const_mul C
  refine squeeze_zero_norm (fun n => ?_) ht
  rw [Real.norm_eq_abs]
  have hε : 0 ≤ ε n := (abs_nonneg _).trans (z n 0).compareLo
  apply (Finset.abs_sum_le_sum_abs _ _).trans
  apply le_trans _ (mul_le_mul_of_nonneg_right (budget n) (add_nonneg (abs_nonneg _) hε))
  rw [Finset.sum_mul]
  apply Finset.sum_le_sum
  intro i _
  rw [abs_mul, mul_assoc]
  exact mul_le_mul_of_nonneg_left (scalar_current_bound _) (abs_nonneg _)

/-- The last algebraic substitution. Given S and the scale equation,
the two scalar equations suffice. No balance along a curve is used. -/
theorem scalar_pair_closes_reduced (p : CoupledResidualPoint)
    (hS : p.S = 0) (hR : p.Rstar = 0) (h₀ : p.b0 = 0) (h₁ : p.b15 = 0) :
    p.lam = 0 ∧ p.E = 0 := by
  have hl : p.lam = 0 := by
    unfold CoupledResidualPoint.Rstar CoupledResidualPoint.bPlus at hR
    linarith
  exact ⟨hl, by rw [sub_eq_zero.mp hS, hl, zero_smul]⟩

/-- One signed square after freezing the coframe at the start.
The four vertices have test offsets 0, αa, αa+βb, βb. The neighbouring
scale ratio is ρ and the opposite corner has ratio 1. The regular
case has ρ = 1. The other ratios test a two-colour oscillation. -/
noncomputable def squareTest (α β a b q r ρ : ℝ) : ℝ :=
  let x := ρ * (α * a)
  let y := α * a + β * b
  let z := ρ * (β * b)
  let first := α * (x - y - z) / 2
  let second := β * (x + y - z) / 2
  α * β * (first * r - second * q)

/-- Summing signs leaves a factor (1+ρ)/2. There are six ordered
pairs containing any specified axis, each with prefactor 1/32. -/
theorem signed_square_test (a b q r ρ : ℝ) :
    squareTest 1 1 a b q r ρ + squareTest 1 (-1) a b q r ρ +
    squareTest (-1) 1 a b q r ρ + squareTest (-1) (-1) a b q r ρ =
      -4 * ((1 + ρ)/2) * (a*q + b*r) := by
  unfold squareTest
  ring

/-- A simple mean of the two amplitudes need not give the weak flux.
Here the scale alternates between 1 and 2. -/
theorem oscillation_hides_flux :
    (1 + (2 : ℝ))/2 * 1 + (1 + 1/2)/2 * (-2) = 0 ∧
    ((1 : ℝ) + (-2))/2 ≠ 0 := by
  norm_num

end D0.Condensed.MasterBridge
