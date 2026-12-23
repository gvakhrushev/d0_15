import JointAnswer
import Strain

/-! The two expansions come from changes of variables, off shell.
The auxiliary test identifies linear weak errors. Only a measured
symmetric insertion can then survive on a stationary tape. -/
namespace D0.Independent
open D0.GRFinish Filter Topology
noncomputable section

variable {F : Family} {t : F.Tape} {x : F.Field}

abbrev ProbePath (F : Family) (t : F.Tape) := ∀ n, (F.stage t n).W

def observed (F : Family) (t : F.Tape) (u : ProbePath F t) (n : ℕ) :=
  (F.stage t n).source (u n)

def limited (F : Family) (t : F.Tape) (u : ProbePath F t) :=
  ∃ C : ℝ, ∀ n, ‖u n‖ ≤ C

theorem on_path (zero : Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0))
    {u : ProbePath F t} (b : limited F t u) :
    Tendsto (observed F t u) atTop (𝓝 0) := by
  obtain ⟨C,h⟩ := b
  apply tendsto_zero_iff_norm_tendsto_zero.mpr
  exact squeeze_zero (fun n => norm_nonneg _) (fun n =>
    ((F.stage t n).source.le_opNorm (u n)).trans
      (mul_le_mul_of_nonneg_left (h n) (norm_nonneg _)))
    (by simpa only [zero_mul] using zero.mul_const C)

/-- Aux ranges over 56 independent probe functions. Test ranges over
16 frame, two scale and 24 common connection functions.
A smooth limiting chart need not
solve any field equation. The split statements are analytic inputs. -/
structure Expansion (F : Family) (t : F.Tape) (x : F.Field) where
  Aux : Type
  Test : Type
  aux : Aux → ProbePath F t
  probe : Test → ProbePath F t
  linear : Aux → ℕ → ℝ
  compensate : Test → Aux
  insert : Test → ℕ → ℝ
  target : Test → ℝ
  first : ∀ a, limited F t (aux a) ∧
    Tendsto (fun n => observed F t (aux a) n - linear a n) atTop (𝓝 0)
  second : ∀ z, limited F t (probe z) ∧
    Tendsto (fun n => observed F t (probe z) n - linear (compensate z) n - insert z n)
      atTop (𝓝 (target z))
  separate : F.solves x ↔ ∀ z, target z = 0

namespace Expansion
variable (a : Expansion F t x)
  (zero : Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0))

include zero in
theorem forced (u : a.Aux) : Tendsto (a.linear u) atTop (𝓝 0) := by
  have k := (on_path zero (a.first u).1).sub (a.first u).2
  simpa only [sub_sub_cancel,sub_zero] using k

include zero in
theorem defect (z : a.Test) : Tendsto (a.insert z) atTop (𝓝 (-a.target z)) := by
  have k := ((on_path zero (a.second z).1).sub (a.forced zero (a.compensate z))).sub
    (a.second z).2
  simpa only [sub_sub_cancel,sub_zero,zero_sub] using k

/-- A different cofinal subsequence is allowed for each test. -/
def returns := ∀ z : a.Test, ∀ ε : ℝ, 0 < ε → ∃ᶠ n in atTop, |a.insert z n| < ε

include zero in
theorem iff_return : F.solves x ↔ a.returns := by
  rw [a.separate]
  constructor
  · intro h z ε pos
    have k := a.defect zero z
    rw [h,neg_zero] at k
    simpa only [Real.dist_eq,sub_zero] using (Metric.tendsto_nhds.mp k ε pos).frequently
  intro h z
  by_contra ne
  have pos := abs_pos.mpr ne
  obtain ⟨n,u,v⟩ := ((h z _ (half_pos pos)).and_eventually
    (Metric.tendsto_nhds.mp (a.defect zero z) _ (half_pos pos))).exists
  rw [Real.dist_eq] at v
  have k := abs_sub_le (0:ℝ) (a.insert z n) (-a.target z)
  rw [zero_sub,zero_sub,neg_neg,abs_neg] at k
  linarith

end Expansion

namespace Registers
variable {d : Ledger F} (r : Registers d) (e : ∀ t n, Layout (r.a t n))

include e in
/-- No transfer of an equation from the limit back into the data. -/
theorem criterion (old : Printer.possible (r.a t)) (a : Expansion F t x) :
    F.solves x ↔ a.returns :=
  a.iff_return (F.recoverSource d.work t (r.required e t old))

variable (data : ∀ t x, F.tends t x → Expansion F t x)
  (keep : ∀ t x (h : F.tends t x), (data t x h).returns)

include data keep in
theorem reduce (u : F.Tape) (w : F.Field) (h : F.tends u w)
    (zero : Tendsto (fun n => ‖(F.stage u n).source‖) atTop (𝓝 0)) : F.solves w :=
  ((data u w h).iff_return zero).mpr (keep u w h)

include data keep in
theorem weak_finish
    (lift : ∀ x, F.solves x →
      ∃ t, F.liftCandidate t ∧ F.tends t x ∧ r.separate t ∧
        F.small t (fun n => (F.stage t n).pull))
    (room : ∀ t, F.liftCandidate t → Printer.grows (r.a t))
    (need : ∀ t, F.issued t → Printer.possible (r.a t))
    (allow : ∀ t, F.liftCandidate t → Printer.standard (e t) → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x) : F.Conclusion :=
  r.joint_finish e (reduce data keep) lift room need allow curved wrong

end Registers
end
end D0.Independent
