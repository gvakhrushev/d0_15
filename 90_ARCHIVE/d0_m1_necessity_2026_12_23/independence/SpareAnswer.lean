import AddressCheck

/-! Differences of the *actual* correctly reported equality tests.
Both observers can use the same hardware with different reference
words. The truth tables need not be known by the last receiver. -/
namespace D0.Independent.Echo.Mark
open D0.Foundation.VerifiabilityNecessity
noncomputable section

structure Point where
  P : VerificationProtocol
  M : VerificationContract P
  line : P.Line
  catalogue : P.Catalogue
  before : P.State
  after : P.State

namespace Point
variable (p : Point)
def answer (x r : p.P.State) :=
  p.P.compare p.line p.catalogue (p.P.record x) (p.P.record r)
def change (r : p.P.State) := p.answer p.before r != p.answer p.after r

theorem test (r : p.P.State) :
    p.change r = true ↔ p.before ≠ p.after ∧ (r = p.before ∨ r = p.after) := by
  have h (x : p.P.State) : p.answer x r = true ↔ x ≠ r := by
    rw [answer,p.M.correct,decide_eq_true_eq]
  rw [change,bne_iff_ne,ne_eq,Bool.eq_iff_iff,h,h]
  grind

def third := ∃ y, y ≠ p.before ∧ y ≠ p.after

theorem varies : (∃ r t, p.change r ≠ p.change t) ↔ p.before ≠ p.after ∧ p.third := by
  constructor
  · rintro ⟨r,t,ne⟩
    by_cases eq : p.before = p.after
    · simp [change,eq] at ne
    refine ⟨eq,?_⟩
    by_contra none
    have on (x : p.P.State) : p.change x = true :=
      (p.test _).mpr ⟨eq,Classical.byContradiction
        (fun h => none ⟨x,fun a => h (.inl a), fun a => h (.inr a)⟩)⟩
    exact ne ((on _).trans (on _).symm)
  rintro ⟨ne,y,dy,ey⟩
  have mark := (p.test p.before).mpr ⟨ne,.inl rfl⟩
  exact ⟨p.before,y,fun k => ((p.test _).mp (k.symm.trans mark)).2.elim dy ey⟩

/-- Full product of local choices. This tests a difference in two
retained histories, with no independent writing to either history. -/
theorem both (o : Point) :
    (∀ r t, (p.change r ^^ o.change t) = false) ↔
    (p.before = p.after ∧ o.before = o.after) ∨
    (p.before ≠ p.after ∧ o.before ≠ o.after ∧ ¬p.third ∧ ¬o.third) := by
  have eq : ∀ a b : Bool, (a ^^ b) = false ↔ a = b := by decide
  simp only [eq]
  constructor
  · intro h
    have k := h p.before o.before
    have v : p.before ≠ p.after ↔ o.before ≠ o.after := by
      have e := congrArg (· = true) k
      simpa [test] using (Iff.of_eq e)
    by_cases d : p.before = p.after
    · exact .inl ⟨d,Classical.byContradiction (fun ne => v.mpr ne d)⟩
    have u := v.mp d
    refine .inr ⟨d,u,?_,?_⟩
    · intro third
      obtain ⟨r,t,bad⟩ := p.varies.mpr ⟨d,third⟩
      exact bad ((h r o.before).trans (h t o.before).symm)
    intro third
    obtain ⟨r,t,bad⟩ := o.varies.mpr ⟨u,third⟩
    exact bad ((h p.before r).symm.trans (h p.before t))
  rintro (⟨a,b⟩|⟨a,b,c,d⟩) r t
  · simp [change,a,b]
  apply Bool.eq_iff_iff.mpr
  rw [test,test]
  constructor
  · exact fun _ => ⟨b,Classical.byContradiction
      (fun h => d ⟨t,fun u => h (.inl u),fun v => h (.inr v)⟩)⟩
  exact fun _ => ⟨a,Classical.byContradiction
    (fun h => c ⟨r,fun u => h (.inl u),fun v => h (.inr v)⟩)⟩

end Point
end
end D0.Independent.Echo.Mark
