import Fourteen
import D0.Foundation.VerificationCore

/-!
The existing verification kernel supplies separation by *one* archived
position. It does not supply the physical archive, its joint support,
the protocol enabling that question, or the paid transcript.
-/
noncomputable section
namespace D0.ArchiveTest
open D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore
open D0.Foundation.EndogenousActionQuantum
open D0.JointTest
open D0.Fourteen

variable {F : FutureExecution} {E : TheoryVerification F.futureEmpiricalTheory}
    {I : Type} {S : Set (I → F.Outcome)}
    (W : SigmaWitness E)
    (history : ↥S → List (F.State × E.protocol.Line))
    (position : I → ℕ)

/-- A legal reference can itself come from the ensemble of retained
trials. Only one position is chosen after commitment. -/
def probe (x : ↥S) (p : I × ↥S) : Prop :=
  W.query (W.archive (history x)) (position p.1) =
    W.query (W.archive (history p.2)) (position p.1)

/-- An operational premise on the existing histories. It suffices that
a specified observation of each stored state after a fixed finite
experiment reads the corresponding vertex. No encoding injectivity is
assumed as a separate premise. -/
def Reads (exp : I → List F.Action) (obs : I → F.Test) : Prop :=
  ∀ (x : ↥S) (i : I), ∃ (s : F.State) (l : E.protocol.Line),
    (history x)[position i]? = some (s,l) ∧ F.profile s (exp i) (obs i) = x.val i

theorem separates {exp : I → List F.Action} {obs : I → F.Test}
    (reads : Reads history position exp obs) :
    Separates (probe W history position) := by
  intro x y h
  apply Subtype.ext
  funext i
  obtain ⟨s, l, hs, see⟩ := reads x i
  obtain ⟨t, r, ht, look⟩ := reads y i
  have equal : probe W history position y (i,x) := (h (i,x)).mp rfl
  change W.query (W.archive (history y)) (position i) =
    W.query (W.archive (history x)) (position i) at equal
  rw [W.query_archive, W.query_archive, ht, hs] at equal
  have same : W.archiveCode (t,r) = W.archiveCode (s,l) := Option.some.inj equal
  have profiles := ((W.archiveCode_eq_iff t s r l).mp same).1
  rw [← see, ← look, profiles]

/-- Price minimum for the original task. Only a fixed-position observer
and the paid single-channel replacement experiment are used. -/
def original [Fintype ↥S] {exp : I → List F.Action} {obs : I → F.Test}
    (reads : Reads history position exp obs)
    {D : ProspectiveDynamics} {s : D.State} {goal : D.State → Prop}
    (repeatable : Retest D s goal (probe W history position) 3)
    (population : allOrders ≤ Fintype.card ↥S + 73*maxCell)
    (chosen : List D.Action) (live : D.executable s chosen)
    (ends : goal (D.run s chosen)) (measured : D.totalPrice s chosen ≤ 178) :
    ProspectiveExecution D :=
  forced (m := 178) (separates W history position reads)
    repeatable (demand population) chosen live ends (by simpa using measured)

/-- The only changes needed to get the transfer bound are real receipts
and the indicated retesting right on each actual branch. -/
theorem archive_carry [Fintype ↥S] {exp : I → List F.Action} {obs : I → F.Test}
    (reads : Reads history position exp obs)
    (population : allOrders ≤ Fintype.card ↥S + 73*maxCell)
    (l m h : Ticket (I × ↥S))
    (la : l.covers (probe W history position))
    (ma : m.covers (probe W history position))
    (ha : h.covers (probe W history position))
    (lc mc hc lo mo ho : ℤ)
    (lp : (l.work : ℤ) ≤ lc + lo + 3)
    (mp : (m.work : ℤ) ≤ mc + mo + 3)
    (hp : (h.work : ℤ) ≤ hc + ho + 3)
    (start l2 m2 m7 h7 h8 : ℤ)
    (bound : lo + mo + ho + (h8-start) + (l2-m2) + (m7-h7) ≤ 530) :
    2 ≤ lc - (l2-start) ∨ 2 ≤ mc - (m7-m2) ∨ 2 ≤ hc - (h8-h7) :=
  pooled_complements (separates W history position reads) population
    l m h la ma ha lc mc hc lo mo ho lp mp hp start l2 m2 m7 h7 h8 bound

#print axioms separates
#print axioms original
#print axioms archive_carry

end D0.ArchiveTest
