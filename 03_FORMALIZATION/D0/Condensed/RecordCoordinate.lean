import D0.Condensed.RecordCode
import D0.Condensed.GoldenTorusSurjectivity
import Mathlib.Analysis.Normed.Group.FunctionSeries
import Mathlib.Topology.Order.Compact

/-!
# The real coordinate of a history

The sequence and the finite shift identity come from GoldenSFT. The unit
interval expansion also supplies the tail in every closed cylinder, including
both endpoint histories. No measure or generic-point qualification is used.
-/

namespace D0.Condensed.Records

open scoped goldenRatio
open Filter Topology D0.CondensedAnchor Function

noncomputable section

abbrev r : ℝ := φ⁻¹

theorem r_pos : 0 < r := TwoSidedGoldenSFT.phi_inv_pos
theorem r_lt : r < 1 := TwoSidedGoldenSFT.phi_inv_lt_one
theorem r_law : r + r ^ 2 = 1 := inv_gold_closure
theorem r_phi : r = φ - 1 := TwoSidedGoldenSFT.phi_inv_eq_sub_one

theorem r_liquid : PLiquidSeq.goldenInvReal = r := by
  rw [r_phi]
  unfold PLiquidSeq.goldenInvReal Real.goldenRatio
  ring

def signal (w : GoldenSFT) : ℝ := ∑' j, w.toPLiquid1.seq j

def z (s : History) : ℝ := r * signal (code s)

theorem seq_norm (w : GoldenSFT) (n : ℕ) : ‖w.toPLiquid1.seq n‖ ≤ r ^ n := by
  change ‖w.bitReal n * PLiquidSeq.goldenInvReal ^ n‖ ≤ _
  rw [r_liquid, Real.norm_eq_abs, abs_mul, abs_of_nonneg (w.bitReal_nonneg n),
    abs_of_nonneg (pow_nonneg r_pos.le n)]
  exact mul_le_of_le_one_left (pow_nonneg r_pos.le n) (w.bitReal_le_one n)

theorem seq_summable (w : GoldenSFT) : Summable w.toPLiquid1.seq :=
  Summable.of_norm_bounded (summable_geometric_of_lt_one r_pos.le r_lt) (seq_norm w)

theorem partial_tendsto (w : GoldenSFT) :
    Tendsto w.codePartial atTop (𝓝 (signal w)) :=
  (seq_summable w).hasSum.tendsto_sum_nat

/-- Pass the owned finite-step equality to the convergent series. -/
theorem signal_shift (w : GoldenSFT) : signal w = w.bitReal 0 + r * signal w.shift := by
  have hh := (partial_tendsto w).comp (tendsto_add_atTop_nat 1)
  have ht : Tendsto (fun n => w.bitReal 0 + r * w.shift.codePartial n) atTop
      (𝓝 (w.bitReal 0 + r * signal w.shift)) :=
    tendsto_const_nhds.add (tendsto_const_nhds.mul (partial_tendsto w.shift))
  have hfun : (w.codePartial ∘ (fun n => n + 1)) =
      (fun n => w.bitReal 0 + r * w.shift.codePartial n) := by
    funext n
    rw [comp_apply, GoldenSFT.codePartial_shift, r_liquid]
  rw [hfun] at hh
  exact tendsto_nhds_unique hh ht

theorem continuous_z : Continuous z := by
  apply continuous_const.mul
  apply continuous_tsum (f := fun j s => (code s).toPLiquid1.seq j)
    _ (summable_geometric_of_lt_one r_pos.le r_lt) (fun n s => seq_norm _ _)
  intro j
  exact ((tape_local j).comp (fun a => (if a then (1 : ℝ) else 0) *
    PLiquidSeq.goldenInvReal ^ j)).continuous

theorem shift_A (s : History) : (code (put true s)).shift = code s := by
  apply Subtype.ext
  change drop (tape (put true s)) = tape s
  rw [tape_A, drop_put]

