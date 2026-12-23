import OneMore
import MeanFinish

/-! Consume the measured one-record excess in the original proof. -/
namespace D0.Independent
open D0.GRFinish
noncomputable section

namespace Signal
variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)} (e : ∀ n, Layout (z n)) (g : Meter)
  (m : ℕ → ℕ)

def carries :=
  ∃ p : ∀ n, (z n).Plan, Guess.continued m (fun i => (e i).available (p i)) g

theorem cut (pos : ∀ k, 0 < m k) : carries e g m ↔ retained e g := by
  refine Iff.trans ?_ (borrow e g m pos)
  exact exists_congr fun p => Guess.replacement pos (a := fun i => (e i).available (p i))
    (fun i => ⟨((e i).limits _).1,((e i).limits _).2.1⟩) g

end Signal

namespace Registers
variable {F : Family} {d : Ledger F} (r : Registers d)
  (e : ∀ t n, Layout (r.a t n)) {X : Type} [NormedAddCommGroup X] [CompleteSpace X]
  (s : F.Tape → Sample X) (g : F.Tape → Meter) (u : ∀ t, Mesh (s t) (g t))
  (m : F.Tape → ℕ → ℕ) (pos : ∀ t k, 0 < m t k)

def occupied (t : F.Tape) := Signal.carries (e t) (g t) (m t) ∧ Summable (u t).gap

omit [CompleteSpace X] in
include pos in
theorem cut (t : F.Tape) : r.occupied e s g u m t ↔ r.calibrated e s g u t :=
  and_congr_left' (Signal.cut _ _ _ (pos t))

variable (law : analytic (F := F) s)
  (lift : ∀ x, F.solves x → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
    (g t).scale ∧ (g t).finite ∧ Summable (fun n => (r.a t n).load) ∧ Summable (u t).gap)

include pos law lift in
theorem occupied_image (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ r.occupied e s g u m t := by
  simp_rw [r.cut e s g u m pos]
  exact r.calibrated_image e s g u law lift x

include pos law lift in
theorem occupied_finish
    (need : ∀ t, F.issued t → r.occupied e s g u m t)
    (allow : ∀ t, F.liftCandidate t → r.occupied e s g u m t → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x ∧ (s t).strong) :
    F.Conclusion :=
  r.calibrated_finish e s g u law lift
    (fun t h => (r.cut e s g u m pos t).mp (need t h))
    (fun t l h => allow t l ((r.cut e s g u m pos t).mpr h)) curved wrong

end Registers
end
end D0.Independent
