import GRFinish

/-!
Exact converses for the *logical* endpoint. No assumption of the
physical acceptance contract is edited by these equivalences.
-/
namespace D0.GRFinish.Family

open Filter Topology

variable (F : Family)

def image (p : F.Tape → Prop) (x : F.Field) : Prop := ∃ t, p t ∧ F.tends t x

def zeroSource (t : F.Tape) := F.small t (fun n => (F.stage t n).pull)
def available (t : F.Tape) := F.tests t Reading.possible

/-- The source bound needs only the right inverse. No price has been used. -/
theorem source_from_right
    (right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (t : F.Tape) (h : F.zeroSource t) :
    Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) := by
  refine squeeze_zero (fun _ => norm_nonneg _) (fun n => ?_) h
  let s := F.stage t n
  have eq : s.pull.comp s.lift = s.source :=
    ContinuousLinearMap.ext fun v => congrArg s.source (right t n v)
  calc
    ‖s.source‖ = ‖s.pull.comp s.lift‖ := congrArg norm eq.symm
    _ ≤ ‖s.pull‖ * ‖s.lift‖ := s.pull.opNorm_comp_le _
    _ ≤ (1 + ‖s.lift‖) * ‖s.pull‖ := by
      rw [mul_comm]
      exact mul_le_mul_of_nonneg_right (by simp) (norm_nonneg _)

/-- A useful intermediate conclusion. The image of the finite tests, the
image of zero pullback and the geometric solution set coincide. -/
theorem images (l : F.Limits)
    (right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project)
    (x : F.Field) :
    (F.image F.available x ↔ F.solves x) ∧ (F.image F.zeroSource x ↔ F.solves x) := by
  have ok : F.solves x → F.image F.available x := by
    intro sol
    obtain ⟨t,_,hx,pass⟩ := l.backward x sol
    exact ⟨t,(F.capacity t).mpr pass,hx⟩
  have step : F.image F.available x → F.image F.zeroSource x := by
    rintro ⟨t,h,hx⟩
    exact ⟨t,l.count t ((F.capacity t).mp h),hx⟩
  have go : F.image F.zeroSource x → F.solves x := by
    rintro ⟨t,h,hx⟩
    exact l.forward t x hx (F.source_from_right right t h)
  exact ⟨⟨go ∘ step,ok⟩,⟨go,step ∘ ok⟩⟩

/-- Necessary and sufficient replacement of Admission when Work and
Limits are given. An issued representative of the same field suffices.
No universal realizability of every admissible candidate is inferred. -/
theorem exact_admission (l : F.Limits) (w : F.Work) :
    F.Conclusion ↔
      (∀ t, F.issued t → F.zeroSource t) ∧
      (∀ x, F.image F.available x → F.image F.issued x) := by
  constructor
  · intro c
    refine ⟨fun t h => (F.transfer w t).mp (c.2.1 t h),?_⟩
    intro x hx
    obtain ⟨t,h,tx,_⟩ := (c.2.2.2.2 x).mp ((F.images l w.right x).1.mp hx)
    exact ⟨t,h,tx⟩
  · rintro ⟨ok,cover⟩
    have still (t : F.Tape) (h : F.issued t) : F.stationary t :=
      (F.transfer w t).mpr (ok t h)
    have take (x : F.Field) (s : F.solves x) : F.image F.issued x :=
      cover x ((F.images l w.right x).1.mpr s)
    refine ⟨w.positive,still,?_,?_,?_⟩
    · obtain ⟨t,x,tx,fail⟩ := l.offShell
      exact ⟨t,x,tx,fail,fun h => fail (l.forward t x tx (F.recoverSource w t h))⟩
    · obtain ⟨x,k,s⟩ := l.inhabited
      obtain ⟨t,h,tx⟩ := take x s
      exact ⟨t,x,h,tx,k,s⟩
    · intro x
      constructor
      · intro s
        obtain ⟨t,h,tx⟩ := take x s
        exact ⟨t,h,tx,still t h⟩
      · rintro ⟨t,h,tx,_⟩
        exact (F.images l w.right x).2.mp ⟨t,ok t h,tx⟩

/-- The exact price information that survives in Conclusion if
Admission, the geometric Limits and the right inverse are already supplied.
Physical A-D additionally asks for the full off-shell covector. -/
theorem exact_work (a : F.Admission) (l : F.Limits)
    (right : ∀ t n, Function.RightInverse (F.stage t n).lift (F.stage t n).project) :
    F.Conclusion ↔ (∀ t n, 0 < (F.stage t n).gain) ∧
      (∀ t, F.issued t → F.stationary t) ∧
      (∃ t x, F.tends t x ∧ ¬ F.solves x ∧ ¬ F.stationary t) := by
  constructor
  · intro c
    exact ⟨c.1,c.2.1,c.2.2.1⟩
  · rintro ⟨pos,stat,bad⟩
    have lift (x : F.Field) (s : F.solves x) : F.image F.issued x := by
      obtain ⟨t,c,tx,b⟩ := l.backward x s
      exact ⟨t,a.allowed t c ((F.capacity t).mpr b),tx⟩
    refine ⟨pos,stat,bad,?_,?_⟩
    · obtain ⟨x,k,s⟩ := l.inhabited
      obtain ⟨t,h,tx⟩ := lift x s
      exact ⟨t,x,h,tx,k,s⟩
    · intro x
      constructor
      · intro s
        obtain ⟨t,h,tx⟩ := lift x s
        exact ⟨t,h,tx,stat t h⟩
      · rintro ⟨t,h,tx,_⟩
        exact (F.images l right x).1.mp ⟨t,a.required t h,tx⟩