theorem shift_B (s : History) : (code (put false s)).shift = code (put true s) := by
  apply Subtype.ext
  change drop (tape (put false s)) = tape (put true s)
  rw [tape_B, tape_A, drop_put]

@[simp] theorem z_A (s : History) : z (put true s) = r * z s := by
  rw [z, signal_shift, shift_A, show (code (put true s)).bitReal 0 = 0 by rfl, zero_add]
  rfl

@[simp] theorem z_B (s : History) : z (put false s) = r + r ^ 2 * z s := by
  rw [z, signal_shift, shift_B, show (code (put false s)).bitReal 0 = 1 by rfl, mul_add,
    mul_one, ← z, z_A]
  ring

theorem z_nonneg (s : History) : 0 ≤ z s := by
  apply mul_nonneg r_pos.le
  apply tsum_nonneg
  intro n
  exact mul_nonneg ((code s).bitReal_nonneg n)
    (pow_nonneg PLiquidSeq.goldenInvReal_pos.le n)

theorem z_le_one (s : History) : z s ≤ 1 := by
  obtain ⟨t, _, ht⟩ := isCompact_univ.exists_isMaxOn Set.univ_nonempty continuous_z.continuousOn
  apply le_trans (ht (Set.mem_univ s))
  have he : z (drop t) ≤ z t := ht (Set.mem_univ _)
  have h := congrArg z (put_drop t)
  cases ha : t 0
  · rw [ha, z_B] at h
    have hp := mul_le_mul_of_nonneg_left he (sq_nonneg r)
    apply le_of_mul_le_mul_left _ r_pos
    nlinarith only [h, hp, congrArg (fun v => v * z t) r_law]
  · rw [ha, z_A] at h
    have hp := mul_le_mul_of_nonneg_left he r_pos.le
    nlinarith [r_lt, z_nonneg t]

theorem signal_eq_tsum (w : GoldenSFT) :
    signal w = ∑' n, (if w.val n then (1 : ℝ) else 0) * r ^ n := by
  apply tsum_congr
  intro n
  simp only [GoldenSFT.toPLiquid1, GoldenSFT.bitReal, r_liquid]

/-- The leading zero of the owner's expansion is removed by one coded shift. -/
theorem exists_z {p : ℝ} (hp : 0 ≤ p) (hu : p ≤ 1) : ∃ s, z s = p := by
  obtain ⟨u, h0, hg, he⟩ := exists_pos_word_unit hp hu
  let w : GoldenSFT := ⟨u, hg⟩
  have hs : signal w = p := (signal_eq_tsum w).trans he
  have hb : w.bitReal 0 = 0 := by simp [GoldenSFT.bitReal, w, h0]
  rw [signal_shift, hb, zero_add] at hs
  exact ⟨parse w.shift, by rw [z, code_parse]; exact hs⟩

theorem range_z : Set.range z = Set.Icc (0 : ℝ) 1 := by
  ext p
  exact ⟨by rintro ⟨s, rfl⟩; exact ⟨z_nonneg s, z_le_one s⟩, fun h => exists_z h.1 h.2⟩

def allA : History := fun _ => true
def allB : History := fun _ => false

@[simp] theorem z_allA : z allA = 0 := by
  have he : z allA = r * z allA := (congrArg z (put_drop allA)).symm.trans (z_A allA)
  nlinarith [z_nonneg allA, r_lt]

@[simp] theorem z_allB : z allB = 1 := by
  have he : z allB = r + r ^ 2 * z allB :=
    (congrArg z (put_drop allB)).symm.trans (z_B allB)
  apply mul_left_cancel₀ r_pos.ne'
  nlinarith only [he, congrArg (fun v => v * z allB) r_law]

/-- The two histories have one reading, two immediate answers and two distinct
successor readings. Even the empty test can refute a coordinate-only rule. -/
theorem same_z_control :
    z (put true allB) = r ∧ z (put false allA) = r ∧
    put true allB 0 ≠ put false allA 0 ∧
    z (drop (put true allB)) = 1 ∧ z (drop (put false allA)) = 0 := by
  simp

end
end D0.Condensed.Records
