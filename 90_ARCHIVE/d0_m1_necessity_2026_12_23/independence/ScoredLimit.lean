import ScoredStage

/-! No admission, work or counting theorem is assumed. Mathematical
consistency and recovery of the regular fields remain explicit.
Every index includes its full copy, node, component and sign. -/
namespace D0.Independent.Echo.Born
open D0.GRFinish Finset Filter Topology
noncomputable section

structure Course (F : Family) where
  step : ∀ t n, Tested F t n
  accuracy : ∀ t, Tendsto (fun n =>
    let p := (step t n).price.response
    (1+‖(F.stage t n).lift‖)*(p.tail+p.discrepancy)) atTop (𝓝 0)
  resolution : ∀ t, Tendsto (fun n =>
    (1+‖(F.stage t n).lift‖)*(step t n).allowance) atTop (𝓝 0)

namespace Course
variable {F : Family} (c : Course F)

def ledger : Ledger F := ⟨fun t n => (c.step t n).price.response,c.accuracy⟩
def passes (t : F.Tape) := ∀ n, (c.step t n).trial.passes
def frozen (t : F.Tape) := ∀ n i,
  (Execution.ask F t n i).possible → ((c.step t n).trial.order i).good

theorem all (t : F.Tape) (h : c.passes t) : F.tests t Reading.possible :=
  fun n i j k => (c.step t n).trial.correct (h n) (i,j,k)

theorem recovery (t : F.Tape) (f : c.frozen t) (fit : F.tests t Reading.possible) :
    c.passes t :=
  fun n => (c.step t n).trial.lift (c.step t n).charged (f n)
    (fun i => fit n i.1 i.2.1 i.2.2)

include c in
theorem stationary (t : F.Tape) (fit : F.tests t Reading.possible) : F.stationary t := by
  have combined := (c.ledger.decays t).add (c.resolution t)
  rw [add_zero] at combined
  apply squeeze_zero (fun _ => by positivity) _ combined
  intro n
  dsimp only
  rw [← mul_add]
  apply mul_le_mul_of_nonneg_left _ (by positivity)
  have h := (c.step t n).bound (fun i => fit n i.1 i.2.1 i.2.2)
  have pos : 0 ≤ (c.step t n).price.response.discrepancy :=
    sum_nonneg fun _ _ => mul_nonneg (mul_nonneg
      (((c.step t n).price.response.strict _).le) (abs_nonneg _)) (norm_nonneg _)
  exact h.trans (add_le_add (le_add_of_nonneg_right pos) le_rfl)

include c in
theorem count (t : F.Tape) (fit : F.tests t Reading.bound) :
    F.small t (fun n => (F.stage t n).pull) :=
  (F.transfer c.ledger.work t).mp (c.stationary t ((F.capacity t).mpr fit))

variable
  (forward : ∀ t x, F.tends t x →
    Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
  (backward : ∀ x, F.solves x →
    ∃ t, F.liftCandidate t ∧ F.tends t x ∧ c.frozen t ∧ F.tests t Reading.bound)

include forward backward in
theorem image (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ c.passes t := by
  constructor
  · intro sol
    obtain ⟨t,_,here,f,fit⟩ := backward x sol
    exact ⟨t,here,c.recovery t f ((F.capacity t).mpr fit)⟩
  rintro ⟨t,here,pass⟩
  exact forward t x here (F.recoverSource c.ledger.work t (c.stationary t (c.all t pass)))

include forward backward in
theorem physical (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x)
    (take : ∀ t, F.issued t → c.passes t)
    (issue : ∀ t, F.liftCandidate t → c.frozen t → c.passes t → F.issued t) :
    F.Conclusion := by
  -- Restrict only the candidate predicate used in the recovery proof.
  -- The issued tapes, covectors and solution predicate are unchanged.
  let actual := { F with liftCandidate := fun t => F.liftCandidate t ∧ c.frozen t }
  have back (x) (sol : F.solves x) :
      ∃ t, actual.liftCandidate t ∧ actual.tends t x ∧ actual.tests t Reading.bound := by
    obtain ⟨t,h,here,f,fit⟩ := backward x sol
    exact ⟨t,⟨h,f⟩,here,fit⟩
  have m := c.ledger.work
  have work : actual.Work := ⟨m.positive,m.right,m.residual⟩
  apply actual.sameFamily ⟨curved,wrong,c.count,forward,back⟩ _ work
  exact ⟨fun t h => c.all t (take t h),
     fun t h fit => issue t h.1 h.2 (c.recovery t h.2 fit)⟩

end Course
end
end D0.Independent.Echo.Born