/-- Change only which tapes are issued. Prices and all comparisons stay fixed. -/
def give (I : F.Tape → Prop) : Family := { F with issued := I }

def least (t : F.Tape) := F.liftCandidate t ∧ F.available t

theorem range_iff (I : F.Tape → Prop) :
    (F.give I).Admission ↔
      (∀ t, F.least t → I t) ∧ (∀ t, I t → F.available t) :=
  ⟨fun a => ⟨fun t h => a.allowed t h.1 h.2,a.required⟩,
    fun h => ⟨h.2,fun t c p => h.1 t ⟨c,p⟩⟩⟩

theorem extremes :
    (F.give F.least).Admission ∧ (F.give F.available).Admission :=
  ⟨(F.range_iff _).mpr ⟨fun _ h => h,fun _ h => h.2⟩,
   (F.range_iff _).mpr ⟨fun _ h => h.2,fun _ h => h⟩⟩

/-- Universal robustness under exactly the freedom in Admission, with
no assumption about the price or limits. This is a logical test. -/
theorem between :
    (∀ I, (F.give I).Admission → (F.give I).Conclusion) ↔
      (F.give F.least).Conclusion ∧ (F.give F.available).Conclusion := by
  constructor
  · exact fun h => ⟨h _ F.extremes.1,h _ F.extremes.2⟩
  · rintro ⟨lo,hi⟩ I a
    obtain ⟨need,may⟩ := (F.range_iff I).mp a
    refine ⟨lo.1,fun t p => hi.2.1 t (may t p),lo.2.2.1,?_,?_⟩
    · obtain ⟨t,x,p,tx,c,s⟩ := lo.2.2.2.1
      exact ⟨t,x,need t p,tx,c,s⟩
    · intro x
      constructor
      · intro s
        obtain ⟨t,p,tx,z⟩ := (lo.2.2.2.2 x).mp s
        exact ⟨t,need t p,tx,z⟩
      · rintro ⟨t,p,tx,z⟩
        exact (hi.2.2.2.2 x).mpr ⟨t,may t p,tx,z⟩

def fading (t : F.Tape) := Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0)

/-- A tape failing the finite tests is allowed to have the same limiting
field as a tape that passes. The two tapes need not agree pointwise. -/
def coverage := ∀ x, F.image F.fading x → F.image F.available x

/-- Exact converse for the third premise. The two extreme policies recover
the lower and upper requirements for all admissions. An independently
checked source-coverage condition is exactly what is still needed. -/
theorem exact_limits (w : F.Work) :
    F.Limits ↔ (F.give F.least).Conclusion ∧ (F.give F.available).Conclusion ∧
      F.coverage := by
  constructor
  · intro l
    have all (I : F.Tape → Prop) (a : (F.give I).Admission) : (F.give I).Conclusion := by
      have m : (F.give I).Limits :=
        ⟨l.inhabited,l.offShell,l.count,l.forward,l.backward⟩
      exact (F.give I).sameFamily m a ⟨w.positive,w.right,w.residual⟩
    refine ⟨all _ F.extremes.1,all _ F.extremes.2,?_⟩
    rintro x ⟨t,h,tx⟩
    exact (F.images l w.right x).1.mpr (l.forward t x tx h)
  · rintro ⟨lo,hi,map⟩
    refine ⟨?_,?_,?_,?_,?_⟩
    · obtain ⟨_,x,_,_,curved,sol⟩ := lo.2.2.2.1
      exact ⟨x,curved,sol⟩
    · obtain ⟨t,x,tx,bad,_⟩ := lo.2.2.1
      exact ⟨t,x,tx,bad⟩
    · intro t pass
      exact (F.transfer w t).mp (hi.2.1 t ((F.capacity t).mpr pass))
    · intro t x tx zero
      obtain ⟨u,p,ux⟩ := map x ⟨t,zero,tx⟩
      exact (hi.2.2.2.2 x).mpr ⟨u,p,ux,hi.2.1 u p⟩
    · intro x sol
      obtain ⟨t,p,tx,_⟩ := (lo.2.2.2.2 x).mp sol
      change F.liftCandidate t ∧ F.available t at p
      exact ⟨t,p.1,tx,(F.capacity t).mp p.2⟩

theorem all_admissions (w : F.Work) :
    F.Limits ↔ (∀ I, (F.give I).Admission → (F.give I).Conclusion) ∧ F.coverage := by
  rw [F.exact_limits w,F.between,and_assoc]

end D0.GRFinish.Family
