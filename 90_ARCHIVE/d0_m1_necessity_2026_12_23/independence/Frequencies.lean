import Blackwell

/-! Each old release can be tested on as late a continuation as
needed. No uniform rate, common order along the retests or individual
recovery of a signed word is used. -/
namespace D0.Independent.Echo
open D0.GRFinish Finset
noncomputable section

namespace Issue
variable {I : Type} {q : I → Reading} (b : Issue q) (d : Contact) (s : Gate)

/-- A fixed finite contact need only have a nonzero mass floor.
The chosen strategies may depend on both the request and the desired
accuracy. The first query is the origin. On e the later event is
forbidden. On B the target rate is calibrated by the signed table. -/
def statistics :=
  ∀ η : ℝ, 0 < η → ∃ p, ∃ f : Frequency,
    f.miss s ≤ η ∧ f.early ≤ η ∧
    Instrument.mass (b.toRun.flags d p) b.w - f.delayed ≤ η

theorem below :
    ∃ δ : ℝ, 0 < δ ∧ ∀ x, δ ≤ b.w x ^ 2 := by
  have ne : (univ : Finset b.X).Nonempty := by
    by_contra a
    have e := b.unit
    rw [not_nonempty_iff_eq_empty.mp a,sum_empty] at e
    exact zero_ne_one e
  obtain ⟨x,_,v⟩ := exists_min_image univ (fun i => b.w i ^ 2) ne
  exact ⟨_,sq_pos_of_ne_zero (b.live x),fun y => v y (mem_univ _)⟩

theorem criterion : b.statistics d s ↔ b.can d s := by
  constructor
  · intro k
    obtain ⟨δ,pos,floor⟩ := b.below
    have live := sq_pos_of_pos s.pos
    obtain ⟨p,f,old,start,report⟩ := k (s.b^2*δ/8) (by positivity)
    refine ⟨p,(b.toRun.together _ _ _ _ b.unit b.live).mpr ?_⟩
    rw [← b.toRun.changes d p]
    intro x mismatch
    have a := single_le_sum (s := univ)
      (f := fun y => if b.toRun.flags d p y then b.w y^2 else 0)
      (fun _ _ => by dsimp only; split <;> positivity) (mem_univ x)
    dsimp only at a
    rw [if_pos mismatch] at a
    have r := f.rough s _ _ _ old start report
    have u := mul_le_mul_of_nonneg_left ((floor x).trans a) live.le
    unfold Instrument.mass at r
    linarith only [r,u,mul_pos live pos]
  · rintro ⟨p,joint⟩ η pos
    have g := (b.toRun.together _ _ _ _ b.unit b.live).mp joint
    have always := (b.toRun.changes d p).mpr g
    refine ⟨p,⟨ℝ,fun _ => 0,fun _ => 0⟩,?_⟩
    simp [Frequency.miss,Frequency.early,Frequency.delayed,Instrument.mass,always,pos.le]

end Issue

namespace Use
variable (F : Family) (d : Contact) (s : Gate) (u : Application F)

theorem as_late (limits : F.Limits) (work : F.Work)
    (left : ∀ t, F.issued t → ∀ n, (u t n).statistics d s)
    (right : ∀ t, F.liftCandidate t → (∀ n, (u t n).can d s) → F.issued t) :
    F.Conclusion := by
  refine compare F d s u limits work ?_ right
  intro t ok n
  exact ((u t n).weaker d s).mpr (((u t n).criterion d s).mp (left t ok n))

theorem limit_iff (limits : F.Limits) (work : F.Work) (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ ∀ n, (u t n).statistics d s := by
  simp only [Issue.criterion]
  exact image F d s u limits work x

end Use
end
end D0.Independent.Echo
