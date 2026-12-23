import SameSwitch
import OldOrder

/-! At least one separated pair at each required rank, version and
message. Arbitrary other addresses and idle histories are allowed. -/
namespace D0.Independent.Echo.Oriented
open D0.GRFinish D0GRExecution Frame Finset
noncomputable section
variable {I : Type} {q : I → Reading}

structure Start (q : I → Reading) extends Issue q where
  ac : X → Pair
  reachAC : ∀ j i, ∀ hi : i ∉ (q j).last, ∀ s m, ∃ x h,
    (ac x).1 ≠ (ac x).2 ∧ hit x = ⟨j,i,s,m,h,true,true,fun _ => hi⟩

namespace Start
variable (r : Start q) (g : Gate) (p : ∀ j, Order (q j)) (s : Device) (o : Other)

def movedLetter (x : r.X) := old (first (r.hit x)) (last (r.hit x) p) (r.ac x)

theorem unchanged :
    (∀ x, r.movedLetter p x ≠ true) ↔ ∀ j, (p j).good := by
  simp only [movedLetter,old,ne_eq,Bool.and_eq_true,bne_iff_ne]
  constructor
  · intro h j i hi v m
    obtain ⟨x,_,diff,eq⟩ := r.reachAC j i hi v m
    have same : first (r.hit x) = last (r.hit x) p :=
      Classical.byContradiction fun ne => h x ⟨ne,diff⟩
    rw [controls,eq] at same
    exact same rfl rfl
  intro yes x bad
  exact bad.1 ((controls _ _).mpr fun a _ => yes _ _ ((r.hit x).inside a) _ _)

def phases (x : r.X) := four s o (first (r.hit x)) (last (r.hit x) p) (r.ac x)
def passes := fail g (r.phases p s o) r.w = 0

theorem result : r.passes g p s o ↔ s.1 = s.2 ∨ ∀ j, (p j).good := by
  rw [passes,accepts _ _ _ r.unit r.live,← r.unchanged p]
  unfold phases movedLetter
  by_cases eq : s.1 = s.2
  · simp [price,eq]
  simp [price,eq]

def canPass := ∃ p, r.passes g p s o

theorem capacity (fixed : keeps s) : r.canPass g s o ↔ ∀ j, (q j).possible := by
  have neq := (criterion s).mp fixed
  simp only [canPass,result,neq,false_or,← order_iff]
  exact Classical.skolem.symm

theorem reversible (blind : ¬keeps s) : r.canPass g s o := by
  obtain ⟨p,_⟩ := common_program
  refine ⟨fun j => p (q j), (r.result _ _ _ _).mpr (.inl ?_)⟩
  simpa [criterion] using blind

end Start

abbrev Starts (F : Family) := ∀ t n, Start (Execution.ask F t n)
variable (F : Family) (r : Starts F) (g : Gate) (s : Device) (o : Other) (fixed : keeps s)

include fixed in
theorem test (t : F.Tape) :
    (∀ n, (r t n).canPass g s o) ↔ F.tests t Reading.possible := by
  simp only [Start.capacity _ _ _ _ fixed,Family.tests,Execution.ask,Execution.Idx,Prod.forall]

include fixed in
theorem complete (limits : F.Limits) (work : F.Work)
    (supply : ∀ t, F.issued t → ∀ n, (r t n).canPass g s o)
    (issue : ∀ t, F.liftCandidate t → (∀ n, (r t n).canPass g s o) → F.issued t) :
    F.Conclusion := by
  apply F.sameFamily limits _ work
  exact ⟨fun t ht => (test F r g s o fixed t).mp (supply t ht),
    fun t ht ok => issue t ht ((test F r g s o fixed t).mpr ok)⟩

include fixed in
theorem image (limits : F.Limits) (work : F.Work) (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ ∀ n, (r t n).canPass g s o := by
  constructor
  · intro sol
    obtain ⟨t,_,here,ok⟩ := limits.backward x sol
    exact ⟨t,here,(test F r g s o fixed t).mpr ((F.capacity t).mpr ok)⟩
  rintro ⟨t,here,ok⟩
  have small := limits.count t ((F.capacity t).mp ((test F r g s o fixed t).mp ok))
  exact limits.forward t x here (F.recoverSource work t ((F.transfer work t).mpr small))

theorem by_order (comparison : earlier s) (limits : F.Limits) (work : F.Work)
    (supply : ∀ t, F.issued t → ∀ n, (r t n).canPass g s o)
    (issue : ∀ t, F.liftCandidate t → (∀ n, (r t n).canPass g s o) → F.issued t) :
    F.Conclusion :=
  complete F r g s o ((two_inputs s).mp comparison) limits work supply issue

end
end D0.Independent.Echo.Oriented
