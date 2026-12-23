import TwoSided

/-! Quantitative substitution for the actual work in a Family, before
choosing which tapes have the end comparison. Raw step errors are divided
by the measured gain, including the two traversals and all old copies. -/
namespace D0.Independent.Charge
open D0.GRFinish Filter Topology
noncomputable section

namespace Changes
variable {s : Stage} (d : Changes s)

def count := d.p.step * (Fintype.card d.J *
  (Fintype.card d.p.A * (d.p.H + d.p.κ * d.p.fee.excess)))

def leak := d.p.cell * Fintype.card d.J *
  (d.p.H + d.p.κ * d.p.fee.excess) /
  (d.p.κ * d.p.fee.lo * d.p.U)

theorem relative : d.count ≤ s.gain * d.leak := by
  rcases isEmpty_or_nonempty d.J with h | h
  · haveI : IsEmpty d.J := h
    simp [count,leak]
  · obtain ⟨j⟩ := h
    obtain ⟨a⟩ := d.p.occupied
    have heat := le_trans (abs_nonneg _) (d.bounded (a,j))
    have κ := d.p.count
    have pos := d.p.resolution
    have U := d.p.unit
    have lo := d.p.fee.pos
    have cell := d.p.volume
    have excess := d.p.fee.nonneg
    let G := d.p.κ * (Fintype.card d.p.A * d.p.fee.lo) *
      d.p.U * d.p.step / d.p.cell
    have g : G ≤ s.gain := by
      rw [d.gain]
      exact div_le_div_of_nonneg_right
        (mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right
          (mul_le_mul_of_nonneg_left d.p.effective κ.le) U.le) pos.le) cell.le
    apply le_trans _ (mul_le_mul_of_nonneg_right g
      (show 0 ≤ d.leak by unfold leak; positivity))
    apply le_of_eq
    unfold count leak G
    field_simp

theorem all (old : ℝ) (archive : ‖d.older‖ ≤ s.gain * old) :
    ‖d.response.history‖ ≤ s.gain * (old + d.leak) := by
  rw [mul_add]
  exact d.paid_error.trans (add_le_add archive d.relative)

end Changes

variable {F : Family}

/-- All stages of the same tape including off-shell data. The last
assumption is an explicit envelope for the retained stencil error,
old history and the bound on the two measured endpoint costs. -/
structure Series (F : Family) where
  stage : ∀ t n, Changes (F.stage t n)
  eps : F.Tape → ℕ → ℝ
  historical : F.Tape → ℕ → ℝ
  test : ∀ t n i, |(stage t n).x i - (stage t n).row i| ≤ eps t n
  archive : ∀ t n, ‖(stage t n).older‖ ≤ (F.stage t n).gain * historical t n
  decay : ∀ t, Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) *
    (historical t n + (stage t n).leak + (stage t n).response.size * eps t n))
    atTop (𝓝 0)

def Series.record (u : Series F) : Record F :=
  ⟨fun t n => (u.stage t n).response,u.eps,fun t n => u.historical t n + (u.stage t n).leak,
    u.test,fun t n => (u.stage t n).all _ (u.archive t n),u.decay⟩

theorem Series.substitute (u : Series F) : F.Work := u.record.work

end
end D0.Independent.Charge
