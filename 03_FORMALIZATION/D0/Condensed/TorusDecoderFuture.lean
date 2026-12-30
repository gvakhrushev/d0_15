import D0.Condensed.TorusDecoderBlock

/-!
# The positive coordinate with a prescribed prefix

We transport the *closed* range theorem for a cut. The extra coded position
in the exponent is present exactly when the final 1 forces a following 0.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

open D0.CondensedAnchor

noncomputable section

variable {h : ℕ}

theorem r_mul_phi : r * φ = 1 := inv_mul_cancel₀ Real.goldenRatio_pos.ne'

theorem p_bounds (w : Word) : 0 ≤ posCoord w ∧ posCoord w ≤ φ := by
  constructor
  · exact (mul_nonneg_iff_of_pos_left r_pos).mp (by rw [← p_raw]; exact z_nonneg _)
  · apply (mul_le_mul_iff_right₀ r_pos).mp
    rw [r_mul_phi, ← p_raw]
    exact z_le_one _

theorem p_le_one (w : Word) (e : w.val 0 = false) : posCoord w ≤ 1 := by
  rw [posCoord_eq_add_shift, bit, if_neg (by simp [e]), zero_add, ← r_mul_phi]
  exact mul_le_mul_of_nonneg_left (p_bounds _).2 r_pos.le

theorem p_ge_one (w : Word) (e : w.val 0 = true) : 1 ≤ posCoord w := by
  rw [posCoord_eq_add_shift, bit, if_pos e]
  exact le_add_of_nonneg_right (mul_nonneg r_pos.le (p_bounds _).1)

theorem lo_partial (h : ℕ) (s : History) :
    lo (cut h s) = r * (code s).codePartial h := by
  unfold lo
  induction h using Nat.strong_induction_on generalizing s with
  | h h ih =>
    cases h with
    | zero => simp [prepend, GoldenSFT.codePartial]
    | succ n =>
      obtain ⟨a,t,rfl⟩ := split_history s
      rw [cut_put, prepend, GoldenSFT.codePartial_shift, r_liquid]
      cases a with
      | true =>
        rw [z_A, ih _ (smaller n true), shift_A,
          show (code (put true t)).bitReal 0 = 0 by rfl, zero_add]
        rfl
      | false =>
        rw [z_B, ih _ (smaller n false), shift_B,
          show (code (put false t)).bitReal 0 = 1 by rfl]
        cases n with
        | zero => simp [cost, GoldenSFT.codePartial]
        | succ k =>
          rw [GoldenSFT.codePartial_shift, r_liquid, shift_A,
            show (code (put true t)).bitReal 0 = 0 by rfl,
            show k+1+1 - cost false = k by simp [cost]]
          ring

def firstBit (v : V h) := (extend v).val 0
def lastBit (v : V h) := (extend v).val (h-1)
def leftP (v : V h) := (extend v).codePartial h
def rightP (v : V h) := leftP v + r ^ (h-1 + if lastBit v then 1 else 0)

theorem leftP_sum (v : V h) :
    leftP v = ∑ i : Fin h, (if v.val i then (1 : ℝ) else 0) * r ^ i.val := by
  rw [leftP, GoldenSFT.codePartial, ← Fin.sum_univ_eq_sum_range]
  simp [GoldenSFT.toPLiquid1, GoldenSFT.bitReal, extend, r_liquid]

theorem first_block (hh : 0 < h) (w : Word) : firstBit (block h w) = w.val 0 := by
  simp [firstBit, extend, hh, block, takeBits, future]

theorem cut_bounds (hh : 0 < h) (v : V h) :
    lo (unpack v) = r * leftP v ∧ hi (unpack v) = r * rightP v := by
  have hl : lo (unpack v) = r * leftP v := by
    rw [unpack, lo_partial, code_parse]; rfl
  refine ⟨hl, ?_⟩
  cases h with
  | zero => omega
  | succ n =>
    rw [hi_eq, hl, unpack, cost_last, tape_parse, rightP, mul_add, ← pow_succ']
    simp [lastBit, Nat.add_right_comm]

theorem p_range (hh : 0 < h) (v : V h) (p : ℝ) :
    (∃ s : History, takeBits h (code s) = v ∧ z s = r * p) ↔
      p ∈ Set.Icc (leftP v) (rightP v) := by
  have e (s : History) : takeBits h (code s) = v ↔ cut h s = unpack v := by
    rw [← unpack_inj.eq_iff, unpack_take, parse_code]
  simp only [e]
  rw [unpack, cut_range, ← unpack, Set.mem_Icc, (cut_bounds hh v).1, (cut_bounds hh v).2,
    mul_le_mul_iff_right₀ r_pos, mul_le_mul_iff_right₀ r_pos, Set.mem_Icc]

theorem p_mem (hh : 0 < h) (w : Word) :
    posCoord w ∈ Set.Icc (leftP (block h w)) (rightP (block h w)) :=
  (p_range hh _ _).mp ⟨raw w, by rw [raw, code_parse]; rfl, p_raw _⟩

end

end D0.Condensed.TorusDecoder
