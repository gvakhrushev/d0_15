import RankBound

/-! Full price on all histories. Charging undetected ranks after
the physical lift suffices even when some entire trials have zero
contrast. A zero-loss recovery is inherited on the actual lifts. -/
namespace D0.Independent.Echo.Single
open D0.GRFinish Filter Topology
noncomputable section
variable {F : Family}

structure Series (d : Ledger F) where
  test : ∀ t n, StageCheck (d.p t n)
  ε : F.Tape → ℕ → ℝ
  nonnegative : ∀ t n, 0 ≤ ε t n
  interface : ∀ t, F.tests t Reading.possible → ∀ n i, ((test t n).row i).q.possible

namespace Series
variable {d : Ledger F} (r : Series d) (t : F.Tape)

/-- The calibration is the answer to the old question with four
equal commands on each history. -/
def honest := ∀ n, (r.test t n).branch.blank
def passes := ∀ n, (r.test t n).selected (r.ε t n)

def enough := ∃ k : ℕ → ℝ, (∀ n, 0 ≤ k n) ∧
  Tendsto (fun n => (1 + ‖(F.stage t n).lift‖) *
    ((r.test t n).slack (k n) + k n * r.ε t n)) atTop (𝓝 0)

theorem force (equipped : r.honest t) (ok : r.passes t) (h : r.enough t) :
    F.stationary t := by
  obtain ⟨k,pos,small⟩ := h
  have limit := (d.decays t).add small
  rw [add_zero] at limit
  apply squeeze_zero (fun n => by positivity) _ limit
  intro n
  dsimp only
  rw [← mul_add]
  apply mul_le_mul_of_nonneg_left _ (by positivity)
  have w := (r.test t n).response _ _ (pos n) (equipped n) (ok n)
  have nonneg : 0 ≤ (d.p t n).discrepancy := Finset.sum_nonneg fun i _ =>
    mul_nonneg (mul_nonneg ((d.p t n).strict i).le (abs_nonneg _)) (norm_nonneg _)
  exact w.trans (by linarith only [nonneg])

theorem build (equipped : r.honest t) (fit : F.tests t Reading.bound) : r.passes t :=
  fun n => (r.test t n).restored (r.interface t ((F.capacity t).mpr fit) n) (equipped n)
    _ (r.nonnegative t n)

variable
  (forward : ∀ t x, F.tends t x →
    Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
  (backward : ∀ x, F.solves x →
    ∃ t, F.liftCandidate t ∧ F.tends t x ∧ F.tests t Reading.bound)

include forward backward in
theorem image (lift : ∀ t, F.liftCandidate t → r.honest t ∧ r.enough t)
    (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ r.honest t ∧ r.passes t ∧ r.enough t := by
  constructor
  · intro sol
    obtain ⟨a,candidate,here,fit⟩ := backward x sol
    obtain ⟨cal,read⟩ := lift a candidate
    exact ⟨a,here,cal,r.build a cal fit,read⟩
  rintro ⟨a,here,cal,ok,read⟩
  exact forward a x here (F.recoverSource d.work a (r.force a cal ok read))

include forward backward in
theorem conclusion
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x)
    (supply : ∀ t, F.issued t → r.honest t ∧ r.passes t ∧ r.enough t)
    (ready : ∀ t, F.liftCandidate t → r.honest t)
    (issue : ∀ t, F.liftCandidate t → r.passes t → F.issued t) :
    F.Conclusion := by
  have stat (a) (ha : F.issued a) := by
    obtain ⟨cal,ok,budget⟩ := supply a ha
    exact r.force a cal ok budget
  have buildAll (x) (hx : F.solves x) : ∃ t, F.issued t ∧ F.tends t x := by
    obtain ⟨a,ht,here,fit⟩ := backward x hx
    exact ⟨a,issue _ ht (r.build a (ready a ht) fit),here⟩
  refine ⟨d.work.positive,stat,?_,?_,fun x => ⟨?_,?_⟩⟩
  · obtain ⟨a,x,here,bad⟩ := wrong
    exact ⟨a,x,here,bad,fun yes => bad (forward a x here (F.recoverSource d.work a yes))⟩
  · obtain ⟨x,bent,sol⟩ := curved
    obtain ⟨a,given,here⟩ := buildAll x sol
    exact ⟨a,x,given,here,bent,sol⟩
  · intro sol
    obtain ⟨a,given,here⟩ := buildAll x sol
    exact ⟨a,given,here,stat a given⟩
  · rintro ⟨a,_,here,small⟩
    exact forward a x here (F.recoverSource d.work a small)

include forward backward in
/-- On a mere image theorem the reverse direction does not need the
issuance of any history, nor any contrast condition on the lifts.
It suffices that the equipment used on answering tapes is adequate. -/
theorem simple (lift : ∀ t, F.liftCandidate t → r.honest t)
    (tested : ∀ t, r.honest t → r.passes t → r.enough t) (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ r.honest t ∧ r.passes t := by
  constructor
  · intro sol
    obtain ⟨a,candidate,here,fit⟩ := backward x sol
    exact ⟨a,here,lift a candidate,r.build a (lift a candidate) fit⟩
  rintro ⟨a,here,cal,ok⟩
  exact forward a x here (F.recoverSource d.work a (r.force a cal ok (tested a cal ok)))

end Series
end
end D0.Independent.Echo.Single
