import D0PhiPrice

/-!
The obstruction survives every enlargement of information which leaves a
previously executable comparison feasible. Even changing the pricing rule
cannot repair the field conclusion while preserving a bad candidate, its
permitted answers, convergence and the field equations. This says nothing
against an actual change of test, preparation, eligibility or deadline.
-/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
open D0.Foundation.VerificationCore D0.M1Test

def decodes {X A Y : Type} (s : X → A → Y) (q : X → Bool) :=
  ∃ a : A, ∃ d : Y → Bool, ∀ x, d (s x a) = q x

/-- Each earlier plan can be refined by ONE plan, fixed for all
its inputs. Nothing about a common table of pairs is presumed. -/
theorem still_decodes {X A B Y Z : Type} {s : X → A → Y} {u : X → B → Z}
    (more : ∀ a, ∃ b, ∀ x y, u x b = u y b → s x a = s y a)
    (q : X → Bool) (ok : decodes s q) : decodes u q := by
  obtain ⟨a,h⟩ := (one_strategy_iff s q).mp ok
  obtain ⟨b,r⟩ := more a
  exact (one_strategy_iff u q).mpr ⟨b,fun x y e => h x y (r x y e)⟩

variable {F G : Family}

theorem compulsory_refusal (g : F.Conclusion)
    (allowed : ∀ t, F.liftCandidate t → F.available t → F.issued t)
    (t : F.Tape) (x : F.Field) (candidate : F.liftCandidate t)
    (tx : F.tends t x) (wrong : ¬F.solves x) : ¬F.available t := by
  intro ok
  have issued := allowed t candidate ok
  exact wrong ((g.2.2.2.2 x).mpr ⟨t,issued,tx,g.2.1 t issued⟩)

/-- This is a finite failure at an actual signed address, not a bound
on a limiting value inferred from a norm estimate. -/
theorem one_failed_address (g : F.Conclusion) (a : F.Admission)
    (t : F.Tape) (x : F.Field) (candidate : F.liftCandidate t)
    (tx : F.tends t x) (wrong : ¬F.solves x) :
    ∃ k, ∃ i : Index F t k,
       ((ask F t k i).last.card : ℝ) <
         |((ask F t k i).left.card : ℝ) - (ask F t k i).right.card| := by
  have fail := compulsory_refusal g a.allowed t x candidate tx wrong
  by_contra! bound
  exact fail fun k c i sign => (gap _).mpr (bound k (c,i,sign))

/-- Only the transport of this tape and its failed field equation
is required. A full map of all microscopic implementations is unnecessary. -/
theorem extension_obstruction
    {t : F.Tape} {x : F.Field} (oldOK : F.least t)
    (tx : F.tends t x) (bad : ¬F.solves x)
    {u : G.Tape} {y : G.Field}
    (candidate : F.liftCandidate t → G.liftCandidate u)
    (access : F.available t → G.available u)
    (limit : F.tends t x → G.tends u y)
    (equations : G.solves y → F.solves x)
    (take : G.Admission) :
    ¬G.Conclusion ∧ ¬(G.Work ∧ G.Limits) := by
  have no : ¬G.Conclusion := fun g =>
    compulsory_refusal g take.allowed u y (candidate oldOK.1) (limit tx)
      (mt equations bad) (access oldOK.2)
  exact ⟨no,fun h => no (G.sameFamily h.2 take h.1)⟩

theorem old_failure :
    openClock.least (false,true) ∧ openClock.tends (false,true) (false,true) ∧
      ¬openClock.solves (false,true) := by
  have oldIssued : openClock.issued (false,true) := by
    change deliver wide (false,true) = true
    decide
  refine ⟨⟨trivial,actual_open.required _ oldIssued⟩,rfl,?_⟩
  exact fun h => Bool.false_ne_true ((solves_iff wide _).mp h)

theorem no_information_rescue (u : G.Tape) (y : G.Field)
    (keep : G.liftCandidate u)
    (answers : openClock.available (false,true) → G.available u)
    (limit : G.tends u y)
    (same : G.solves y → openClock.solves (false,true))
    (take : G.Admission) :
    ¬G.Conclusion ∧ ¬(G.Work ∧ G.Limits) :=
  extension_obstruction (F := openClock) (t := (false,true)) (x := (false,true))
    (G := G) (u := u) (y := y) old_failure.1 old_failure.2.1 old_failure.2.2
    (fun _ => keep) answers (fun _ => limit) same take

/-- Apply the obstruction to any regular branch whose limits and
membership in the candidate set have actually been established.
Only the single-increment observations are tested here. -/
theorem band_obstruction {V : ℝ} (v : 0 < V) (a : Sequence F (fun _ => 0) V)
    (t : F.Tape) (x : F.Field) (candidate : F.liftCandidate t)
    (tx : F.tends t x) (wrong : ¬F.solves x)
    (read : ∀ k i, unitBill a t k i ≤ V) (admission : F.Admission) :
    ¬F.Conclusion ∧ ¬(F.Work ∧ F.Limits) ∧ ¬F.Limits := by
  have no := extension_obstruction (F := F) (t := t) (x := x) (G := F) (u := t) (y := x)
    ⟨candidate,old_samples v t read⟩ tx wrong id id id id admission
  exact ⟨no.1,no.2,fun l => no.2 ⟨work a,l⟩⟩

end D0.PhiTest
