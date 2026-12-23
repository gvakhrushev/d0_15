import Carry

/-!
Is there even one way of extending the polarities on this clock to a
memory-bearing observer with a repeatable end test? A common component is
enough. There is no restriction whatsoever on what the other outputs say.
-/
namespace D0.Independent.Recheck
open D0.GRFinish
noncomputable section

variable {x : ℕ → ℝ} {a : ∀ n, Pool (x n)} {p : ∀ n, Order (a n).q}

def repeatable (p : ∀ n, Order (a n).q) :=
  ∃ (M : Type) (η : ℝ) (d : Run p η M), d.audible

theorem any_output (ok : repeatable p) :
    Summable (fun n => (a n).floorLoss) := by
  obtain ⟨_,_,d,h⟩ := ok
  exact d.necessary h

/-- For the converse keep the cumulative sign, whatever else is
permitted. For testability the common component may be the entire
record. For a physically supplied record use Run.enough directly. -/
def onlyB (p : ∀ n, Order (a n).q) : Run p 1 Bool where
  unit := le_rfl
  pos := zero_lt_one
  issue n := {
    give w i s m := ⟨1, zero_le_one, le_rfl, w, w != (p n).send i s m⟩
    same := by
      intro w i s e
      simp [e]
  }

def checkB (p : ∀ n, Order (a n).q) : (onlyB p).Display where
  start := false
  read _ := Order.spin
  sign := by intro _ w; cases w <;> norm_num [Order.spin]
  keep := by
    intro n w i s m
    simp only [Output.read,onlyB]
    cases w <;> cases (p n).send i s m <;> norm_num [Order.spin]

theorem from_polarity (h : Relay.survives a p) : repeatable p :=
  ⟨Bool,1,onlyB p,(onlyB p).enough (checkB p) h⟩

theorem same_cost (a : ∀ n, Pool (x n)) :
    (∃ p : ∀ n, Order (a n).q, repeatable p) ↔ Relay.possible a := by
  constructor
  · rintro ⟨_,h⟩
    exact (Relay.criterion a).mpr (any_output h)
  · rintro ⟨p,h⟩
    exact ⟨p,from_polarity h⟩

variable {F : Family} {d : Record F} (u : Relay.Experiment d)

def extendsOn (t : F.Tape) :=
  ∃ p : ∀ n, Order (((u.survey t).a n).q), repeatable p

/-- No Admission or Limits.count input. The test is run on the
same family, including the lift of every regular solution. -/
theorem equation (t : F.Tape) :
    extendsOn u t ↔ ∀ z, (u.track t).value z = 0 :=
  (same_cost _).trans (u.iff_zero t)

theorem recover (t : F.Tape) (h : extendsOn u t) : F.stationary t :=
  u.use t ((same_cost _).mp h)

theorem work (history : ∀ t, F.issued t → extendsOn u t)
    (allow : ∀ t, F.liftCandidate t → extendsOn u t → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x)
    (reduce : ∀ t x, F.tends t x →
      Filter.Tendsto (fun n => ‖(F.stage t n).source‖) Filter.atTop (nhds 0) → F.solves x)
    (lift : ∀ x, F.solves x →
      ∃ t, F.liftCandidate t ∧ F.tends t x ∧ ∀ w, (u.track t).value w = 0) :
    F.Conclusion :=
  u.physical (fun t h => (same_cost _).mp (history t h))
    (fun t k h => allow t k ((same_cost _).mpr h)) curved wrong reduce lift

end
end D0.Independent.Recheck
