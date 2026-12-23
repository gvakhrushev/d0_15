import TagBit
import TrialFinish

/-! The old mark on one Boolean comparison supplies the hypothesis of
the full assembly. The field conclusion is also available in the
weaker case, even when a full assertion on all levels would fail. -/
namespace D0.Independent.Registers
open Filter Topology D0.GRFinish TailTransfer
noncomputable section

variable {F : Family} {d : Ledger F} (r : Registers d)

structure Hearing (t : F.Tape) where
  S : ℕ → Type
  [finite : ∀ k, Fintype (S k)]
  a : Series S
  old : Table S
  dials : Budget a (r.charge t)
  uses : needed a old

attribute [instance] Hearing.finite

namespace Hearing
variable {r} {t : F.Tape} (b : Hearing r t)

include b in
theorem frequent : Sweep.often (r.charge t) :=
  often _ _ _ b.dials b.uses

include b in
theorem field {x : F.Field} (a : Expansion F t x) (k : a.stable) : F.solves x :=
  a.field_often r k b.frequent

theorem repeatable (c : essential b.a b.old ∨ Nonempty (Sweep.Comparison (r.charge t))) :
    r.repeatable t := by
  apply (Volume.threshold _).mpr
  rcases c with h|h
  · exact TailTransfer.all _ _ _ b.dials h
  exact (Classical.choice h).all b.frequent (r.positive_charge t)

end Hearing

variable {X : Type} [NormedAddCommGroup X] (s : F.Tape → Sample X)

/-- The reverse implication uses only a constructible issued lift.
It does not require a labelling theorem for all possible controls. -/
theorem window_finish (law : analytic (F := F) s)
    (need : ∀ t, F.issued t → (s t).strong ∧ ∃ b : Hearing r t,
      essential b.a b.old ∨ Nonempty (Sweep.Comparison (r.charge t)))
    (device : F.Tape → (ℕ → TagBit) → Prop)
    (lift : ∀ x, F.solves x → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
      (s t).strong ∧ ∃ a : ℕ → TagBit, device t a ∧ Summable fun k => (a k).error)
    (allow : ∀ t, F.liftCandidate t → (s t).strong → ∀ a : ℕ → TagBit,
      device t a → (∃ f, essential (fun k => (a k).port) f ∧ same code f) → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x ∧ (s t).strong) :
    F.Conclusion := by
  apply r.support_finish s law _ _ curved wrong
  · intro t i
    obtain ⟨h,b,w⟩ := need t i
    exact ⟨b.repeatable w,h⟩
  intro x k
  obtain ⟨t,u,h,b,a,n,p⟩ := lift x k
  exact ⟨t,allow t u b a n (TagBit.receive a p),h⟩

end
end D0.Independent.Registers
