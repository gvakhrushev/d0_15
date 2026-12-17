import Mathlib.Analysis.Normed.Module.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
The two labels reach the same ray. All probabilities here are absolute
masses before conditioning. A common continuation has no extra input
carrying the old label. Failure to return an answer can be charged explicitly.
-/

namespace D0HistoryDeadline

/-- x counts the outcomes decoded as the first label. -/
noncomputable def errorMass (q mass x : ℝ) : ℝ :=
  (1 - q) * (mass - x) + q * x

theorem error_lower (q mass x : ℝ) (hx : 0 ≤ x) (hu : x ≤ mass) :
    min q (1 - q) * mass ≤ errorMass q mass x := by
  calc
    _ = min q (1 - q) * (mass - x) + min q (1 - q) * x := by ring
    _ ≤ _ := add_le_add
      (mul_le_mul_of_nonneg_right (min_le_right _ _) (sub_nonneg.mpr hu))
      (mul_le_mul_of_nonneg_right (min_le_left _ _) hx)

/-- Guessing one label constantly attains the lower bound. -/
theorem sharp_bound (q mass : ℝ) (hm : 0 ≤ mass) :
    ∃ x, 0 ≤ x ∧ x ≤ mass ∧ errorMass q mass x = min q (1 - q) * mass := by
  rcases le_total q (1 - q) with h | h
  · exact ⟨mass, hm, le_rfl, by simp [errorMass, min_eq_left h]⟩
  · exact ⟨0, le_rfl, hm, by simp [errorMass, min_eq_right h]⟩

/-- If the abort mass is a, only mass - a can be decoded.
For general abort price w the sharp universal coefficient includes w. -/
theorem abort_lower (q mass a x w : ℝ) (ha : 0 ≤ a) (hx : 0 ≤ x) (hu : x ≤ mass - a) :
    min (min q (1 - q)) w * mass ≤ errorMass q (mass - a) x + w * a := by
  have h := hx.trans hu
  calc
    _ = min (min q (1 - q)) w * (mass - a) + min (min q (1 - q)) w * a := by ring
    _ ≤ _ := add_le_add
      ((mul_le_mul_of_nonneg_right (min_le_left _ _) h).trans (error_lower q _ x hx hu))
      (mul_le_mul_of_nonneg_right (min_le_right _ _) ha)

/-- Wrong and invalid answers both count, with no postselection. -/
theorem invalid_lower (q mass a x : ℝ) (ha : 0 ≤ a) (hx : 0 ≤ x) (hu : x ≤ mass - a) :
    min q (1 - q) * mass ≤ errorMass q (mass - a) x + a := by
  have h : min q (1 - q) ≤ 1 := by linarith [min_le_left q (1 - q), min_le_right q (1 - q)]
  simpa only [min_eq_left h, one_mul] using abort_lower q mass a x 1 ha hx hu

variable {E F : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
  [NormedAddCommGroup F] [NormedSpace ℝ F]

/-- Minimal consequences of an eventual binary effect on the entire history.
The same function is used for both labels, including any internal delays. -/
structure BinaryEffect (E : Type*) [NormedAddCommGroup E] [NormedSpace ℝ E] where
  read : E → ℝ
  nonneg : ∀ v, 0 ≤ read v
  bounded : ∀ v, read v ≤ ‖v‖ ^ 2
  scale : ∀ (c : ℝ) v, read (c • v) = c ^ 2 * read v

noncomputable def wrong (B : BinaryEffect E) (u v : E) : ℝ :=
  (‖u‖ ^ 2 - B.read u) + B.read v

variable {c d q : ℝ}

theorem common_ray (B : BinaryEffect E) (v : E) (hc : c ^ 2 = 1 - q) (hd : d ^ 2 = q) :
    wrong B (c • v) (d • v) = (1 - q) * (‖v‖ ^ 2 - B.read v) + q * B.read v := by
  rw [wrong, B.scale, B.scale, norm_smul, Real.norm_eq_abs, mul_pow, sq_abs, hc, hd]
  ring

theorem deadline_lower (B : BinaryEffect E) (v : E)
    (hc : c ^ 2 = 1 - q) (hd : d ^ 2 = q) :
    min q (1 - q) * ‖v‖ ^ 2 ≤ wrong B (c • v) (d • v) := by
  rw [common_ray B v hc hd]
  exact error_lower q _ _ (B.nonneg v) (B.bounded v)

theorem zero_deadline (B : BinaryEffect E) (v : E) (hq : 0 < q) (hq' : q < 1)
    (hc : c ^ 2 = 1 - q) (hd : d ^ 2 = q)
    (hzero : wrong B (c • v) (d • v) = 0) : v = 0 := by
  by_contra hv
  have hpos := mul_pos (lt_min hq (sub_pos.mpr hq')) (sq_pos_of_pos (norm_pos_iff.mpr hv))
  exact hpos.not_ge ((deadline_lower B v hc hd).trans_eq hzero)

/-- A common contraction may erase part of the input. Its missing mass is
the total abort across both labels, since their squared coefficients sum to one. -/
theorem abort_mass (K : E →ₗ[ℝ] F) (v : E) (hc : c ^ 2 = 1 - q) (hd : d ^ 2 = q) :
    (‖c • v‖ ^ 2 - ‖K (c • v)‖ ^ 2) + (‖d • v‖ ^ 2 - ‖K (d • v)‖ ^ 2) =
      ‖v‖ ^ 2 - ‖K v‖ ^ 2 := by
  simp only [map_smul, norm_smul, Real.norm_eq_abs, mul_pow, sq_abs, hc, hd]
  ring

theorem common_suffix (K : E →ₗ[ℝ] F) (v : E) (hk : ‖K v‖ ≤ ‖v‖) (B : BinaryEffect F)
    (hc : c ^ 2 = 1 - q) (hd : d ^ 2 = q) :
    min q (1 - q) * ‖v‖ ^ 2 ≤
      wrong B (K (c • v)) (K (d • v)) + (‖v‖ ^ 2 - ‖K v‖ ^ 2) := by
  have ha := sub_nonneg.mpr (pow_le_pow_left₀ (norm_nonneg (K v)) hk 2)
  have hu : B.read (K v) ≤ ‖v‖ ^ 2 - (‖v‖ ^ 2 - ‖K v‖ ^ 2) := by
    rw [sub_sub_cancel]
    exact B.bounded _
  have hl := invalid_lower q _ _ _ ha (B.nonneg _) hu
  rw [sub_sub_cancel] at hl
  rw [map_smul, map_smul, common_ray B (K v) hc hd]
  exact hl

theorem zero_suffix (K : E →ₗ[ℝ] F) (v : E) (hk : ‖K v‖ ≤ ‖v‖) (B : BinaryEffect F)
    (hq : 0 < q) (hq' : q < 1) (hc : c ^ 2 = 1 - q) (hd : d ^ 2 = q)
    (hzero : wrong B (K (c • v)) (K (d • v)) + (‖v‖ ^ 2 - ‖K v‖ ^ 2) = 0) : v = 0 := by
  by_contra hv
  have hpos := mul_pos (lt_min hq (sub_pos.mpr hq')) (sq_pos_of_pos (norm_pos_iff.mpr hv))
  exact hpos.not_ge ((common_suffix K v hk B hc hd).trans_eq hzero)

end D0HistoryDeadline
